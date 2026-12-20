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

EXTRA_STATS = ("scores_140_plus", "scores_100_plus", "checkout_hits",
               "checkout_attempts", "checkouts_100_plus")


def player_stats(raw, index):
    """Live v1 returns pairs by metric in the same order as players."""
    if isinstance(raw, dict):
        extra = {name: pair(raw.get(name))[index] for name in EXTRA_STATS}
        hits = extra["checkout_hits"]
        attempts = extra["checkout_attempts"]
        rate = pair(raw.get("checkout_percent"))[index]
        if rate is None and str(hits).isdigit() and str(attempts).isdigit() and 0 <= int(hits) <= int(attempts) and int(attempts):
            rate = round(100 * int(hits) / int(attempts), 2)
        return dict(extra, checkout=rate, max180=pair(raw.get("maximums"))[index],
                    highest_checkout=pair(raw.get("highest_checkout"))[index])
    legacy = pair(raw)[index]
    legacy = legacy if isinstance(legacy, dict) else {}
    return dict({name: legacy.get(name) for name in EXTRA_STATS},
                checkout=legacy.get("checkout_rate"), max180=legacy.get("180s"),
                highest_checkout=legacy.get("highest_checkout"))


def ranking_table(data):
    """Keep only the dated identity/position tuples needed by the card."""
    day = date.fromisoformat(data["date"]).isoformat()
    rows = []
    for row in data["table"]:
        if not isinstance(row, dict):
            continue
        name, position = row.get("name"), row.get("position")
        if not isinstance(name, str) or not name.strip():
            continue
        if type(position) is not int or position < 1:
            continue
        pid = row.get("player_id")
        rows.append([pid if isinstance(pid, str) else None, name.strip(), position])
    if not rows:
        raise ValueError("Keine PDC-Ränge")
    return {"date": day, "rows": rows}


def player_ids(players):
    return [p.get("player_id") if isinstance(p, dict) else None for p in players]


def parse(row,live=True):
    players = pair(row.get("players") or [row.get("player_1"),row.get("player_2")])
    names = [p.get("name") if isinstance(p,dict) else p for p in players]
    if not all(isinstance(n,str) and n for n in names):
        raise ValueError("players")
    d = {"match":" – ".join(names),"live":live, "countries":countries(players),
         "player_ids":player_ids(players)}
    sets = row.get("set_scores") or []
    for i in range(2):
        p = players[i] if isinstance(players[i],dict) else {}
        stats = player_stats(row.get("statistics"), i)
        for key,value in dict(player=names[i],sets=pair(row.get("score"))[i],
            legs=pair(sets[-1])[i] if isinstance(sets,list) and sets else None,
            average=p.get("average",pair(row.get("averages"))[i]),
            **stats).items():
            d[f"{key}_{i+1}"] = value if isinstance(value,(int,float,str)) else None
    return d

def is_world(r):
    event = r.get("event") or {}
    title = str(event.get("name","")).casefold()
    return ("world championship" in title or "world darts championship" in title) and not any(
        term in title for term in ("youth","junior","wdf","women","qualif"))


def remaining_points(row):
    """Optional explicit remaining scores, never inferred from sets, legs or averages."""
    fields = ("points_remaining", "remaining_points", "remaining_scores", "score_remaining",
              "points_left", "scores_remaining", "remaining")
    def valid(values):
        if not isinstance(values, (tuple,list)) or len(values) != 2:
            return None
        if all(str(v).isascii() and str(v).isdigit() and len(str(v))<=3 and 0<=int(v)<=501
               for v in values):
            return [int(v) for v in values]
        return None

    for source in (row, row.get("current_leg"), row.get("leg")):
        if not isinstance(source, dict):
            continue
        players = pair(source.get("players"))
        for field in fields:
            points = valid(source.get(field))
            if points is None and all(isinstance(p, dict) for p in players):
                points = valid([p.get(field) for p in players])
            if points is not None:
                return points
    return None


def details(row):
    players = pair(row.get("players") or [row.get("player_1"),row.get("player_2")])
    turn = row.get("throwing", row.get("thrower") or row.get("throwing_player_id"))
    if isinstance(turn,dict):
        turn = turn.get("player_id") or turn.get("name")
    who = None
    for i, player in enumerate(players,1):
        p = player if isinstance(player,dict) else {"name":player}
        if p.get("throwing") is True or (turn and turn in (p.get("player_id"),p.get("name"))):
            who = i
    # A null index is normal between legs. Index zero is the first player.
    if "throwing" in row and (turn is None or type(turn) is int or turn in ("0","1")):
        who = int(turn)+1 if turn in (0,1,"0","1") else None
    sets = []
    for line in (row.get("set_scores") or [])[:13] if isinstance(row.get("set_scores"),list) else []:
        a,b = pair(line)
        if str(a).isdigit() and str(b).isdigit():
            sets.append([int(a),int(b)])
        else:
            sets.append([None,None])
    return {"round":row.get("round"),"throwing":who,"sets":sets,
            "remaining_points":remaining_points(row),
            "best_of":row.get("best_of_sets"), "statistics_at":row.get("statistics_at")}


def result(r):
    a,b = r["winner"],r["loser"]
    return {"round":r.get("round"),"wm":is_world(r),"countries":countries([a,b]), "date":r["played_on"],"name":a["name"]+" – "+b["name"],
            "player_ids":player_ids([a,b]),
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
    return {"name": info["match"], "at": at, "countries": info.get("countries", {}),
            "player_ids": info["player_ids"]}


def demo(t, now=None):
    """Two alternating simulated matches. No archive writes or network calls."""
    k = t % 12
    now = now or datetime.now(timezone.utc)
    games = [("Martin Schindler", "Luke Littler"), ("Luke Humphries", "Rob Cross")]
    current, following = games[::1 if (t // 12) % 2 == 0 else -1]
    d = {"live": False}
    if k < 9:
        legs = [[0,0],[0,0],[0,0],[1,0],[1,0],[1,1],[1,1],[2,1],[2,2]][k]
        rest = [[501,501],[281,321],[81,121],[501,501],[221,184],[501,501],[161,84],[100,120],[40,85]][k]
        d = parse({"players":current, "score":[2,1], "set_scores":[[3,1],[1,3],[3,2],legs],
                   "averages":[round(98.1+k/10,1),101.2],
                   "statistics":{"maximums":[3+k//4,5],"highest_checkout":[124,101],
                                 "scores_140_plus":[8+k//3,11+k//4],
                                 "scores_100_plus":[19+k,23+k],
                                 "checkout_hits":[7+legs[0],6+legs[1]],
                                 "checkout_attempts":[17+2*legs[0],13+2*legs[1]],
                                 "checkouts_100_plus":[2,1]}})
        d.update(round="second_round", throwing=1+k%2, best_of=5,
                 sets=[[3,1],[1,3],[3,2],legs], remaining_points=rest)
    start = now + timedelta(seconds=(12-k)*10)
    games_today = [{"name":" – ".join(following), "at":int(start.timestamp())},
                   {"name":"Niko Springer – Michael van Gerwen", "at":int(start.timestamp())+2700},
                   {"name":"Gabriel Clemens – Gary Anderson", "at":int(start.timestamp())+5400}]
    results = [{"date":"Demo","name":"Gerwyn Price – Michael Smith","score":"3:2"},
               {"date":"Demo","name":"Max Hopp – Danny Noppert","score":"3:1"}]
    if k >= 9:
        results.insert(0, {"date":"Demo","name":" – ".join(current),"score":"3:1"})
    return dict(d, status="DEMO", schedule=[g["name"] for g in games_today],
                fixtures=games_today, results=results,
                tomorrow=[{"name":"Ricardo Pietreczko – Stephen Bunting",
                           "at":int((now+timedelta(days=1)).replace(hour=14,minute=0,second=0).timestamp())}])
