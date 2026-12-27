# Contributing

The most useful contribution is a report: [advice that was wrong or did not fit](https://github.com/Houstoten/glak/issues). Leave out private code and names.

## What is where

| Path | What it is |
|---|---|
| `skills/research-software-architecture/SKILL.md` | The instructions that your agent follows |
| `skills/research-software-architecture/glak.sh` | Search and display of the pages |
| `skills/research-software-architecture/evidence/*.md` | One page for each decision, with real projects |
| `skills/research-software-architecture/evidence/patterns/` | One card for each pattern |
| `skills/research-software-architecture/evidence/search-*.tsv` | Word weights for the search |
| `skills/map-codebase/SKILL.md` | The instructions for drawing a map |
| `skills/map-codebase/*.py`, `model.html` | Scripts that read a repository, check the description and build the page |
| `plugin.json`, `.claude-plugin/`, `.agents/`, `gemini-extension.json` | Descriptions of the plugin for the different agents |
| `tests/check.py` | Checks files, links between pages, versions and the search |
| `tests/map/` | Builds the map of a made-up project, and breaks it in 23 ways |

The repository is also the plugin: agents install it as it is.

## Changes

This repository is built from a private source, where the pages are generated and their links and quotes are checked. A change made here would be overwritten by the next version, so please open an issue instead of a pull request. An accepted correction is made in the source and appears in the next version.

## Check a copy

```
python3 tests/check.py
python3 tests/map/check.py
```

It needs Python 3.9 or later and a POSIX shell, and no other packages.
