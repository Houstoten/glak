# Human-in-the-Loop (Approval Gate)

Insert human approval checkpoints into AI agent workflows at critical decision points, preventing high-risk or irreversible actions from executing without explicit human authorization.

Also called: HITL, Approval Gate, Human Checkpoint, Maker-Checker Gate

## Problem
Autonomous AI agents equipped with tool-calling capabilities can execute actions with real-world consequences that are difficult or impossible to reverse. An agent that misinterprets a prompt may delete production data, transfer funds to the wrong account, or deploy a broken configuration.

## How it works
Intercept proposed agent actions at a gating layer before execution, present them to a human reviewer with structured context, and resume only upon explicit authorization.

## Fits when
- Irreversible operations such as data deletion, financial transfers, production deployments, and permission grants that cannot be trivially undone
- Regulated domains including finance, healthcare, and government where documented human accountability is legally required
- High-consequence write operations like sending customer communications, publishing content, or executing trades
- Early deployment phases when agent reliability is unproven and trust has not been empirically established

## Leave it out when
- Read-only operations such as search, summarization, and analytics queries with no side effects
- High-frequency, low-stakes automation like log rotation, cache invalidation, and health check pings where gate cost exceeds error cost
- Fully reversible actions such as writing to staging environments or creating drafts with trivially low undo cost
- Deterministic rule-based operations where the decision is binary and human review adds no judgment value

## Costs
- Synchronous approval gates block workflow execution, creating user-perceived delays for real-time interactions and serialized throughput for batch operations.
- High-volume approval requests cause reviewer cognitive overload, with error rates increasing measurably after extended continuous review sessions.
- Human review capacity becomes the binding constraint in high-throughput systems, requiring priority queues and triage logic to prevent critical approvals from being buried.
- Reviewers may not understand the implications of complex proposed actions such as intricate SQL queries or infrastructure-as-code changes, providing an illusion of safety without genuine risk reduction.
