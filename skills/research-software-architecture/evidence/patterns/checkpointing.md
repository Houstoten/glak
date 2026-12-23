# Checkpointing

Save how far a long scan, stream or computation has got, so that a restart continues from there and neither skips nor double-counts work.

Also called: Progress Checkpoint, Saved Position, Resumable Processing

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
