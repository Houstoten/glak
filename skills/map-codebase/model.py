"""The scale model: checks its description against the code and gives everything a place. Used by build.py."""
import re
PARTS = {
 "gate": "entry with a limited number of slots", "stages": "chambers in a row, one process with several steps", "router": "arm that points to one of several exits", "queue": "tracks with waiting jobs",
 "clock": "scheduler or timer", "loop": "event loop or update cycle", "match": "board and lens, comparing with a list or index", "dial": "classify, score or measure",
 "model": "neural network or model call", "tree": "syntax tree, component tree or graph", "mill": "compile, transform or optimize", "chip": "kernels on a processor or GPU",
 "vectors": "glass cases with points: vector store or separate stores per tenant", "database": "tables on disk", "cache": "drawers with a fast way in and out", "log": "tape: append-only log, journal or trace",
 "merge": "several inputs become one", "collect": "waits until all owed parts are there", "requests": "small services that answer requests", "writer": "clock, press and book: scheduled documents",
 "charts": "aggregates and statistics", "screen": "user interface or rendered output", "plugs": "adapters, drivers or plugins", "toolbox": "shared library", "checks": "build, tests and quality gates", "watch": "monitoring and operations"}
BUS_X, X, Z, RISE = 17.5, 21, 23, 5

def prepare(M, S, stops, fs, read, anchor, say):
    """M: the "model" of map.json. Returns the data of the page, or None if something is wrong."""
    n0 = [0]
    def no(w, t): n0[0] += 1; say(w, t)
    def text(w, o, k, most, need=True):
        v = o.get(k)
        if not v: need and no(w, f'"{k}" is missing')
        elif not isinstance(v, str) or len(v) > most: no(w, f'"{k}" must be a text of at most {most} characters, it has {len(v)}')
    areas = {a["id"]: a for a in S["areas"]}; topics = {t["id"]: t for t in stops}; P, O = M.get("stations", []), M.get("outside", []); at = {}
    if not 3 <= len(P) <= 24: no("model", f'needs 3 to 24 "stations", it has {len(P)}')
    for p in P + O:
        w = f"station {p.get('id')}"; text(w, p, "n", 24); out = p in O
        if not re.fullmatch(r"[a-z][a-z0-9-]*", p.get("id") or "") or p["id"] in at: no(w, "id is missing, used twice or not lowercase"); continue
        at[p["id"]] = p; xy = p.get("at")
        if not (isinstance(xy, list) and len(xy) == 2 and all(isinstance(v, (int, float)) for v in xy) and xy[1] == int(xy[1])): no(w, '"at" must be [column, row], the row is a whole number'); p["at"] = [0, 0]
        if any(len(x) > 13 for x in (p.get("n") or "").split()): no(w, f"a word in the name has more than 13 characters: {p['n']!r}")
        if out: p["part"] = "box"; continue
        text(w, p, "form", 190)
        if p.get("part") not in PARTS: no(w, f"unknown part {p.get('part')!r}. Choose from: " + ", ".join(PARTS))
        a = areas.get(p.get("area"))
        if not a: no(w, f"unknown area {p.get('area')!r}"); p["topics"] = p["folders"] = []; continue
        own = [t["id"] for t in stops if t["area"] == a["id"]]; p["whole"] = "topics" not in p; p.setdefault("topics", own)
        for t in p["topics"]: t in own or no(w, f"topic {t!r} is not in the area {a['id']}")
        p["topics"] or no(w, "has no topic, so there is nothing to open"); F = {q["p"]: q for q in a["packages"]}
        for f in p.get("folders", []): f in F or no(w, f"folder {f!r} is not in the area {a['id']}")
        p["_dirs"] = p.get("folders") or list(F)
    if n0[0]: return
    for t in stops: sum(t["id"] in p["topics"] for p in P) == 1 or no("model", f"topic {t['id']!r} is on {sum(t['id'] in p['topics'] for p in P)} stations, it must be on one")
    for a in areas.values():
        Q = [p for p in P if p["area"] == a["id"]]; given = [f for p in Q for f in p.get("folders", [])]; rest = [q["p"] for q in a["packages"] if q["p"] not in given]
        if len(given) != len(set(given)): no("model", f"a folder of area {a['id']} is on two stations")
        free = [p for p in Q if "folders" not in p]
        if rest and not free: no("model", f"folders on no station: {', '.join(rest[:6])}")
        if len(Q) > 1 and rest and free: free[0]["rest"] = rest
        for p in Q: p.setdefault("folders", rest if free and p is free[0] else [])
    used = [p["part"] for p in P]
    for k in set(used):
        if used.count(k) > 2: no("model", f"the part {k!r} is used {used.count(k)} times. Take a part that shows what each station does")
    # the broker: every lane, sender and reader is proven in the code
    B, ids = M.get("bus"), {p["id"] for p in P}; lanes = {}; plugs = 0; body = {}
    def code_of(p):
        if p["id"] not in body: body[p["id"]] = [read(f) or "" for f in fs if any(f == d or f.startswith(d + "/") for d in p["_dirs"])]
        return body[p["id"]]
    if B:
        text("bus", B, "n", 20); isinstance(B.get("row"), int) or no("bus", '"row" must be the row of the broker'); L = B.get("lanes", [])
        if not 2 <= len(L) <= 18: no("bus", f"needs 2 to 18 lanes, it has {len(L)}")
        for l in L:
            if not (3 <= len(l) <= 4 and l[1] and l[2]): no("bus", f"lane {l[:1]} needs a name, senders and readers"); continue
            lanes[l[0]] = l; proof = l[3] if len(l) > 3 else {}; q = re.compile(r"(\w+)\s*(?::\s*[\w.\[\]]+\s*)?[=:]\s*[\"'`]" + re.escape(l[0]) + r"[\"'`]")
            if len(l[0]) > 26: no("bus", f"lane name has more than 26 characters: {l[0]!r}")
            names = {m for f in fs for m in (q.findall(read(f)) if l[0] in (read(f) or "") else [])}; rx = re.compile(r"\b(" + "|".join(map(re.escape, names)) + r")\b") if names else None
            if not any(l[0] in (read(f) or "") for f in fs): no("bus", f"lane {l[0]!r}: this name is not in the code"); continue
            for x in l[1] + l[2]:
                plugs += 1
                if x not in ids: no("bus", f"lane {l[0]!r}: no station {x!r}"); continue
                if abs(at[x]["at"][1] - B["row"]) != 1: no("bus", f"{x!r} uses lane {l[0]!r}, so it must stand in a row beside the broker")
                if x in proof: anchor(f"lane {l[0]} at {x}", {"says": l[0], **proof[x]})
                elif not any(l[0] in c or rx and rx.search(c) for c in code_of(at[x])): no("bus", f"lane {l[0]!r}: neither the name nor its constant is in the folders of {x!r}. Correct it, or add proof as a fourth value: {{\"{x}\": {{\"file\": ..., \"find\": ...}}}}")
        any(p["at"][1] == B["row"] for p in P + O) and no("bus", f"row {B['row']} is the broker, no station can stand there")
        at_side = {r for p in P for r in [p["at"][1]] if abs(r - B["row"]) == 1}; at_side or no("bus", "no station stands beside the broker")
    # direct connections, each with the line that proves it
    K = []
    for l in M.get("links", []):
        w = f"link {l.get('from')} to {l.get('to')}"; text(w, l, "n", 60)
        if l.get("from") not in at or l.get("to") not in at or l["from"] == l["to"]: no(w, "needs two different stations"); continue
        if {l["from"], l["to"]} in [{k["a"], k["b"]} for k in K]: no(w, "these two are linked twice. One cable is enough, it works both ways"); continue
        K.append({"a": l["from"], "b": l["to"], "n": l.get("n"), "code": anchor(w, {"says": l.get("n", ""), **l.get("code", {})}) if l.get("code") else no(w, '"code" is missing: the place where one calls or feeds the other')})
    # pipelines: whole ways, from where the work comes in to where the result goes
    Q = M.get("pipelines", []); pair = [{k["a"], k["b"]} for k in K]; seen = set(); steps = 0; topics_seen = set()
    if len(Q) < 3 and not M.get("few"): no("model", f'needs all core pipelines, usually 4 to 7, it has {len(Q)}. If the system really has fewer than 3, say why in "few"')
    if len(Q) > 9: no("model", f"has {len(Q)} pipelines, at most 9. Keep the ones that most work passes through")
    for p in Q:
        w = f"pipeline {p.get('id')}"; text(w, p, "n", 36); text(w, p, "says", 120); text(w, p, "thing", 14, False); text(w, p, "starts", 170, False); text(w, p, "ends", 170, False); T = p.get("steps", [])
        if not re.fullmatch(r"[a-z][a-z0-9-]*", p.get("id") or "") or p["id"] in seen: no(w, "id is missing, used twice or not lowercase")
        seen.add(p.get("id"))
        if not 3 <= len(T) <= 12: no(w, f"needs 3 to 12 steps, it has {len(T)}")
        here = set(); first = last = None
        for i, s in enumerate(T):
            v = f"{w} step {i + 1}"; steps += 1; text(v, s, "n", 42); text(v, s, "say", 300); t = topics.get(s.get("topic")); C = s.setdefault("carries", [])
            if not t: no(v, f"no such topic: {s.get('topic')!r}")
            else:
                topics_seen.add(s["topic"])
                for j in s.get("steps", []): isinstance(j, int) and 0 <= j < len(t["steps"]) or no(v, f"topic {s['topic']} has no step {j}, they count from 0")
            if len(C) > 4 or any(len(c) > 40 for c in C): no(v, '"carries" has at most 4 rows of 40 characters')
            V = s.get("moves", []); out = []
            if not V:
                x = s.get("at")
                if x not in at: no(v, 'needs "moves", or "at" with the station that works'); continue
                V = [[x, x]]
            for m in V:
                a, b, lane = (list(m) + [None])[:3]
                if a not in at or b not in at: no(v, f"move {m}: unknown station"); continue
                if lane: lane in lanes and a in lanes[lane][1] and b in lanes[lane][2] or no(v, f"{a} to {b} is not on lane {lane!r}")
                elif a != b and {a, b} not in pair: no(v, f"no cable between {a} and {b}. Add a link, or name the lane")
                if first is None: first = a; here.add(a)
                if a not in here: no(v, f"the way is broken: nothing has reached {a!r} yet. Show the whole way, or start another pipeline")
                before = [q for q in out if q[2] == a and q[0] != q[2]]; out.append([a, lane, b, max(q[3] for q in before) + 1 if before and not s.get("together") else 0])
                here.add(b); last = b
            s["moves"] = [[*m[:3], i * .6] for i, m in enumerate(out)] if s.get("together") else out; s["at"] = sorted({q[2] for q in out}); s["small"] = bool(s.get("together")); s.pop("together", None)
        names = {o["id"] for o in O}
        if first and first not in names and not p.get("starts"): no(w, f'starts at {first!r}, in the middle of the system. Start where the work comes in (a station in "outside"), or say in "starts" why nothing comes before')
        if last and last not in names and not p.get("ends"): no(w, f'ends at {last!r}. Follow it to where the result goes (a station in "outside"), or say in "ends" why this is the end')
    miss = [t["n"] for t in stops if t["area"] == S["areas"][0]["id"] and t["id"] not in topics_seen]
    if miss: no("model", "topics of the main road in no pipeline: " + ", ".join(miss))
    if n0[0]: return
    return {**place(P, O, K, B, M, no), "pipes": Q, "plugs": plugs, "steps": steps}

def place(P, O, K, B, M, no):
    """columns and rows become positions; mats, rail and cables follow from them"""
    mats = M.get("mats") or [{"n": M.get("mat") or "System"}]; mat = {}
    for i, m in enumerate(mats):
        for x in m.get("stations", []): mat[x] = i
    rest = next((i for i, m in enumerate(mats) if "stations" not in m), None)
    for p in P:
        if p["id"] not in mat:
            if rest is None: no("mats", f"{p['id']!r} is on no mat"); return {}
            mat[p["id"]] = rest
    for x in mat: any(p["id"] == x for p in P) or no("mats", f"no station {x!r}")
    for m in mats: isinstance(m.get("level", 0), int) and 0 <= m.get("level", 0) <= 6 and len(m.get("n") or "") in range(1, 31) or no("mats", 'each needs "n" of at most 30 characters and "level" from 0 to 6')
    br = B["row"] if B else None; cw = BUS_X if B else X; lv = lambda p: mats[mat[p["id"]]].get("level", 0); near = [p for p in P if B and any(p["id"] in l[1] + l[2] for l in B["lanes"])]; end = max((p["at"][0] for p in near), default=None)
    if B and len({mat[p["id"]] for p in near}) > 1: no("mats", "all stations beside the broker must be on the same mat")
    if B and any(lv(p) for p in near): no("mats", "the mat of the broker has level 0")
    # columns: more room where another mat begins
    cols = sorted({p["at"][0] for p in P}); add = {}; extra = 0; last = None
    for c in cols:
        if last is not None:
            L, R = {mat[p["id"]] for p in P if p["at"][0] <= last}, {mat[p["id"]] for p in P if p["at"][0] >= c}
            if {mat[p["id"]] for p in P if p["at"][0] == c} - L and {mat[p["id"]] for p in P if p["at"][0] == last} - R: extra += 11 + (14.5 if B and last == end else 0)
        add[c] = extra; last = c
    x0, x1 = cols[0], cols[-1]; side = 14.5 if B and end == x1 else 0
    X_ = lambda c: c * cw + (add[c] if c in add else add[x0] - 10 if c < x0 else add[x1] + 10 + side if c > x1 else add[max(q for q in cols if q <= c)])
    rows = sorted({p["at"][1] for p in P} | ({br} if B else set())); z = {rows[0]: 0.0}; bw = len(B["lanes"]) * 1.2 + 1.2 if B else 0
    for a, b in zip(rows, rows[1:]):
        MA, MB = {mat[p["id"]] for p in P if p["at"][1] == a}, {mat[p["id"]] for p in P if p["at"][1] == b}
        z[b] = z[a] + (bw / 2 + 9.65 if br in (a, b) else Z + (0 if not (MA - MB and MB - MA) else 8 if {mats[i].get("level", 0) for i in MA} != {mats[i].get("level", 0) for i in MB} else 9))
    for p in P + O:
        c, r = p["at"]; p["x"] = X_(c); p["z"] = z[r] if r in z else z[rows[0]] - 24 * (rows[0] - r) if r < rows[0] else z[rows[-1]] + 24 * (r - rows[-1]) if r > rows[-1] else z[max(q for q in rows if q < r)]
        p["y"] = RISE * lv(p) if p in P else 0; p["floor"] = not (B and p["at"][1] == br - 1)
    for i, p in enumerate(P + O):
        for q in (P + O)[:i]:
            if abs(p["x"] - q["x"]) < 17 and abs(p["z"] - q["z"]) < 14: no("model", f"{p['id']!r} and {q['id']!r} stand in each other's way. In one row, stations need a distance of 1 column")
    bus = None
    if B: xs = [p["x"] for p in near]; a, b = min(xs) - 9, max(xs) + 9 + 14.5; bus = {"n": B["n"], "lanes": [l[:3] for l in B["lanes"]], "x": (a + b) / 2, "w": b - a, "z": z[br]}
    out = []
    for i, m in enumerate(mats):
        Q = [p for p in P if mat[p["id"]] == i]
        if not Q: no("mats", f"mat {m.get('n')!r} has no station"); continue
        a, b, c, d = min(p["x"] for p in Q) - 11.5, max(p["x"] for p in Q) + 11.5, min(p["z"] for p in Q) - 10, max(p["z"] for p in Q) + 17.5; d += 2.2 if b - a < 24 and len(m["n"]) > 10 and " " in m["n"] else 0  # a long name on a narrow mat takes two lines
        if bus and mat[near[0]["id"]] == i: a, b, c, d = min(a, bus["x"] - bus["w"] / 2 - 4), max(b, bus["x"] + bus["w"] / 2 + 4), min(c, bus["z"] - bw / 2 - 8), max(d, bus["z"] + bw / 2 + 8)
        out.append({"n": m["n"], "x": (a + b) / 2, "z": (c + d) / 2, "w": b - a, "d": d - c, "y": RISE * m.get("level", 0)})
    for i, m in enumerate(out):
        for q in out[:i]:
            if abs(m["x"] - q["x"]) < (m["w"] + q["w"]) / 2 - .2 and abs(m["z"] - q["z"]) < (m["d"] + q["d"]) / 2 - .2: no("mats", f"{m['n']!r} and {q['n']!r} lie on top of each other. A mat is a rectangle around its stations: no station of another mat can stand inside it")
        for o in O:
            if abs(o["x"] - m["x"]) < m["w"] / 2 + 5 and abs(o["z"] - m["z"]) < m["d"] / 2 + 4: no("model", f"{o['id']!r} is outside, but stands on the mat {m['n']!r}. Give it a free place beside the mats")
    at = {p["id"]: p for p in P + O}; G = cw / 2; lane_of = {}
    for i, k in enumerate(K):
        a, b = at[k["a"]], at[k["b"]]; j = lane_of.setdefault((a["at"][1], b["at"][1]), []); off = ((len(j) + 1) // 2) * (.9 if len(j) % 2 else -.9); off = max(-2.7, min(2.7, off)); j.append(i); s = 1 if b["x"] > a["x"] else -1; dx = abs(b["x"] - a["x"]); edge = 7.2
        A, Z_ = (a["x"] + s * edge, a["z"] - .8 + off * .5), (b["x"] - s * edge, b["z"] - .8 + off * .5); block = [q for q in P + O if q not in (a, b) and abs(q["z"] - a["z"]) < 9 and min(a["x"], b["x"]) < q["x"] < max(a["x"], b["x"])]
        if abs(a["z"] - b["z"]) < 1 and not block: way = [A, Z_]
        elif dx < 1: way = [A, (a["x"] + G + off, a["z"] - .8), (a["x"] + G + off, b["z"] - .8), (b["x"] + edge, b["z"] - .8)]; way[0] = (a["x"] + edge, a["z"] - .8)
        else:
            g1, g2 = a["x"] + s * (G + off * .6), b["x"] - s * (G + off * .6); back = min(a["z"], b["z"]) - 7.6 + off * .4 if abs(a["z"] - b["z"]) < 1 else (max(a["z"], b["z"]) - 7.6 + off * .4)
            way = [A, (g1, A[1]), (g1, back), (g2, back), (g2, Z_[1]), Z_]
            if dx < cw * 1.6: g = (a["x"] + b["x"]) / 2 + off * .6; way = [A, (g, A[1]), (g, Z_[1]), Z_]
        k.update(way=[[round(u, 2), round(v, 2)] for u, v in way], ya=a["y"], yb=b["y"])
    box = [min([m["x"] - m["w"] / 2 for m in out] + [o["x"] - 7 for o in O]), min([m["z"] - m["d"] / 2 for m in out] + [o["z"] - 6 for o in O]), max([m["x"] + m["w"] / 2 for m in out] + [o["x"] + 7 for o in O]), max([m["z"] + m["d"] / 2 for m in out] + [o["z"] + 11 for o in O])]
    keep = ("id", "n", "part", "form", "area", "topics", "folders", "whole", "rest", "x", "y", "z", "floor")
    return {"parts": [{k: p[k] for k in keep if k in p} for p in P], "outside": [{"id": o["id"], "n": o["n"], "x": o["x"], "y": 0, "z": o["z"], "floor": True} for o in O], "links": K, "mats": out, "bus": bus, "box": box, "az": M.get("az", -.36)}
