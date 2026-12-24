# Retry

Transparently re-attempt failed operations caused by transient faults in remote calls, using configurable backoff and jitter to balance recovery probability against downstream load.

Also called: Retry Pattern, Automatic Retry, Retry with Backoff, Transient Fault Handling

## Seen in these pages
- [Fill or copy a large live table safely](../backfill-a-large-table.md): Repeat a batch after a deadlock or timeout, with a limit, then stop and report.
- [Run background jobs with retries](../background-jobs-with-retries.md): Runs a failed job again after a growing, randomised delay, up to a fixed number of attempts.
- [Connect an application to a language model and keep the model replaceable](../connect-an-app-to-language-models.md): Repeats short failures in exactly one layer, with a small limit and growing waits.
- [Convert uploaded videos and deliver them](../convert-and-deliver-video.md): Repeats temporary failures a few times and stops at once for a broken file.
- [Delete everything about a user or customer, in every store, and be able to show it](../delete-a-users-data-completely.md): Repeats a failed step with a delay, and reports it to a person when it keeps failing.
- [Get data in a fixed form from a language model, and trust only what was checked](../get-reliable-structured-output-from-a-model.md): Repeats a call after a network or server error, with a limit shared with the correction above.
- [Handle errors the same way in the whole application](../handle-errors-consistently.md): Repeats only temporary failures of work that is safe to repeat, in one place.
- [Import a large file from a user in the background and report the bad rows](../import-a-large-file-from-a-user.md): Repeats a row or batch after a temporary fault, such as a lost connection. A row with wrong data is not retried.
- [Keep a copy of your data in another team's or company's system up to date](../keep-a-copy-in-another-system-up-to-date.md): Repeats temporary failures with growing delays and respects Retry-After.
- [Keep a search index in step with the database without losing or reversing changes](../keep-search-in-sync-with-the-database.md): Keeps a change until the index confirms it, and tries again with increasing delays.
- [Run a long workflow that survives crashes](../long-running-workflow-that-survives-crashes.md): Runs a failed or timed-out step again after a saved delay, up to a limit.
- [Make a request safe to repeat](../make-a-request-safe-to-repeat.md): Needed when the client tries again by itself. It tries again with the same key after a timeout, waits longer each time, and stops at a limit.
- [Tell people about events without flooding them](../notify-people-without-flooding-them.md): Repeats a failed send of one message with a growing delay and a limit, without repeating the messages that already went out.
- [Take a payment or order and reliably tell other services](../pay-and-notify.md): Republishes events until the broker or receiver confirms them, with backoff. Repeats a charge only with the same key.
- [Show changes in open browser tabs at once, without gaps after a lost connection](../push-live-updates-to-browsers.md): Reconnects with growing, random delays, so that all tabs do not return at the same moment.
- [Accept webhooks from another company without losing, faking or repeating them](../receive-webhooks-safely.md): Retries temporary processing failures with backoff and a limit. Does not retry permanent rejections.
- [Keep a running system matching its declared state](../reconcile-desired-state.md): Tries failed objects again with a growing delay for each object, and resets the delay only after a result that lasts.
- [Restart without dropping requests](../restart-without-dropping-requests.md): Lets the client or proxy resend a request that was refused before any work was done.
- [Send webhooks to customers' servers reliably and safely](../send-webhooks-reliably.md): Schedules further attempts over hours or days, with growing delays, random variation and a limit.
- [Shed load under pressure](../shed-load-under-pressure.md): On the client side, waits for Retry-After with backoff and jitter instead of returning at once.
- [Survive a failing dependency](../survive-a-failing-dependency.md): Hides short faults with a few attempts, exponential backoff and jitter, for retryable errors only.
- [Keep an application usable without a connection and send the changes later](../work-offline-and-sync-later.md): Repeats a failed sending with growing pauses. After a final refusal it stops and tells the user.
- [Keep an outside API from leaking into the code](../wrap-a-third-party-api.md): Repeats calls that failed for a temporary reason, a few times and with growing, random waits.
- [Generate and deliver scheduled reports written by an LLM](../write-scheduled-reports-with-an-llm.md): Repeats a failed stage alone. A send whose result is unclear follows your written rule instead.

## Problem
Distributed systems depend on remote services, databases, and third-party APIs that are subject to transient failures: momentary network drops, service throttling (HTTP 429), temporary unavailability, and timeouts caused by load spikes. These faults are typically self-correcting within seconds to minutes.

## How it works
Wrap outbound calls in a retry executor that intercepts failures and re-attempts the operation according to a configurable policy. The policy specifies which errors are retryable (transient versus permanent), the maximum number of attempts, the delay strategy between attempts (none, fixed, linear, exponential, or exponential with jitter), a backoff cap to bound maximum wait time, and optional jitter to decorrelate concurrent retriers. On each failure the executor evaluates whether the error is retryable and whether attempts remain; if so it waits the computed delay then retries.

## Fits when
- Synchronous calls to remote services, databases, or third-party APIs with known transient failure modes
- Operations that fail with retryable status codes such as 429, 503, 504, or connection reset errors
- Idempotent operations like GET, PUT, or DELETE with idempotency keys that are safe to repeat
- Batch or background processing where additional latency from retries is acceptable

## Leave it out when
- Non-idempotent operations without idempotency keys where retries risk duplicate mutations
- Long-lasting or permanent faults where retrying wastes resources and a circuit breaker is more appropriate
- Failures caused by invalid client requests such as 400, 401, 403, or 404 status codes
- As a substitute for capacity planning, auto-scaling, or architectural improvements

## Costs
- Adds latency to operations that fail then succeed due to cumulative backoff delay
- Non-idempotent operations risk duplicate side effects such as double charges or duplicate writes
- Uncontrolled retries without backoff or caps can cause retry storms that deepen outages
- Layered retries across application, SDK, and proxy multiply attempts geometrically

## Instead of it
- [Circuit Breaker](circuit-breaker.md): The other side is down for longer, and more calls make it worse.
- [Hedged Requests](hedged-requests.md): When a repeatable request is slower than usual, send a second copy to another replica, use the first good answer and cancel the other.

## Needs
- [Idempotent Operations](idempotent-operations.md): A call may have worked although the answer was lost.
- [Timeout](timeout.md): Without a time limit there is no point at which to try again.
- [Retry Budget](retry-budget.md): Many callers that repeat at once can keep a weak service down.

## Often used together in the pages
[Idempotent Operations](idempotent-operations.md), [Timeout](timeout.md), [Outbox Pattern](outbox.md), [Dead Letter Queue](dead-letter-queue.md), [Reconciliation](reconciliation.md), [Heartbeat and Lease](heartbeat-lease.md)
