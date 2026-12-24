# Timeout

Bound how long a caller waits for an operation, and pass the time left down the call chain, so a slow dependency cannot hold resources without limit.

Also called: Deadline, Deadline Propagation, Request Time Budget

## Seen in these pages
- [Put nothing, a proxy, an API gateway or a backend per frontend between clients and services](../choose-an-api-gateway-or-a-backend-per-frontend.md): Limits each call from the joining layer. The limits must fit together from the outside to the inside.
- [Split a service into several, or keep one with clear parts](../split-or-keep-one-service.md): Limits how long one service waits for another. Calls between parts did not need this in one process.
- [Run background jobs with retries](../background-jobs-with-retries.md): Limits the total run time of one attempt. Heartbeats alone do not stop a job that hangs while its process is alive.
- [Break a circular dependency between modules or services](../break-a-circular-dependency.md): Between services, limits how long each remaining call may wait.
- [Connect an application to a language model and keep the model replaceable](../connect-an-app-to-language-models.md): Limits the whole call, including retries, and really stops the request when the user or job has given up.
- [Convert uploaded videos and deliver them](../convert-and-deliver-video.md): Ends a conversion that makes no more progress, together with the process it started.
- [Elect one leader among several servers](../elect-one-leader.md): Limits every call to the lock store, so a silent store cannot keep the leader waiting past its renewal deadline.
- [Let other people extend your product without breaking it](../extend-a-product-with-plugins.md): Limits how long the core waits for one plugin call, so that a stuck plugin does not hold the core's own work.
- [Find out why a page or query is slow and cut database calls](../find-and-fix-slow-queries.md): Stops one bad query from holding a connection and slowing everybody else.
- [Get data in a fixed form from a language model, and trust only what was checked](../get-reliable-structured-output-from-a-model.md): Ends a call that takes too long, so that a form or a job does not wait forever.
- [Know when an item that passes through several services is finished](../know-when-an-item-is-finished-across-services.md): Gives each step a saved deadline.
- [Let an AI agent run commands and change files without losing control](../let-an-ai-agent-use-tools-safely.md): Ends commands that hang, and treats an approval that nobody answers as a refusal.
- [Run a long workflow that survives crashes](../long-running-workflow-that-survives-crashes.md): Saves a deadline with every step sent to a worker, so a step whose worker died or hangs is noticed.
- [Take a payment or order and reliably tell other services](../pay-and-notify.md): Limits the wait for the provider. After it, the payment is unknown and not failed.
- [Rate-limit a public API](../rate-limit-a-public-api.md): Bounds the call to the counter store, so a slow store cannot stall every API request.
- [Show reports and dashboards without slowing the live application](../reports-without-slowing-the-live-app.md): Ends a report query after a fixed time, so it cannot hold a connection and other resources for long.
- [Restart without dropping requests](../restart-without-dropping-requests.md): Limits the whole drain, so one stuck request or peer cannot block the restart.
- [Run background work in a desktop app](../run-a-background-process-in-a-desktop-app.md): Finds a second process that is alive but no longer answers.
- [Sell in more countries, currencies and languages](../sell-in-more-countries.md): Needed with an outside tax service. It limits the wait, with a decision about what checkout does when it does not answer.
- [Shed load under pressure](../shed-load-under-pressure.md): Gives each request a deadline measured from arrival, and drops work whose caller has already stopped waiting.
- [Survive a failing dependency](../survive-a-failing-dependency.md): Bounds each attempt and the whole operation, including retries and backoff. Cancels the work, and passes the time left to the dependency where it can use it.
- [Talk with a voice assistant in real time](../talk-with-a-voice-assistant-in-real-time.md): Limits the wait for the end of a turn, for a transcript, for a model and for a tool.
- [Trace a request across services](../trace-a-request-across-services.md): Ends an export that gets no answer, so a silent collector does not hold memory or the sender.
- [Keep an outside API from leaking into the code](../wrap-a-third-party-api.md): Limits how long a call may take, including the total time of a slow answer.
- [Generate and deliver scheduled reports written by an LLM](../write-scheduled-reports-with-an-llm.md): Limits each stage and each model call.
- [Change a live database schema without stopping the application](../zero-downtime-schema-change.md): Limit how long a schema statement waits for its table lock and how long it may then run, so it fails instead of queueing all traffic behind it.

## Problem
A remote call can take far longer than usual or never return. While it waits, the caller holds a thread, a connection, memory and often a lock. A small share of hung calls is enough to use up a pool and fail healthy requests too. Many clients wait forever unless told otherwise: gRPC, for example, sets no deadline by default.

## How it works
Set a limit on every call that crosses a process boundary. At the entry point, turn the time the user or upstream allows into one deadline for the whole request. Before each downstream call, compute the time left, subtract a small reserve for building the reply, and use the smaller of that and a cap chosen for the dependency. If nothing is left, fail without sending. Send the remaining duration with the request so the next service can do the same. When time runs out, cancel the work, not only the wait: close or reset the request and stop child tasks.

## Fits when
- Every network, database, cache, queue and subprocess call, including calls to a process on the same host
- Waits for a lock, a pooled connection or a place in a queue
- Call chains of two or more services, where one deadline should cover the whole request

## Leave it out when
- As a total limit on a healthy long-lived stream; use an idle limit and a maximum lifetime instead
- To bound a job that runs for hours; accept it, return an id and track progress with durable-execution or task-queues
- Around a local step that cannot be interrupted and must finish, such as writing a checkpoint; check the deadline before or after it

## Costs
- A timed-out write has an unknown outcome and needs idempotency or a status check
- A limit set too low turns a small latency increase into errors and extra retry load
- Values drift out of date as latency, payload size and call paths change
- Cancellation must be supported by every layer, or work goes on in the background

## Often used together in the pages
[Idempotent Operations](idempotent-operations.md), [Retry](retry.md), [Graceful Shutdown](graceful-shutdown.md), [Outbox Pattern](outbox.md), [Reconciliation](reconciliation.md), [Graceful Degradation](graceful-degradation.md)
