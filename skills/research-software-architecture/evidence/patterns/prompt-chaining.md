# Prompt Chaining

Decompose a complex task into a fixed sequence of focused LLM calls where each step processes the previous output, trading latency for accuracy, controllability, and auditability.

Also called: Sequential Pipeline, Sequential Orchestration, Linear Delegation, Multi-Step Prompt Pipeline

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
