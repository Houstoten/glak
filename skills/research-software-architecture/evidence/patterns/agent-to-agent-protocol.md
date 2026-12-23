# Agent-to-Agent Protocol

Standardize how autonomous AI agents discover capabilities, delegate tasks, and exchange multimodal messages across vendor and framework boundaries via an open JSON-RPC 2.0 protocol.

Also called: A2A, A2A Protocol, Agent2Agent, Google A2A, Inter-Agent Communication Protocol

## In a real project: google-gemini/gemini-cli
Gemini CLI, Google's coding agent for the terminal.

- What it does: It can give a task to a remote agent over the A2A protocol. A user configures the address of the agent card, which describes the remote agent, and the client is created from that card.
- Limits: Here the CLI is the caller, and a person lists the remote agents in a file. It does not search for unknown agents by itself.
- The client is built from the card of the remote agent. https://github.com/google-gemini/gemini-cli/blob/2c4e541ce7e0/packages/core/src/agents/a2a-client-manager.ts#L166-L170
- Remote agents get their own limit of 30 minutes. https://github.com/google-gemini/gemini-cli/blob/2c4e541ce7e0/packages/core/src/agents/a2a-client-manager.ts#L44-L46
- 2026-03-03 (pull request, merged): "can complete their tasks without being cut off by the default 5-minute timeout." A normal HTTP time limit was too short for an agent that works for many minutes. https://github.com/google-gemini/gemini-cli/pull/21028
- 2026-02-23 (pull request, merged): "Fixed a bug where a finished `taskId` could be accidentally restored by late-arriving chunks." Messages of a stream can arrive after the task has ended. The caller must not reopen a finished task because of them. https://github.com/google-gemini/gemini-cli/pull/20091

## Problem
Multi-agent AI systems increasingly consist of specialized agents built on different frameworks, maintained by different teams, and deployed across organizational boundaries. A LangChain agent cannot natively collaborate with a Google ADK agent, a CrewAI agent, or a custom Python microservice without bespoke adapter code.

## How it works
Define a standardized communication layer built on established web protocols that enables opaque, autonomous agents to collaborate as peers. The protocol introduces four core abstractions. Agent Cards are JSON metadata files that serve as machine-readable capability advertisements, declaring an agent's identity, skills, supported modalities, network endpoint, and required authentication scheme.

## Fits when
- Multi-agent systems spanning multiple vendors, frameworks, or programming languages that need a shared communication standard
- Enterprise workflows requiring cross-organizational agent collaboration where agents must not expose internal logic
- Systems where agents must discover and delegate to specialist peers at runtime without hardcoded wiring
- Long-running multi-turn collaborative tasks requiring lifecycle tracking, streaming progress, and asynchronous completion

## Leave it out when
- Single-agent systems where one agent handles all tasks with local tools and no delegation is needed
- Performance-critical ultra-low-latency paths where HTTP and JSON-RPC overhead is unacceptable
- Agents within the same process that share memory and context efficiently and benefit from direct function calls
- Single-vendor single-framework deployments where all agents already share a runtime and serialization format

## Costs
- Every inter-agent interaction incurs network round-trip latency and JSON-RPC serialization overhead compared to in-process function calls
- The specification is still evolving rapidly with no stable 1.0 release, creating risk for production systems that depend on interface contracts
- No built-in mechanism protects sensitive payloads (credentials, PII, payment data) beyond transport-layer encryption, requiring additional application-layer safeguards
- Agent Card trust relies on proper implementation of authentication and optional signing, leaving spoofing and identity verification as operational concerns

## Instead of it
- [Model Context Protocol](model-context-protocol.md): Take it when the other side is a tool or a data source, not an agent that plans its own work.
- [Handoff](handoff.md): Take it when both agents run in the same application, so no network protocol is needed.
