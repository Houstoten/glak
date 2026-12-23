# Fan-Out / Fan-In

Distribute independent subtasks to parallel workers and aggregate their results, reducing latency and increasing confidence through concurrent multi-perspective or redundant processing.

Also called: Scatter-Gather, Map-Reduce, Parallel Dispatch and Aggregate, Concurrent Orchestration, Fork-Join Agent

## Seen in these pages
- [Generate and deliver scheduled reports written by an LLM](../write-scheduled-reports-with-an-llm.md): Gathers facts for several sections in parallel before one writing step.

## Problem
A single sequential agent or processing pipeline becomes the bottleneck when a task is decomposable into independent subtasks or when multiple perspectives on the same input would produce higher-quality results.

## How it works
An orchestrator decomposes the incoming task and dispatches independent subtasks to multiple workers — agents, LLM calls, or functions — that execute concurrently during the fan-out phase. Each worker processes its portion independently, producing an intermediate result with no lateral communication. A fan-in aggregator then collects all intermediate results and combines them using a strategy appropriate to the use case: merging complementary outputs, majority voting for consensus, selecting the best candidate, or synthesizing a unified summary via an additional LLM call.

## Fits when
- Tasks that decompose into genuinely independent subtasks with no shared mutable state
- Multi-perspective analysis where different specializations contribute complementary insights to the same problem
- High-confidence requirements where self-consistency sampling or prompt ensembles reduce hallucination risk below acceptable thresholds
- Latency-sensitive scenarios where parallel execution significantly reduces response time compared to sequential processing

## Leave it out when
- Tasks with sequential dependencies where each step requires the output of the previous step
- Simple queries where a single LLM call is sufficient and parallelism adds unjustified overhead
- Real-time conversational interactions where users expect sub-second responses and cannot tolerate fan-out coordination latency
- Resource-constrained environments where model quota or compute limits make parallel processing counterproductive

## Costs
- Coordinating failures, timeouts, and partial results across multiple concurrent workers is significantly harder than handling a single sequential call
- Multiple parallel LLM calls multiply API expenses, token consumption, and compute costs in direct proportion to the fan-out degree
- The fan-in synchronization phase must wait for workers, manage result ordering, and handle late-arriving or missing responses
- Excessive parallelism can exhaust model quotas, thread pools, or network bandwidth, causing resource contention that degrades overall throughput

## Instead of it
- [Prompt Chaining](prompt-chaining.md): Take it when a step needs the result of the step before.
- [Orchestrator-Worker](orchestrator-worker.md): Take it when a model must first decide which parts exist.
- [Chain of Thought](chain-of-thought.md): Elicit multi-step reasoning from large language models by structuring prompts with intermediate derivation steps, decomposing complex problems into auditable sub-computations before the final answer.
- [Plan-and-Execute](plan-and-execute.md): Decompose complex tasks into an explicit multi-step plan before execution, then delegate each step to a specialized executor, enabling strategic coherence and optional adaptive replanning.
- [Generator-Critic](generator-critic.md): Separate generation and evaluation into two decoupled LLM roles that iterate through structured feedback until outputs satisfy acceptance criteria or an iteration budget is exhausted.
- [Handoff](handoff.md): Transfer full conversational control from one AI agent to a specialized peer agent at runtime, enabling dynamic multi-agent routing without a centralized orchestrator retaining ownership.

## Often used together in the pages
[Timeout](timeout.md), [Idempotent Operations](idempotent-operations.md), [Feature Toggle](feature-toggle.md), [Health Check](health-check.md), [Retry](retry.md), [Durable Execution](durable-execution.md)
