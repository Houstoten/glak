#!/usr/bin/env python3
"""Checks a map description against the code and writes the page.
Usage: python3 -I build.py <repository> <map.json> <out.html>      (add --check to only check, --draft to check while areas are still missing, --review to print every text next to its code, --glak <folder of glak.sh> if it is not next to this skill, --no-credit to leave out the link "Made with glak" on the page and in its pictures)
Stops with a list of problems if a quoted line is not in the code, a function name does not exist, or a folder is missing, invented or listed twice."""
import collections, html, json, re, shutil, subprocess, sys
from pathlib import Path
sys.dont_write_bytecode = True; sys.path.insert(0, str(Path(__file__).resolve().parent))
import repo as g, model as scale
SITE = "https://glak.dev"  # for the links to pattern pages
review = "--review" in sys.argv; draft = "--draft" in sys.argv; only = draft or review or "--check" in sys.argv; arg = [a for a in sys.argv[1:] if a not in ("--check", "--draft", "--review", "--no-credit")]; glak = None
if "--glak" in arg: i = arg.index("--glak"); glak = Path(arg[i + 1]).expanduser(); del arg[i:i + 2]
glak = next((p for p in [glak, Path(__file__).resolve().parent.parent / "research-software-architecture"] if p and (p / "glak.sh").is_file()), None)
root = g.start(arg[0] if len(arg) > 1 else "", __doc__); spec = Path(arg[1]).resolve(); bad, warn = [], []
def load(p):
    try: return json.loads(p.read_text())
    except FileNotFoundError: raise SystemExit(f"{p} is missing. Write it first, or list only files that exist and check with --draft.")
    except ValueError as e: raise SystemExit(f"{p.name} is not valid JSON: {e}")
S = load(spec)
def say(w, t): bad.append(f"{w}: {t}")
S["areas"] = [load(spec.parent / a["file"]) if "file" in a else a for a in S.get("areas", [])]
fs = g.files(root); scope = S.get("scope", "").strip("/")
if scope: fs = {n: c for n, c in fs.items() if n == scope or n.startswith(scope + "/")}
if not fs: sys.exit("No code files here.")
sha = g.git(root, "rev-parse", "HEAD"); day = g.git(root, "log", "-1", "--format=%cs")
if glak and (glak.resolve() == root or root in glak.resolve().parents) and root not in Path(__file__).resolve().parents: sys.exit("--glak names a folder inside the repository. Use the installed one.")
m = re.search(r"(github\.com|gitlab\.com)[:/]+((?!\.)[\w.-]+/(?!\.)[\w.-]+?)(?:\.git)?/?$", g.git(root, "remote", "get-url", "origin"))
web = f"https://{m[1]}/{m[2]}" + ("/-" if "gitlab" in m[1] else "") if m and sha else ""
SECRET = re.compile(r"""-----BEGIN|\b(AKIA|ASIA)[0-9A-Z]{16}|gh[pousr]_\w{20}|github_pat_\w{20}|glpat-[\w-]{20}|xox[abposr]-[\w-]{10}|AIza[\w-]{35}|\b[sr]k_live_\w{16}|npm_\w{30}|\bhf_\w{30}|sk-[\w-]{20}|eyJ[\w-]{10,}\.eyJ[\w-]{10,}|://[^/\s:@"']+:[^/\s@"'${<]+@|(?i:(password|passwd|secret|api_?key|token|access_key)["']?\s*[:=]\s*["'][^"'\s]{8,}["'])|^\s*(export\s+)?[A-Z0-9_]*(PASSWORD|SECRET|TOKEN|KEY)=[^\s"'$]{8,}|(?i:bearer\s+[\w.-]{20,})""", re.M)
CLOSED = re.compile(r"(?i)(^|/)(\.git/|\.env(?!\.(example|sample|template)$)[^/]*$|id_(rsa|dsa|ecdsa|ed25519)$|\.netrc$|\.npmrc$|\.pypirc$|[^/]*\.(pem|key|p12|pfx|keystore)$)")
texts = {}
def read(f):
    if f not in texts:
        p = (root / f).resolve(); ok = root in p.parents and p.is_file() and not CLOSED.search(f) and not CLOSED.search(p.relative_to(root).as_posix()); texts[f] = p.read_text(errors="replace") if ok else None
    return texts[f]
def words(w, o, k, most, need=True):
    v = o.get(k)
    if v is None and not need: return
    if not (isinstance(v, list) and len(v) == 2 and all(isinstance(x, str) and x.strip() for x in v)): return say(w, f'"{k}" must be [heading, text]')
    if len(v[0]) > 62: say(w, f"heading has {len(v[0])} characters, at most 62: {v[0]!r}")
    if len(v[1]) > most: say(w, f"text has {len(v[1])} characters, at most {most}")
names_ = []
def anchor(w, c):
    f, t = c.get("file", ""), c.get("find", ""); body = read(f)
    if body is None: return say(w, f"no such file, or one that often holds secrets: {f}")
    L = body.split("\n"); *inside, t = [x.strip() for x in t.split(" >> ")]; frm = 0
    if not t: return say(w, f'"find" is empty for {f}')
    for q in inside:
        frm = next((i for i, x in enumerate(L) if i >= frm and q in x), None)
        if frm is None: return say(w, f"not in {f}: {q!r}")
    at = [i for i, x in enumerate(L) if i >= frm and t in x]
    if not at: return say(w, f"not in {f}: {t!r}" + (f" after line {frm + 1}, where {inside[-1]!r} is" if inside else ""))
    if len(at) > 1 and not inside: return say(w, f"{t!r} is in {f} {len(at)} times, first on lines {', '.join(str(i + 1) for i in at[:4])}. Take a longer text, or name the function first: \"def name >> text\"")
    l = at[0]; n = c.get("lines", 0); out = {"s": c.get("says", ""), "f": f.rpartition("/")[2], "l": l + 1, "p": f, "u": f"{web}/blob/{sha}/{f}#L{l + 1}" if web else ""}
    if not out["s"]: say(w, f'"says" is missing for {f}')
    if n:
        if not 3 <= n <= 14: say(w, f"show 3 to 14 lines of code, not {n}")
        src = [x.expandtabs(4).rstrip() for x in L[l:l + n]]; cut = min([len(x) - len(x.lstrip()) for x in src if x.strip()] or [0]); out["t"] = "\n".join(x[cut:] for x in src)
        if SECRET.search(out["t"]): say(w, f"the excerpt from {f} looks like it holds a secret. Choose other lines")
    return out
def picture(w, it):
    kind = [k for k in ("rows", "cells", "tree") if k in it]
    if len(kind) != 1: return say(w, 'each entry in "show" needs exactly one of rows, cells or tree')
    if kind != ["tree"] and not it.get("title"): say(w, "a record or table needs a title")
    if "rows" in it:
        if not 1 <= len(it["rows"]) <= 6: say(w, "a record has 1 to 6 rows")
        for r in it["rows"]: len(r) > 40 and say(w, f"row is too long, at most 40 characters: {r!r}")
    elif "cells" in it:
        if not 1 <= len(it["cells"]) <= 5 or max(map(len, it["cells"])) > 7: say(w, "a table has at most 5 rows and 7 columns")
    else:
        seen = set()
        for n in it["tree"]:
            if len(n) > 1 and n[1]: n[1] = n[1].lstrip("*")
            if n[0][:1] == "*": n[:] = [n[0][1:], n[1] if len(n) > 1 else None, "orange"]
        for n in it["tree"]:
            if n[0] in seen: say(w, f"tree node twice: {n[0]!r}")
            if len(n) > 1 and n[1] and n[1] not in seen: say(w, f"tree parent must come first: {n[1]!r}")
            if len(n) > 2 and n[2] and n[2] not in ("peach", "blue", "grey", "red", "green", "orange"): say(w, f"unknown color {n[2]!r}")
            if len(n[0]) > 18: say(w, f"tree node is too long, at most 18 characters: {n[0]!r}")
            seen.add(n[0])
        it["tree"] = [[*n, None, None][:3] for n in it["tree"]]
        if len(seen) > 10: say(w, "a tree has at most 10 nodes")
        if sum(1 for n in it["tree"] if not n[1]) != 1: say(w, "a tree needs exactly one root")
for k, most in (("title", 40), ("name", 30), ("search", 590)):
    if not S.get(k): say("map", f'"{k}" is missing')
    elif len(S[k]) > most: say("map", f'"{k}" has {len(S[k])} characters, at most {most}')
words("map", S, "deep", 330)
if not 2 <= len(S["areas"]) <= 9 and not draft: say("map", "use 2 to 9 areas")
stops, told, links, ids = [], [], 0, set()
for ai, a in enumerate(S["areas"]):
    w = f"area {a.get('id')}"; words(w, a, "deep", 330); T = a.pop("topics", [])
    for k in ("id", "n"): a.get(k) or say(w, f'"{k}" is missing')
    if len(a.get("n", "")) > 22: say(w, "name has more than 22 characters")
    if ai == 0 and not 3 <= len(T) <= 12: say(w, f"the first area is the main road and needs 3 to 12 topics, it has {len(T)}")
    if ai and not 1 <= len(T) <= 5: say(w, f"needs 1 to 5 topics, it has {len(T)}. Every area is explained, not only named")
    if not 1 <= len(a.get("folders", [])) <= 26: say(w, f"needs 1 to 26 folders, it has {len(a.get('folders', []))}")
    for x in [a] + T:
        if x.get("id") in ids or not re.fullmatch(r"[a-z][a-z0-9-]*", x.get("id") or ""): say(w, f"id {x.get('id')!r} is used twice or not lowercase")
        ids.add(x.get("id"))
    for t in T:
        tw = f"{a.get('id')}/{t.get('id')}"; ch = t.get("chain", []); t["area"] = a.get("id")
        if not t.get("n") or len(t["n"]) > 26: say(tw, "name is missing or has more than 26 characters")
        if not 2 <= len(ch) <= 5: say(tw, "chain needs 2 to 5 stations")
        for c in ch: len(c) > 22 and say(tw, f"station is too long, at most 22 characters: {c!r}")
        if not 2 <= len(t.get("steps", [])) <= 5: say(tw, "needs 2 to 5 steps")
        for i, s in enumerate(t.get("steps", [])):
            sw = f"{tw} step {i + 1}"; words(sw, s, "deep", 300); words(sw, s, "easy", 300, False)
            for k, most in (("n", 20), ("tag", 34)):
                if not s.get(k) or len(s[k]) > most: say(sw, f'"{k}" is missing or has more than {most} characters')
            if not isinstance(s.setdefault("at", min(i, len(ch) - 1)), int) or not 0 <= s["at"] < max(1, len(ch)): say(sw, '"at" must be the number of a station in chain, from 0')
            if not 1 <= len(s.get("show", [])) <= 2: say(sw, '"show" needs 1 or 2 pictures')
            for it in s.get("show", []): picture(sw, it)
            C = s.get("code", [])
            if not 1 <= len(C) <= 4: say(sw, '"code" needs 1 to 4 places in the code')
            elif not C[0].get("lines"): say(sw, 'the first place in "code" needs "lines", so that the code is shown')
            s["code"] = [x for x in (anchor(sw, c) for c in C) if x]; links += len(s["code"])
            names_ += [(sw, n, [c["p"] for c in s["code"]]) for n in set(re.findall(r"([A-Za-z_][\w.:]*)\(\)", " ".join(s.get("deep", []) + [s.get("tag", "")])))]
        t["src"] = (t["steps"][0]["code"] or [{"p": ""}])[0]["p"].rpartition("/")[0] if t.get("steps") else ""; stops.append(t)
    P = []
    for f in a.pop("folders", []):
        p = f.get("p", "").strip("/"); told.append(p)
        if not f.get("says") or len(f["says"]) > 170: say(f"{w}, {p}", '"says" is missing or has more than 170 characters')
        P.append({"p": p, "deep": f.get("says", "")})
    a["packages"] = P
# architecture, patterns and decisions: each with proof
Z = S.get("design"); Z = load(spec.parent / Z["file"]) if Z and "file" in Z else Z
flat = lambda t: re.sub(r"[\s>*`#/]+", " ", t).strip().lower()
def quoted(w, q, body, where):
    if not 12 <= len(q or "") <= 260: return say(w, '"quote" must have 12 to 260 characters')
    if SECRET.search(q): return say(w, f"the quote from {where} looks like it holds a secret")
    if flat(q) not in flat(body): say(w, f"these words are not in {where}: {q!r}")
def source(w, s):
    if "file" in s:
        body = read(s["file"]); quoted(w, s.get("quote"), body or "", s["file"])
        l = next((i for i, x in enumerate((body or "").split("\n"), 1) if flat(s.get("quote") or "-")[:24] in flat(x)), 1); d = g.git(root, "log", "-1", "--format=%cs", "--", s["file"])
        return {"q": s.get("quote"), "f": f"{s['file']}, last changed {d}" if d else s["file"], "u": f"{web}/blob/{sha}/{s['file']}#L{l}" if web else ""}
    if "commit" in s:
        c = s["commit"]
        if not re.fullmatch(r"[0-9a-f]{7,40}", c): return say(w, f"not a commit: {c!r}")
        full, _, rest = g.git(root, "log", "-1", "--format=%H %cs%n%B", c).partition(" ")
        if not full: return say(w, f"no such commit: {c}")
        quoted(w, s.get("quote"), rest[11:], f"the message of commit {c}"); return {"q": s.get("quote"), "f": f"Commit {c[:9]}, {rest[:10]}", "u": f"{web}/commit/{full}" if web else ""}
    if "pull" in s:
        far = re.fullmatch(r"((?!\.)[\w.-]+/(?!\.)[\w.-]+)#(\d+)", str(s["pull"])); num = int(far[2]) if far else s["pull"]; where = far[1] if far else m[2] if m and "github" in m[1] else ""
        if not where or not isinstance(num, int): return say(w, "pull requests can only be checked on GitHub")
        if not shutil.which("gh"): return say(w, f"#{s['pull']} needs GitHub's gh tool, which is missing. Quote a commit or a file instead")
        body, d, head, done = "", "", "", set()
        found = lambda: flat(s.get("quote") or "-") in flat(body)
        for kind in ("issues/%d" % num, *(f"{k}/{num}/comments?per_page=100&page={i}" for k in ("issues", "pulls") for i in range(1, 31))):
            if found() or kind[:6] in done: continue
            r = subprocess.run(["gh", "api", f"repos/{where}/{kind}"], capture_output=True, text=True)
            if r.returncode: done.add(kind[:6] if "?" in kind else "")
            else:
                j = json.loads(r.stdout); d = d or (j.get("created_at", "")[:10] if isinstance(j, dict) else ""); head = head or (f"{'Pull request' if 'pull_request' in j else 'Issue'} #{num}{' in ' + where if far else ''}: {j.get('title')}" if isinstance(j, dict) else ""); body += "\n".join((x.get("title") or "") + "\n" + (x.get("body") or "") + "\n" for x in (j if isinstance(j, list) else [j]))
                if isinstance(j, list) and len(j) < 100: done.add(kind[:6])
        if not body: return say(w, f"#{s['pull']} can't be read with gh, so its words can't be checked. Quote a commit or a file instead")
        quoted(w, s.get("quote"), body, f"#{s['pull']}"); return {"q": s.get("quote"), "f": f"{head}, {d}", "u": f"https://github.com/{where}/issues/{num}"}
    say(w, 'a source needs "file", "commit" or "pull"')
def proof(w, o):
    C = [x for x in (anchor(w, c) for c in o.get("code", [])) if x]
    if not o.get("code"): say(w, '"code" is missing: show where this is in the code')
    return C
def field(w, o, k, most, need=True):
    if not o.get(k): need and say(w, f'"{k}" is missing')
    elif len(o[k]) > most: say(w, f'"{k}" has {len(o[k])} characters, at most {most}')
design, tid = None, {t["id"] for t in stops}
if not Z: warn.append("no architecture, patterns and decisions yet")
else:
    design = {"styles": [], "patterns": [], "decisions": []}
    if not 1 <= len(Z.get("styles", [])) <= 3: say("design", "name 1 to 3 architecture styles")
    for o in Z.get("styles", []):
        w = f"style {o.get('n')}"; field(w, o, "n", 34); field(w, o, "says", 330); design["styles"].append({"n": o.get("n"), "says": o.get("says"), "code": proof(w, o)})
    for o in Z.get("patterns", []):
        w = f"pattern {o.get('n')}"; field(w, o, "n", 30)
        for k in ("says", "gain", "cost"): field(w, o, k, 260)
        T = o.get("topics", []); T or say(w, '"topics" is missing')
        for t in T: t in tid or say(w, f"no such topic: {t}")
        r = {"n": o.get("n"), "says": o.get("says"), "gain": o.get("gain"), "cost": o.get("cost"), "topics": T, "code": proof(w, o)}
        if o.get("glak"):
            if not glak: say(w, "glak.sh was not found, so the glak page can't be checked. Use --glak, or leave it out")
            elif not re.fullmatch(r"[a-z0-9-]+", o["glak"]): say(w, "not a glak page: " + o["glak"])
            else:
                v = subprocess.run(["sh", str(glak / "glak.sh"), "view", o["glak"]], capture_output=True, text=True).stdout; h = re.search(r"^# (.+)\n+([^\n#].+)", v, re.M)
                if h: r["glak"] = {"id": o["glak"], "n": h[1].strip(), "t": h[2].strip()}
                else: say(w, "no such glak page: " + o["glak"])
        design["patterns"].append(r)
    for o in Z.get("decisions", []):
        w = f"decision {o.get('n')}"; field(w, o, "n", 62); field(w, o, "instead", 160, bool(o.get("sources"))); field(w, o, "note", 260, False); field(w, o, "why", 300, bool(o.get("sources"))); o.get("topic") in tid or say(w, f"no such topic: {o.get('topic')}")
        if o.get("why") and not o.get("sources"): say(w, 'a reason needs "sources" with a quote. If no reason is written down, leave out "why"')
        design["decisions"].append({"n": o.get("n"), "instead": o.get("instead"), "why": o.get("why"), "note": o.get("note"), "topics": [o.get("topic")], "code": proof(w, o), "sources": [x for x in (source(w, s) for s in o.get("sources", [])) if x]})
# every code file belongs to a listed folder
for p, n in collections.Counter(told).items():
    if n > 1: say("folders", f"listed twice: {p}")
    if p not in fs and not any(n_.startswith(p + "/") for n_ in fs): say("folders", f"no code files in {p!r}")
own = g.owner(told); size = collections.Counter(); left = collections.Counter(); loose = []
for n, c in fs.items():
    o = own(n)
    if o: size[o] += c
    elif "/" not in n: loose.append(n)
    else: left["/".join(n.split("/")[:2]) if n.count("/") > 1 else n.split("/")[0]] += c
if draft: left and print(f"Still without an area, {len(left)} folders: " + ", ".join(f"{d} {c:,}" for d, c in left.most_common(60)))
else:
    for d, c in left.most_common(): say("folders", f"not on the map: {d} ({c:,} lines)")
total = sum(fs.values())
for p, c in size.most_common(8):
    if c > total * .15 and len(told) > 6: warn.append(f"{p} holds {c * 100 // total}% of the code. List its important folders separately")
if loose: warn.append("files in the top folder are not on the map: " + ", ".join(loose[:12]))
# every function named as name() exists
miss = [(w, n) for w, n, F in names_ if not any(re.search(rf"\b{re.escape(re.split(r'[.:]+', n)[-1])}\b", read(f) or "") for f in F)]
if miss:
    want = {re.split(r"[.:]+", n)[-1] for _, n in miss}; found = set(); rx = re.compile(r"\b(" + "|".join(map(re.escape, want)) + r")\b")
    for f in fs:
        if found == want: break
        found |= set(rx.findall((root / f).read_text(errors="ignore")))
    for w, n in miss: re.split(r"[.:]+", n)[-1] in found or say(w, f"{n}() is not in the code")
model = None; Y = S.get("model"); Y = load(spec.parent / Y["file"]) if Y and "file" in Y else Y
if Y and not draft and not bad: model = scale.prepare(Y, S, stops, fs, read, anchor, say)
elif not draft and not Y: say("map", '"model" is missing, see SKILL.md section 5')
rest = [(p["id"], r) for p in (model or {}).get("parts", []) if (r := p.pop("rest", None))]
if rest: warn.append('stations without "folders" get what is left of their area. Is this right? ' + "; ".join(f"{i}: {', '.join(r[:2])}{f' and {len(r) - 2} more' if len(r) > 2 else ''}" for i, r in rest))
for x in warn: print("Note:", x)
if bad: sys.exit(f"{len(bad)} problems:\n- " + "\n- ".join(bad))
use = g.imports(root, fs, told, lambda n: bool(g.TESTS.search(n))); back = collections.defaultdict(list)
for x, c in use.items():
    for y, k in c.items(): back[y].append((x, k))
MOST = 12
for a in S["areas"]:
    for p in a["packages"]: n = p["p"]; p.update(lines=size[n], uses=sorted(use[n].items(), key=lambda t: (-t[1], t[0]))[:MOST], by=sorted(back[n], key=lambda t: (-t[1], t[0]))[:MOST], u=f"{web}/{'blob' if n in fs else 'tree'}/{sha}/{n}" if web else "")
note = S.get("note", "") + f" Code as of {day or 'an unknown date'}{', commit ' + sha[:10] if sha else ''}. Simplified. Imports are read from the source text without tests, so some can be missing; a folder shows its {MOST} strongest links."
D = {"layout": None, "deep": S["deep"], "easy": S.get("easy"), "ask": S.get("ask"), "design": design, "note": note.strip(), "play": S.get("play") or "Follow the main path", "stops": stops, "areas": S["areas"], "count": len(told), "road": sum(t["area"] == S["areas"][0]["id"] for t in stops)}
if model:
    F = {p["p"]: p for a in S["areas"] for p in a["packages"]}
    for p in model["parts"]: p["folders"] = [F[x] for x in p["folders"]]
    for a in S["areas"]: a["packages"] = []
line = f"{links} code places checked, {len(fs):,} code files on the map in {len(told)} folders, {len(S['areas'])} areas, {len(stops)} topics, {sum(len(t['steps']) for t in stops)} steps" + (f", {len(design['patterns'])} patterns, {len(design['decisions'])} decisions ({sum(1 for x in design['decisions'] if x['sources'])} with a written reason)" if design else "") + (f", {len(model['parts'])} stations, {len(model['pipes'])} pipelines with {model['steps']} steps" + (f", {len(model['bus']['lanes'])} lanes with {model['plugs']} plugs" if model["bus"] else "") if model else "")
if review:
    def near(c): L = read(c["p"]).split("\n"); return f"    [{c['s']}] {c['p']}:{c['l']}\n" + "\n".join(f"    {i + 1:5} {L[i][:170]}" for i in range(max(0, c["l"] - 4), min(len(L), c["l"] + max(8, c.get("t", "").count("\n") + 4))))
    for a in S["areas"]:
        print(f"\n######## {a['id']}: {a['deep'][0]} {a['deep'][1]}")
        for t in stops:
            for i, s in enumerate(t["steps"] if t["area"] == a["id"] else []): print(f"\n== {t['id']} step {i + 1}: {s['deep'][0]}\n   {s['deep'][1]}\n   tag {s['tag']}; {json.dumps(s['show'], ensure_ascii=False)}\n" + "\n".join(near(c) for c in s["code"]))
    for k, l in (design or {}).items():
        for o in l: print(f"\n== {k}: {json.dumps({x: y for x, y in o.items() if x not in ('code', 'glak')}, ensure_ascii=False)}\n" + "\n".join(near(c) for c in o["code"]))
    for q in (Y or {}).get("pipelines", []):
        print(f"\n######## pipeline {q.get('id')}: {q.get('n')}. {q.get('says')} {q.get('starts', '')} {q.get('ends', '')}")
        for i, s in enumerate(q.get("steps", [])): print(f"== step {i + 1}: {s.get('n')}\n   {s.get('say')}\n   carries {s.get('carries')}; moves {s.get('moves')}; proof: topic {s.get('topic')} {s.get('steps', '')}")
    for k in (model or {}).get("links", []): print(f"\n== cable {k['a']} to {k['b']}: {k['n']}\n" + near(k["code"]))
if only: print("Everything fits. " + line); sys.exit()
page = Path(__file__).resolve().with_name("model.html").read_text()
if "--no-credit" in sys.argv:
    page, n = re.subn(r'<a id="made".*?</a>', "", page, flags=re.S)  # the picture takes its mark from this link, so it has none then either
    if n != 1: raise SystemExit("The link 'Made with glak' was not found in model.html.")
S["sub"] = S.get("sub") or (f"Architecture of {scope}" if scope else "Architecture of the whole repository")
js = lambda o: json.dumps(o, ensure_ascii=False).replace("</", "<\\/").replace("<!--", "\\u003c!--")
if model: model["sub"] = "Scale model of " + (scope or "the whole repository")
put = {"@SITE@": SITE, "/*DATA*/null": js(D), "/*MODEL*/null": js(model), **{f"@{k.upper()}@": html.escape(S[k]) for k in ("title", "search", "name", "sub")}}
page = re.sub("|".join(map(re.escape, put)), lambda m: put[m[0]], page)  # in one pass, so that inserted text is never searched again
out = Path(arg[2]).resolve(); out.parent.mkdir(parents=True, exist_ok=True); out.write_text(page); print(f"{line}, {len(page) // 1024} KB\n{out}")
