# Model Cascade Routing

Send each request to the cheapest model that can handle it; escalate to a stronger model only when a router or post-hoc verifier judges the cheap-model output insufficient.

Also called: LLM Router, LLM Cascade, Model Router, Cost-Aware Model Routing, Tiered Inference Routing, Cascade-and-Escalate

## Seen in these pages
- [Choose a ready-made model, adapt an open one, or train your own](../choose-a-model-or-train-your-own.md): Lets a cheap model or rule settle the clear cases and sends only the unclear ones to an expensive model.

## In a real project: google-gemini/gemini-cli
Gemini CLI, a coding agent for the terminal.

- What it does: In automatic mode a small model reads the request and recent messages and picks the fast Flash model or the stronger Pro model. Fixed rules, such as a model chosen by the user, come first.
- Limits: It decides before the answer. We saw no step here that checks a weak answer and tries again with the strong model. If the classifier fails, the next rule decides.
- The extra model call that makes the choice. https://github.com/google-gemini/gemini-cli/blob/2c4e541ce7e0/packages/core/src/routing/strategies/classifierStrategy.ts#L172-L183
- The order: fixed rules, then classifiers, then a default. https://github.com/google-gemini/gemini-cli/blob/2c4e541ce7e0/packages/core/src/routing/modelRouterService.ts#L42-L61
- 2025-09-16 (pull request, merged): "ensuring the routing decision is fast and low-cost" The router itself uses the lightest model, because its cost is added to every routed request. https://github.com/google-gemini/gemini-cli/pull/8455
- 2026-02-18 (issue): "relying on the classifier during planning might occasionally route to Flash, leading to sub-optimal plans" A known state of the program is a better signal than a guess. Planning now goes to Pro by a fixed rule. https://github.com/google-gemini/gemini-cli/issues/19454

## Problem
Per-request large language model serving cost scales with the parameter count of the model called, but production traffic is heavily long-tailed in difficulty.

## How it works
Compose two or more model tiers behind one entry point and decide the serving tier per request, not per route. Two structural variants dominate, plus a hybrid. A router classifies the request before any expensive model is called. A small classifier — a BERT head over a sentence embedding, a matrix-factorization scorer over model-and-query embeddings, a similarity-weighted ranker over preference pairs, or a small causal language model used as a judge — predicts the probability that the strong model would beat the weak model on this query.

## Fits when
- Monthly aggregate LLM spend is large enough that single-digit-percent cost reductions are worth dedicated engineering, typically once spend crosses several thousand dollars per month
- Production traffic is mixed in complexity, with a meaningful fraction of structurally easy requests (intent classification, extraction, formatting, short retrieval answers) and a smaller fraction of genuinely hard ones
- At least two interchangeable model tiers are available behind the same canonical request contract, such as a frontier model and a distilled or small open-weight model accessed through a shared gateway
- A calibration set of representative production prompts with quality labels (human-rated, judge-scored, or task-grounded by tests) is available or affordable to construct, since the router or scorer needs supervision

## Leave it out when
- Latency-sensitive single-request critical paths where p99 matters more than the mean, since sequential cascades widen the tail beyond single-model serving
- Workloads where every request is genuinely hard, since the router will end up routing essentially all traffic to the strong tier and only pay the routing overhead
- Low traffic volumes where the cost saved per month does not amortize the routing infrastructure, calibration labeling effort, and ongoing recalibration burden
- Regulated or audit-bound use cases that require provable single-model determinism per user session, since heterogeneous tiers break the auditability story

## Costs
- Router-classifier and cascade-scorer accuracy is bounded by the calibration distribution; production drift causes silent quality regressions that look like cost wins until users complain, and re-calibration cadence becomes a standing operational burden
- Cascade verification adds at least one extra forward pass per escalated request, so when the escalation rate rises above roughly thirty to forty percent the verification overhead can erase cheap-tier savings entirely
- Sequential cascades widen the p99 latency tail because the worst-case path runs the small tier and then the large tier in series; speculative variants flatten the tail only at the cost of doubled memory and redundant compute
- Per-request model heterogeneity breaks deterministic A-versus-B testing and complicates incident analysis because the same prompt may be served by different models on different days as the threshold or budget is tuned

## Instead of it
- [Failover](failover.md): Take it when the reason to change the model is an outage and not the difficulty of the task.
- [Knowledge Distillation](distillation.md): Train a small student model to mimic a larger teacher model's output distribution, transferring task-specific quality into a faster, cheaper model.

## Often used together in the pages
[Agent Evaluation](agent-evaluation.md), [Dataset Tiering](dataset-tiering.md), [Knowledge Distillation](distillation.md), [Fine-Tuning](fine-tuning.md), [Human-in-the-Loop (Approval Gate)](human-in-the-loop.md), [LoRA (Low-Rank Adaptation)](lora.md)
