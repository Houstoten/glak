#!/usr/bin/env python3
"""Applies the replacements from an independent check. Usage: python3 -I fix.py <folder with the area files> <findings.json>"""
import json, sys
from pathlib import Path
folder, found = Path(sys.argv[1]), json.loads(Path(sys.argv[2]).read_text()); files, hits = {}, 0
def rep(o, a, b):
    global hits
    if isinstance(o, str):
        if a in o: hits += 1; return o.replace(a, b, 1)
        return o
    return [rep(x, a, b) for x in o] if isinstance(o, list) else {k: rep(v, a, b) for k, v in o.items()} if isinstance(o, dict) else o
for i, x in enumerate(found):
    where = f"{i}: {x['file']} {x.get('topic')} step {x.get('step')}"
    if not x.get("replace"): print(f"{where}: by hand. {x['problem']} ({x['evidence']})"); continue
    f = Path(x["file"]).name; D = files.setdefault(f, json.loads((folder / f).read_text())); (a, b), hits = x["replace"], 0; T = next((t for t in D.get("topics", []) if t["id"] == x.get("topic")), None)
    if T and x.get("step") is not None: new = rep(T["steps"][x["step"]], a, b)
    else: O = T or D; skip = "steps" if T else "topics"; new = rep({k: v for k, v in O.items() if k != skip}, a, b)
    if hits != 1: print(f"{where}: not applied, the text is there {hits} times: {a!r}"); continue
    if T and x.get("step") is not None: T["steps"][x["step"]] = new
    else: O.update(new)
for f, D in files.items(): (folder / f).write_text(json.dumps(D, ensure_ascii=False, indent=1))
print("Done. Run build.py again.")
