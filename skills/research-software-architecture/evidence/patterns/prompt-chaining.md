# Prompt Chaining

Decompose a complex task into a fixed sequence of focused LLM calls where each step processes the previous output, trading latency for accuracy, controllability, and auditability.

Also called: Sequential Pipeline, Sequential Orchestration, Linear Delegation, Multi-Step Prompt Pipeline

## Seen in these pages
- [Translate and dub video or audio](../translate-and-dub-video-or-audio.md): Separates a faithful translation from the later step that makes it shorter or more natural.
- [Generate and deliver scheduled reports written by an LLM](../write-scheduled-reports-with-an-llm.md): Separates planning the queries from writing the text in the PostHog AI subscriptions, with checks in code between them.

## In a real project: PostHog/posthog
PostHog, a product analytics platform that can write scheduled reports with a model.

- What it does: The order is fixed in code: one call lists what the user asked for, one writes the queries, and code checks that every item is covered. Code then runs the queries, and a last call writes the report.
- Limits: The chain has branches: a repair call runs only when something is missing, and the last call is skipped when no query found data or a fixed template is used.
- Why one call became several, with a check between them. https://github.com/PostHog/posthog/blob/91bf421c3992/products/subscriptions/backend/temporal/ai_subscription/spec_generator.py#L1180-L1182
- A check in code decides whether the last model call happens at all. https://github.com/PostHog/posthog/blob/91bf421c3992/products/subscriptions/backend/temporal/ai_subscription/report_pipeline.py#L405-L410
- 2026-11-13 (pull request, merged): "Luna alone drops the previous-period comparison that "what changed" prompts need." A cheaper model missed parts of the task in one call. With several smaller calls, no prompt was worse than with the old model in the authors' test of 10 prompts. Planning took longer. https://github.com/PostHog/posthog/pull/134851
- 2026-10-22 (pull request, merged): "it fills the gaps with invented figures" An empty result was passed on to the writing step. Check between the steps, not only at the end. https://github.com/PostHog/posthog/pull/121870

## Problem
Large language models struggle with complex multi-step tasks when given a single monolithic prompt. Combining extraction, transformation, analysis, and formatting instructions in one request causes the model to drop constraints, hallucinate intermediate reasoning, and produce inconsistent outputs.

## How it works
Decompose the large task into a linear chain of smaller, focused prompts. Each step in the chain has a single well-defined objective: it receives structured input from the previous step's output, performs one transformation, and produces structured output for the next step. Between steps, programmatic validation gates verify that intermediate results meet quality thresholds before the pipeline proceeds. If a gate fails, the chain can retry the step, reroute to a fallback, or halt with a diagnostic error.

## Fits when
- Tasks that decompose into clearly defined sequential sub-steps where each step builds upon the output of the previous one
- Workflows requiring progressive refinement such as draft, review, and revise cycles
- Scenarios where intermediate results need to be validated, logged, or audited before the pipeline proceeds to the next stage
- Multi-step document processing pipelines such as extract, synthesize, format, and verify

## Leave it out when
- Simple tasks achievable in a single LLM call where decomposition adds unnecessary overhead without quality improvement
- Stages that are embarrassingly parallel and can run independently without shared state between them
- Real-time applications with strict sub-second latency requirements that cannot tolerate sequential API calls
- Tasks requiring dynamic routing where the next step depends on content analysis of intermediate results rather than a fixed sequence

## Costs
- Sequential API calls add cumulative round-trip latency that cannot be parallelized when steps depend on prior outputs
- Failures or low-quality outputs in early stages cascade through the entire chain, potentially amplifying errors downstream
- Multiple API calls increase total token consumption and monetary cost per task completion compared to a single prompt
- Overly rigid chains can break when inputs deviate from expected shapes, and schema validation cannot cover all edge cases

## Instead of it
- [Agentic Loop](agentic-loop.md): Take it when the steps are not known in advance.
- [Knowledge Distillation](distillation.md): Train a small student model to mimic a larger teacher model's output distribution, transferring task-specific quality into a faster, cheaper model.
- [Fan-Out / Fan-In](fan-out-fan-in.md): Distribute independent subtasks to parallel workers and aggregate their results, reducing latency and increasing confidence through concurrent multi-perspective or redundant processing.
- [Fine-Tuning on Trajectories](fine-tuning-on-trajectories.md): Distill logged production agent or LLM trajectories into supervised fine-tuning data, training a smaller student model that matches the teacher on a narrow task at a fraction of the cost.
- [Fine-Tuning](fine-tuning.md): Adapt a pre-trained foundation model to a specific task or domain by continuing training on a curated dataset, modifying internal weights for consistently aligned outputs.
- [Handoff](handoff.md): Transfer full conversational control from one AI agent to a specialized peer agent at runtime, enabling dynamic multi-agent routing without a centralized orchestrator retaining ownership.

## Needs
- [Structured Output](structured-output.md): Force language model outputs to conform to a predefined schema by restricting token-level generation, guaranteeing machine-parseable, schema-compliant responses.

## Often used together in the pages
[Structured Output](structured-output.md), [Checkpointing](checkpointing.md), [Idempotent Operations](idempotent-operations.md), [Agent Cost Budgeting](agent-cost-budgeting.md), [Agent Evaluation](agent-evaluation.md), [Human-in-the-Loop (Approval Gate)](human-in-the-loop.md)
