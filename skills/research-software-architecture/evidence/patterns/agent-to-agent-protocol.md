# Agent-to-Agent Protocol

Standardize how autonomous AI agents discover capabilities, delegate tasks, and exchange multimodal messages across vendor and framework boundaries via an open JSON-RPC 2.0 protocol.

Also called: A2A, A2A Protocol, Agent2Agent, Google A2A, Inter-Agent Communication Protocol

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
