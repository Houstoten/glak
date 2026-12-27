"""Shared helpers: which files belong to a repository, and which folder imports which. Reads files only, never runs project code."""
import collections, json, os, re, shutil, subprocess, sys
from pathlib import Path
CODE = {".py":"Python",".pyi":"Python",".c":"C/C++",".cc":"C/C++",".cpp":"C/C++",".cxx":"C/C++",".h":"C/C++",".hpp":"C/C++",".hh":"C/C++",".cu":"CUDA",".cuh":"CUDA",".mm":"Objective-C",".m":"Objective-C",".metal":"Metal",".glsl":"GLSL",".js":"JavaScript",".jsx":"JavaScript",".mjs":"JavaScript",".cjs":"JavaScript",".gjs":"JavaScript",".ts":"TypeScript",".tsx":"TypeScript",".mts":"TypeScript",".gts":"TypeScript",".vue":"Vue",".svelte":"Svelte",".go":"Go",".rs":"Rust",".java":"Java",".kt":"Kotlin",".scala":"Scala",".rb":"Ruby",".php":"PHP",".cs":"C#",".fs":"F#",".swift":"Swift",".ex":"Elixir",".exs":"Elixir",".erl":"Erlang",".clj":"Clojure",".hs":"Haskell",".ml":"OCaml",".lua":"Lua",".r":"R",".jl":"Julia",".sh":"Shell",".bash":"Shell",".cmake":"CMake",".sql":"SQL",".proto":"Protobuf",".zig":"Zig",".dart":"Dart",".pyx":"Cython",".tf":"Terraform",".s":"Assembly"}
SKIP = {"node_modules", ".git", "dist", "target", "__pycache__", ".venv", "venv", ".next", ".tox"}
def start(arg, usage):
    """The folder to read. Says in words what is missing."""
    if not arg: sys.exit(usage)
    if not shutil.which("git"): sys.exit("git is missing. Install it first.")
    if not Path(arg).is_dir(): sys.exit(f"Not a folder: {arg}")
    return Path(arg).resolve()
# The settings inside a strange repository can name programs for git to start. These switch them off.
SAFE = [x for k in ("core.fsmonitor=false", "core.hooksPath=/dev/null", "log.showSignature=false", "safe.bareRepository=explicit", "protocol.allow=never") for x in ("-c", k)]
def git(root, *a):
    r = subprocess.run(["git", *SAFE, "-C", str(root), *a], capture_output=True, text=True); return r.stdout.strip() if r.returncode == 0 else ""
def files(root):
    """{path: lines} of all code files; tracked files if this is a git checkout."""
    root = Path(root); out = subprocess.run(["git", *SAFE, "-C", str(root), "ls-files", "-z"], capture_output=True)
    names = [x for x in out.stdout.decode(errors="replace").split("\0") if x] if out.returncode == 0 else [os.path.relpath(os.path.join(a, f), root) for a, ds, fs in os.walk(root) if not ds.__setitem__(slice(None), [d for d in ds if d not in SKIP]) for f in fs]
    res = {}
    for n in names:
        p = root / n
        if os.path.splitext(n)[1].lower() in CODE and not SKIP & set(n.split("/")) and p.is_file() and not p.is_symlink() and p.stat().st_size < 3_000_000: res[n] = p.read_bytes().count(b"\n") + 1
    return res
def lang(n): return CODE[os.path.splitext(n)[1].lower()]
def owner(units):
    """function: path -> deepest listed folder (or file) that holds it"""
    u = set(units)
    def f(n):
        while n:
            if n in u: return n
            n = n.rpartition("/")[0]
        return None
    return f
RX = {"py": re.compile(r"^[ \t]*(?:from[ \t]+(\.*[\w.]*)[ \t]+import[ \t]+([\w, \t(]*)|import[ \t]+([\w.]+(?:[ \t]*,[ \t]*[\w.]+)*))", re.M),
      "c": re.compile(r"^[ \t]*#[ \t]*(?:include|import)[ \t]*[<\"]([^>\"]+)[>\"]", re.M),
      "js": re.compile(r"""^[ \t]*(?:import|export)\s+(type\s|typeof\s)?[^;'"]*?from\s+['"]([^'"]+)|(?:require|import)\(\s*['"]([^'"]+)|^[ \t]*import\s+['"]([^'"]+)""", re.M),
      "go": re.compile(r"^[ \t]*(?:import[ \t]+)?(?:[\w.]+[ \t]+)?\"([\w./-]+)\"[ \t]*$", re.M), "rs": re.compile(r"\b([a-z_][a-z0-9_]*)::"), "java": re.compile(r"^[ \t]*import\s+(?:static\s+)?([\w.]+)", re.M)}
KIND = {"Python":"py","Cython":"py","C/C++":"c","CUDA":"c","Objective-C":"c","JavaScript":"js","TypeScript":"js","Vue":"js","Svelte":"js","Go":"go","Rust":"rs","Java":"java","Kotlin":"java","Scala":"java"}
def imports(root, fs, units, skip=lambda n: False):
    """{folder: Counter(other folder)}. Counted per file that imports; tests are left out by `skip`."""
    root = Path(root); own = owner(units); allf = set(fs); dirs = {n.rpartition("/")[0] for n in fs}
    for d in list(dirs):
        while d: d = d.rpartition("/")[0]; dirs.add(d)
    suf = collections.defaultdict(list)
    for n in fs:
        if KIND.get(lang(n)) in ("c", "java"):
            ps = n.split("/")
            for i in range(len(ps)): suf["/".join(ps[i:])].append(n)
    names, mods, crates = {}, {}, {}
    for m in (git(root, "ls-files", "*package.json", "*go.mod", "*Cargo.toml").split("\n")):
        p = root / m
        if not m or SKIP & set(m.split("/")) or p.is_symlink() or not p.is_file() or p.stat().st_size > 3_000_000: continue
        try: t = p.read_text(errors="ignore")
        except OSError: continue
        d = m.rpartition("/")[0]
        if m.endswith("package.json"):
            try: names[json.loads(t).get("name") or ""] = d
            except Exception: pass
        elif m.endswith("go.mod"):
            x = re.search(r"^module\s+(\S+)", t, re.M); x and mods.__setitem__(x[1], d)
        else:
            x = re.search(r"\[package\][^\[]*?^name\s*=\s*\"([^\"]+)", t, re.M | re.S); x and crates.__setitem__(x[1].replace("-", "_"), d)
    pyroots = sorted({d.rpartition("/")[0] for d in dirs if d + "/__init__.py" in allf and d.rpartition("/")[0] + "/__init__.py" not in allf} | {""}, key=len)
    def pyfind(base, parts):
        for r in base:
            for k in range(len(parts), 0, -1):
                q = "/".join([x for x in [r] if x] + parts[:k])
                for c in (q + ".py", q + "/__init__.py", q + ".pyi"):
                    if c in allf: return c
                if q in dirs and k == len(parts): return q
        return None
    use = collections.defaultdict(collections.Counter)
    for n in fs:
        me = own(n); k = KIND.get(lang(n))
        if not me or not k or skip(n): continue
        t = (root / n).read_text(errors="ignore"); here = n.rpartition("/")[0]; hit = set()
        if k in ("js", "c", "java", "go", "rs"): t = re.sub(r"^[ \t]*(//|\*|/\*).*$", "", t, flags=re.M)
        if k == "py":
            for fr, what, im in RX["py"].findall(t):
                if im:
                    for x in im.split(","): hit.add(pyfind(pyroots, x.strip().split(".")))
                else:
                    dots = len(fr) - len(fr.lstrip(".")); parts = [x for x in fr.strip(".").split(".") if x]; base = pyroots
                    if dots:
                        b = here.split("/") if here else []; base = ["/".join(b[:len(b) - dots + 1])]
                    for w in [x.strip(" (\t") for x in what.split(",")] or [""]:
                        hit.add(pyfind(base, parts + ([w] if w else [])) or (pyfind(base, parts) if parts else None))
        elif k == "c":
            for x in RX["c"].findall(t):
                x = os.path.normpath(x); near = os.path.normpath(os.path.join(here, x)); c = suf.get(x, []); hit.add(near if near in allf else c[0] if c and len({own(q) for q in c}) == 1 else None)
        elif k == "js":
            for ty, a, b, c in RX["js"].findall(t):
                x = a or b or c
                if ty or not x: continue
                if x[0] == ".": hit.add(os.path.normpath(os.path.join(here, x)))
                else:
                    q = x.split("/"); nm = "/".join(q[:2]) if x[0] == "@" else q[0]
                    if nm in names: rest = q[2 if x[0] == "@" else 1:]; hit.add("/".join([v for v in [names[nm]] if v] + rest))
        elif k == "go":
            for x in RX["go"].findall(t):
                for m, d in mods.items():
                    if x == m or x.startswith(m + "/"): hit.add((d + "/" if d else "") + x[len(m) + 1:])
        elif k == "rs":
            for x in set(RX["rs"].findall(t)): hit.add(crates.get(x))
        else:
            for x in RX["java"].findall(t):
                for e in (".java", ".kt", ".scala"):
                    c = suf.get(x.replace(".", "/") + e)
                    if c: hit.add(c[0])
        for o in {own(h) for h in hit if h} - {me, None}: use[me][o] += 1
    return use
TESTS = re.compile(r"(^|/)(tests?|__tests__|spec|specs|testing|fixtures|e2e)(/|$)|(_test|\.test|\.spec|_spec)\.\w+$|(^|/)test_[^/]+$")
