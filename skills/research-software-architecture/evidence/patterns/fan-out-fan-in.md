# Fan-Out / Fan-In

Distribute independent subtasks to parallel workers and aggregate their results, reducing latency and increasing confidence through concurrent multi-perspective or redundant processing.

Also called: Scatter-Gather, Map-Reduce, Parallel Dispatch and Aggregate, Concurrent Orchestration, Fork-Join Agent

## Seen in these pages
- [Build and release software through a fast and safe pipeline](../build-a-deploy-pipeline.md): Splits the full tests into parallel groups of similar length.
- [Convert uploaded videos and deliver them](../convert-and-deliver-video.md): Splits a long video into parts for several workers and joins them when all are ready.
- [Know when an item that passes through several services is finished](../know-when-an-item-is-finished-across-services.md): Starts parallel steps and joins their results against a saved list.
- [Generate and deliver scheduled reports written by an LLM](../write-scheduled-reports-with-an-llm.md): Gathers facts for several sections in parallel before one writing step.

## In a real project: assafelovic/gpt-researcher
GPT Researcher, an agent that searches the web and writes long reports.

- What it does: In its multi-agent mode, all sections of a report are researched at the same time. The program waits for all drafts and joins them.
- Limits: Parallel workers do not see each other's text and can repeat it. Also, one failed section stops the whole step here (our reading of the code).
- Start all sections, then wait for all of them. https://github.com/assafelovic/gpt-researcher/blob/972de01cdb27/multi_agents/agents/editor.py#L73-L82
- Each worker gets the titles of the other sections, to avoid repeated text. https://github.com/assafelovic/gpt-researcher/blob/972de01cdb27/multi_agents/agents/editor.py#L189-L191
- 2026-09-26 (commit): "Keep the sections parallel and pass each writer the titles of the other sections" The fix for issue 1495, where chapters repeated the same content. https://github.com/assafelovic/gpt-researcher/commit/dcb781e40bb7

## In a real project: thanos-io/thanos
Thanos, a system that queries and stores metrics of many Prometheus servers.

- What it does: One query goes to all stores that may have the data, and the sorted answers are merged. If the caller allows it, a store that cannot be reached gives a warning and not an error.
- Limits: A partial answer can look complete, so the user must see the warning.
- The choice between a warning and a failed query. https://github.com/thanos-io/thanos/blob/36aaab61c162/pkg/store/proxy.go#L370-L383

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
