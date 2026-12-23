# Trace Sampling

Keep only some traces to limit cost, but decide once per trace and make every service follow, so that each kept trace is complete.

Also called: Head Sampling, Tail Sampling, Parent-Based Sampling

## Seen in these pages
- [Decide what to log, measure and raise an alarm for](../decide-what-to-log-measure-and-alert-on.md): Keeps only some of the traces to limit the cost. Counts and alarms must come from numbers that include every request.
- [Trace a request across services](../trace-a-request-across-services.md): Decides at the first service whether to keep a trace. Later services follow that decision. Needed at volume. OpenTelemetry keeps every trace by default, which is fine for a small application.

## Problem
Recording every request at high traffic costs CPU, network and storage, and most traces show the same healthy path. If each service decides alone, kept traces have holes. At 10 percent in each of three services, only 1 in 1,000 requests is recorded by all three.

## How it works
Decide at the first service that you control, before the work starts. Calculate the choice from the random trace id, and send it with the context as the sampled flag. Every later service, thread and message follows it, "no" as well as "yes", and an unsampled request still passes on its trace id. This is head sampling. It is cheap but cannot know that a request will fail or be slow. If you must keep all errors and slow requests, use tail sampling: services send every span to collectors, which hold a trace for some seconds and then decide.

## Fits when
- Trace volume costs too much or slows the services
- Most traffic is similar, and a part of it shows the pattern

## Leave it out when
- Traffic is low, such as tens of small traces per second or fewer; keep everything
- Only totals are needed; use metrics
- Every request must be recorded for law, billing or security; use audit-log

## Costs
- A given request, for example from a support ticket, is probably not recorded
- Counts taken directly from sampled traces are wrong
- Tail sampling adds a stateful service that needs scaling and monitoring

## Needs
- [Distributed Tracing](distributed-tracing.md): Provide end-to-end visibility into request flow across service boundaries by propagating trace context and recording span timing through every hop.
- [Correlation ID Propagation](correlation-id-propagation.md): Thread a unique identifier through every service call, message, and log entry in a distributed transaction so the full request journey can be reconstructed from scattered telemetry.

## Often used together in the pages
[Correlation ID Propagation](correlation-id-propagation.md), [Distributed Tracing](distributed-tracing.md), [Centralized Logging](centralized-logging.md), [Metrics Collection](metrics-collection.md), [OpenTelemetry Instrumentation](opentelemetry.md), [Structured Logging](structured-logging.md)
