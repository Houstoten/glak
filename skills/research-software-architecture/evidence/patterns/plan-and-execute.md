# Plan-and-Execute

Decompose complex tasks into an explicit multi-step plan before execution, then delegate each step to a specialized executor, enabling strategic coherence and optional adaptive replanning.

Also called: Plan-and-Solve Agent, Planning Agent, Plan-Execute-Replan, Planner-Executor Architecture

## Seen in these pages
- [Generate and deliver scheduled reports written by an LLM](../write-scheduled-reports-with-an-llm.md): In the PostHog AI subscriptions, a model plans the queries, code runs them, and a saved plan can be used again for the next report.

## Problem
Reactive agent architectures that interleave reasoning and action in tight loops consult a large language model after every tool invocation.

## How it works
Separate the agent into distinct planning and execution phases that operate sequentially. A powerful planner model receives the complete task description and generates an ordered list of subtasks as an explicit data structure — a numbered list, JSON array, or directed acyclic graph — not freeform prose. Each subtask specifies the objective and optionally which tools to invoke.

## Fits when
- Complex multi-step tasks requiring five or more coordinated actions with dependencies between steps
- Tasks where strategic coherence matters such as research projects, multi-module code generation, and pipeline construction
- High-accuracy scenarios where missing a step is costly such as compliance verification and multi-stage data processing
- Cost-sensitive deployments where a powerful planner model paired with cheap executor models outperforms a powerful model at every step

## Leave it out when
- Simple single-step tasks or direct question answering where planning overhead exceeds execution cost
- Highly dynamic environments where intermediate results are unpredictable and frequent replanning negates cost benefits
- Real-time interactive scenarios requiring sub-second response times since planning adds unavoidable initial latency
- Tasks where the solution path is completely unknown and can only be discovered through open-ended exploration

## Costs
- Generating a complete plan before any execution adds initial latency that exceeds the cost of direct execution for simple one or two step tasks
- Plans generated under incomplete information may be invalidated by early step results, and without replanning the agent executes a stale strategy
- The planning step itself consumes significant tokens, making the pattern costlier per task than reactive approaches for short workflows
- Adding a replanning loop introduces design questions around trigger conditions, regeneration scope, and cycle-prevention mechanisms

## Instead of it
- [ReAct Agent](react-agent.md): Take it when each result decides the next step and a plan would soon be wrong.
- [Prompt Chaining](prompt-chaining.md): Take it when the steps are the same every time, so no model has to plan them.
- [Agentic Loop](agentic-loop.md): Drive autonomous AI agent behavior through an iterative cycle of reasoning about state, executing an action, and observing the result until the objective is met or a termination condition fires.
- [Chain of Thought](chain-of-thought.md): Elicit multi-step reasoning from large language models by structuring prompts with intermediate derivation steps, decomposing complex problems into auditable sub-computations before the final answer.
- [Fan-Out / Fan-In](fan-out-fan-in.md): Distribute independent subtasks to parallel workers and aggregate their results, reducing latency and increasing confidence through concurrent multi-perspective or redundant processing.
- [Handoff](handoff.md): Transfer full conversational control from one AI agent to a specialized peer agent at runtime, enabling dynamic multi-agent routing without a centralized orchestrator retaining ownership.

## Special form of
- [Orchestrator-Worker](orchestrator-worker.md): Decompose complex tasks at runtime via a central orchestrator that delegates subtasks to specialized parallel workers, collects results, and synthesizes a unified output iteratively.

## Often used together in the pages
[Fan-Out / Fan-In](fan-out-fan-in.md), [Guardrails](guardrails.md), [Hallucination Detection](hallucination-detection.md), [LLM as Judge](llm-as-judge.md), [Production Regression Detection](production-regression-detection.md), [Prompt Chaining](prompt-chaining.md)
