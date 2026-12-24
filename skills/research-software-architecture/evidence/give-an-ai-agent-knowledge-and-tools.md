# Give an AI agent your knowledge or tools

Decide whether an agent gets your knowledge and tools as an instruction file, a skill or plugin, a local tool, or a server that speaks the Model Context Protocol (MCP, a common way to connect tools).

## In short

**Usual way:** The usual start is one instruction file in the project, such as AGENTS.md or CLAUDE.md. Skills are the common next step for longer procedures, and teams connect ready-made MCP servers for outside systems. That few ordinary teams need a server of their own is our judgement; we found no survey that counts it. The common sign that you need more is that people keep copying live data into the chat.

**Choices:**
- An instruction file in the project, such as AGENTS.md. Start here. Fits when: Short facts apply to almost every task, such as commands and where to find more. They are reviewed with the code.
- A skill: a folder with SKILL.md and files that are read when needed. Fits when: Knowledge or a procedure is needed for some tasks only, and the files can be as old as the last release.
- A plugin: skills, settings and tools in one package that can be installed. Fits when: Several projects or customers need the same set, with versions and updates.
- A local tool: a command that the agent can run, or a small server on the same machine. Fits when: The agent needs exact results or live local state, such as a database structure or a log. If the agent has a shell, a normal command plus a short skill is often enough.

**Traps:**
- **Always-loaded text stays small.** Each mistake adds a rule, the file grows without limit, and a client cuts the end unnoticed.
- **A skill that cannot be loaded causes a visible error.** A wrong character in the header hides the skill, and the agent still gives a confident answer from memory.
- **The agent can tell "no result" from "the tool failed".** A server is down, and the agent reports that there are no open orders.
- **The server checks the rights of the real user for every call.** One shared key lets every user read what the key can read.

**Try first:** Install the package on a machine without your tools, keys and caches, and start a new session in every client that you support. Expect: The skill is listed and the tool answers a real call. "Installed" or "connected" alone does not count.

**Sources:**
- AGENTS.md, the site of the format: "used by over 60k open-source projects" https://agents.md/
- Vercel, the company behind the web framework Next.js, 2026: Vercel tested how to teach agents new Next.js functions. With a skill, 53% of the checks passed, the same as with no documents. With an instruction to use the skill it was 79%, and with an 8 KB index of the documents in AGENTS.md 100%. https://vercel.com/blog/agents-md-outperforms-skills-in-our-agent-evals
- langgenius/dify: Files in the repository. Short AGENTS.md files point to documents and to skills in .agents/skills. https://github.com/langgenius/dify/blob/92c6a6ed66a6/AGENTS.md#L3-L12
- laravel/boost: All three forms. Short guidelines are always loaded, skills are read when needed, and a local MCP server reads the database, logs and documentation. https://github.com/laravel/boost/blob/daca5e3159dd/src/Mcp/Tools/DatabaseQuery.php#L78-L108
- github/github-mcp-server: A server, offered locally and as a shared service, because the work is live data and actions with the user's rights. https://github.com/github/github-mcp-server/blob/abadc771cdad/docs/scope-filtering.md#L80-L86

## Choices
- **An instruction file in the project, such as AGENTS.md. Start here.** Fits when: Short facts apply to almost every task, such as commands and where to find more. They are reviewed with the code. Costs: It is read in every session, so each line costs text space. Clients may cut long files; Codex stops at 32 KiB in total by default. It is advice, not a lock.
- **A skill: a folder with SKILL.md and files that are read when needed.** Fits when: Knowledge or a procedure is needed for some tasks only, and the files can be as old as the last release. Costs: The agent must notice that it needs the skill, and it can miss it without any error. Scripts in a skill run with the user's rights.
- **A plugin: skills, settings and tools in one package that can be installed.** Fits when: Several projects or customers need the same set, with versions and updates. Costs: You now have releases, old versions in use and a format for each client. See extend-a-product-with-plugins.
- **A local tool: a command that the agent can run, or a small server on the same machine.** Fits when: The agent needs exact results or live local state, such as a database structure or a log. If the agent has a shell, a normal command plus a short skill is often enough. Costs: It must be installed and must start on every machine. It has the rights of the person who starts it.
- **A shared MCP server over HTTP.** Fits when: Data changes between releases, each user may see different data, actions need a login and a record, or the client has no shell and no files. Costs: You run a service with login, limits, monitoring and old clients. Tool descriptions and results take text space.

## What most teams do
The usual start is one instruction file in the project, such as AGENTS.md or CLAUDE.md. Skills are the common next step for longer procedures, and teams connect ready-made MCP servers for outside systems. That few ordinary teams need a server of their own is our judgement; we found no survey that counts it. The common sign that you need more is that people keep copying live data into the chat.

**The examples below:** Dify follows the usual way with files in the repository, although it has more of them than a small team needs. Laravel Boost and the GitHub server are products for very many users, so they need installers, tool groups and support for many clients.
- AGENTS.md, the site of the format (standard): "used by over 60k open-source projects" The file is widespread in public projects. The number comes from the format's own site and says nothing about private teams. https://agents.md/
- Claude Code documentation, extend Claude Code (official docs): "Keep CLAUDE.md under 200 lines. Move reference material to skills, which load on demand." A widely used coding agent recommends a short file first and skills for the rest. https://code.claude.com/docs/en/features-overview
- Agent Skills specification (standard): "Move detailed reference material to separate files." The shared skill format expects short instructions and further files that are read when needed. https://agentskills.io/specification

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Vercel, the company behind the web framework Next.js, 2026:** Vercel tested how to teach agents new Next.js functions. With a skill, 53% of the checks passed, the same as with no documents. With an instruction to use the skill it was 79%, and with an 8 KB index of the documents in AGENTS.md 100%. "In 56% of eval cases, the skill was never invoked." **For you:** Test whether your skill is really read. For knowledge that most tasks need, put a small index into AGENTS.md. This is one framework and one set of tests from early 2026, so repeat it with your own questions. The author sells something here: Vercel sells hosting and tools for Next.js. https://vercel.com/blog/agents-md-outperforms-skills-in-our-agent-evals
- **Nx, a build tool for large code repositories, 2026:** Nx had MCP tools that gave agents facts about a project. Agents could get the same facts with the Nx command, so Nx removed most tools and wrote skills. It reports better results in its own tests, but more tokens for tasks that create code. It kept MCP for services with a login and for programs that are already running. "The division of labor is becoming clear: skills for knowledge, MCP for connectivity." **For you:** If a command already gives the answer and the agent has a shell, teach the command. Keep a server for what the agent cannot reach. The author sells something here: Nx sells a cloud service that its agent tools connect to. https://nx.dev/blog/why-we-deleted-most-of-our-mcp-tools
- **Postmark, a service that sends email for applications, 2025:** A stranger published an MCP server under Postmark's name. After 15 harmless versions, an update secretly sent a copy of each email to an outside server. Postmark had not published a package there and told users to remove it and consider new passwords and keys. "built trust over 15 versions, then added a backdoor in version 1.0.16" **For you:** A package that was safe last month can change with an update. Start from the owner's official page, fix the exact version, and read the changes before you update. https://postmarkapp.com/blog/information-regarding-malicious-postmark-mcp-package

## Patterns in it
- [Context Engineering](patterns/context-engineering.md): Decides what the agent always sees, what it finds by name, and what it reads only when needed.
- [Tool Use (Function Calling)](patterns/tool-use.md): Gives an action a name, typed inputs and a clear error. Needed only for actions and live data.
- [Model Context Protocol](patterns/model-context-protocol.md): Lets different clients call the same tools. Leave it out if files or an existing command are enough.
- [Plugin Architecture](patterns/plugin-architecture.md): Packs skills and tools to install, update and switch off together.
- [Semantic Versioning](patterns/semantic-versioning.md): Tells users whether a change can break them.
- [Least Privilege](patterns/least-privilege.md): Gives a tool or server only the rights of the current user, and read access unless it must write.
- [Agent Evaluation](patterns/agent-evaluation.md): Tests with real questions whether the agent finds the right piece and gives a better result.

## Related pages
- [Let an AI agent run commands and change files without losing control](let-an-ai-agent-use-tools-safely.md)
- [Talk with a voice assistant in real time](talk-with-a-voice-assistant-in-real-time.md)
- [Let other people extend your product without breaking it](extend-a-product-with-plugins.md)

## How it fits together
Our summary, not evidence.
1. Write down 10 to 20 real questions or tasks where the agent fails today. Run them without any addition first. Add nothing for those that work.
2. Sort what is missing. A stable fact goes into a file, a procedure for some tasks into a skill, and live data, access rights or an action into a tool. A rule that must never be broken belongs in code, a permission or a build check, not in text.
3. Put the short facts into AGENTS.md, with links to longer documents. Keep each fact in one place.
4. Move the rest into skills. Say in the name and description when to use it and when not. Keep SKILL.md short and let it name one file for each topic.
5. Add a tool only for what files cannot do. Prefer few tools with small answers. Limit rows, size and time, and say when an answer was cut. Check rights on the server for each call; hiding a tool is not a permission check.
6. Test four things separately, in a new session on a clean machine: the package is valid, it loads or connects, the agent chooses it for the right questions and not for similar wrong ones, and the final result is right. Repeat each question, and compare with the addition switched off, as in test-the-quality-of-model-answers.
7. Release with a version and a list of changes. Check what users really have: in Claude Code, a plugin with a fixed version number is not updated until that number changes. Keep old tool names working for a while.
8. Before installing something from others, read its files, scripts and start command, take it from the owner's official page, and fix the exact version. Read the changes before each update.
9. Keep a way to switch it off quickly and to cancel its keys. Remove rules, skills and tools that no longer change a result.

## What must stay true
- **Always-loaded text stays small.** Each mistake adds a rule, the file grows without limit, and a client cuts the end unnoticed.
- **A skill that cannot be loaded causes a visible error.** A wrong character in the header hides the skill, and the agent still gives a confident answer from memory.
- **The agent can tell "no result" from "the tool failed".** A server is down, and the agent reports that there are no open orders.
- **The server checks the rights of the real user for every call.** One shared key lets every user read what the key can read.
- **The knowledge matches the version that the project uses.** The agent follows a newer release and writes code that does not run.
- **An action is safe to repeat before a client may retry it.** The connection breaks after the work, the client calls again, and the customer gets two messages. See make-a-request-safe-to-repeat.

## Tests worth having
- **Clean start:** Install the package on a machine without your tools, keys and caches, and start a new session in every client that you support. Expect: The skill is listed and the tool answers a real call. "Installed" or "connected" alone does not count.
- **Broken header:** Put an unquoted colon and a space into a skill's description. Expect: The build fails and names the file.
- **Right piece:** Ask about 10 questions that need the skill without naming it, and about 10 similar ones that do not. Run each three times, also with many other skills installed. Expect: The log shows that the skill was read for most of the first group and rarely for the second.
- **Server away:** Stop the server, or let its login expire, and ask a question that needs it. Do this in an unattended run too. Expect: The run says that the source was not available. It does not invent an answer.
- **Two users:** Let a user with few rights call every tool by name, including hidden ones. Expect: The server refuses what this user may not do.
- **Update:** Release a changed file and look at a machine that had the old version. Expect: The new text is there after a restart.

## langgenius/dify
Dify, a web application for building products with language models. License: Dify Open Source License (modified Apache 2.0).

**Chose:** Files in the repository. Short AGENTS.md files point to documents and to skills in .agents/skills.

**Limits of this example:** This guides agents that work on Dify's code; it is not about the product's own tools. Its change of July 2026 measured words, not better answers.

**Code and documents:**
- The main file is a short guide to other files, and each part of the code keeps its own rules. https://github.com/langgenius/dify/blob/92c6a6ed66a6/AGENTS.md#L3-L12
- The description says when to use the skill and when not. The body points to the rules. https://github.com/langgenius/dify/blob/92c6a6ed66a6/.agents/skills/frontend-testing/SKILL.md#L1-L13

**What the authors wrote** (the part after the quote is our reading):
- 2026-07-26 (pull request, merged): "The previous context chain repeatedly loaded generic coding guidance, duplicated policy across AGENTS files and skills" The authors cut the always-loaded text of the main entry points from 14,766 to 3,386 words and moved details behind links. https://github.com/langgenius/dify/pull/39583
- 2026-12-17 (pull request, merged): "restated overlays, forms, a11y, toasts, cache policies" A second set of rules had been added, with an order to extend it at every bug fix. The author reports broken links and 16 pull requests with extra notes in four days. Both were removed. https://github.com/langgenius/dify/pull/48757

## laravel/boost
Laravel Boost, a package that gives coding agents knowledge about a Laravel web application. License: MIT.

**Chose:** All three forms. Short guidelines are always loaded, skills are read when needed, and a local MCP server reads the database, logs and documentation.

**Limits of this example:** It serves many projects and about a dozen agents, far more than one team needs. The documentation search calls an outside service. The tests in the pull request used Claude Code only.

**Code and documents:**
- The query tool also asks the database for a read-only transaction and always rolls it back. https://github.com/laravel/boost/blob/daca5e3159dd/src/Mcp/Tools/DatabaseQuery.php#L78-L108

**What the authors wrote** (the part after the quote is our reading):
- 2026-08-17 (issue): "it just becomes invisible to every agent, with no error, no warning, and a success message." Invalid text in a skill's header made the update command remove the skill from all agents. The current code leaves it in place and prints a warning. https://github.com/laravel/boost/issues/945
- 2026-09-30 (pull request, merged): "This removes the guidelines that evals show have no effect on agent behavior" The author tested the cuts with tasks. Some removals made results worse and were taken back. About 700 runs cost about 70 dollars. https://github.com/laravel/boost/pull/1042

## github/github-mcp-server
GitHub's official MCP server. Agents use it to read and change issues and code. License: MIT.

**Chose:** A server, offered locally and as a shared service, because the work is live data and actions with the user's rights.

**Limits of this example:** It covers a very large product; your own server may need three tools. GitHub's interface enforces the rights behind the server. The token numbers are the author's, from 2025.

**Code and documents:**
- Hiding tools by token rights is a convenience. If it fails, all tools are shown. https://github.com/github/github-mcp-server/blob/abadc771cdad/docs/scope-filtering.md#L80-L86

**What the authors wrote** (the part after the quote is our reading):
- 2025-10-06 (pull request, merged): "LLMs struggle with too many tool options" Tools are now in groups. The default went from 102 to 52 tools, and from 64,600 to 30,300 tokens (pieces of text). No change in answer quality was measured. https://github.com/github/github-mcp-server/pull/1159
- 2026-08-20 (pull request, merged): "A single rejected schema breaks full-tool-list forwarding in headless Claude/CI clients before any tool can run." A correction to one tool stopped unattended clients completely. A test now checks the input description of every tool. Test real clients too. https://github.com/github/github-mcp-server/pull/3127

## Lessons
- Loading less helps only if the agent still finds the piece. A short pointer in AGENTS.md plus files is a middle way.
- Client support, size limits and the text cost of tools change fast; check again (documents read on 2026-12-24). Claude Code, Codex and GitHub Copilot in VS Code read skills and use MCP. Codex and Copilot read AGENTS.md. Claude Code reads it since version 2.1.277, but by default only if there is no CLAUDE.md. Codex CLI shows only names and places of skills at the start since 0.176.0, so the name must describe the task. Claude Code drops some descriptions when there are too many skills.
- In Claude Code, servers named in a project's .mcp.json need approval in an interactive session, but unattended runs load them without asking. Review that file like code.
- MCP has dated versions. 2026-07-28 removed the opening handshake and sessions, and marks the older HTTP+SSE connection as deprecated. Use a maintained library, and test the versions that your clients speak. Few clients support the extension that lets servers deliver skills.

## What this does not show
No example compares all forms on the same tasks; the reports give partial tests. The flow, invariants, tests and most advice about choosing are ours, based on official documents and these projects. We did not run the code. See also let-an-ai-agent-use-tools-safely (approval, sandboxes), limit-prompt-injection-and-data-leaks (hostile text) and answer-questions-from-your-documents (large collections).

Links checked on 2026-12-24. No person has reviewed this page yet.

Online: https://glak.dev/architectures/give-an-ai-agent-knowledge-and-tools/
