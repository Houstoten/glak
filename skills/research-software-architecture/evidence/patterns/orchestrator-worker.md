# Orchestrator-Worker

Decompose complex tasks at runtime via a central orchestrator that delegates subtasks to specialized parallel workers, collects results, and synthesizes a unified output iteratively.

Also called: Supervisor-Worker, Coordinator-Subagent, Manager-Worker, Master-Worker AI Agent

## In a real project: onyx-dot-app/onyx
Onyx, a search and chat assistant for company documents.

- What it does: For deep research, the main agent writes a plan and starts up to three researchers at once. Each gets one self-contained task and returns facts with sources. The main agent looks for gaps, may start another round, and writes the report itself.
- Limits: The limits of three at a time and eight in total are written as instructions to the model. The authors said in December 2026 that code does not enforce them. The step limit and the tool list of a researcher are set in its definition.
- The rules for the main agent: rounds, limits and when to stop. https://github.com/onyx-dot-app/onyx/blob/5069d9ee7a9c/backend/onyx/skills/builtin/deep-research/skills/run/SKILL.md#L50-L56
- A worker has three tools and nine steps, so it cannot start more agents. https://github.com/onyx-dot-app/onyx/blob/5069d9ee7a9c/backend/onyx/skills/builtin/deep-research/agents/researcher.md#L2-L8
- 2026-12-11 (pull request, merged): "A chat subagent got the same model, tools, prompt and step limit as the chat that started it." Workers were copies of the main agent. The change gives them their own smaller role. https://github.com/onyx-dot-app/onyx/pull/19059

## Problem
Single-agent systems encounter fundamental throughput and quality ceilings when confronting multi-domain, open-ended tasks. A monolithic agent burdened with dozens of tools and a sprawling system prompt suffers from degraded tool selection accuracy, context window exhaustion, and compounding reasoning errors as task complexity grows.

## How it works
Introduce a two-tier agent architecture with strict separation of responsibilities. An orchestrator (lead) agent receives the initial task, analyzes its complexity, and formulates a decomposition strategy that produces a set of scoped subtask specifications. Each specification includes a concrete objective, expected output format, permitted tools, and explicit scope boundaries.

## Fits when
- The task is multi-domain or unstructured, requiring runtime decomposition into subtasks whose count and type cannot be predetermined
- Subtasks vary significantly in required tools, domain expertise, or model capability, making worker specialization beneficial
- The workload is read-heavy and parallelizable — research, retrieval, and analysis tasks where independent exploration reduces total latency
- Total information volume exceeds a single context window and must be distributed across multiple agents

## Leave it out when
- The task is simple enough for a single agent with prompt engineering and tool access — multi-agent orchestration adds unjustified overhead
- The workflow follows a fixed, linear sequence where a static pipeline pattern is simpler and more reliable
- The workload is write-heavy with interdependent outputs where parallel agents making conflicting mutations produce inconsistent state
- Real-time or voice-driven interactions where orchestrator reasoning latency is unacceptable

## Costs
- Orchestrator reasoning adds at least one extra model call per iteration for planning and synthesis, increasing baseline latency and token cost for every interaction
- Multi-agent token consumption runs approximately 15x higher than equivalent single-agent interactions, requiring high-value tasks to justify the spend
- The centralized orchestrator is a single point of failure — poor decomposition quality, orchestrator hallucination, or infrastructure errors propagate to the entire workflow with no peer-level fallback
- Decomposition quality dependency means vague or overlapping subtask specifications produce duplicate work, coverage gaps, or contradictory outputs that the synthesis step cannot reconcile

## Instead of it
- [Prompt Chaining](prompt-chaining.md): Take it when each step needs the result of the one before.
- [Fan-Out / Fan-In](fan-out-fan-in.md): Take it when the parts are known in advance and code can split them.
- [Handoff](handoff.md): Transfer full conversational control from one AI agent to a specialized peer agent at runtime, enabling dynamic multi-agent routing without a centralized orchestrator retaining ownership.
- [Plan-and-Execute](plan-and-execute.md): Decompose complex tasks into an explicit multi-step plan before execution, then delegate each step to a specialized executor, enabling strategic coherence and optional adaptive replanning.

## Needs
- [Tool Use (Function Calling)](tool-use.md): The main agent starts workers with a tool call.
- [Command](command.md): Encapsulate a request as a standalone object binding receiver, action, and arguments, enabling parameterized invocation, queued execution, undo/redo, and uniform cross-cutting decoration.
- [Factory Method](factory.md): Define an interface for creating objects in a superclass, allowing subclasses to determine which concrete class to instantiate, decoupling client code from specific product implementations.

## Special form of
- [Mediator](mediator.md): Define an intermediary object that encapsulates how a set of objects interact, promoting loose coupling by preventing direct references between colleagues and centralizing their coordination logic.
- [Saga](saga.md): Coordinate distributed transactions across multiple services using a sequence of local transactions with compensating actions to maintain data consistency without two-phase commit.
