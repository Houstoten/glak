# Idempotent Operations

Ensure an operation produces the same result regardless of how many times it executes, enabling safe retries and duplicate message handling in distributed systems.

Also called: Idempotency Key, Safe Retry, Deduplication Key, Idempotent Consumer, Idempotent Receiver, Idempotency Key Pattern

## Seen in these pages
- [Let parts of one application call each other directly, or through events](../direct-calls-or-events.md): Makes a second delivery of a stored event harmless.
- [Choose how application data reaches a warehouse for reports](../move-app-data-to-a-warehouse.md): Makes a repeated load give the same rows, by merging on a key and a version.
- [Structure a mobile app: modules, state, offline data and shared code](../structure-a-mobile-app.md): Makes a queued change safe to send again after a crash.
- [Absorb a flood of messages without losing any or blocking normal work](../absorb-a-flood-of-messages.md): Makes a message that is sent again harmless. Needed before any replay.
- [Answer questions from your own documents, with sources](../answer-questions-from-your-documents.md): Makes indexing a document again replace its old passages. The content hash is saved only after the index write succeeds.
- [Fill or copy a large live table safely](../backfill-a-large-table.md): Make a repeated batch harmless and stop it from replacing a newer value written by live traffic.
- [Run background jobs with retries](../background-jobs-with-retries.md): Makes a second or overlapping run of the same job harmless, using a key that stays the same across all attempts.
- [Build pipeline steps that can run again and fill in past days](../build-pipeline-steps-that-can-run-again.md): Makes a repeated run replace its own earlier output, by partition or by key. It never adds the same rows a second time.
- [Convert uploaded videos and deliver them](../convert-and-deliver-video.md): Lets the same upload message or job arrive twice without a second video or bill.
- [Delete everything about a user or customer, in every store, and be able to show it](../delete-a-users-data-completely.md): Allows one open request per account, and makes "already gone" count as success when a step runs twice.
- [Let several people edit the same document at the same time](../edit-one-document-together.md): Lets a client send an edit again after a lost answer without applying it twice.
- [Elect one leader among several servers](../elect-one-leader.md): Lets a new leader repeat a step that the old leader may or may not have finished.
- [Handle bad records and source data that changes](../handle-bad-records-and-changed-source-data.md): Lets a repaired row or a whole period be loaded again without a second copy.
- [Import a large file from a user in the background and report the bad rows](../import-a-large-file-from-a-user.md): Gives each row a fixed identity, such as import id and row number, and matches existing records by a natural key, so a repeated step changes nothing.
- [Take in a stream of events and count each one once, even after crashes and resends](../ingest-events-without-double-counting.md): The sender creates one id per event and reuses it for every resend. Storage keeps one row per id, or readers count distinct ids.
- [Keep a search index in step with the database without losing or reversing changes](../keep-search-in-sync-with-the-database.md): Treats a change as "refresh record X". The worker reads the current row and writes the whole document under the record's id, or deletes it.
- [Know when an item that passes through several services is finished](../know-when-an-item-is-finished-across-services.md): Keeps one result per item, run and step, so repeats change nothing.
- [Run a long workflow that survives crashes](../long-running-workflow-that-survives-crashes.md): Makes repeated steps and repeated completion messages harmless, using a key per workflow and step.
- [Make a request safe to repeat](../make-a-request-safe-to-repeat.md): Gives every intended action one key. The same key leads to one effect and the same answer.
- [Measure what each item, request or customer costs](../measure-what-each-item-or-customer-costs.md): One key per item and step stops a second paid call, and one key per attempt stops a second cost row.
- [Tell people about events without flooding them](../notify-people-without-flooding-them.md): Keeps a record per person, event and channel, and checks it before sending, so a second trigger or a retry does not send again.
- [Take a payment or order and reliably tell other services](../pay-and-notify.md): One key per logical payment, enforced by a unique constraint and sent to the provider. Consumers also skip event ids they have already handled.
- [Stop two users from booking the same thing or overwriting each other's changes](../prevent-double-booking-and-lost-edits.md): Makes a double click, a client retry or a repeated payment message return the first result, not a second booking.
- [Show changes in open browser tabs at once, without gaps after a lost connection](../push-live-updates-to-browsers.md): The browser applies events by record id and version, so an event already included in the loaded state changes nothing.
- [Accept webhooks from another company without losing, faking or repeating them](../receive-webhooks-safely.md): A unique constraint on provider and event id, plus business changes that are safe to repeat.
- [Keep a running system matching its declared state](../reconcile-desired-state.md): Makes every correction safe to repeat after a crash or a timeout.
- [Replace a pile of conditions or business rules](../replace-a-pile-of-conditions.md): Makes a repeated outside call, such as a payment, have its effect only once.
- [Restart without dropping requests](../restart-without-dropping-requests.md): Makes it safe to resend a request that was cut off after it may have run.
- [Run models on your own or rented GPUs](../run-models-on-your-own-gpus.md): Makes a repeated part of a batch replace its old result instead of adding a second one.
- [Run a scheduled job once when several servers are up](../scheduled-jobs-across-servers.md): Gives each run a fixed key (job name plus scheduled time) with a unique constraint, so creating it twice has no effect. The job uses the same key for its own effects, so a run that is taken over does not repeat them.
- [Send webhooks to customers' servers reliably and safely](../send-webhooks-reliably.md): Gives each event one id that stays the same on every attempt, so that receivers can ignore repeats.
- [Survive a failing dependency](../survive-a-failing-dependency.md): Makes a repeated attempt safe when the first one succeeded but its answer was lost.
- [Talk with a voice assistant in real time](../talk-with-a-voice-assistant-in-real-time.md): Makes an action safe when an interruption or a retry starts it again. Required if the assistant books, pays or sends.
- [Translate and dub video or audio](../translate-and-dub-video-or-audio.md): Uses a saved line again only if its text, voice, model and settings are the same.
- [Let users upload large files straight to object storage](../upload-large-files-directly-to-storage.md): Makes "start" and "finish" safe to repeat, so that a lost response does not lose or duplicate a file.
- [Keep an application usable without a connection and send the changes later](../work-offline-and-sync-later.md): Gives each change an id made on the device, so that sending it twice has the effect of sending it once.
- [Keep an outside API from leaking into the code](../wrap-a-third-party-api.md): Gives each write a fixed key, so a repeated call after a lost answer does not charge or record twice.
- [Generate and deliver scheduled reports written by an LLM](../write-scheduled-reports-with-an-llm.md): A stored fact for report, period and recipient, so that a repeated run does not send twice.
- [Change a live database schema without stopping the application](../zero-downtime-schema-change.md): Let the backfill of existing rows run again after a crash without duplicating rows or overwriting newer values.

## Problem
In distributed systems, communication between services is inherently unreliable.

## How it works
Design operations so that executing them multiple times with the same input produces the same outcome as executing them once. Several complementary mechanisms achieve this. First, clients generate a unique idempotency key (typically a UUID v4) for each logical operation and include it with every request attempt. The server stores these keys alongside cached responses and checks incoming requests against previously processed keys; if a match is found, the server returns the stored response without re-executing the operation.

## Fits when
- Payment processing and financial transactions where duplicate charges are unacceptable
- Any API endpoint using POST or PATCH that creates or modifies resources
- Message consumers receiving from brokers with at-least-once delivery such as Kafka, RabbitMQ, or SQS
- Webhook receivers that must handle retries from external providers

## Leave it out when
- Read-only operations (GET, HEAD, OPTIONS) that are already inherently idempotent and safe
- Truly single-instance synchronous systems with no retry logic and no message brokers
- Operations where duplicate execution is acceptable or harmless such as logging or analytics ingestion with downstream deduplication
- When the overhead of deduplication storage exceeds the cost of occasional duplicates

## Costs
- Tracking processed request IDs, cached responses, and fingerprints requires persistent storage accessible by all service instances
- Every request must check for duplicates before processing, adding a lookup step that increases latency
- Some operations such as incrementing counters or appending to lists are inherently non-idempotent and require restructuring to use absolute values or conditional writes
- Clients must generate and manage idempotency keys correctly because reusing keys across different logical operations causes incorrect behavior

## Instead of it
- [Inbox](inbox.md): Processing has effects that cannot be repeated safely, so handled messages are remembered.
- [Two-Phase Commit](two-phase-commit.md): Make one transaction commit in several databases or shards, or in none, by asking each to promise first and then recording one durable decision.

## Often used together in the pages
[Retry](retry.md), [Reconciliation](reconciliation.md), [Outbox Pattern](outbox.md), [Timeout](timeout.md), [Dead Letter Queue](dead-letter-queue.md), [Heartbeat and Lease](heartbeat-lease.md)
