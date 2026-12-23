# Handoff

Transfer full conversational control from one AI agent to a specialized peer agent at runtime, enabling dynamic multi-agent routing without a centralized orchestrator retaining ownership.

Also called: Agent Delegation, Agent Routing, Agent Triage, Agent Transfer, Swarm Handoff

## In a real project: openai/openai-agents-python
The OpenAI Agents SDK, a Python library for building agents.

- What it does: Each possible receiver appears to the model as a tool named transfer_to_<agent>. When the model calls it, the runner makes that agent the active one, and by default it sees the whole conversation.
- Limits: It is a library, so your application chooses the agents and limits. The full history is useful but can also carry private data and old plans to the next agent; an input filter can remove them.
- A handoff is offered to the model as a normal tool. https://github.com/openai/openai-agents-python/blob/f0a2af858522/src/agents/handoffs/__init__.py#L233-L244
- What the receiver gets, and where to remove content. https://github.com/openai/openai-agents-python/blob/f0a2af858522/src/agents/handoffs/__init__.py#L160-L176
- 2026-12-08 (pull request, merged): "A receiving agent can continue the previous agent's plan instead of taking up its own task." The authors added a mode that passes only messages, without old tool calls. It was merged into the v1-alpha branch, not into the main branch that we link. The full history stays the default there. https://github.com/openai/openai-agents-python/pull/6561

## Problem
As AI agent systems grow in capability, a single monolithic agent cannot maintain deep expertise across all domains simultaneously.

## How it works
Represent agent delegation as tool calls within the LLM action space. Each agent is configured with a set of handoff targets — other agents it may transfer control to. The framework generates a callable tool for each target (e.g., transfer_to_billing_agent) that the active LLM can invoke when it determines another agent would handle the current request more effectively.

## Fits when
- Customer support systems routing across billing, technical, returns, and human escalation teams
- Multi-domain conversational agents where different specialists own distinct topic areas
- Tasks where the required expertise only emerges during processing and cannot be predetermined from the initial input
- Multi-stage conversational flows requiring sequential constraint enforcement such as information collection before processing

## Leave it out when
- The appropriate agent is identifiable from the initial input — use deterministic routing or a simple classifier instead
- Task routing is fully rule-based and does not require dynamic interpretation by an LLM
- A single agent with sufficient tools handles the entire task reliably — adding agents introduces unnecessary coordination overhead
- Multiple operations should run concurrently on the same input — use parallel fan-out patterns instead

## Costs
- Agents can bounce requests between each other in infinite loops when capability boundaries overlap or instructions are ambiguous — requires explicit loop detection or maximum handoff depth limits
- Each handoff adds 100-500ms of serialization, context transfer, and model cold-start overhead — multi-hop chains degrade response time noticeably
- Incorrect handoffs are immediately visible to users and more disruptive than a mediocre single-agent response — routing errors erode trust quickly
- Full conversation history transferred across handoffs grows token usage rapidly in multi-hop scenarios, requiring compaction or summarization strategies

## Instead of it
- [Orchestrator-Worker](orchestrator-worker.md): Take it when one agent must stay responsible and combine the results.
- [Prompt Chaining](prompt-chaining.md): Take it when the order of the steps is always the same.
- [Fan-Out / Fan-In](fan-out-fan-in.md): Distribute independent subtasks to parallel workers and aggregate their results, reducing latency and increasing confidence through concurrent multi-perspective or redundant processing.
- [Plan-and-Execute](plan-and-execute.md): Decompose complex tasks into an explicit multi-step plan before execution, then delegate each step to a specialized executor, enabling strategic coherence and optional adaptive replanning.
- [Supervisor Agent](supervisor-agent.md): Maintain persistent oversight of worker agents throughout their lifecycle, managing delegation, monitoring execution, and orchestrating recovery for multi-agent workflows.
- [Chain of Responsibility](chain-of-responsibility.md): Decouple request senders from receivers by passing requests along a chain of handlers, where each handler either processes the request or forwards it to the next.

## Needs
- [Tool Use (Function Calling)](tool-use.md): The model asks for the transfer with a tool call.

## Special form of
- [Orchestrator-Worker](orchestrator-worker.md): Decompose complex tasks at runtime via a central orchestrator that delegates subtasks to specialized parallel workers, collects results, and synthesizes a unified output iteratively.
