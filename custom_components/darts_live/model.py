from datetime import date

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
    d = {"match":" – ".join(names),"live":live}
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
    return {"date":r["played_on"],"name":a["name"]+" – "+b["name"],
            "score":str(a["score"])+":"+str(b["score"])}

def demo(t):
    k = t%12
    d = parse({"players":["Martin Schindler","Luke Littler"],"score":[2,1],
        "set_scores":[[min(k//3,2),min(k//4,2)]],"averages":[98.1+k/10,101.2],
        "statistics":[{"180s":3+k//4,"checkout_rate":"42 %"},{"180s":5,"checkout_rate":"48 %"}]})
    if k>=9:
        d={"live":False}
    return dict(d,status="DEMO",schedule=["Humphries – Cross"],
        results=[{"date":"Demo","name":"Schindler – Littler","score":"3:1"}] if k>=9 else
        [{"date":"Demo","name":"Price – Smith","score":"3:2"}])
