# Correlation ID Propagation

Thread a unique identifier through every service call, message, and log entry in a distributed transaction so the full request journey can be reconstructed from scattered telemetry.

Also called: Correlation Identifier, Request Correlation, Transaction ID Propagation, Conversation Identifier

## Seen in these pages
- [Put nothing, a proxy, an API gateway or a backend per frontend between clients and services](../choose-an-api-gateway-or-a-backend-per-frontend.md): Passes one request id through the entry and every service, because one more step makes errors harder to follow.
- [Decide what to log, measure and raise an alarm for](../decide-what-to-log-measure-and-alert-on.md): Gives every request and job an id and puts it in each log line, so that all lines of one failure can be found together.
- [Handle errors the same way in the whole application](../handle-errors-consistently.md): Gives the user a short id to quote, which support can find in the log.
- [Keep parallel jobs, their data and their costs apart](../keep-parallel-jobs-and-their-costs-apart.md): Carries the job id into logs and into work in other threads and processes.
- [Know when an item that passes through several services is finished](../know-when-an-item-is-finished-across-services.md): Carries the item id and run id in every message and log line.
- [Show who changed what, and undo it](../show-who-changed-what-and-undo-it.md): Gives all changes of one request or job the same id, so that they can be shown and undone together.
- [Trace a request across services](../trace-a-request-across-services.md): Carries the trace id, parent span id and sampling flag across every network call, thread and message.

## Problem
In distributed and microservices architectures a single user-facing operation may traverse many independently deployed services, each writing its own logs and metrics to separate stores. Without a shared identifier linking these disparate records, operators cannot reconstruct the end-to-end transaction flow.

## How it works
Generate a unique identifier at the earliest external entry point, typically the API gateway or edge proxy, using a UUID, CUID, or business-meaningful key. Inject this identifier into a well-known propagation slot: an HTTP header such as X-Correlation-ID or the W3C traceparent header, a message envelope property, or a gRPC metadata field.

## Fits when
- Microservices or service-oriented architectures where a single transaction traverses two or more independently deployed services
- Systems with centralized log aggregation that need request-level grouping across services
- Asynchronous messaging architectures where replies arrive out of order and must be matched to originating requests
- Organizations with multiple teams owning different services who need shared debugging context during incidents

## Leave it out when
- Monolithic applications where a single process call stack already provides natural request context
- Simple two-service architectures where request flow is obvious from timestamps alone
- Batch processing systems where job-level identifiers serve the same purpose more naturally
- Ultra-low-latency hot paths where even nanosecond-level header processing overhead is unacceptable

## Costs
- Requires consistent adoption across every service in the call chain because a single service that drops the header creates a blind spot in the trace
- Intermediaries such as message routers load balancers and legacy adapters may strip or rewrite correlation headers breaking the propagation chain
- Thread-local or MDC-based propagation breaks when crossing async boundaries including thread pools reactive streams and coroutines unless explicitly bridged
- Adds overhead to every request for ID generation header injection context extraction and log enrichment though the cost is typically sub-millisecond

## Instead of it
- [Distributed Tracing](distributed-tracing.md): You need to see where the time goes between services.

## Often used together in the pages
[Timeout](timeout.md), [Audit Log](audit-log.md), [Structured Logging](structured-logging.md), [Graceful Degradation](graceful-degradation.md), [Distributed Tracing](distributed-tracing.md), [Centralized Logging](centralized-logging.md)
