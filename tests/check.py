#!/usr/bin/env python3
"""Checks this repository: versions, file limits, links between pages, and the search. Uses no network."""
import json, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/research-software-architecture"
EVIDENCE = SKILL / "evidence"
problems = []


def expect(ok, text):
    if not ok:
        problems.append(text)


def glak(*args):
    return subprocess.run(["sh", str(SKILL / "glak.sh"), *args], capture_output=True, text=True, timeout=30)


files = [p for p in ROOT.rglob("*") if p.is_file() and not {".git", "__pycache__"} & set(p.relative_to(ROOT).parts)]
versions = {name: json.loads((ROOT / name).read_text())["version"] for name in ("plugin.json", ".claude-plugin/plugin.json", "gemini-extension.json")}
expect(len(set(versions.values())) == 1, f"versions differ: {versions}")
expect(f"## {versions['plugin.json']}\n" in (ROOT / "CHANGELOG.md").read_text(), "CHANGELOG.md does not name this version")

# Limits of the Claude plugin directory
expect(len(files) <= 512, f"{len(files)} files, at most 512 are allowed")
for p in files:
    name = p.relative_to(ROOT).as_posix()
    expect(p.suffix in (".png", ".webp") or p.stat().st_size < 256 * 1024, f"{name} is 256 KiB or larger")
    if p.suffix == ".json":
        json.loads(p.read_text())
    if p.suffix == ".md":
        for link in re.findall(r"\]\((?!https?:|#|mailto:)([^)#\s]+)", p.read_text(encoding="utf-8")):
            expect((p.parent / link).exists(), f"{name} links to {link}, which does not exist")

# Every page and card that the search can name can also be shown
ids = [line.split("\t")[3].split(":")[0] for n in (1, 2) for line in (EVIDENCE / f"search-{n}.tsv").read_text(encoding="utf-8").splitlines() if line.startswith("D\t")]
expect(len(ids) > 400, f"the search knows only {len(ids)} pages and cards")
for i in ids:
    expect((EVIDENCE / f"{i}.md").is_file() or (EVIDENCE / f"patterns/{i}.md").is_file(), f"the search names {i}, which does not exist")

for words, page in {
    "split a monolith into microservices": "split-or-keep-one-service",
    "circular dependency between modules": "limit-what-parts-may-import",
    "three.js scene slow draw calls": "show-a-3d-scene-in-a-web-page",
}.items():
    expect(f"\n- {page}:" in glak("search", words).stdout, f"the search for '{words}' does not find {page}")
    shown = glak("view", page)
    expect(shown.returncode == 0 and "## In short" in shown.stdout, f"{page} cannot be shown")
expect(glak("view", "../SKILL").returncode != 0, "view accepts a path outside the pages")

if problems:
    sys.exit("\n".join(problems))
print(f"ok: version {versions['plugin.json']}, {len(files)} files, {len(ids)} pages and cards")
