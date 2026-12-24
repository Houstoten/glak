# Process Supervision

Let a small parent start a process, notice when it ends, clean up after it, and restart it with a growing delay and a limit, so that it either comes back or is clearly shown as failed.

Also called: Supervisor, Process Manager, Automatic Restart with Backoff

## Seen in these pages
- [Let other people extend your product without breaking it](../extend-a-product-with-plugins.md): Notices that a plugin process died, cleans it up, and restarts it with a delay and a limit. Needed only when plugins run in their own process.
- [Run background work in a desktop app](../run-a-background-process-in-a-desktop-app.md): Restarts a dead part with a delay and a limit. Needed as soon as there is a second process.

## Problem
Processes die from bugs, memory limits and bad input. If nobody watches, a feature disappears silently until a person restarts it. A simple restart loop is not enough. When the cause is permanent, such as a wrong setting, it starts the process many times per second, fills the logs and hides the fault.

## How it works
One supervisor owns the process for its whole life. It starts it, waits for its exit, and records the reason. Before a restart it removes everything left of the old run. The wait grows with each failure in a row, with a random part and an upper limit. A run that stays up long enough resets the count. After too many short runs the supervisor stops trying and reports a failed state with the last reason; a person or a higher level decides what happens next. A requested stop is not a failure and never causes a restart, even during the wait. Restarting clears bad state in memory.

## Fits when
- A program starts long-running child processes, such as plugins, workers or language servers
- A service on one machine must come back after a crash

## Leave it out when
- systemd, Kubernetes or another platform already runs the process; set its restart options and let the process exit on fatal errors
- A one-time job; report its failure, or retry it from a task queue
- The process stops because its input is bad; reject or set aside that input first

## Costs
- Restarts can hide a bug that should be fixed, so they must be counted and shown
- Work in progress is lost or repeated at each crash
- Wrong limits either give up too soon or never give up

## Instead of it
- [Health Check](health-check.md): An outside system must know whether to send traffic.

## Often used together in the pages
[Process Isolation](process-isolation.md), [Timeout](timeout.md), [Lazy Activation](lazy-activation.md), [Plugin Architecture](plugin-architecture.md), [Finite State Machine](finite-state-machine.md), [Health Check](health-check.md)
