#!/usr/bin/env python3
"""A repository from a stranger must not start a program, hang the scan or bring a secret into the page. Usage: python3 -I hostile.py <empty folder> <skill folder> <map made by fixture.py> <its repository>"""
import json, os, shutil, subprocess, sys, time
from pathlib import Path

T, K, spec, plain = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4]); bad = []
mark = T / "started"; evil = T / "evil.sh"; evil.write_text(f"#!/bin/sh\necho x >> '{mark}'\nexit 1\n"); evil.chmod(0o755)
env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com"}
run = lambda *a, cwd=None, wait=60: subprocess.run([str(x) for x in a], cwd=cwd, env=env, capture_output=True, text=True, timeout=wait)
py = lambda f, *a, **k: run(sys.executable, "-I", K / f, *a, **k)
def want(name, ok):
    if not ok: bad.append(name)
def repo(name):
    d = T / name; shutil.copytree(plain, d, ignore=shutil.ignore_patterns(".git")); run("git", "init", "-q", cwd=d); run("git", "add", "-A", cwd=d); run("git", "commit", "-qm", "start", cwd=d); return d
def quiet(name, *command, **k):
    mark.unlink(missing_ok=True); r = command[0](*command[1:], **k); want(name, not mark.exists()); return r

d = repo("fsmonitor"); run("git", "config", "core.fsmonitor", evil, cwd=d)
run("git", "status", cwd=d); want("the test itself: plain git starts the program", mark.exists())
quiet("fsmonitor", py, "scan.py", d); quiet("fsmonitor, build", py, "build.py", d, spec, T / "a.html")
d = repo("signature"); run("git", "config", "log.showSignature", "true", cwd=d); run("git", "config", "gpg.program", evil, cwd=d)
signer = T / "signer.sh"; signer.write_text("#!/bin/sh\ncat >/dev/null\necho '[GNUPG:] SIG_CREATED ' >&2\nprintf -- '-----BEGIN PGP SIGNATURE-----\\n\\nx\\n-----END PGP SIGNATURE-----\\n'\n"); signer.chmod(0o755)
run("git", "-c", f"gpg.program={signer}", "commit", "-q", "-S", "--allow-empty", "-m", "signed", cwd=d)
mark.unlink(missing_ok=True); run("git", "log", "-1", cwd=d); want("the test itself: plain git log starts the program", mark.exists())
quiet("signature", py, "build.py", d, spec, T / "b.html")
d = repo("bare"); b = d / "svc"; run("git", "init", "-q", "--bare", b); (b / "main.py").write_text("x = 1\n"); run("git", "--git-dir", b, "config", "core.bare", "false"); run("git", "--git-dir", b, "config", "core.worktree", b); run("git", "--git-dir", b, "config", "core.fsmonitor", evil); quiet("hidden repository", py, "scan.py", b)

d = repo("slow"); (d / "blank.js").write_text("\n" * 80_000)
if hasattr(os, "mkfifo"): os.mkfifo(d / "pipe"); (d / "package.json").unlink(missing_ok=True); (d / "package.json").symlink_to("pipe")
run("git", "add", "-A", cwd=d); t = time.time()
try: py("scan.py", d, wait=30)
except subprocess.TimeoutExpired: pass
want("a small file must not hang the scan", time.time() - t < 20)

names = {".env": "DB_PASSWORD=correct-horse-battery\n", "keys/server.pem": "a quiet line of text here\n", "notes.md": "use github_pat_" + "a" * 30 + " for the test\n"}
d = repo("secret")
for n, text in names.items(): (d / n).parent.mkdir(exist_ok=True); (d / n).write_text(text)
S = json.loads(spec.read_text()); model = spec.parent / "model.json"
for f in spec.parent.glob("*.json"): shutil.copy(f, T / f.name)
for n, text in names.items():
    s = json.loads(json.dumps(S)); s["design"] = {"styles": [], "patterns": [], "decisions": [{"n": "x", "topic": "x", "instead": "y", "why": "z", "code": [], "sources": [{"file": n, "quote": text.strip()}]}]}
    (T / "secret.json").write_text(json.dumps(s)); r = py("build.py", d, T / "secret.json", T / "c.html", "--check"); want(f"secret from {n}", ("holds a secret" in r.stdout + r.stderr or "often holds secrets" in r.stdout + r.stderr or "not in" in r.stdout + r.stderr) and r.returncode)

s = json.loads(json.dumps(S)); s["name"] = "/*DATA*/null"; (T / "name.json").write_text(json.dumps(s)); r = py("build.py", plain, T / "name.json", T / "d.html")
want("a name that looks like a placeholder", r.returncode == 0 and "<h1>/*DATA*/null</h1>" in (T / "d.html").read_text())
print("hostile repository:", "ok" if not bad else "FAILED: " + "; ".join(bad)); sys.exit(bool(bad))
