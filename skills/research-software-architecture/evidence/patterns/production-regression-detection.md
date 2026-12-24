# Production Regression Detection

Continuously replay a frozen canary set of production-representative inputs against the live system after every change and alert on per-category quality drops from a stored baseline.

Also called: Continuous Production Evals, Online Regression Detection, Canary Eval Loop, Post-Deploy Quality Monitoring, Live Eval Campaign

## Seen in these pages
- [Choose a ready-made model, adapt an open one, or train your own](../choose-a-model-or-train-your-own.md): Shows when answers get worse after a change of model, prompt or input.
- [Find out whether a prompt or model change makes the answers better](../test-the-quality-of-model-answers.md): Follows the quality of real answers after the release and warns when it falls.
- [Generate and deliver scheduled reports written by an LLM](../write-scheduled-reports-with-an-llm.md): Tests prompt and model changes on past cases, and watches real reports afterwards.

## Problem
Agent and LLM quality degrades silently after model swaps, prompt edits, upstream API revisions, or retrieval-corpus updates.

## How it works
Maintain a frozen, versioned canary dataset of fifty to several hundred production-representative inputs and replay it against the live system on a fixed cadence that combines per-deploy execution with scheduled intervals. Build the canary set by sampling production traces stratified by intent, customer tier, model variant, and observed failure modes, then freeze each version under semantic versioning so score deltas are attributable to system change rather than dataset drift.

## Fits when
- Production LLM or agent systems where model, prompt, or retrieval corpus changes ship more than once per week
- Workflows sensitive to silent quality regressions such as customer support, tool-calling agents, or regulated content generation
- Teams already running pre-deployment evaluation gates that need a continuous post-deploy signal on the same metric rubrics
- Systems consuming third-party model APIs where upstream model upgrades shift behavior without a local code change

## Leave it out when
- Early-stage prototypes where the agent surface changes faster than canary curation can keep up
- Single-turn deterministic prompts whose output can be validated by exact match or schema check alone
- Internal demos without a quality SLA or deployment system that can act on alerts
- Privacy-locked environments where production traces cannot be retained for replay or sent to scoring services

## Costs
- LLM-as-judge scoring is non-deterministic, so distinguishing real regressions from judge variance requires repeated runs or statistical sampling discipline
- Frozen canary sets gradually diverge from live traffic distribution, requiring scheduled refresh that reintroduces baseline-instability risk on every version bump
- Continuous judge calls accumulate API cost proportional to canary size times replay frequency times scored model count
- Per-category threshold tuning requires upfront calibration where overly tight bounds produce alert fatigue and overly loose bounds miss meaningful regressions

## Needs
- [Trajectory Logs](trajectory-logs.md): Capture every step of an agent run as a structured, queryable, replayable artifact that drives debugging, evaluation, and downstream model training from a single instrumentation pass.

## Often used together in the pages
[Agent Evaluation](agent-evaluation.md), [Dataset Tiering](dataset-tiering.md), [Human-in-the-Loop (Approval Gate)](human-in-the-loop.md), [LLM as Judge](llm-as-judge.md), [Prompt Versioning](prompt-versioning.md), [Knowledge Distillation](distillation.md)
