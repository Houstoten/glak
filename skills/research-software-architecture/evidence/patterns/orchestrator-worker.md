# Orchestrator-Worker

Decompose complex tasks at runtime via a central orchestrator that delegates subtasks to specialized parallel workers, collects results, and synthesizes a unified output iteratively.

Also called: Supervisor-Worker, Coordinator-Subagent, Manager-Worker, Master-Worker AI Agent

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
