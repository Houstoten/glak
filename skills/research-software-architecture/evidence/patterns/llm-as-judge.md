# LLM as Judge

Employ a capable large language model to assess the quality of outputs produced by another LLM system, using structured rubrics and scoring criteria to approximate human judgment at scale.

Also called: LLM-as-a-Judge, LLM Evaluator, AI Judge, Model-Based Evaluation

## Seen in these pages
- [Build a dataset for training or fine-tuning a model, and know when it is good enough](../build-a-dataset-for-training-a-model.md): Scores more rows than people can read, after its scores were compared with people.
- [Connect an application to a language model and keep the model replaceable](../connect-an-app-to-language-models.md): The Discourse example compares prompts or models on the same cases and lets a model pick the winner.
- [Find out whether a prompt or model change makes the answers better](../test-the-quality-of-model-answers.md): Lets another model score answers that code cannot check, with a written rule. Its scores need checking too.
- [Generate and deliver scheduled reports written by an LLM](../write-scheduled-reports-with-an-llm.md): Checks quality with a model, after its marks have been compared with those of your experts.

## In a real project: discourse/discourse
Discourse, a forum with built-in AI features such as summaries.

- What it does: Developers run saved cases against several models or prompts. A judge model marks each result from 1 to 10 against a written rubric with a reason, or picks a winner between candidates.
- Limits: It is a tool for developers, not a check on live answers. We found no comparison of the judge with human marks in this file. The candidates also carry labels in the prompt, and a label could influence the judge; that is our concern, not a reported problem.
- Code compares the mark with a pass limit from the test case. https://github.com/discourse/discourse/blob/6693a3b5545d/plugins/discourse-ai/evals/lib/judge.rb#L83-L107
- The judge gets the rubric, the source input and all candidates with their labels. https://github.com/discourse/discourse/blob/6693a3b5545d/plugins/discourse-ai/evals/lib/judge.rb#L155-L173
- 2025-11-18 (pull request, merged): "have a judge model declare a winner with per-candidate scores" The authors describe what was added: comparing models or prompts on the same cases. They give no measured accuracy of the judge. https://github.com/discourse/discourse/pull/36027

## Problem
Evaluating LLM-generated text is fundamentally difficult because many valid responses exist for any given prompt, and no single reference answer captures the full range of acceptable outputs.

## How it works
Submit the LLM system's output, along with the original input, evaluation criteria expressed as a rubric, and optionally a reference answer, to a separate judge LLM that is typically more capable than the system under evaluation. The judge produces a structured assessment containing a numerical score, a categorical label, or a preference ranking, accompanied by chain-of-thought reasoning that explains the verdict. Three primary paradigms exist. Pointwise scoring evaluates a single prompt-response pair against a rubric on a defined scale, typically one to five.

## Fits when
- Evaluating subjective qualities where traditional metrics fail, including tone, helpfulness, coherence, safety, and creativity
- Production monitoring of LLM systems at scale with hundreds to thousands of outputs per day requiring quality signals
- Development-time evaluation for comparing model versions, prompt variations, or RAG pipeline configurations
- Regression testing after system changes where exact-match assertions are too brittle for non-deterministic outputs

## Leave it out when
- Tasks with clear deterministic correct answers where exact match or traditional metrics suffice
- Real-time guardrails requiring sub-hundred-millisecond validation latency incompatible with LLM judge inference time
- Privacy-sensitive data that cannot be sent to external LLM APIs for evaluation
- Severely constrained evaluation budgets where per-evaluation LLM API call costs are prohibitive

## Costs
- Position bias where judges favor responses based on prompt position, with GPT-4 preferring first position and ChatGPT preferring second
- Verbosity bias producing strong preference for longer responses regardless of quality, with some models favoring verbose outputs over ninety percent of the time
- Self-enhancement bias where models favor their own outputs, with self-selection rates significantly exceeding human preference baselines
- Non-determinism from identical inputs producing different scores across runs due to LLM sampling variance

## Instead of it
- [Human-in-the-Loop (Approval Gate)](human-in-the-loop.md): Take it for decisions with high cost, and to check whether the judge agrees with people.
- [Hallucination Detection](hallucination-detection.md): Verify that LLM-generated content is faithful to provided source material and factually grounded by decomposing output into atomic claims and evaluating each claim against available evidence.
- [Re-ranking (Cross-Encoder)](re-ranking.md): Refine a first-stage candidate set by scoring each query-document pair through a cross-attention transformer, promoting the most relevant results to the top.

## Needs
- [Structured Output](structured-output.md): Code needs the mark in a fixed shape.

## Often used together in the pages
[Prompt Versioning](prompt-versioning.md), [Human-in-the-Loop (Approval Gate)](human-in-the-loop.md), [Checkpointing](checkpointing.md), [Reconciliation](reconciliation.md), [Agent Evaluation](agent-evaluation.md), [Guardrails](guardrails.md)
