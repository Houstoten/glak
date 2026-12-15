# ReAct Agent

Interleave explicit reasoning traces with tool-invoked actions in an iterative loop, enabling an LLM agent to plan, gather external data, and adapt its strategy from observed results.

Also called: Reason and Act, Thought-Action-Observation Loop, ReAct Prompting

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
