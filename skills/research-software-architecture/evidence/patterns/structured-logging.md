# Structured Logging

Emit log events as machine-parsable key-value records with a consistent schema, enabling automated indexing, querying, correlation, and aggregation across distributed services.

Also called: Semantic Logging, JSON Logging, Machine-Readable Logging, Key-Value Logging

## Seen in these pages
- [Change a public API without breaking the programs that use it](../change-a-public-api-without-breaking-clients.md): Records which client still uses which deprecated form. A metric with the same labels also works. The removal decision needs these numbers.
- [Decide what to log, measure and raise an alarm for](../decide-what-to-log-measure-and-alert-on.md): Writes each event with named fields such as route, status, duration and version, so that you can filter and count, not only read.
- [Handle errors the same way in the whole application](../handle-errors-consistently.md): Needed when you search logs by request or user. A small application can use plain text. Writes one entry for each unexpected failure, with the original error, the request id and the place, but without passwords or personal data.
- [Remove code, jobs, endpoints and columns that look unused](../remove-code-that-looks-unused.md): Records each use of the suspected entry point with the caller, so silence can be measured and a late user can be named.
- [Roll out features gradually](../roll-out-features-gradually.md): Records which flags a request saw and their values, so errors can be compared between the two groups.
- [Store secrets outside the code and change them without downtime](../store-and-rotate-secrets.md): Gives one place to remove secrets from logs, traces and error reports before they leave the process.
- [Trace a request across services](../trace-a-request-across-services.md): Adds the trace id to log lines, so you can move from a log to its trace and back.

## Problem
Traditional text-based logging produces free-form strings optimized for human reading.

## How it works
Replace free-form text logging with structured records emitted as JSON objects (or logfmt key-value pairs). Each log entry contains well-defined fields: timestamp in ISO 8601 UTC, severity level, service name, message template with named placeholders, correlation ID, and domain-specific context attributes. A structured logging library (Pino, structlog, Serilog, slog) handles serialization, context propagation through async boundaries, and output formatting — separating the human-readable message from the machine-indexed metadata.

## Fits when
- Microservices or distributed architectures where requests traverse multiple service boundaries
- Production systems requiring centralized log aggregation querying and alerting
- Services exceeding ten thousand daily requests where manual log inspection is infeasible
- Organizations investing in observability maturity integrating logs with metrics and distributed traces

## Leave it out when
- Simple CLI tools or one-off scripts where console output suffices for debugging
- Single-developer prototypes with no aggregation infrastructure
- Embedded or resource-constrained environments where JSON serialization overhead is prohibitive
- Systems with extreme storage constraints and no centralized log management platform

## Costs
- JSON encoding increases log volume approximately 1.5x to 2x compared to equivalent plain-text messages increasing storage and bandwidth costs
- Synchronous JSON serialization adds 0.1 to 0.5 milliseconds per log entry without asynchronous buffering optimization
- Requires organizational discipline for consistent field naming conventions across teams and languages
- Raw JSON output is not human-readable without a pretty-printing tool or log viewer making local development noisier

## Instead of it
- [Audit Log](audit-log.md): The record is evidence: it must be complete, protected and kept for a set time.

## Needs
- [Correlation ID Propagation](correlation-id-propagation.md): Lines of one request can only be joined by a shared id.

## Often used together in the pages
[Metrics Collection](metrics-collection.md), [Expand-Contract Migration](expand-contract-migration.md), [Feature Toggle](feature-toggle.md), [Correlation ID Propagation](correlation-id-propagation.md), [Audit Log](audit-log.md), [API Versioning](api-versioning.md)
