"""Writes a made-up project and its map: all parts, three levels, a second machine, cables, no broker.
python3 -I fixture.py <empty folder> <folder of the skill>"""
import json, sys, pathlib
out = pathlib.Path(sys.argv[1]); sys.path.insert(0, sys.argv[2]); sys.dont_write_bytecode = True
import model
P = list(model.PARTS); half = [P[:12], P[12:]]
for k, ids in enumerate(half):
    root = out / f"r{k}"; m = out / f"m{k}"; m.mkdir(parents=True, exist_ok=True); areas = []
    lay = {0: [(0, 4), (1, 4), (2, 2)], 1: [(0, 7), (1, 7)]}[k]; at = []; mats = []
    for r, n in lay: at += [[c, r] for c in range(n)]
    for a in range(3):
        mine = ids[a * 5:a * 5 + 5] if k else ids[a * 4:a * 4 + 4]; ts = []
        for p in mine:
            f = root / "src" / p / "main.py"; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(f"def run_{p}(job):\n    # {model.PARTS[p]}\n    value = prepare(job)\n    return send_{p}(value)\n")
            code = [{"file": f"src/{p}/main.py", "find": f"def run_{p}(job):", "lines": 4, "says": "The whole function"}]
            ts.append({"id": "t-" + p, "n": p.title() + " topic", "chain": ["job", p, "result"], "steps": [{"n": w, "tag": "a value", "deep": [f"{w} in {p}", "Made up."], "show": [{"title": "Job", "rows": ["id", "*value"]}], "code": code} for w in ("Take", "Give")]})
        areas.append({"id": f"a{a}", "n": f"Area {a}", "deep": [f"Area {a}", "Made up."], "folders": [{"p": f"src/{p}", "says": "Made up."} for p in mine], "topics": ts})
    if k == 0: at = [[c, 0] for c in range(4)] + [[c, 1] for c in range(4)] + [[c, 2] for c in range(3)] + [[4.4, 2]]; mats = [{"n": "Top layer", "level": 2, "stations": ids[:4]}, {"n": "Middle layer", "level": 1, "stations": ids[4:8]}, {"n": "Ground"}, {"n": "Other machine", "stations": [ids[11]]}]
    else: at = [[c, 0] for c in range(7)] + [[c, 1] for c in range(7)]; mats = [{"n": "One program"}]
    st = [{"id": p, "n": p.title(), "part": p, "area": f"a{i // (5 if k else 4)}", "topics": ["t-" + p], "folders": [f"src/{p}"], "at": at[i], "form": model.PARTS[p]} for i, p in enumerate(ids)]
    proof = lambda p: {"file": f"src/{p}/main.py", "find": f"return send_{p}(value)"}
    way = ids[:4] + ids[4:8][::-1] + ids[8:] if k == 0 else ids[:7] + ids[7:][::-1]
    pairs = [("in", way[0])] + list(zip(way, way[1:])) + [(way[-1], "out")] + ([(ids[0], ids[2]), (ids[1], ids[9]), (ids[0], ids[8])] if k == 0 else [(ids[0], ids[3]), (ids[1], ids[10])])
    links = [{"from": a, "to": b, "n": "passes a value", "code": proof(a if a != "in" else b)} for a, b in pairs]
    main = [{"topic": "t-" + (b if b != "out" else a), "n": f"To {b}", "say": "Made up.", "carries": ["id", "*value"], "moves": [[a, b]]} for a, b in pairs[:len(ids) + 1]]
    main = main[:7] + [{**main[i], "moves": main[i]["moves"] + (main[i + 1]["moves"] if i + 1 < len(main) else [])} for i in range(7, len(main), 2)]
    pipes = [{"id": "all", "n": "Through everything", "says": "Made up.", "steps": main},
             {"id": "fan", "n": "Several at once", "says": "Made up.", "ends": "Made up.", "steps": [{"topic": "t-" + ids[0], "n": "In", "say": "Made up.", "moves": [["in", ids[0]]]}, {"topic": "t-" + ids[1], "n": "Two at once", "say": "Made up.", "moves": [[ids[0], ids[1]], [ids[0], pairs[len(ids) + 1][1]]]}, {"topic": "t-" + ids[1], "n": "Works", "say": "Made up.", "at": ids[1]}]},
             {"id": "back", "n": "There and back", "says": "Made up.", "steps": [{"topic": "t-" + ids[0], "n": "In", "say": "Made up.", "moves": [["in", ids[0]]]}, {"topic": "t-" + ids[1], "n": "There", "say": "Made up.", "moves": [[ids[0], ids[1]]]}, {"topic": "t-" + ids[0], "n": "Back", "say": "Made up.", "moves": [[ids[1], ids[0]], [ids[0], "in"]]}]}]
    M = {"stations": st, "outside": [{"id": "in", "n": "Caller", "at": [-1, 0]}, {"id": "out", "n": "Result", "at": [6 if k == 0 else -1, lay[-1][0]]}], "mats": mats, "links": links, "pipelines": pipes}
    for n, o in (("model", M), ("map", {"title": f"Test {k}", "name": f"Test {k}", "search": "Test.", "deep": ["A made-up project", "All parts in a row."], "model": {"file": "model.json"}, "areas": areas})): (m / f"{n}.json").write_text(json.dumps(o, indent=1))
