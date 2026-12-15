# Handoff

Transfer full conversational control from one AI agent to a specialized peer agent at runtime, enabling dynamic multi-agent routing without a centralized orchestrator retaining ownership.

Also called: Agent Delegation, Agent Routing, Agent Triage, Agent Transfer, Swarm Handoff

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
