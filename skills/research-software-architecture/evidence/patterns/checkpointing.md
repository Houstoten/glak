# Checkpointing

Save how far a long scan, stream or computation has got, so that a restart continues from there and neither skips nor double-counts work.

Also called: Progress Checkpoint, Saved Position, Resumable Processing

## Seen in these pages
- [Choose how application data reaches a warehouse for reports](../move-app-data-to-a-warehouse.md): Records progress only after the data is safely stored.
- [Fill or copy a large live table safely](../backfill-a-large-table.md): Store the last finished position so a restart continues from there. Optional when a rescan is cheap; if used, it must never claim work that is not committed.
- [Build a dataset for training or fine-tuning a model, and know when it is good enough](../build-a-dataset-for-training-a-model.md): For long paid runs, saves each answer when it arrives, so a restart pays only for missing ones.
- [Build pipeline steps that can run again and fill in past days](../build-pipeline-steps-that-can-run-again.md): Records which windows are finished, only after the output is stored and tested. A scheduler such as Airflow keeps this list for you. A failed or skipped day stays visible as missing.
- [Delete everything about a user or customer, in every store, and be able to show it](../delete-a-users-data-completely.md): Records progress for each store and deletes in small batches, so a restart continues instead of starting again or stopping for good.
- [Import a large file from a user in the background and report the bad rows](../import-a-large-file-from-a-user.md): Saves the result of each row or batch in the same transaction as the data it changed, so a restart continues with the rows that are left.
- [Take in a stream of events and count each one once, even after crashes and resends](../ingest-events-without-double-counting.md): Saves the reading position together with the output, in one transaction. If that is impossible, saves it only after the output is stored. Needed when you read from a stream. Saving the position in the same transaction as the result is the stronger way. The usual way is to accept that an event may come twice and to ignore known ids.
- [Keep a copy of your data in another team's or company's system up to date](../keep-a-copy-in-another-system-up-to-date.md): Remembers, for each record, the last version that the receiver confirmed as stored.
- [Keep players in sync in a multiplayer game](../keep-players-in-sync.md): Keeps recent states, so that rollback can go back a few steps, and a crashed match can continue.
- [Let an AI agent run commands and change files without losing control](../let-an-ai-agent-use-tools-safely.md): Saves the project files before the agent changes them. The saved state is used here to go back, not to continue after a crash.
- [Run models on your own or rented GPUs](../run-models-on-your-own-gpus.md): Saves progress outside the machine. It is required for long jobs and for machines that the provider may take back.
- [Translate and dub video or audio](../translate-and-dub-video-or-audio.md): Saves the result of every step and every spoken line, so that a restart does not pay for them again.
- [Generate and deliver scheduled reports written by an LLM](../write-scheduled-reports-with-an-llm.md): Saves the result of the expensive stage, so that a retry does not pay for it again.

## Problem
A backfill, event consumer or long computation will be interrupted by a deploy or a crash. Starting again from the beginning can take hours, or never finish. Saving a position looks easy, but if it is saved before the output is stored, a crash skips work. Nothing fails, and the gap is found much later.

## How it works
Store a small record that states the next input to read, together with any state needed to continue. The rule is that the position never claims work whose output is not durable. The best way is to commit output and position in one transaction, because then they cannot disagree. If they are in different systems, store the output first and the position second. A crash between them repeats the last batch, so the output must be safe to repeat. On start, read the checkpoint, continue from it, and move it only if nobody else has. This saves progress through one input.

## Fits when
- A scan or computation runs longer than you can accept to repeat
- A consumer reads from a log or stream that can be read again from a position
- Changes must continue from an exact point after a stop, as when a job follows a database log

## Leave it out when
- The unfinished work can be found by a query, such as rows where the new column is still empty
- The job is short enough to run again from the start
- A queue tracks each message separately; acknowledge each one after its work is stored
- The process has many different steps with external calls; use durable-execution

## Costs
- A position that runs ahead loses data silently
- The input must stay readable from the saved position for as long as the job may be stopped
- The checkpoint format and meaning must stay compatible across code versions

## Instead of it
- [Durable Execution](durable-execution.md): Execute long-running multi-step processes as journaled workflows that resume from the last checkpoint after any crash, redeploy, or outage without redoing completed work.
- [Write-Ahead Log](write-ahead-log.md): Make a description of each change durable in an append-only log before changing the main data, so a crash can be repaired by replaying the log.

## Often used together in the pages
[Idempotent Operations](idempotent-operations.md), [Reconciliation](reconciliation.md), [Retry](retry.md), [Dead Letter Queue](dead-letter-queue.md), [ETL (Extract-Transform-Load)](etl.md), [Upsert](upsert.md)
