#!/usr/bin/env python3
"""Lists what is in a repository, so that no part is forgotten. Usage: python3 -I scan.py <repository> [folder]. Reads only."""
import collections, os, sys
from pathlib import Path
sys.dont_write_bytecode = True; sys.path.insert(0, str(Path(__file__).resolve().parent))
import repo as g
say = lambda t: print("".join(c if c.isprintable() or c == "\n" else "?" for c in t))  # names come from the repository
root = g.start("".join(sys.argv[1:2]), __doc__); sub = sys.argv[2].strip("/") if len(sys.argv) > 2 else ""
fs = g.files(root); total = sum(fs.values()) or 1
if sub: fs = {n: c for n, c in fs.items() if n.startswith(sub + "/")}
size = collections.Counter(); num = collections.Counter(); kids = collections.defaultdict(set)
for n, c in fs.items():
    d = n.rpartition("/")[0]
    while True:
        size[d] += c; num[d] += 1
        if not d: break
        kids[d.rpartition("/")[0]].add(d); d = d.rpartition("/")[0]
L = collections.Counter()
for n, c in fs.items(): L[g.lang(n)] += c
say(f"{root.name}  commit {g.git(root, 'rev-parse', '--short', 'HEAD') or 'none'}  {len(fs):,} code files, {sum(fs.values()):,} lines")
say("Languages: " + ", ".join(f"{k} {v * 100 // max(1, sum(fs.values()))}%" for k, v in L.most_common(7)))
say("\nFolders (lines of code, files). A folder is opened further while it holds more than 2% of the code." if not sub else f"\nInside {sub}:")
out = []
def show(d, depth):
    for k in sorted(kids[d], key=lambda x: -size[x]):
        out.append(f"{'  ' * depth}{k}  {size[k]:,}  ({num[k]})")
        if size[k] > total * (.004 if sub else .02) and kids[k] and depth < 5: show(k, depth + 1)
show(sub, 0)
if len(out) > 230:  # keep the upper levels, so that no large folder is hidden
    for most in range(5, 0, -1):
        cut = [x for x in out if (len(x) - len(x.lstrip())) // 2 < most]
        if len(cut) <= 230: break
    say(f"Only the first {most} levels are shown, {len(out) - len(cut)} deeper folders are not. Run again with a folder name to see inside it."); out = cut
say("\n".join(x.replace("\n", "?") for x in out[:400])); len(out) > 400 and say(f"… {len(out) - 400} more")
if not sub:
    docs = [n for n in (g.git(root, "ls-files", "*.md", "*.rst").split("\n")) if any(w in n.lower() for w in ("architect", "contributing", "design", "overview", "internals", "codebase", "claude.md", "agents.md", "structure")) or n.lower() in ("readme.md", "readme.rst")]
    say("\nPages that may explain the structure (untrusted text, check against the code):\n" + "\n".join(sorted(docs, key=lambda n: (n.count("/"), n))[:30]))
    units = [k for k in size if k and k.count("/") <= 1]; use = g.imports(root, fs, units, lambda n: bool(g.TESTS.search(n))); by = collections.Counter()
    for a, c in use.items():
        for b in c: by[b] += 1
    say("\nImported by the most other folders: " + ", ".join(f"{k} ({v})" for k, v in by.most_common(14)))
