# ReAct Agent

Interleave explicit reasoning traces with tool-invoked actions in an iterative loop, enabling an LLM agent to plan, gather external data, and adapt its strategy from observed results.

Also called: Reason and Act, Thought-Action-Observation Loop, ReAct Prompting

## In a real project: langgenius/dify
Dify, a platform for building applications with language models.

- What it does: For models without built-in tool calls, it asks the model to write a thought and an action as text. Code reads the action, runs the tool, and adds the result as an "Observation" before the next call.
- Limits: If the model supports tool calls, Dify switches to those even when this mode was set. The number of rounds is limited, and tools are removed in the last one.
- The tool result goes back to the model as text. https://github.com/langgenius/dify/blob/2c39cc49af24/api/core/agent/cot_agent_runner.py#L254-L268
- Built-in tool calls win when the model has them. https://github.com/langgenius/dify/blob/2c39cc49af24/api/core/app/apps/agent_chat/app_runner.py#L193-L200
- 2026-11-09 (pull request, merged): "a payload whose string value contains a brace was cut short" A bracket inside normal text broke the reading of the action, so the tool did not run and the user saw raw JSON. We read this as the price of actions written as text. https://github.com/langgenius/dify/pull/45741

## Problem
Language models face an inherent tension between reasoning and acting. Chain-of-thought prompting produces step-by-step logic but operates in a closed world — unable to access external information, verify facts, or correct course when intermediate assumptions prove wrong. Hallucinations compound unchecked because no grounding mechanism exists.

## How it works
Structure agent behavior as an iterative loop of three interleaved phases. In the Thought phase the model generates a natural-language reasoning trace that decomposes the current goal, evaluates progress, and plans the next action. In the Action phase the model selects and invokes a tool, API, database query, or environmental interaction from a declared action space. In the Observation phase the external system returns a result — a search snippet, API response, calculation output, or error — which is appended to context.

## Fits when
- Task requires multi-step reasoning combined with external information retrieval such as multi-hop QA, fact verification, or research
- Action sequence cannot be determined upfront — the agent must adapt based on intermediate observations
- Explainability is a requirement — stakeholders need step-by-step audit trails of agent decisions
- The task involves selecting among heterogeneous tools or APIs where choice depends on runtime context

## Leave it out when
- Simple predictable tasks with known tool sequences — direct function calling or hardcoded workflows are faster and cheaper
- Latency-critical applications requiring sub-second responses
- Token-budget-constrained environments where reasoning overhead exceeds cost thresholds at high request volumes
- Tasks requiring deterministic reproducible outputs for formal verification or compliance

## Costs
- High token consumption — each Thought-Action-Observation cycle uses 2000-3000 tokens per task, creating significant cost at scale
- Increased latency from multiple sequential LLM inference calls plus network round-trips for each tool invocation
- Reasoning brittleness — studies show performance improvements may stem more from exemplar-query similarity than genuine reasoning, and minor task variations can cause disproportionate accuracy drops
- Infinite loop risk — agents can oscillate between actions or repeat failing tool calls without progress, requiring explicit termination guards

## Instead of it
- [Plan-and-Execute](plan-and-execute.md): Take it when a person should approve the whole route before work starts.
- [Generator-Critic](generator-critic.md): Separate generation and evaluation into two decoupled LLM roles that iterate through structured feedback until outputs satisfy acceptance criteria or an iteration budget is exhausted.
- [Prompt Chaining](prompt-chaining.md): Decompose a complex task into a fixed sequence of focused LLM calls where each step processes the previous output, trading latency for accuracy, controllability, and auditability.
- [Supervisor Agent](supervisor-agent.md): Maintain persistent oversight of worker agents throughout their lifecycle, managing delegation, monitoring execution, and orchestrating recovery for multi-agent workflows.
- [Tree of Thought](tree-of-thought.md): Explore multiple reasoning paths as a tree of intermediate thoughts, using LLM self-evaluation and classical search algorithms to enable backtracking and deliberate problem solving.

## Needs
- [Tool Use (Function Calling)](tool-use.md): The action in each round is a call to a tool.

## Special form of
- [Agentic Loop](agentic-loop.md): It is an agent loop in which the model writes its reasoning before each action.
- [Chain of Thought](chain-of-thought.md): Elicit multi-step reasoning from large language models by structuring prompts with intermediate derivation steps, decomposing complex problems into auditable sub-computations before the final answer.
