# Distributed Tracing

Provide end-to-end visibility into request flow across service boundaries by propagating trace context and recording span timing through every hop.

Also called: Distributed Request Tracing, End-to-End Tracing, Request Flow Tracing

## Seen in these pages
- [Decide what to log, measure and raise an alarm for](../decide-what-to-log-measure-and-alert-on.md): Shows where the time went when a request passes through several services or many database calls.
- [Find out why a page or query is slow and cut database calls](../find-and-fix-slow-queries.md): Shows for real requests how much time went to each query, so you fix the part that costs most.
- [Talk with a voice assistant in real time](../talk-with-a-voice-assistant-in-real-time.md): Records the time of each stage for each turn, so that you can see where the delay comes from.
- [Trace a request across services](../trace-a-request-across-services.md): Records each unit of work as a span with a trace id, a parent, a start, an end and a result.

## Problem
In distributed architectures a single user request can traverse dozens of independently deployed services, each producing its own logs and metrics.

## How it works
Instrument services to participate in a trace propagation protocol. Model each request journey as a trace — a directed acyclic graph of spans — where the trace carries a globally unique 128-bit identifier and each span represents a discrete unit of work (HTTP handler, database query, message publish) with its own identifier, start and end timestamps, attributes, events, and a reference to its parent span.

## Fits when
- Microservices or service-oriented architectures where a single request traverses three or more services
- Systems experiencing latency issues that cannot be diagnosed from individual service metrics alone
- Organizations with multiple teams owning different services who need shared debugging context
- Production environments where reproducing issues locally is impractical due to distributed state

## Leave it out when
- Monolithic applications where standard profiling and APM tools provide better value with less overhead
- Simple two-service architectures where request flow is obvious and centralized logging suffices
- Batch processing systems where individual request tracing is less meaningful than job-level monitoring
- Extremely latency-sensitive hot paths where even microsecond per-span overhead is unacceptable

## Costs
- Requires deploying and operating trace collection, storage, and visualization infrastructure which is non-trivial at scale
- Adds CPU, memory, and network overhead for span creation, attribute recording, and context propagation on every instrumented request
- Head-based sampling discards potentially valuable error traces while tail-based sampling requires buffering all spans increasing infrastructure complexity
- Middleware, load balancers, legacy services, or message queues that do not propagate trace headers create broken traces with orphaned spans

## Instead of it
- [Correlation ID Propagation](correlation-id-propagation.md): Finding all log lines of one request is enough.

## Needs
- [Correlation ID Propagation](correlation-id-propagation.md): The parts of a trace are joined by an id that travels with each call.
- [Trace Sampling](trace-sampling.md): Keeping every trace is too expensive under load.

## Often used together in the pages
[Timeout](timeout.md), [Correlation ID Propagation](correlation-id-propagation.md), [Centralized Logging](centralized-logging.md), [Metrics Collection](metrics-collection.md), [OpenTelemetry Instrumentation](opentelemetry.md), [Structured Logging](structured-logging.md)
