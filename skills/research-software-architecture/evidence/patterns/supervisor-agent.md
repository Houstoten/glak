# Supervisor Agent

Maintain persistent oversight of worker agents throughout their lifecycle, managing delegation, monitoring execution, and orchestrating recovery for multi-agent workflows.

Also called: Scheduler-Agent-Supervisor, Agent Supervisor, Supervisor-Worker Agent, Hierarchical Agent Controller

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
