# Audit Log

Record every state-changing operation as an immutable append-only entry capturing who, what, when, and why to provide a verifiable trail for compliance, debugging, and accountability.

Also called: Audit Trail, Audit Logging, Change Log, Activity Log

## Seen in these pages
- [Connect an application to a language model and keep the model replaceable](../connect-an-app-to-language-models.md): Keeps one record per attempt with feature, model, prompt version, tokens, estimated cost, time and result.
- [Decide what to log, measure and raise an alarm for](../decide-what-to-log-measure-and-alert-on.md): Records who did what in the product, for customers and investigations. It has its own rules for access and storage time and must not be lost, unlike ordinary logs.
- [Delete everything about a user or customer, in every store, and be able to show it](../delete-a-users-data-completely.md): Keeps who asked, when, and the result for each store, without the deleted personal data.
- [Keep parallel jobs, their data and their costs apart](../keep-parallel-jobs-and-their-costs-apart.md): One cost record for each model attempt, added and never changed.
- [Let an AI agent run commands and change files without losing control](../let-an-ai-agent-use-tools-safely.md): Records each call, its arguments, who or what allowed it, and the result.
- [Let support see what a customer sees](../let-support-see-what-a-customer-sees.md): Records start, reason, change to writing, end, and each change with both identities.
- [Keep hidden instructions in outside text from causing harm or leaking data](../limit-prompt-injection-and-data-leaks.md): Records which text was read, which tool was called, for whom, and who agreed.
- [Sign users in with single sign-on and keep them signed in safely](../login-and-sessions.md): Record sign-ins, failures, account links and session revocations, without logging the tokens.
- [Manage settings for development, test and production](../manage-configuration-across-environments.md): Records who changed a run-time setting, when, and the old and new value. Leave out the value of secrets.
- [Measure what each item, request or customer costs](../measure-what-each-item-or-customer-costs.md): Keeps one row per paid attempt. Later price corrections are added beside the first amount.
- [Replace a pile of conditions or business rules](../replace-a-pile-of-conditions.md): For rules stored as data, records who changed which rule and which version decided a case.
- [Control what each user can do with roles](../role-based-permissions.md): Record role changes and refused actions, with the rule or role that decided.
- [Roll out features gradually](../roll-out-features-gradually.md): Records who changed a flag, when and to what, so an incident can be matched with a change.
- [Send webhooks to customers' servers reliably and safely](../send-webhooks-reliably.md): Records each attempt with its time, status and shortened response, with secrets removed.
- [Show who changed what, and undo it](../show-who-changed-what-and-undo-it.md): Keeps one entry for each change with who, what, when and from where. The application only adds entries.
- [Store secrets outside the code and change them without downtime](../store-and-rotate-secrets.md): Records who read or changed a secret, without the value. After a leak this tells you what to check.
- [Translate and dub video or audio](../translate-and-dub-video-or-audio.md): Keeps who allowed a voice to be copied, for what use and when it was withdrawn. Required if you clone voices.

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

## Instead of it
- [Event Sourcing](event-sourcing.md): The history itself is the source of the current state.
- [Structured Logging](structured-logging.md): The record helps to find errors, and losing a line does no harm.
- [Trajectory Logs](trajectory-logs.md): Capture every step of an agent run as a structured, queryable, replayable artifact that drives debugging, evaluation, and downstream model training from a single instrumentation pass.

## Often used together in the pages
[Fail Open or Fail Closed](fail-open-or-closed.md), [Idempotent Operations](idempotent-operations.md), [Secrets Management](secrets-management.md), [Guardrails](guardrails.md), [Retry](retry.md), [Correlation ID Propagation](correlation-id-propagation.md)
