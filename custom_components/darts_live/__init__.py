from datetime import timedelta
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.helpers.storage import Store
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.util import dt
import logging
from .model import demo, parse, result, expired, fixture

PLATFORMS = ["sensor","binary_sensor"]

class Scores(DataUpdateCoordinator):
    def __init__(self,hass,entry):
        super().__init__(hass,logging.getLogger(__name__),name="Darts Live",config_entry=entry,
                         update_interval=timedelta(seconds=10),always_update=False)
        self.cfg = entry.options or entry.data
        self.store = Store(hass,1,"darts_live.results")
        self.saved = None
        self.next_list = 0
        self.schedule = []
        self.fixtures = []
        self.tick = -1
        self.calls = 0
        self.status = ""

    async def get(self,path,**params):
        cid = self.cfg.get("competition_id","").strip()
        if cid:
            params["competition_id"] = cid
        self.calls += 1
        async with async_get_clientsession(self.hass).get(
            "https://api.dartsapi.com/v1/"+path,params=params,timeout=12,
            headers={"Authorization":"Bearer "+self.cfg["api_key"]},allow_redirects=False) as res:
            if res.status != 200:
                raise UpdateFailed(f"{path} HTTP {res.status}")
            rows = (await res.json())["data"]
            if not isinstance(rows,list):
                raise UpdateFailed("Unbekanntes API-Format")
            return rows

    async def _async_update_data(self):
        now = dt.now()
        cfg = self.cfg
        if expired(now.date()):
            if self.saved != {}:
                await self.store.async_remove()
            self.saved = {}
            self.schedule = []
            self.update_interval = timedelta(hours=12)
            return {"status":"Archiv abgelaufen","results":[],"schedule":[],"live":False,"favorite":False}
        if self.saved is None:
            self.saved = await self.store.async_load() or {}
        if cfg["mode"] == "Demo":
            self.tick += 1
            d = demo(self.tick,now)
        else:
            d = {"live":False}
            self.update_interval = timedelta(seconds=60)
            if now.date().isoformat() <= "2027-01-03":
                try:
                    rows = await self.get("live")
                    if rows:
                        d = parse(rows[0])
                        self.update_interval = timedelta(seconds=int(cfg["interval"]))
                except Exception as exc:
                    self.update_interval = timedelta(minutes=5)
                    return {"status":str(exc) if isinstance(exc,UpdateFailed) else "API oder Datenformat prüfen",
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
                    if now.date().isoformat() <= "2027-01-03":
                        fixtures = await self.get("fixtures",**{"from":end,"to":end})
                        self.fixtures = [f for row in fixtures if (f := fixture(row))]
                        self.fixtures.sort(key=lambda f: f["at"] or float("inf"))
                        self.schedule = [f["name"] for f in self.fixtures]
                except Exception as exc:
                    self.status = str(exc) if isinstance(exc,UpdateFailed) else "Spielplan oder Ergebnisse prüfen"
            d["fixtures"] = [f for f in self.fixtures if f["name"] != d.get("match")]
            d["schedule"] = [f["name"] for f in d["fixtures"]]
            d.update(status=self.status or "DartsAPI",
                     results=sorted(self.saved.values(),key=lambda x:x["date"],reverse=True),calls=self.calls)
            if now.date().isoformat() > "2027-01-04":
                d["status"]="Archiv"
        d["favorite"] = bool(d["live"] and any(f.strip().lower() in d["match"].lower()
            for f in cfg.get("favorites","").split(",") if f.strip()))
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

