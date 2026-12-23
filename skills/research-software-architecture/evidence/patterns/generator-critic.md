# Generator-Critic

Separate generation and evaluation into two decoupled LLM roles that iterate through structured feedback until outputs satisfy acceptance criteria or an iteration budget is exhausted.

Also called: Evaluator-Optimizer, Maker-Checker Loop, Generate-Evaluate-Refine, Dual-Role Critique Loop

## In a real project: assafelovic/gpt-researcher
GPT Researcher, an agent that searches the web and writes long reports.

- What it does: In its multi-agent mode, one agent writes a section and another reviews it against the user's guidelines. A third rewrites it with the notes, and it goes back to the reviewer.
- Limits: After too many rounds the draft is accepted, not refused, so the end of the loop does not prove quality. Mark such drafts if quality matters.
- The three roles and the way back to the reviewer. https://github.com/assafelovic/gpt-researcher/blob/972de01cdb27/multi_agents/agents/editor.py#L136-L147
- The limit on rounds, three by default. https://github.com/assafelovic/gpt-researcher/blob/972de01cdb27/multi_agents/agents/draft_review.py#L17-L32
- 2026-08-23 (commit): "nothing caught them, so passing a cap crashed the run instead of ending it" The limit existed, but reaching it stopped the whole run with an error. Decide and test what happens at the limit. https://github.com/assafelovic/gpt-researcher/commit/6fa7e5379d90

## Problem
Single-pass LLM generation frequently produces outputs containing subtle errors, missed edge cases, incomplete coverage, or violations of nuanced quality standards.

## How it works
Establish two specialized roles — a Generator (also called maker, writer, or optimizer) and a Critic (also called checker, evaluator, or editor) — that interact through a bounded iterative loop. In the Generation phase, the Generator LLM produces an output for the given task, incorporating any prior feedback context from previous iterations.

## Fits when
- Tasks where LLM responses demonstrably improve when given specific structured feedback — the pattern automates this human feedback loop
- Scenarios with well-defined measurable evaluation criteria such as code correctness via test suites, document compliance via checklists, or factual accuracy via knowledge base lookups
- High-stakes content generation where errors carry real consequences including legal documents, medical summaries, financial analysis, and security-sensitive code
- Complex tasks requiring multi-dimensional quality assessment across correctness, style, completeness, and safety dimensions simultaneously

## Leave it out when
- Real-time interactive applications where users expect sub-second responses and the iterative loop adds unacceptable latency
- Simple classification, extraction, or single-step tasks where a single well-crafted prompt achieves sufficient quality
- Tasks without clear or measurable evaluation criteria — if acceptable output cannot be defined the evaluator cannot provide useful feedback
- When marginal quality improvement per iteration does not justify the additional cost and latency

## Costs
- Increased latency — multiple sequential LLM calls multiply response time, making the pattern impractical for real-time or interactive use cases requiring sub-second responses
- Higher compute and API cost — each iteration roughly doubles token consumption, so N iterations cost approximately N times a single pass
- Evaluator fallibility — the Critic LLM can itself be wrong, approving flawed outputs or rejecting correct ones, especially on tasks at the frontier of model capability
- Convergence risk — poorly designed stopping criteria can cause infinite refinement loops that never pass or premature termination that passes too easily

## Instead of it
- [Self-Correction Loop](self-correction-loop.md): Take it when a test, a compiler or a schema can judge the result.
- [Human-in-the-Loop (Approval Gate)](human-in-the-loop.md): Take it when a wrong approval is expensive.
- [Agent Evaluation](agent-evaluation.md): Assess AI agent performance across multi-step trajectories by measuring tool call accuracy, reasoning quality, and task completion to ensure sound intermediate decisions.
- [Fan-Out / Fan-In](fan-out-fan-in.md): Distribute independent subtasks to parallel workers and aggregate their results, reducing latency and increasing confidence through concurrent multi-perspective or redundant processing.
- [Reflection](reflection.md): Improve LLM outputs through iterative generate-critique-refine cycles, enabling an agent to evaluate its own work against quality criteria and produce progressively better results without retraining.
- [ReAct Agent](react-agent.md): Interleave explicit reasoning traces with tool-invoked actions in an iterative loop, enabling an LLM agent to plan, gather external data, and adapt its strategy from observed results.

## Special form of
- [Reflection](reflection.md): It is reflection in which writer and critic are separate roles.
