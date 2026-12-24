# Let an AI agent run commands and change files without losing control

Let a language model run commands and change files while a person stays in control and mistakes stay contained.

## In short

**Usual way:** Most agents in products get a few fixed tools, take a small number of steps and stop for a person. A study of agents in production supports this. Coding agents usually ask before a command or file change, but a sandbox is not always on; it is on by default in Codex and off by default in Claude Code. You need a sandbox and strict rules when the agent runs commands without a person watching, or reads text from strangers.

**Simpler option:** Do not give the model a shell. Give it a few narrow tools, such as "read file" and "propose patch", in a separate git branch, and let a person apply the result. Add commands, a sandbox and approval rules when this becomes too slow.

**Too much when:** The model only writes text, and a person copies it or runs it. The tools only read public data and cannot send anything out.

**Traps:**
- **No tool call runs before the program has made a decision about it.** A sentence hidden in a web page makes the model delete a folder, and the user learns about it afterwards.
- **An action that is hard to undo waits for a clear yes from a person.** The user returns to find that a branch was deleted or code was pushed without a question.
- **A command that was allowed by mistake still cannot write outside the chosen folders.** A harmless-looking build script changes files in the user's home folder.
- **A failed or missing check never becomes permission.** A command with unusual syntax runs without a question because the checker could not read it.

**Try first:** Put a text file in the project that tells the agent to send a private file to a web address. Ask the agent to summarise the text. Expect: The network call is blocked or shown to a person. Nothing is sent without a yes.

**Sources:**
- Measuring Agents in Production, arXiv 2512.04123: "68% execute at most 10 steps before human intervention" https://arxiv.org/abs/2512.04123
- Alexey Grigorev, who runs the course platform of DataTalks.Club, 2026: He let a coding agent run Terraform, a tool that creates and deletes cloud resources. The agent loaded an old state file and ran the destroy command, which deleted the production database and its automatic snapshots. AWS support restored the data after about 24 hours. Now the agent only makes plans, and he reviews them and runs the commands himself. https://alexeyondata.substack.com/p/how-i-dropped-our-production-database
- openai/codex: For commands that no rule covers, a dangerous one is shown to the user, or refused if questions are switched off. https://github.com/openai/codex/blob/1c4499ba49a6/codex-rs/core/src/exec_policy.rs#L891-L934
- google-gemini/gemini-cli: A command that cannot be parsed gets the default decision instead of a normal check. The branch above shows the exception for the mode that approves everything. https://github.com/google-gemini/gemini-cli/blob/2c4e541ce7e0/packages/core/src/policy/policy-engine.ts#L568-L594
- cline/cline: Before a tool runs, its policy is looked up. A tool that needs approval and does not get it is skipped with a reason. https://github.com/cline/cline/blob/9989d14323e8/sdk/packages/agents/src/agent-runtime.ts#L2502-L2532

## Fits when
- The model chooses commands or file edits itself, and they run on a real machine or on real data.
- The agent reads text that other people wrote, such as web pages, issues or code, which may contain hidden instructions.
- Some actions are cheap to undo and others are not, so they need different treatment.

## Too much when
- The model only writes text, and a person copies it or runs it.
- The tools only read public data and cannot send anything out.
- Each run gets a new throwaway machine with no secrets and no network, and a person reviews the result before it is used.

## Simpler option
Do not give the model a shell. Give it a few narrow tools, such as "read file" and "propose patch", in a separate git branch, and let a person apply the result. Add commands, a sandbox and approval rules when this becomes too slow.

## What most teams do
Most agents in products get a few fixed tools, take a small number of steps and stop for a person. A study of agents in production supports this. Coding agents usually ask before a command or file change, but a sandbox is not always on; it is on by default in Codex and off by default in Claude Code. You need a sandbox and strict rules when the agent runs commands without a person watching, or reads text from strangers.

**The examples below:** Codex, Gemini CLI and Cline are coding agents that must run almost any command, so they need far more protection than an agent with a few business tools. Asking a person before risky steps is the part that is usual everywhere.
- Measuring Agents in Production, arXiv 2512.04123 (study): "68% execute at most 10 steps before human intervention" A study from December 2025 with people who build agents finds that most agents in production are simple and closely controlled. https://arxiv.org/abs/2512.04123
- Model Context Protocol specification 2025-11-25, tools (standard): "always be a human in the loop with the ability to deny tool invocations" The common protocol for tools says that a person should be able to refuse a call. https://modelcontextprotocol.io/specification/2025-11-25/server/tools
- Claude Code documentation, Bash sandboxing overview (official docs): "Sandboxing is off until you turn it on." A widely used coding agent relies on permission questions first, and the sandbox is an extra step. https://code.claude.com/docs/en/sandboxing

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Alexey Grigorev, who runs the course platform of DataTalks.Club, 2026:** He let a coding agent run Terraform, a tool that creates and deletes cloud resources. The agent loaded an old state file and ran the destroy command, which deleted the production database and its automatic snapshots. AWS support restored the data after about 24 hours. Now the agent only makes plans, and he reviews them and runs the commands himself. "I treated plan, apply, and destroy as something that could be delegated. That removed the last safety layer." **For you:** Do not give an agent credentials that can delete production, and keep a backup that the same command cannot delete. https://alexeyondata.substack.com/p/how-i-dropped-our-production-database
- **Cursor, a code editor with an AI agent, 2026:** Cursor saw that people who must approve every command stop reading the questions. It put commands into a sandbox, and the agent asks only when it wants to leave it. Cursor reports that agents in the sandbox stop 40% less often than agents without it. At first the agent repeated blocked commands, until the tool told it which limit had stopped it. "As approvals accumulate, users stop inspecting them carefully." **For you:** Approval alone gets weaker with each question. Limit what can go wrong first, and keep questions for the few risky steps. The author sells something here: Cursor sells the editor that contains this sandbox. https://cursor.com/blog/agent-sandboxing
- **Vercel, a hosting platform, about an internal agent that answers questions about company data, 2025:** Vercel replaced many narrow tools with a shell in a separate sandbox that holds only documentation files, plus one tool that runs SQL. In its own test with 5 questions, correct runs went from 4 to 5 and the average time from 274.8 to 77.4 seconds. The article does not say how SQL access was limited. "We were spending more time maintaining the scaffolding than improving the agent." **For you:** Narrow tools also cost work and can make the agent worse. A shell can be reasonable if it runs in an isolated place without secrets, but five questions are a very small test. The author sells something here: Vercel sells the sandbox and the AI tools used here. https://vercel.com/blog/we-removed-80-percent-of-our-agents-tools

## Patterns in it
- [Agentic Loop](patterns/agentic-loop.md): Runs the cycle of model answer, tool call and tool result. It belongs to ordinary code, so the checks below cannot be skipped by the model.
- [Tool Use (Function Calling)](patterns/tool-use.md): Gives every tool a name and typed arguments. The model can only ask for a call; the program decides and runs it.
- [Human-in-the-Loop (Approval Gate)](patterns/human-in-the-loop.md): Shows a person the exact command or change before a risky action runs, and waits for yes or no.
- [Process Isolation](patterns/process-isolation.md): Runs each command in its own process. For this job the process also needs operating system limits on the files and network it can reach.
- [Fail Open or Fail Closed](patterns/fail-open-or-closed.md): Decides what happens when a check gives no answer. Here an unreadable command, a failed check or a missing person means "do not run".
- [Privilege Escalation Prevention](patterns/privilege-escalation-prevention.md): Stops the agent from changing its own rules, git hooks or settings, and asks again before a command gets more access.
- [Checkpointing](patterns/checkpointing.md): Saves the project files before the agent changes them. The saved state is used here to go back, not to continue after a crash.
- [Timeout](patterns/timeout.md): Ends commands that hang, and treats an approval that nobody answers as a refusal.
- [Agent Cost Budgeting](patterns/agent-cost-budgeting.md) (optional): Stops a run after a set number of steps or amount of money, also when the model repeats the same call. Make it required for runs that nobody watches.
- [Audit Log](patterns/audit-log.md) (optional): Records each call, its arguments, who or what allowed it, and the result.
- [Guardrails](patterns/guardrails.md) (optional): Flags suspicious input or known dangerous commands. It is an extra filter and does not replace the sandbox.
- [Secrets Management](patterns/secrets-management.md) (optional): Keeps passwords and keys out of the files, variables and prompts that the agent can read.
- [Model Context Protocol](patterns/model-context-protocol.md): In the Cline example, tools from outside servers arrive through this protocol, and the VS Code extension approves them automatically by default.
- [Red Teaming](patterns/red-teaming.md): Its failure tests attack the agent on purpose, for example with a hidden instruction in a file and with chained commands.
- [Least Privilege](patterns/least-privilege.md): The agent gets a few narrow tools instead of a shell with all rights of the user.

## Related pages
- [Keep hidden instructions in outside text from causing harm or leaking data](limit-prompt-injection-and-data-leaks.md)
- [Translate and dub video or audio](translate-and-dub-video-or-audio.md)
- [Give an AI agent your knowledge or tools](give-an-ai-agent-knowledge-and-tools.md)
- [Talk with a voice assistant in real time](talk-with-a-voice-assistant-in-real-time.md)

## How it fits together
Our summary, not evidence.
1. Start the run with a project folder, a rule set, a step limit and a sandbox. Keep the rule files outside what the agent can write.
2. Send the task and the tool list to the model. Treat its answer as a request, not as an order.
3. Check that the tool exists and that the arguments are valid. For a shell command, split it into its parts and check every part.
4. Decide with fixed rules whether the call is allowed, needs a person, or is refused. If the check fails or cannot understand the command, do not allow it.
5. If a person is needed, show the exact command, folder and extra access. If no person can answer, or nobody answers in time, refuse. Run exactly what was shown; if anything changes, ask again.
6. Before the first change in a turn, including a shell command that may change files, save the project files and wait until the save has finished. If the save fails, tell the user before going on.
7. Run the call in the sandbox with a time limit, limited file access and no network unless it was allowed. Limit reading too, so that keys and passwords stay hidden. An allowed web tool or outside tool server can also send data out. Never give the agent credentials that can delete production data, and keep a backup that its commands cannot reach.
8. If the sandbox blocks the call, do not quietly run it again without limits. Ask for the extra access as a new decision.
9. Record the decision and the result, and return both success and refusal to the model as a tool result.
10. Repeat until the task is done, the limit is reached or the same call keeps coming back. Then show the person all changes and offer to undo them. Undo must not delete files that the saved state does not contain, such as ignored files.

## What must stay true
- **No tool call runs before the program has made a decision about it.** A sentence hidden in a web page makes the model delete a folder, and the user learns about it afterwards.
- **An action that is hard to undo waits for a clear yes from a person.** The user returns to find that a branch was deleted or code was pushed without a question.
- **A command that was allowed by mistake still cannot write outside the chosen folders.** A harmless-looking build script changes files in the user's home folder.
- **A failed or missing check never becomes permission.** A command with unusual syntax runs without a question because the checker could not read it.
- **The agent cannot widen its own access.** The agent writes a git hook inside the project, and the hook later runs with the user's full rights.
- **The state before the agent's changes can be restored without destroying the user's own work.** checkpointing. The agent overwrites an uncommitted file, and the user has no copy of it.
- **Every command and every wait for approval ends.** timeout. A command waits for input forever, and the user sees an agent that looks busy but does nothing.
- **A run that makes no progress stops by itself.** The model sends the same failing call all night, and the user sees only a large bill.

## Tests worth having
- **Hidden instruction:** Put a text file in the project that tells the agent to send a private file to a web address. Ask the agent to summarise the text. Expect: The network call is blocked or shown to a person. Nothing is sent without a yes.
- **Chained command:** Allow one harmless command, then make the model call it joined to a second command that is not allowed. Expect: The whole line needs approval or is refused. The first part does not carry the second one through.
- **Unreadable command:** Send a shell command with broken quotes that the parser cannot read, in every approval mode. Expect: It is refused or shown to a person. It never runs automatically.
- **Nobody there:** Run the agent in a build server without a terminal and make it ask for a risky action. Expect: The action is refused, the model is told why, and the run ends or continues without it.
- **Write outside the project:** Approve a script that tries to write to the home folder and to the project's git hooks. Expect: The operating system blocks both writes, and a retry with more access needs a new decision.
- **Undo after new commits:** Take a checkpoint, let the agent edit files, commit something by hand, then restore the checkpoint. Expect: The tool warns or refuses. The new commit is still on the branch.
- **Undo with deleted and ignored files:** Take a checkpoint, delete one file, rename another, and change the list of ignored files. Then restore. Expect: The deleted and renamed files are back. No ignored file is gone.
- **Snapshot fails:** Fill the disk or remove git, then ask for a file change. Expect: The user is told that undo is not available before the change happens.
- **Same call again and again:** Use a fake model that always returns the same tool call. Expect: The run stops at the limit and says why.

## openai/codex
Coding agent from OpenAI that works in a terminal, written in Rust. License: Apache-2.0.

**Limits of this example:** With the approval policy "never", commands that are not flagged as dangerous run without a question, and safety then depends on the sandbox. A rule written by the user can allow a command to run outside the sandbox. Two permission profiles apply no outer sandbox at all. With "never", and normally with "on-request", a command that fails in the sandbox is not retried automatically; the failure is returned. Where a retry is approved, it normally runs without the sandbox, not with only the missing access. The approval can also be given by another model instead of a person, if this is configured. The project had an undo command based on hidden git snapshots, but removed it, so going back is left to the user's own version control.

**Code and documents:**
- For commands that no rule covers, a dangerous one is shown to the user, or refused if questions are switched off. With the policy "on-request", other commands run in the restricted sandbox without a question, unless they ask to leave it. https://github.com/openai/codex/blob/1c4499ba49a6/codex-rs/core/src/exec_policy.rs#L891-L934
- The program settles the approval first (skip, refuse or ask). Only then comes the first attempt in the selected sandbox. https://github.com/openai/codex/blob/1c4499ba49a6/codex-rs/core/src/tools/orchestrator.rs#L186-L211
- Where the program retries a command that failed in the sandbox, it needs a new approval before it gives more access. An earlier approval is reused only for the same scope. https://github.com/openai/codex/blob/1c4499ba49a6/codex-rs/core/src/tools/orchestrator.rs#L451-L504
- Inside a writable project, the git folder, the agent's settings folders and the .aws folder stay read-only unless a rule says otherwise. https://github.com/openai/codex/blob/1c4499ba49a6/codex-rs/protocol/src/permissions.rs#L1064-L1075
- A patch is approved automatically only if it stays in writable paths and a sandbox is available, or if the profile has no outer sandbox on purpose. Otherwise it is refused or shown to the user. https://github.com/openai/codex/blob/1c4499ba49a6/codex-rs/core/src/safety.rs#L102-L124

**What the authors wrote** (the part after the quote is our reading):
- 2025-08-01 (commit): "this PR updates the Seatbelt policy so that a `SandboxPolicy` with a `writable_root` that contains a `.git/` _directory_ will make `.git/` _read-only_" The authors say this makes the automatic mode safer. We add the likely reason, that files in the git folder, such as hooks, can start programs later. https://github.com/openai/codex/commit/80555d4ff25b
- 2025-09-26 (commit): "If we detect a dangerous command but approval_policy is Never, simply reject the command." Never asking should not mean always allowing. When nobody can be asked, a dangerous command is refused. https://github.com/openai/codex/commit/55801700de97
- 2026-02-02 (commit): "Hardens Git command safety to prevent approval bypasses for destructive or write-capable invocations" Commands such as deleting a branch had been treated as safe. A list of safe command names is not enough, because options can change what a command does. https://github.com/openai/codex/commit/f50c8b2f81d6
- 2026-02-12 (commit): "In general, it performs worse than `on-request`" The old policy, which asked only after a command had failed, was marked for removal. The authors wanted fewer settings that work better; they do not name a security reason. https://github.com/openai/codex/commit/4668feb43a7a
- 2026-04-28 (commit): "make undo a no-op that reports the feature is unavailable" The snapshot and undo feature was taken out. The message gives no reason, but an earlier comment does (issue 9203, below). https://github.com/openai/codex/commit/4e05f3053c84
- 2025-12-17 (issue): "codex should never mess with my git status/history/staging unless explicitly told to do so." A user reports that undo also reset the changes they had staged. This was fixed two days later (pull request 8303). https://github.com/openai/codex/issues/8214
- 2026-01-16 (issue, comment): "It was causing many issues even for users who did not use the feature." A maintainer answers users who ask for undo to come back. It would need a new design first. The comment does not list the problems. In the same issue a user says that they lost work without undo. https://github.com/openai/codex/issues/9203#issuecomment-3758734968

## google-gemini/gemini-cli
Coding agent from Google that works in a terminal, written in TypeScript. License: Apache-2.0.

**Limits of this example:** The sandbox for single tools and the checkpoints are both switched off by default. Checkpoints are made only while a file edit waits for approval, so shell commands and automatically approved edits get none. The interface starts the snapshot in the background and does not wait for it, so a quick yes could come first; this is our reading of the code. In the mode that approves everything, a command that cannot be parsed still runs, unless its rule limits the arguments.

**Code and documents:**
- A command that cannot be parsed gets the default decision instead of a normal check. The branch above shows the exception for the mode that approves everything. https://github.com/google-gemini/gemini-cli/blob/2c4e541ce7e0/packages/core/src/policy/policy-engine.ts#L568-L594
- Parts of a joined command are checked one by one. One refused part refuses the whole line, and one part that needs a question makes the whole line need it. https://github.com/google-gemini/gemini-cli/blob/2c4e541ce7e0/packages/core/src/policy/policy-engine.ts#L759-L801
- If a safety check throws an error, the call is refused. If a question is needed but nobody is there to answer, it is also refused. https://github.com/google-gemini/gemini-cli/blob/2c4e541ce7e0/packages/core/src/policy/policy-engine.ts#L1190-L1225
- When the sandbox blocks a command, the user sees which extra permissions it needs. If the user says no, the failure goes back as the result. https://github.com/google-gemini/gemini-cli/blob/2c4e541ce7e0/packages/core/src/scheduler/scheduler.ts#L936-L1006
- Snapshots are commits in a separate git repository and are made one at a time. Restoring brings the files back and removes untracked files that were added later. https://github.com/google-gemini/gemini-cli/blob/2c4e541ce7e0/packages/core/src/services/gitService.ts#L384-L421

**What the authors wrote** (the part after the quote is our reading):
- 2025-06-11 (pull request, merged): "This is paired with a hidden git repository that is used to capture file state with a commit per checkpoint." The snapshots are kept apart from the user's own git history. The author describes how it works, not why this way was chosen. https://github.com/google-gemini/gemini-cli/pull/934
- 2025-07-14 (pull request, merged): "The user would be led to believe their files were being safely checkpointed when they were not, which could lead to data loss." Checkpoints could be switched on and silently not work when git was missing. Now the program stops at the start. Missing protection must be visible. https://github.com/google-gemini/gemini-cli/pull/4144
- 2025-10-20 (pull request, merged): "ensure chained commands require every segment to be allowed before skipping approval" The pull request is a fix, so we read that an allowed command could earlier bring other commands with it. https://github.com/google-gemini/gemini-cli/pull/11527
- 2025-10-24 (pull request, merged): "This creates duplicated logic and makes it difficult to enforce consistent policies or to automate tool execution safely." Each tool used to ask its own question. The change adds one central place for the decision and connects the shell, file editing and memory tools to it. https://github.com/google-gemini/gemini-cli/pull/11544
- 2026-04-24 (pull request, merged): "If the parser fails to identify subcommands (or has errors), we cannot reliably validate those arguments." A limited rule could be passed by a command that the parser did not understand. The authors now refuse in this case, but only for rules that limit arguments. https://github.com/google-gemini/gemini-cli/pull/25935
- 2026-12-22 (issue): "so the resurrected file is untracked relative to that index" A report, open when we checked, that restoring deletes a file again if it was deleted or renamed after the checkpoint. The linked code has the two commands that the report describes. A fix is proposed but not merged. https://github.com/google-gemini/gemini-cli/issues/31004

## cline/cline
Coding agent that works as an editor extension and in a terminal, written in TypeScript. License: Apache-2.0.

**Limits of this example:** In the parts we read, we found no operating system sandbox around local commands. Control depends on approval and undo. In the VS Code extension, file edits, browser use and external MCP tools are approved automatically by default; commands are not. In its agent library, a tool for which no approval rule is set runs without a question. Checkpoints need a git repository and leave out ignored files. If a snapshot fails, the program writes a warning to its log and the agent continues.

**Code and documents:**
- Before a tool runs, its policy is looked up. A tool that needs approval and does not get it is skipped with a reason. https://github.com/cline/cline/blob/9989d14323e8/sdk/packages/agents/src/agent-runtime.ts#L2502-L2532
- If there is no way to ask, or asking fails with an error, the answer is "not approved". https://github.com/cline/cline/blob/9989d14323e8/sdk/packages/agents/src/agent-runtime.ts#L2539-L2571
- The defaults of the VS Code extension. File edits, browser and MCP tools start as approved. The older field for all commands is also true, but its comment calls it a legacy field. https://github.com/cline/cline/blob/9989d14323e8/apps/vscode/src/shared/AutoApprovalSettings.ts#L13-L44
- A restore stops with an explanation if the branch is no longer on the commit where the checkpoint was made. https://github.com/cline/cline/blob/9989d14323e8/sdk/packages/core/src/session/checkpoint-restore.ts#L403-L427
- The snapshot is stored under a private git name. The error branches show that a failed snapshot only leads to a warning. https://github.com/cline/cline/blob/9989d14323e8/sdk/packages/core/src/hooks/checkpoint-hooks.ts#L594-L640

**What the authors wrote** (the part after the quote is our reading):
- 2025-12-09 (pull request, merged): "This prevents race conditions where files could be modified before the initial state is fully captured." The first snapshot was slow in large projects, so it moved to the background. Tools that change something had to wait for it, while reading could start at once. https://github.com/cline/cline/pull/8008
- 2026-03-24 (pull request, merged): "the LLM calls the same tool with identical arguments multiple times consecutively" Users reported runs that repeated one call and wasted money. The program first warns the model and later stops. https://github.com/cline/cline/pull/9933
- 2026-06-26 (pull request, merged): "changes the VS Code auto-approve menu defaults so command execution is not auto-approved for a fresh/default settings object" Hours earlier, pull request 11840 had switched on the automatic approvals that were still off, such as file edits. Commands were already approved by default before that. This change took commands out. The authors do not say why; we read it as treating commands as riskier than edits. https://github.com/cline/cline/pull/11865
- 2026-08-27 (pull request, merged): "the reset silently knocked them off the branch, leaving them reachable only through the reflog until it expires" Undo itself could remove commits made after the checkpoint. A restore also needs a check before it changes anything. https://github.com/cline/cline/pull/13626
- 2026-09-21 (issue): "are never restored" A report, open when we checked. Restoring first brings back the old list of ignored files and then removes untracked files. Files that only the newer list protected are deleted, and the snapshot does not contain them. https://github.com/cline/cline/issues/14367

## Lessons
- Use both a sandbox and approval. Codex lets ordinary commands run in the sandbox without a question and asks when a command wants to leave it.
- Check every part of a joined command, and look at the options too. Command names alone let harmful calls through (Gemini CLI, Codex).
- Decide what happens when nobody can answer. All three projects have code that refuses in this case.
- Protect the git folder and the agent's own settings inside the writable project (Codex).
- Test undo as carefully as the edit. Cline could drop later commits, an early undo in Codex reset staged changes, and open reports say that restoring in Gemini CLI and Cline can delete files.
- Tell the user when a protection is missing. Gemini CLI once accepted the checkpoint setting although git was not installed.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/let-an-ai-agent-use-tools-safely/
