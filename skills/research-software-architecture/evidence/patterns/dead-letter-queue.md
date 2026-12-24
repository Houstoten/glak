# Dead Letter Queue

Isolate undeliverable or unprocessable messages into a secondary queue so the primary processing pipeline continues unblocked while failed messages await investigation and remediation.

Also called: Dead Letter Channel, DLQ, Dead Letter Topic, Poison Message Queue

## Seen in these pages
- [Absorb a flood of messages without losing any or blocking normal work](../absorb-a-flood-of-messages.md): Keeps messages that failed or were pushed out.
- [Run background jobs with retries](../background-jobs-with-retries.md): Keeps jobs that ran out of attempts, with the last error, so a person can inspect and replay them. A final "dead" status in the jobs table also does this.
- [Delete everything about a user or customer, in every store, and be able to show it](../delete-a-users-data-completely.md): Holds steps that failed too many times, so that a person can see and restart them.
- [Handle bad records and source data that changes](../handle-bad-records-and-changed-source-data.md): Holds the rows that were set aside, with the reason, the source and the time, until they are repaired or given up.
- [Handle errors the same way in the whole application](../handle-errors-consistently.md): Keeps a job that failed after its last attempt in a visible place, so that somebody can repair and repeat it.
- [Import a large file from a user in the background and report the bad rows](../import-a-large-file-from-a-user.md): Keeps each rejected row with its number, its original values and the reason. The user downloads these rows, corrects them and imports only them. A "failed" status in the staging table is enough.
- [Take in a stream of events and count each one once, even after crashes and resends](../ingest-events-without-double-counting.md): Keeps events that can never be processed, so that they do not block a partition or disappear.
- [Keep a copy of your data in another team's or company's system up to date](../keep-a-copy-in-another-system-up-to-date.md): Sets aside records that are always refused. Needed when a bad record can block others.
- [Keep a search index in step with the database without losing or reversing changes](../keep-search-in-sync-with-the-database.md): Sets aside a document that the index always rejects, so that it does not block others.
- [Know when an item that passes through several services is finished](../know-when-an-item-is-finished-across-services.md): Holds messages that keep failing. The owner must be told too.
- [Take a payment or order and reliably tell other services](../pay-and-notify.md): Holds events that keep failing, so that a person can inspect and replay them.
- [Accept webhooks from another company without losing, faking or repeating them](../receive-webhooks-safely.md): Keeps events that ran out of retries, for inspection and replay.
- [Send webhooks to customers' servers reliably and safely](../send-webhooks-reliably.md): Keeps deliveries that ran out of attempts, visible to the customer and ready to replay.
- [Check input and data from outside systems](../validate-input-at-the-edges.md): Keeps partner messages that could not be read, so they can be processed after a fix.

## Problem
In distributed messaging systems, messages inevitably fail to be delivered or processed. Failures arise from malformed payloads, expired time-to-live windows, exceeded retry thresholds, unavailable downstream services, or schema mismatches between producers and consumers.

## How it works
Introduce a secondary queue (or topic) alongside the primary message queue. The messaging infrastructure or application logic monitors delivery and processing attempts, and when a configurable failure threshold is reached, automatically diverts the problematic message to the dead letter queue instead of continuing retries or discarding it. The mechanism proceeds through five stages. First, the consumer receives a message from the source queue and attempts normal processing. Second, if processing fails through exception, timeout, or rejection, the message receive count is incremented.

## Fits when
- Processing high volumes of asynchronous messages where individual failures are expected and should not block the pipeline
- Services calling external or third-party APIs where transient failures such as network timeouts and rate limits are common
- Systems where data loss is unacceptable and every failed message must be preserved for eventual reprocessing
- Event-driven microservice architectures using message brokers such as Kafka, RabbitMQ, SQS, or Azure Service Bus

## Leave it out when
- Systems requiring indefinite retry with no failure threshold where a consumer must wait for a dependent process to become available and retry until success
- FIFO queues where strict message ordering is semantically critical and cannot tolerate gaps in the processing sequence
- Simple low-volume applications where the overhead of DLQ infrastructure and monitoring outweighs the resilience benefits it provides
- Scenarios where no operational procedures exist to investigate and remediate DLQ messages because an unmonitored DLQ becomes a data graveyard

## Costs
- DLQ messages do not self-resolve and require active monitoring, investigation, and manual or scripted remediation procedures to be effective
- Introduces additional queues, monitoring dashboards, alerting rules, and reprocessing pipelines that must be maintained alongside the primary messaging infrastructure
- Messages may sit in the DLQ for extended periods, and by the time they are reprocessed the system state may have changed, making simple replay semantically incorrect
- In FIFO queue systems, diverting messages to a DLQ breaks strict ordering guarantees because subsequent messages continue processing while the failed message is set aside

## Needs
- [Publish-Subscribe](publish-subscribe.md): Decouple event producers from consumers by routing messages through a broker that fans out each published message to all interested subscribers asynchronously.

## Often used together in the pages
[Idempotent Operations](idempotent-operations.md), [Reconciliation](reconciliation.md), [Retry](retry.md), [Outbox Pattern](outbox.md), [At-Least-Once Delivery](at-least-once-delivery.md), [Task Queues](task-queues.md)
