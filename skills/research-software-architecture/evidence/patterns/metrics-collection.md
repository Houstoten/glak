# Metrics Collection

Record numbers about the running system at short intervals, so that trends are visible and alerts can fire, at a cost that grows little with traffic.

Also called: Application Metrics, Prometheus Metrics, Monitoring, Time Series Metrics, Golden Signals, Grafana Dashboards

## Seen in these pages
- [Absorb a flood of messages without losing any or blocking normal work](../absorb-a-flood-of-messages.md): Shows for each lane the age of the oldest message and the messages refused, expired or dropped.
- [Animate a web page without slowing it down](../animate-a-web-page-without-slowing-it.md): Compares interaction delay and layout shift of real visitors with and without the animation.
- [Change a public API without breaking the programs that use it](../change-a-public-api-without-breaking-clients.md): Counts which old forms are still used, so that removal is not a guess.
- [Decide what to log, measure and raise an alarm for](../decide-what-to-log-measure-and-alert-on.md): Records numbers at short intervals, such as requests, failures and time needed. Charts and alarms use them.
- [Keep players in sync in a multiplayer game](../keep-players-in-sync.md): Records delay, corrections, lost messages, state differences, step time and bytes for each player.
- [Remove code, jobs, endpoints and columns that look unused](../remove-code-that-looks-unused.md): Counts the uses over a long time, when single log lines are too many or are deleted too early.
- [Roll out features gradually](../roll-out-features-gradually.md): Compares errors and response time between the old and the new way at each step.
- [Run models on your own or rented GPUs](../run-models-on-your-own-gpus.md): Records waiting time, time to the first output, memory for running requests, refusals and finished results.
- [Show a 3D scene in a web page and keep it light](../show-a-3d-scene-in-a-web-page.md): Reports quality level and frame time of real visitors.
- [Trace a request across services](../trace-a-request-across-services.md): Answers questions about totals, and shows how many spans were sent or lost.

## In a real project: rust-lang/crates.io
crates.io, the public package registry for Rust, with a web server and a background worker.

- What it does: The server counts active requests, login checks and database connections. The worker reports how many jobs wait and how old the oldest is. OpenTelemetry sends the numbers out at intervals.
- Limits: If sending cannot be set up, the program logs a warning and runs without metrics. That is kind to users, but an alert must notice missing numbers.
- Number and age of waiting jobs, with only priority and job name as labels. https://github.com/rust-lang/crates.io/blob/40f9c00b5b47/src/metrics/worker.rs#L56-L68
- Used and idle database connections, read each time the numbers are collected. https://github.com/rust-lang/crates.io/blob/40f9c00b5b47/src/metrics/shared.rs#L23-L47
- 2026-06-20 (commit): "keeps its last value instead of returning to zero" An empty queue was no longer reported, so the chart stayed at the old number. The code now writes zero. https://github.com/rust-lang/crates.io/commit/f9d7fe11951f
- 2026-12-17 (commit): "In production, individual counts took up to 200 seconds" Counting a large table for a metric was slow and delayed the other numbers. A small table that is kept up to date replaced it. https://github.com/rust-lang/crates.io/commit/854e7e19e108

## Problem
Users report that the site is slow, and nobody can say since when, for how many or what changed. Logs contain the answer, but counting millions of lines for each question is slow and expensive.

## How it works
The program keeps a few numbers in memory. A counter only goes up, such as requests. A gauge goes up and down, such as jobs that wait. A histogram counts values in ranges, such as response times. Labels split a number, for example by route and status. Every 15 to 60 seconds a collector reads them (Prometheus) or the program sends them (OpenTelemetry, StatsD), and a database stores them with the time. Dashboards and alerts ask this database. For a service, begin with traffic, errors, response time and how full it is. Google calls these the four golden signals.

## Fits when
- A service has users who notice when it is slow or down
- You want autoscaling, alerts or a canary release, which all need numbers

## Leave it out when
- A small application on a hosting platform. Use its built-in charts, an outside check of the address and an error tracker first
- You need details of single events or an exact count for billing; use logs or the database

## Costs
- A metric shows that something is wrong, but not for which user or why; you also need logs or traces
- A label with many values can overload the store or the budget
- Dashboards and alerts that nobody looks after become noise

## Often used together in the pages
[Structured Logging](structured-logging.md), [Bounded Queue](bounded-queue.md), [Lazy Activation](lazy-activation.md), [Expand-Contract Migration](expand-contract-migration.md), [Feature Toggle](feature-toggle.md), [Autoscaling](autoscaling.md)
