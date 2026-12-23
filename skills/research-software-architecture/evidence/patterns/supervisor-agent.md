# Supervisor Agent

Maintain persistent oversight of worker agents throughout their lifecycle, managing delegation, monitoring execution, and orchestrating recovery for multi-agent workflows.

Also called: Scheduler-Agent-Supervisor, Agent Supervisor, Supervisor-Worker Agent, Hierarchical Agent Controller

## In a real project: microsoft/autogen
AutoGen, a Microsoft library for building systems with several agents. Magentic-One is a ready-made team in it. The repository is now archived.

- What it does: After every step, a supervising model fills in a small form: is the task done, is there progress, are we in a loop, who is next. Code counts bad rounds. When there are too many, the supervisor updates the facts and the plan and resets the workers.
- Limits: Workers act one at a time. The supervisor is a model and judges progress itself, so it can be wrong; only the counters and the limit on rounds are fixed rules.
- Rounds without progress are counted. At the limit, a new plan is made. https://github.com/microsoft/autogen/blob/8390985108cb/python/packages/autogen-agentchat/src/autogen_agentchat/teams/_group_chat/_magentic_one/_magentic_one_orchestrator.py#L393-L405
- The questions that the supervisor must answer in each round. https://github.com/microsoft/autogen/blob/8390985108cb/python/packages/autogen-agentchat/src/autogen_agentchat/teams/_group_chat/_magentic_one/_magentic_one_orchestrator.py#L349-L355
- 2025-01-16 (pull request, merged): "Retry multiple times when M1 selects an invalid agent." The supervisor named workers that do not exist. Check its choice in code. In the version we link, such a name seems to end the retry loop and raise an error; this is our reading of the code. https://github.com/microsoft/autogen/pull/5079

## Problem
Multi-agent systems without centralized oversight suffer from compounding failure modes that undermine reliability and cost control. Autonomous agent meshes can enter infinite reasoning loops where agents repeatedly request revisions from each other, burning through API credits without convergence.

## How it works
Introduce a dedicated supervisor agent that sits above a pool of specialized worker agents in a strict hierarchy, owning the complete lifecycle of each worker interaction through a multi-phase control loop. The supervisor receives an incoming request, analyzes intent, and decomposes it into subtasks matched to worker specializations with dependency ordering determined at runtime. Each subtask is dispatched to the appropriate worker along with only the context necessary for that task (data minimization).

## Fits when
- Multi-domain enterprise workflows requiring central oversight, compliance, and auditability such as finance, healthcare, and insurance
- Long-running multi-step processes that must complete reliably despite transient failures in remote services
- Systems where individual agent failures must not compromise overall workflow integrity
- Scenarios requiring cost control and prevention of infinite reasoning loops between agents

## Leave it out when
- Simple single-domain tasks solvable by one agent with tools where supervisor overhead is unjustified
- Real-time or voice-based systems where centralized coordination adds unacceptable latency
- Highly exploratory or creative tasks where emergent agent-to-agent collaboration is more valuable than structured delegation
- Strict token budgets where supervisor meta-reasoning overhead exceeds the value of coordination

## Costs
- Supervisor bottleneck -- all decisions flow through a single coordinator, creating throughput limitations and a potential single point of failure in high-scale environments
- Increased latency from multiple round-trips between supervisor and workers plus validation overhead can exceed 200 percent higher token consumption versus simpler patterns
- Durable state management, timeout tracking, retry logic, and compensating transactions require thorough engineering and testing of every possible failure mode
- Context window pressure -- supervisor must maintain awareness of all active workers, their states, and the overall workflow plan, which can exhaust context windows in complex scenarios

## Instead of it
- [Handoff](handoff.md): Take it when the specialist should talk to the user directly and nobody has to watch.
- [Chain of Thought](chain-of-thought.md): Elicit multi-step reasoning from large language models by structuring prompts with intermediate derivation steps, decomposing complex problems into auditable sub-computations before the final answer.
- [Plan-and-Execute](plan-and-execute.md): Decompose complex tasks into an explicit multi-step plan before execution, then delegate each step to a specialized executor, enabling strategic coherence and optional adaptive replanning.
- [Prompt Chaining](prompt-chaining.md): Decompose a complex task into a fixed sequence of focused LLM calls where each step processes the previous output, trading latency for accuracy, controllability, and auditability.
- [ReAct Agent](react-agent.md): Interleave explicit reasoning traces with tool-invoked actions in an iterative loop, enabling an LLM agent to plan, gather external data, and adapt its strategy from observed results.

## Needs
- [State](state.md): Allow an object to alter its behavior when its internal state changes by delegating state-specific work to discrete state objects behind a common interface.
- [Command](command.md): Encapsulate a request as a standalone object binding receiver, action, and arguments, enabling parameterized invocation, queued execution, undo/redo, and uniform cross-cutting decoration.

## Special form of
- [Orchestrator-Worker](orchestrator-worker.md): It adds watching, counting and recovery to the splitting of work.
