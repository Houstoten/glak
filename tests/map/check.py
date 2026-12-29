#!/usr/bin/env python3
"""Builds the maps of a made-up project, then breaks them in many ways. Uses no network and writes only to a temporary folder."""
import subprocess, sys, tempfile
from pathlib import Path

here = Path(__file__).resolve().parent
skill = here.parents[1] / "skills/map-codebase"
with tempfile.TemporaryDirectory() as t:
    run = lambda *a: subprocess.run([sys.executable, "-I", *map(str, a)], check=True)
    run(here / "fixture.py", t, skill)
    for k in (0, 1):
        page = Path(t) / f"map{k}.html"
        run(skill / "build.py", Path(t) / f"r{k}", Path(t) / f"m{k}/map.json", page)
        text = page.read_text()
        assert text.startswith("<!DOCTYPE html>") and "/*MODEL*/null" not in text and "/*DATA*/null" not in text, "the page is not complete"
        assert text.count('id="made"') == 1, "the credit is missing"
        run(skill / "build.py", Path(t) / f"r{k}", Path(t) / f"m{k}/map.json", page, "--no-credit")
        assert 'id="made"' not in page.read_text(), "--no-credit left the credit in the page"
    run(skill / "scan.py", Path(t) / "r0")
    run(here / "broken.py", t, skill)
    (Path(t) / "hostile").mkdir(); run(here / "hostile.py", Path(t) / "hostile", skill, Path(t) / "m0/map.json", Path(t) / "r0")
