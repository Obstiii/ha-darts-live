from datetime import date, datetime, timedelta, timezone

def expired(day):
    return day >= date(2027,1,16)

def pair(v):
    if isinstance(v,dict):
        return list(v.values())[:2] if len(v)>=2 else [None,None]
    if isinstance(v,(list,tuple)) and len(v)>=2:
        return v[:2]
    if isinstance(v,str):
        for sep in (":","-"):
            if sep in v:
                return v.split(sep,1)
    return [None,None]

def parse(row,live=True):
    players = pair(row.get("players") or [row.get("player_1"),row.get("player_2")])
    names = [p.get("name") if isinstance(p,dict) else p for p in players]
    if not all(isinstance(n,str) and n for n in names):
        raise ValueError("players")
    d = {"match":" – ".join(names),"live":live, "countries":countries(players)}
    sets = row.get("set_scores") or []
    for i in range(2):
        p = players[i] if isinstance(players[i],dict) else {}
        stats = pair(row.get("statistics"))[i] or {}
        if not isinstance(stats,dict):
            stats = {}
        for key,value in dict(player=names[i],sets=pair(row.get("score"))[i],
            legs=pair(sets[-1])[i] if isinstance(sets,list) and sets else None,
            average=p.get("average",pair(row.get("averages"))[i]),
            checkout=stats.get("checkout_rate"),max180=stats.get("180s")).items():
            d[f"{key}_{i+1}"] = value if isinstance(value,(int,float,str)) else None
    return d

def result(r):
    a,b = r["winner"],r["loser"]
    return {"countries":countries([a,b]), "date":r["played_on"],"name":a["name"]+" – "+b["name"],
            "score":str(a["score"])+":"+str(b["score"])}


def countries(players):
    codes = {}
    for p in players:
        if isinstance(p, dict) and p.get("name"):
            code = p.get("country_code") or p.get("country")
            if isinstance(code, str) and len(code) <= 12:
                codes[p["name"]] = code
    return codes


def fixture(row):
    """Preserve provider offsets. A bare time without a zone is ambiguous."""
    try:
        info = parse(row, False)
    except (ValueError, KeyError, TypeError):
        return None
    stamp = row.get("starts_at") or row.get("start_time")
    try:
        when = datetime.fromisoformat(stamp)
        at = int(when.timestamp()) if when.tzinfo else None
    except (TypeError, ValueError, OverflowError, OSError):
        at = None
    return {"name": info["match"], "at": at, "countries": info.get("countries", {})}


def demo(t, now=None):
    """Two alternating simulated matches. No archive writes or network calls."""
    k = t % 12
    now = now or datetime.now(timezone.utc)
    games = [("Martin Schindler", "Luke Littler"), ("Luke Humphries", "Rob Cross")]
    current, following = games[::1 if (t // 12) % 2 == 0 else -1]
    d = {"live": False}
    if k < 9:
        d = parse({"players":current, "score":[2,1], "set_scores":[[min(k//3,2),min(k//4,2)]],
                   "averages":[round(98.1+k/10,1),101.2],
                   "statistics":[{"180s":3+k//4,"checkout_rate":"42 %"},
                                 {"180s":5,"checkout_rate":"48 %"}]})
    start = now + timedelta(seconds=(12-k)*10)
    games_today = [{"name":" – ".join(following), "at":int(start.timestamp())},
                   {"name":"Niko Springer – Michael van Gerwen", "at":int(start.timestamp())+2700},
                   {"name":"Gabriel Clemens – Gary Anderson", "at":int(start.timestamp())+5400}]
    results = [{"date":"Demo","name":"Gerwyn Price – Michael Smith","score":"3:2"},
               {"date":"Demo","name":"Max Hopp – Danny Noppert","score":"3:1"}]
    if k >= 9:
        results.insert(0, {"date":"Demo","name":" – ".join(current),"score":"3:1"})
    return dict(d, status="DEMO", schedule=[g["name"] for g in games_today],
                fixtures=games_today, results=results)
