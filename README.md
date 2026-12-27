<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
  <img src="assets/banner-light.svg" alt="glak. Architecture research for your coding agent." width="100%">
</picture>

# glak

glak researches architecture decisions for your coding agent, using linked examples from real open-source projects.

Ask your agent as usual:

- "build me a booking app with payments"
- "this service is a mess, how should we restructure it?"
- "should this be a queue?"

glak is made to take one look before the first choice that is hard to undo. It gives your agent a short note:

- the decision, and why
- what already exists, if you are about to build something new
- links to code, commits and documents of real projects
- the riskiest step, to try first
- when this advice does not fit

Your agent does the building. glak changes no files.

You can read the same pages on [glak.dev](https://glak.dev).

## Install

In Claude Code, type:

```
/plugin marketplace add Houstoten/glak
/plugin install glak@glak
```

In Codex, run in a terminal:

```
codex plugin marketplace add Houstoten/glak
codex plugin add glak@glak
```

In most other agents that read skills, with Node.js installed:

```
npx skills add Houstoten/glak
```

This installer is made by Vercel and counts installations. `DISABLE_TELEMETRY=1` in front of the command switches that off.

Start a new session afterwards.

glak was tested with Claude Code. Other agents that read skills can load it, but nobody has measured there when it starts or how good its notes are.

## When it starts

Your agent decides, from the description of the skill. It should start once, before a choice that is hard to undo: stored data, payments, login, public interfaces, work that must not get lost, splitting a service, or restructuring a whole codebase. It should stay silent for small tools, bug fixes, small features and scripts.

It can miss a moment, especially when a request to clean up a project is vague. You can always ask: "use glak for this".

Optional: a short reminder for your `AGENTS.md` or `CLAUDE.md`. Ask your agent: "show me the AGENTS.md text of glak, and add it if I agree". In our tests with Claude Code it made no clear difference. glak never adds it by itself.

## What it does with your code

- The plugin is text files and one short shell script, [`glak.sh`](skills/research-software-architecture/glak.sh), which searches those files. You can read all of it.
- The script uses no network and writes nothing. glak itself has no server, account or tracking.
- For something new, your agent also does one web search for existing solutions and opens up to three pages. For other questions it does so only if you ask, or if the answer depends on a current price, version, rule or limit. It is told to use general words, never your code or names. To switch this off, write "glak: no web search" in your `CLAUDE.md` or `AGENTS.md`.
- Your agent processes your code as in any other session.

More in [PRIVACY.md](PRIVACY.md).

## Limits

- This is an early version. No person has reviewed the example pages yet. Links and quotes were checked by scripts and models.
- The pages cover common decisions, not all of them. If none fits, glak says that it has no checked example.
- Real projects differ from yours. Each page names the differences.

## Wrong advice?

That is the most useful thing you can report: [open an issue](https://github.com/Houstoten/glak/issues). Say what you asked, what glak recommended, and why it did not fit. Leave out private code and names. For security problems, see [SECURITY.md](SECURITY.md).

The pages are generated, so please report a mistake instead of sending a change to a page. [CONTRIBUTING.md](CONTRIBUTING.md) shows what is where.

## License

Apache-2.0. The pages quote short passages from public code, documents and articles, each with a link to its source. Those words belong to their authors.
