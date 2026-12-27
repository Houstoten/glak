"""Breaks the made-up map in many ways; the build must stop each time, for the right reason.
python3 -I broken.py <folder made by fixture.py> <folder of the skill>"""
import json, pathlib, subprocess, sys, copy
from concurrent.futures import ThreadPoolExecutor
fx, K = pathlib.Path(sys.argv[1]), sys.argv[2]; M0 = json.loads((fx / "m0/model.json").read_text()); A0 = json.loads((fx / "m0/map.json").read_text())
st = lambda m, i: next(s for s in m["stations"] if s["id"] == i)
def bus(m, lane): m["bus"] = {"n": "Broker", "row": 3, "lanes": [lane, ["run_stages", ["stages"], ["stages"]]]}
C = {
 "clean": (lambda m: None, "Everything fits"),
 "unknown part": (lambda m: st(m, "gate").update(part="castle"), "unknown part 'castle'"),
 "part three times": (lambda m: [st(m, i).update(part="loop") for i in ("gate", "clock")], "is used 3 times"),
 "topic on no station": (lambda m: st(m, "gate").update(topics=["t-gate"]) or m["stations"].remove(st(m, "chip")), "'t-chip' is on 0 stations"),
 "folder on no station": (lambda m: st(m, "gate").update(folders=[]), "folders on no station: src/gate"),
 "same place": (lambda m: st(m, "stages").update(at=[0.2, 0]), "in each other's way"),
 "outside on the mat": (lambda m: m["outside"][0].update(at=[1, 1]), "is outside, but stands on the mat"),
 "link without proof": (lambda m: m["links"][1].pop("code"), '"code" is missing'),
 "link with a false quote": (lambda m: m["links"][1]["code"].update(find="call_nothing("), "not in src/gate/main.py"),
 "move without a cable": (lambda m: m["pipelines"][0]["steps"][1].update(moves=[["gate", "tree"]]), "no cable between gate and tree"),
 "broken way": (lambda m: m["pipelines"][0]["steps"].pop(1), "the way is broken"),
 "starts in the middle": (lambda m: m["pipelines"][0]["steps"].pop(0), "in the middle of the system"),
 "ends inside": (lambda m: m["pipelines"][1].pop("ends"), "Follow it to where the result goes"),
 "too few pipelines": (lambda m: m["pipelines"].pop(), "needs all core pipelines"),
 "few with a reason": (lambda m: m["pipelines"].pop() and m.update(few="Only two entries."), "Everything fits"),
 "unknown topic": (lambda m: m["pipelines"][0]["steps"][0].update(topic="t-x"), "no such topic: 't-x'"),
 "unknown topic step": (lambda m: m["pipelines"][0]["steps"][0].update(steps=[7]), "has no step 7"),
 "long text": (lambda m: m["pipelines"][0]["steps"][0].update(say="a" * 301), "at most 300 characters"),
 "lane not in the code": (lambda m: bus(m, ["order.created", ["gate"], ["stages"]]), "this name is not in the code"),
 "lane not used by a reader": (lambda m: bus(m, ["run_gate", ["gate"], ["stages"]]), "in the folders of 'stages'"),
 "mats mixed": (lambda m: m["mats"][0].update(stations=["gate", "router"]) or m["mats"].append({"n": "Extra", "stations": ["stages", "queue"]}), "lie on top of each other"),
 "tall mat beside two layers": (lambda m: [st(m, "dial").update(at=[4.5, 0]), st(m, "mill").update(at=[4.5, 1]), m["mats"][1]["stations"].remove("dial"), m["mats"].append({"n": "Beside", "stations": ["dial", "mill"]}), m["outside"][1].update(at=[7, 2])], "Everything fits"),
 "no model": (None, '"model" is missing')}
def run(x):
    n, (f, want) = x; d = fx / "bad" / n.replace(" ", "-"); d.mkdir(parents=True, exist_ok=True); m, a = copy.deepcopy(M0), copy.deepcopy(A0)
    if f: f(m)
    else: a.pop("model")
    (d / "model.json").write_text(json.dumps(m)); (d / "map.json").write_text(json.dumps(a))
    r = subprocess.run([sys.executable, "-I", K + "/build.py", str(fx / "r0"), str(d / "map.json"), str(d / "o.html"), "--check"], capture_output=True, text=True); out = r.stdout + r.stderr
    return n, want in out and "Traceback" not in out and (r.returncode == 0) == (want == "Everything fits"), out
R = list(ThreadPoolExecutor(4).map(run, C.items()))
for n, ok, out in R: ok or print("MISSED", n, "\n  ", out[-700:])
print(sum(ok for _, ok, _ in R), "of", len(R), "as expected"); sys.exit(any(not ok for _, ok, _ in R))
