# Plan-and-Execute

Decompose complex tasks into an explicit multi-step plan before execution, then delegate each step to a specialized executor, enabling strategic coherence and optional adaptive replanning.

Also called: Plan-and-Solve Agent, Planning Agent, Plan-Execute-Replan, Planner-Executor Architecture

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
