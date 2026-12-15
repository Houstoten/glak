# Agentic Loop

Drive autonomous AI agent behavior through an iterative cycle of reasoning about state, executing an action, and observing the result until the objective is met or a termination condition fires.

Also called: Agent Loop, Think-Act-Observe Cycle, Perceive-Reason-Act-Observe Loop, Reasoning Loop, Agent Control Loop

## Problem
Single-shot LLM calls and traditional automation pipelines require the complete solution path to be known at design time. When a task involves uncertainty, incomplete information, or multi-step reasoning, a one-pass approach either hallucinates an answer it cannot verify or fails outright when intermediate results deviate from expectations.

## How it works
Wrap the LLM reasoning engine in a while-loop that repeats three phases until a termination condition is met. In the Think phase, the model receives the accumulated context — goal, prior actions, observations, and any constraints — and produces a reasoning trace that decomposes the next sub-goal, evaluates progress, and selects the next action. In the Act phase the agent executes the chosen action — calling a tool, querying an API, modifying a file, or emitting a structured output.

## Fits when
- Complex tasks requiring adaptive multi-step problem-solving where the solution path is not known in advance
- Research and investigation workflows that follow evidence threads across multiple sources
- Debugging and diagnostic tasks that proceed through iterative hypothesis testing
- Any scenario requiring integration with multiple external tools, APIs, or data sources during execution

## Leave it out when
- Simple lookups or single-tool transformations achievable in one or two calls where function calling suffices
- Latency-critical paths where the overhead of multiple model calls is unacceptable
- Domains with slow feedback loops (weeks-scale) where the Observe phase cannot provide timely signals
- Tasks lacking measurable success criteria that the agent can use to assess completion

## Costs
- Each iteration adds an LLM inference call plus tool round-trip latency, making the pattern slower and more expensive than single-pass approaches
- Error propagation — an incorrect tool result can mislead subsequent reasoning steps if the agent does not detect the inconsistency
- Effectiveness is bounded by the underlying model's reasoning capability — weak models produce weak reasoning chains regardless of loop structure
- Risk of infinite loops or runaway cost without well-tuned termination guards
