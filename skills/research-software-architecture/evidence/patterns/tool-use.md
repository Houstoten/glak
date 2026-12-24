# Tool Use (Function Calling)

Enable LLMs to invoke external functions and APIs at runtime by generating structured tool-call output, separating reasoning from execution through a validated dispatch layer.

Also called: Function Calling, Tool Calling, LLM Function Invocation, Agent Tool Use

## Seen in these pages
- [Give an AI agent your knowledge or tools](../give-an-ai-agent-knowledge-and-tools.md): Gives an action a name, typed inputs and a clear error. Needed only for actions and live data.
- [Let an AI agent run commands and change files without losing control](../let-an-ai-agent-use-tools-safely.md): Gives every tool a name and typed arguments. The model can only ask for a call; the program decides and runs it.
- [Talk with a voice assistant in real time](../talk-with-a-voice-assistant-in-real-time.md): Looks up data or performs actions. Slow tools need a spoken sign that work is going on.

## Problem
Large language models are fundamentally constrained by their training data and text-generation capabilities. They cannot access real-time information, perform precise computations, modify external systems, or interact with APIs and databases.

## How it works
The pattern operates through a structured loop with clear separation between reasoning and execution. First, the developer defines available tools as structured schemas (typically JSON Schema) specifying function name, natural language description, parameter types, and required arguments. These schemas are provided to the LLM alongside the conversation context. When a user request arrives, the LLM analyzes it against available tool descriptions and determines whether a tool call is needed.

## Fits when
- The agent needs real-time data from external APIs, databases, or services that the LLM cannot access from training data alone
- Complex user intent must be mapped to specific API calls where rigid rule engines would be impractical due to combinatorial complexity
- The system requires natural language interfaces to existing programmatic services such as conversational database queries or chat-driven e-commerce
- Multi-step workflows require chaining multiple function calls with intermediate reasoning between invocations

## Leave it out when
- Pure information retrieval where the LLM's training data is sufficient and current enough for the use case
- High-stakes decisions requiring guaranteed determinism and full auditability unless combined with human-in-the-loop approval gates
- Strict sub-second latency requirements where tool call round-trips are unacceptable for the user experience
- The external APIs are unreliable, poorly documented, or frequently change schemas without versioning

## Costs
- Adversarial inputs can manipulate the LLM into making unauthorized tool calls through prompt injection, requiring input sanitization, denylists, and guardrail layers
- The LLM's probabilistic nature means identical inputs may produce different tool selections across runs, complicating testing, certification, and deterministic replay
- Each tool call adds a network round-trip and at least one additional LLM inference call to process results, multiplying latency and cost
- Tool execution failures such as API timeouts and invalid responses must be handled gracefully, and the LLM must reason about partial failures in multi-step chains

## Instead of it
- [Structured Output](structured-output.md): You want the answer itself in a fixed form.
- [Model Context Protocol](model-context-protocol.md): Standardize communication between AI applications and external tools via a universal JSON-RPC 2.0 protocol layer that eliminates bespoke integration wiring.

## Needs
- [Guardrails](guardrails.md): The model's wish to act must be checked before it is carried out.

## Often used together in the pages
[Agent Evaluation](agent-evaluation.md), [Model Context Protocol](model-context-protocol.md), [Least Privilege](least-privilege.md), [Human-in-the-Loop (Approval Gate)](human-in-the-loop.md), [Timeout](timeout.md), [Context Engineering](context-engineering.md)
