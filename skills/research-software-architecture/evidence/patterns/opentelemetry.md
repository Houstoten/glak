# OpenTelemetry Instrumentation

Instrument applications with the vendor-neutral OpenTelemetry framework to emit correlated traces, metrics, and logs through a unified pipeline decoupled from backend storage.

Also called: OTel Instrumentation, OpenTelemetry Observability, Unified Telemetry Instrumentation, OTel SDK Integration

## Seen in these pages
- [Decide what to log, measure and raise an alarm for](../decide-what-to-log-measure-and-alert-on.md): Gives common names and one way to send logs, numbers and traces, so that changing the monitoring service does not mean changing all the code.
- [Trace a request across services](../trace-a-request-across-services.md): Provides standard headers, span fields and export format, so different languages and vendors fit together.

## Problem
Distributed systems generate telemetry data across dozens of services, each using different libraries, formats, and export targets. Traces flow to one vendor, metrics to another, and logs to a third — each with its own SDK, wire protocol, and semantic model.

## How it works
Adopt OpenTelemetry as the single instrumentation layer for all telemetry signals. At application startup, initialize a TracerProvider, MeterProvider, and LoggerProvider configured with resource attributes (service name, version, deployment environment) that identify the emitting service. Register auto- instrumentation packages for known frameworks (HTTP servers, database drivers, message brokers, gRPC clients) to capture baseline spans, metrics, and log context without code changes.

## Fits when
- Microservices or distributed architectures where requests traverse three or more independently deployed services
- Organizations that need vendor-neutral telemetry to avoid lock-in or to export to multiple backends simultaneously
- Polyglot environments where consistent observability across languages requires a shared instrumentation standard
- Teams investing in full-stack observability correlating traces, metrics, and logs for production debugging

## Leave it out when
- Single-service applications where a lightweight metrics library and log file suffice for debugging
- Prototypes or hackathon projects where observability infrastructure overhead is unjustified
- Extremely latency-sensitive hot paths where even microsecond-level span creation overhead is unacceptable
- Embedded or resource-constrained environments where SDK memory footprint is prohibitive

## Costs
- SDK initialization, Collector deployment, sampling configuration, and semantic convention adherence create significant initial setup complexity
- Auto-instrumentation agents add memory overhead of 50 to 100 MB and 1 to 3 percent latency overhead particularly in Java and Python runtimes
- Three provider types (tracer, meter, logger) each with their own processors and exporters multiply configuration surface area
- Tail-based sampling in the Collector requires buffering complete traces before making a decision increasing memory consumption and delaying export

## Special form of
- [Distributed Tracing](distributed-tracing.md): It is the common open format and library set for traces, measurements and logs.

## Often used together in the pages
[Correlation ID Propagation](correlation-id-propagation.md), [Distributed Tracing](distributed-tracing.md), [Centralized Logging](centralized-logging.md), [Metrics Collection](metrics-collection.md), [Structured Logging](structured-logging.md), [Trace Sampling](trace-sampling.md)
