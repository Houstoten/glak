![glak. Architecture research for your coding agent.](assets/banner.svg)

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

Your agent does the building. The research changes no files.

You can read the same pages on [glak.dev](https://glak.dev).

## Draw a map of your codebase

[![React as a 3D model: dark mats with small machines, joined by cables](assets/map-react.webp)](https://claude.ai/artifact/7zqrqcwc6XY83TX7Kmbpct#react)

See finished maps of [Temporal, React, PyTorch, vLLM and Huey](https://claude.ai/artifact/7zqrqcwc6XY83TX7Kmbpct).

Ask "draw an architecture map of this project". Your agent reads the code and builds one HTML page: a 3D model that you can turn, where each service or module is an object and the main pipelines play from start to end. Each step shows the real lines of code, and patterns link to their page on glak.dev.

- Scripts check that every quoted line and function is in your code. They can't tell whether an explanation is right, so read it before you show it to others.
- It starts only when you ask. A large repository takes long and uses many tokens.
- The page and the pictures it saves carry a small "Made with glak" link or mark. Say "without the glak credit" and your agent leaves it out.
- It needs Python 3.9 or later and git. The page is saved outside your project, in `~/architecture-maps/`.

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

In most other agents that read skills, paste this line into the agent:

```
Set up glak for me: fetch and follow https://glak.dev/install.md
```

The [install guide](https://glak.dev/install.md) also has the command, if you prefer to type it yourself.

Start a new session afterwards. The first time, Claude Code may ask whether glak may run. Allow it, or glak can't look anything up. For runs without a person, such as `claude -p`, add `--allowedTools "Skill(glak:research-software-architecture)"`.

The guide also says how to update or remove glak.

glak was tested with Claude Code. Other agents that read skills can load it, but nobody has measured there when it starts or how good its notes are.

## When it starts

Your agent decides, from the description of the skill. It should start once, before a choice that is hard to undo: stored data, payments, login, public interfaces, work that must not get lost, splitting a service, or restructuring a whole codebase. It should stay silent for small tools, bug fixes, small features and scripts.

It can miss a moment, especially when a request to clean up a project is vague. You can always ask: "use glak for this".

Optional: a short reminder for your `AGENTS.md` or `CLAUDE.md`. Ask your agent: "show me the AGENTS.md text of glak, and add it if I agree". In our tests with Claude Code it made no clear difference. glak never adds it by itself.

## What it does with your code

- The plugin is text files and a few scripts. You can read all of them. glak itself has no server, account or tracking.
- **Research:** one short shell script, [`glak.sh`](skills/research-software-architecture/glak.sh), searches the text files. It uses no network and writes nothing.
- **Map:** the Python scripts in [`skills/map-codebase`](skills/map-codebase) read your repository and write the map. They never run your code. If a map quotes a pull request or issue as the reason for a decision, they read it with GitHub's `gh` tool. When you open the page, it loads fonts from Google and three.js from cdnjs. It contains excerpts of your code, so treat it like the code itself.
- For research on something new, your agent also does one web search for existing solutions and opens up to three pages. For other questions it does so only if you ask, or if the answer depends on a current price, version, rule or limit. It is told to use general words, never your code or names. To switch this off, write "glak: no web search" in your `CLAUDE.md` or `AGENTS.md`.
- Your agent processes your code as in any other session.

More in [PRIVACY.md](PRIVACY.md).

## Limits

- This is an early version. No person has reviewed the example pages yet. Links and quotes were checked by scripts and models.
- The explanations in a map are written by your agent and can be wrong.
- The pages cover common decisions, not all of them. If none fits, glak says that it has no checked example.
- Real projects differ from yours. Each page names the differences.

## Wrong advice?

That is the most useful thing you can report: [open an issue](https://github.com/Houstoten/glak/issues). Say what you asked, what glak recommended, and why it did not fit. Leave out private code and names. For security problems, see [SECURITY.md](SECURITY.md).

The pages are generated, so please report a mistake instead of sending a change to a page. [CONTRIBUTING.md](CONTRIBUTING.md) shows what is where.

## License

Apache-2.0. The pages quote short passages from public code, documents and articles, each with a link to its source. Those words belong to their authors.
