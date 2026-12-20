from datetime import timedelta, timezone
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.helpers.storage import Store
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.util import dt
import logging
from .model import demo, parse, result, expired, fixture, is_world, details, ranking_table

PLATFORMS = ["sensor","binary_sensor"]

class Scores(DataUpdateCoordinator):
    def __init__(self,hass,entry):
        super().__init__(hass,logging.getLogger(__name__),name="Darts Live",config_entry=entry,
                         update_interval=timedelta(seconds=10),always_update=False)
        self.cfg = entry.options or entry.data
        self.store = Store(hass,1,"darts_live.results")
        self.rank_store = Store(hass,1,"darts_live.rankings")
        self.rank_cache = None
        self.saved = None
        self.next_list = 0
        self.schedule = []
        self.fixtures = []
        self.tick = -1
        self.calls = 0
        self.status = ""

    async def get(self,path,**params):
        cid = self.cfg.get("competition_id","").strip()
        if cid and path != "order-of-merit" and self.cfg["mode"] != "DartsAPI Free":
            params["competition_id"] = cid
        self.calls += 1
        async with async_get_clientsession(self.hass).get(
            "https://api.dartsapi.com/v1/"+path,params=params,timeout=12,
            headers={"Authorization":"Bearer "+self.cfg["api_key"]},allow_redirects=False) as res:
            if res.status != 200:
                raise UpdateFailed(f"{path} HTTP {res.status}")
            rows = (await res.json())["data"]
            if path == "order-of-merit":
                return ranking_table(rows)
            if not isinstance(rows,list):
                raise UpdateFailed("Unbekanntes API-Format")
            return rows

    async def rankings(self, now):
        """One lookup per local day across reloads. Isolate ranking failures from scores."""
        today = now.date().isoformat()
        if self.rank_cache is None:
            try:
                cached = await self.rank_store.async_load()
                self.rank_cache = cached if isinstance(cached, dict) else {}
            except Exception:
                self.rank_cache = {}
        if self.rank_cache.get("checked") != today and today <= "2027-01-04":
            params = {}
            if self.cfg["mode"] == "DartsAPI Free":
                params["date"] = (now.astimezone(timezone.utc).date()-timedelta(days=1)).isoformat()
            try:
                self.rank_cache = await self.get("order-of-merit", **params)
            except Exception as exc:
                logging.getLogger(__name__).warning("PDC-Rangliste nicht verfügbar (%s)", type(exc).__name__)
            self.rank_cache["checked"] = today
            try:
                await self.rank_store.async_save(self.rank_cache)
            except Exception:
                logging.getLogger(__name__).warning("PDC-Rangliste nur im Arbeitsspeicher verfügbar")
        return self.rank_cache

    async def free_results(self, now):
        """One outbound request on startup and every four hours, in the free UTC window."""
        self.update_interval = timedelta(hours=4)
        day = (now.astimezone(timezone.utc).date()-timedelta(days=1)).isoformat()
        out = {"live":False,"status":"Archiv","schedule":[],"fixtures":[],
               "source_day":day, "received":0, "matched":0}
        if "2026-12-11" <= day <= "2027-01-03":
            try:
                rows = await self.get("results", **{"from":day, "to":day,
                                                     "organiser":"pdc", "limit":200})
                out["received"] = len(rows)
                matches = {}
                for r in rows:
                    if not isinstance(r,dict) or not r.get("event"):
                        raise ValueError("event")
                    if not is_world(r) or r.get("played_on") != day:
                        continue
                    if r.get("result_status","final") not in ("final","settled","completed"):
                        continue
                    matches[r["match_id"]] = result(r)
                updated = {**self.saved, **matches}
                if updated != self.saved:
                    await self.store.async_save(updated)
                    self.saved = updated
                out.update(status="DartsAPI Free",matched=len(matches))
            except UpdateFailed as exc:
                out["status"] = str(exc)
            except (TypeError, KeyError, ValueError, AttributeError):
                out["status"] = "Datenformat pr�fen"
            except Exception:
                out["status"] = "Abruf oder Archivierung fehlgeschlagen"
        out["results"] = sorted([r for r in self.saved.values() if r.get("wm")],
                                key=lambda r:r["date"], reverse=True)
        out["calls"] = self.calls
        return out

    async def _async_update_data(self):
        now = dt.now()
        cfg = self.cfg
        if expired(now.date()):
            if self.rank_cache != {}:
                await self.rank_store.async_remove()
            self.rank_cache = {}
            if self.saved != {}:
                await self.store.async_remove()
            self.saved = {}
            self.schedule = []
            self.fixtures = []
            self.tomorrow = []
            self.update_interval = timedelta(hours=12)
            return {"status":"Archiv abgelaufen","results":[],"schedule":[],"live":False,"favorite":False}
        if self.saved is None:
            self.saved = await self.store.async_load() or {}
        ranks = {} if cfg["mode"] == "Demo" else await self.rankings(now)
        if cfg["mode"] == "Demo":
            self.tick += 1
            d = demo(self.tick,now)
        elif cfg["mode"] == "DartsAPI Free":
            d = await self.free_results(now)
        else:
            d = {"live":False}
            self.tomorrow = getattr(self, "tomorrow", [])
            self.update_interval = timedelta(seconds=60)
            if now.date().isoformat() <= "2027-01-03":
                try:
                    rows = await self.get("live")
                    if rows:
                        d = parse(rows[0])
                        d.update(details(rows[0]))
                        self.update_interval = timedelta(seconds=int(cfg["interval"]))
                except Exception as exc:
                    self.update_interval = timedelta(minutes=5)
                    return {"mode":cfg["mode"],"rankings":ranks,"status":str(exc) if isinstance(exc,UpdateFailed) else "API oder Datenformat prüfen",
                            "results":list(self.saved.values()),"schedule":self.schedule,"live":None,"favorite":None}
            else:
                self.update_interval = timedelta(minutes=15)
            if now.timestamp() >= self.next_list:
                self.next_list = now.timestamp()+900
                self.status = ""
                try:
                    end = min(now.date().isoformat(),"2027-01-03")
                    start = max("2026-12-10",(now.date()-timedelta(days=29)).isoformat())
                    if now.date().isoformat() <= "2027-01-04":
                        rows = await self.get("results",**{"from":start,"to":end,"organiser":"pdc","limit":200})
                        new = {**self.saved,**{r["match_id"]:result(r) for r in rows if r.get("winner") and r.get("loser")}}
                        if new != self.saved:
                            await self.store.async_save(new)
                            self.saved = new
                    self.schedule = []
                    self.fixtures = []
                    self.tomorrow = []
                    if now.date().isoformat() <= "2027-01-03":
                        fixtures = await self.get("fixtures",**{"from":end,"to":end})
                        self.fixtures = [f for row in fixtures if (f := fixture(row))]
                        self.fixtures.sort(key=lambda f: f["at"] or float("inf"))
                        self.schedule = [f["name"] for f in self.fixtures]
                        following = (now.date()+timedelta(days=1)).isoformat()
                        if following <= "2027-01-03":
                            upcoming = await self.get("fixtures", **{"from":following,"to":following})
                            self.tomorrow = [f for row in upcoming if (f := fixture(row))]
                except Exception as exc:
                    self.status = str(exc) if isinstance(exc,UpdateFailed) else "Spielplan oder Ergebnisse pr�fen"
            d["tomorrow"] = self.tomorrow
            d["fixtures"] = [f for f in self.fixtures if f["name"] != d.get("match")]
            d["schedule"] = [f["name"] for f in d["fixtures"]]
            d.update(status=self.status or "DartsAPI",
                     results=sorted(self.saved.values(),key=lambda x:x["date"],reverse=True),calls=self.calls)
            if now.date().isoformat() > "2027-01-04":
                d["status"]="Archiv"
        d["favorite"] = bool(d["live"] and any(f.strip().lower() in d["match"].lower()
            for f in cfg.get("favorites","").split(",") if f.strip()))
        d["rankings"] = ranks
        d["mode"] = cfg["mode"]
        d["updated_at"] = now.isoformat()
        d["favorites"] = [f.strip() for f in cfg.get("favorites","").split(",") if f.strip()]
        return d

async def reload_entry(hass,entry):
    await hass.config_entries.async_reload(entry.entry_id)

async def async_setup_entry(hass,entry):
    c = Scores(hass,entry)
    await c.async_config_entry_first_refresh()
    entry.runtime_data = c
    await hass.config_entries.async_forward_entry_setups(entry,PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(reload_entry))
    return True

async def async_unload_entry(hass,entry):
    return await hass.config_entries.async_unload_platforms(entry,PLATFORMS)

async def async_remove_entry(hass,entry):
    await Store(hass,1,"darts_live.results").async_remove()
    await Store(hass,1,"darts_live.rankings").async_remove()
