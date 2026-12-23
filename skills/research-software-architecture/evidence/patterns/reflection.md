# Reflection

Improve LLM outputs through iterative generate-critique-refine cycles, enabling an agent to evaluate its own work against quality criteria and produce progressively better results without retraining.

Also called: Self-Critique, Self-Refine, Reflexion, Generate-Critique-Refine, Maker-Checker Loop, Evaluator-Optimizer

## In a real project: assafelovic/gpt-researcher
GPT Researcher, an agent that searches the web and writes long reports.

- What it does: In its multi-agent mode, a reviewer model compares each draft section with written guidelines and returns notes. A reviser model rewrites the draft, and the reviewer looks again until it accepts or the limit is reached.
- Limits: The review runs only when the task asks to follow guidelines. After too many rounds (by default, more than three) the draft is accepted as it is, so "accepted" does not always mean "good".
- The loop between reviewer and reviser. https://github.com/assafelovic/gpt-researcher/blob/972de01cdb27/multi_agents/agents/editor.py#L141-L147
- The forced end of the loop. https://github.com/assafelovic/gpt-researcher/blob/972de01cdb27/multi_agents/agents/editor.py#L163-L164
- 2026-07-11 (issue): "the draft is published unrevised" The code accepted a draft when the review contained the word "None", so "None of the guideline criteria are met" counted as approval. The loop also had no limit of its own. Both were fixed three days later in pull request 1909. https://github.com/assafelovic/gpt-researcher/issues/1881

## Problem
Large language models produce outputs in a single forward pass, committing to an answer without reviewing it. This one-shot generation suffers from several compounding weaknesses. First, the model cannot detect its own errors — hallucinated facts, logical gaps, missed requirements, and stylistic inconsistencies persist unchecked.

## How it works
Structure agent behavior as an iterative loop with three distinct phases that mirror human revision workflows. In the Generate phase, the model produces an initial output for the given task — code, prose, a plan, or an analytical answer. In the Critique phase, an evaluator examines the output against explicit quality criteria and produces structured feedback identifying specific deficiencies: factual errors, missing elements, logical inconsistencies, or requirement violations.

## Fits when
- Code generation with executable acceptance criteria such as unit tests, linters, or type checkers that provide concrete external feedback for the critique step
- Long-form content creation — documentation, reports, and articles where iterative drafting and editing mirrors the natural authoring process
- Quality-critical tasks where output errors carry high downstream cost, such as legal document review, medical summaries, or financial analysis
- Agent autonomy scenarios where human review is impractical and automated self-critique provides a necessary quality gate before output delivery

## Leave it out when
- Latency-critical applications requiring real-time responses where the 2-3x call overhead is unacceptable
- Simple deterministic tasks — classification, entity extraction, or format conversion where the answer is unambiguous and first-pass quality is sufficient
- Pure reasoning tasks without external grounding — abstract logic puzzles or mathematical proofs where the model lacks tools to verify its own critique, making self-correction empirically unreliable
- Budget-constrained deployments where the token cost multiplier of iterative refinement exceeds the value of incremental quality gains

## Costs
- Multiplicative cost and latency — each cycle requires at least two additional LLM calls (critique plus refinement), creating a minimum 2-3x token cost; advanced variants with tree search can reach 10x or higher
- Sycophantic self-correction risk — without external grounding, the model may change correct answers to incorrect ones because it lacks a reliable internal signal for distinguishing genuine errors from false positives in its own critique
- Unreliable for pure reasoning tasks — critical evaluations demonstrate that intrinsic self-correction without external feedback tools fails to improve abstract reasoning and logic, and can actively degrade performance
- Infinite loop potential — overly strict acceptance criteria or vague critique prompts can trap the agent in endless refinement cycles where changes oscillate without convergence

## Instead of it
- [Self-Correction Loop](self-correction-loop.md): Take it when a test, compiler or schema can decide. That is more reliable than the opinion of a model.
- [Generator-Critic](generator-critic.md): Separate generation and evaluation into two decoupled LLM roles that iterate through structured feedback until outputs satisfy acceptance criteria or an iteration budget is exhausted.
- [Human-in-the-Loop (Approval Gate)](human-in-the-loop.md): Insert human approval checkpoints into AI agent workflows at critical decision points, preventing high-risk or irreversible actions from executing without explicit human authorization.
