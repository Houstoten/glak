# Audit Log

Record every state-changing operation as an immutable append-only entry capturing who, what, when, and why to provide a verifiable trail for compliance, debugging, and accountability.

Also called: Audit Trail, Audit Logging, Change Log, Activity Log

## Problem
Systems that maintain only current state lose the history of how they arrived there. When an incident occurs, teams cannot determine who changed which data, when the change happened, or why it was made. Operational application logs are often sampled, rotated, or lack the structured context needed to reconstruct past events.

## How it works
Capture every state-changing operation as an immutable record in a dedicated append-only store separate from the operational database. Each entry includes an entity identifier, actor identity, server-assigned monotonic sequence number, timestamp, event type, and a payload describing the change as before-and-after values or structured event data. The audit store enforces insert-only permissions at the database level — no updates or deletes are permitted, not just at the application layer but through database grants and policies.

## Fits when
- Regulated industries requiring demonstrable change tracking such as finance, healthcare, and government
- Multi-user systems where accountability for data modifications is a business or legal requirement
- Applications needing to prove compliance with SOX, HIPAA, SOC 2, PCI-DSS, or GDPR
- Systems where incident investigation and root cause analysis depend on reconstructing past state

## Leave it out when
- Read-heavy systems with minimal state changes where audit overhead outweighs the accountability value
- When temporal data access is tightly integrated into core business processes and event sourcing is more appropriate
- Prototypes or MVPs where compliance is not yet a requirement and accountability is informal
- Systems processing exclusively ephemeral data with no regulatory or business need for change history

## Costs
- Audit code interleaved with business logic increases complexity and couples cross-cutting concerns to domain operations
- Easy to write but increasingly difficult to query and process as the log grows to billions of entries
- Storage costs grow without bound for high-throughput systems requiring retention policies and tiered storage strategies
- Write amplification doubles every business mutation into at least two writes for the entity and the audit entry
