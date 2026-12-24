# Trace a request across services

Follow one request through every service, thread and queue it touches, to see where time went and where it failed. Do this without slowing or breaking the request itself.

## In short

**Usual way:** With one or two services, most teams search logs by a request id. In our judgement that is enough for them. Teams that add tracing usually install OpenTelemetry libraries and send the data to a tracing product; they do not write headers, buffers or exports. The library records every trace by default, so sampling becomes important only when volume or cost grows.

**Simpler option:** Create a request id at the edge, pass it in a header on every outgoing call, and put it in every log line. Search the logs by that id. Move to spans when you need timing and parent-child structure. When you do, use OpenTelemetry with the ready instrumentation for your framework. Do not build your own.

**Too much when:** There is one application and one database. A request id in the logs and a profiler are enough. You only need totals, such as error rate. Use metrics.

**Traps:**
- **Every sampled hop of one trace has the same trace id and the correct parent.** Without correlation-id-propagation at one hop, the trace splits in two. The user sees a fast request with an unexplained gap, and an unrelated trace elsewhere.
- **The decision to sample covers the whole trace. Spans can still be lost later through a full buffer, a failed export or a crash, and drops are counted.** Without trace-sampling that follows the parent, each service rolls its own dice. At 10 percent over three services, only 1 in 1,000 requests gives a complete trace.
- **A slow or dead trace collector never slows or fails a user request.** Without bounded-queue and background export, spans pile up until the process runs out of memory, or requests wait for the collector.
- **One request's context never leaks into another.** Without correlation-id-propagation that also clears context, a reused thread adds one user's work to another user's trace.

**Try first:** Send one sampled request through three services, a thread pool and a queue. Expect: One trace id, one root span, and each span's parent exists.

**Sources:**
- Grafana Labs Observability Survey 2026: "half are using it for traces, and 48% are using it for logs" https://grafana.com/observability-survey/2026/
- Gearset, a tool for releasing Salesforce changes. Talk with transcript, 2026: Queue metrics told them that something was wrong but not why, and searching logs sometimes cost hours. OpenTelemetry followed HTTP calls by itself. At queues the trace broke, and they had to open three or four traces for one job. A small shared layer that adds the trace ID to each message fixed it. https://infoq.com/presentations/opentelemetry-queue-observability
- envoyproxy/envoy: A valid incoming header becomes the parent. A malformed one is never trusted. https://github.com/envoyproxy/envoy/blob/016f3419e654/source/extensions/tracers/opentelemetry/opentelemetry_tracer_impl.cc#L286-L308
- apache/skywalking-java: A valid incoming header skips the local sampling limit. The request can still be ignored if the collector is disconnected or its name has an ignored suffix. https://github.com/apache/skywalking-java/blob/6681388a02ec/apm-sniffer/apm-agent-core/src/main/java/org/apache/skywalking/apm/agent/core/context/ContextManager.java#L106-L121

## Fits when
- One user action crosses several services, and logs from each do not show the whole story.
- You need to know which hop made a request slow.
- Calls continue on other threads or through a message queue, where a stack trace ends.

## Too much when
- There is one application and one database. A request id in the logs and a profiler are enough.
- You only need totals, such as error rate. Use metrics.
- You need a complete record for billing or compliance. Traces are sampled and may be dropped, so use audit-log.

## Simpler option
Create a request id at the edge, pass it in a header on every outgoing call, and put it in every log line. Search the logs by that id. Move to spans when you need timing and parent-child structure. When you do, use OpenTelemetry with the ready instrumentation for your framework. Do not build your own.

## What most teams do
With one or two services, most teams search logs by a request id. In our judgement that is enough for them. Teams that add tracing usually install OpenTelemetry libraries and send the data to a tracing product; they do not write headers, buffers or exports. The library records every trace by default, so sampling becomes important only when volume or cost grows.

**The examples below:** Both examples make tracing tools and do not just use them. Envoy is a proxy, and SkyWalking has its own agent and header. Use their problems as things to test, and use a ready library in your own application.
- Grafana Labs Observability Survey 2026 (survey): "half are using it for traces, and 48% are using it for logs" In 2026, half of the respondents used OpenTelemetry for traces. The survey is by a seller and reaches people who already care about this topic, so the real share is probably lower. https://grafana.com/observability-survey/2026/
- OpenTelemetry documentation, SDK configuration (official docs): "Default value: parentbased_always_on" By default the library follows the caller's decision and otherwise records everything. https://opentelemetry.io/docs/languages/sdk-configuration/general/

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Gearset, a tool for releasing Salesforce changes. Talk with transcript, 2026:** Queue metrics told them that something was wrong but not why, and searching logs sometimes cost hours. OpenTelemetry followed HTTP calls by itself. At queues the trace broke, and they had to open three or four traces for one job. A small shared layer that adds the trace ID to each message fixed it. "when it came to following traces through queues, things weren't quite so plug and play" **For you:** Use the ready instrumentation for HTTP, and test each queue separately. Put the sending and reading of the trace ID in one shared place for all queues. https://infoq.com/presentations/opentelemetry-queue-observability
- **Slack, a team chat product, 2020:** Existing tools did not fit their mobile apps and scripts, and did not let them query the raw data. They built their own simple span format and stored it where SQL can read it. They trace 1% of client requests, and 100% for some services with little traffic. "Traces have become one of the primary ways to triage and fix performance issues at Slack." **For you:** Copy the sampling idea and the wish to query traces, not the self-built system. OpenTelemetry has since become the usual choice, and a team of 50 should not write its own. https://slack.engineering/tracing-at-slack-thinking-in-causal-graphs/

Not found: A company that removed tracing or found that nobody used it. We found opinions and advice, but no case that we could open and check.

## Patterns in it
- [Distributed Tracing](patterns/distributed-tracing.md): Records each unit of work as a span with a trace id, a parent, a start, an end and a result.
- [Correlation ID Propagation](patterns/correlation-id-propagation.md): Carries the trace id, parent span id and sampling flag across every network call, thread and message.
- [Trace Sampling](patterns/trace-sampling.md) (optional): Decides at the first service whether to keep a trace. Later services follow that decision. Needed at volume. OpenTelemetry keeps every trace by default, which is fine for a small application.
- [Bounded Queue](patterns/bounded-queue.md) (optional): Holds finished spans in limited memory until export, and drops them when it is full. The export part of OpenTelemetry already has one. Build it only in your own exporter.
- [Middleware](patterns/middleware.md): Reads and writes the trace headers in one shared place for each protocol, not in each handler.
- [Timeout](patterns/timeout.md): Ends an export that gets no answer, so a silent collector does not hold memory or the sender.
- [Request Batching](patterns/request-batching.md) (optional): Sends spans in groups by size or time, to reduce export cost.
- [Structured Logging](patterns/structured-logging.md) (optional): Adds the trace id to log lines, so you can move from a log to its trace and back.
- [OpenTelemetry Instrumentation](patterns/opentelemetry.md) (optional): Provides standard headers, span fields and export format, so different languages and vendors fit together.
- [Graceful Shutdown](patterns/graceful-shutdown.md) (optional): Sends the spans still in the buffer, within a time limit, before a planned exit.
- [Centralized Logging](patterns/centralized-logging.md): Is the simple first step. Put a request id in every line and search all services by it.
- [Metrics Collection](patterns/metrics-collection.md): Answers questions about totals, and shows how many spans were sent or lost.

## Related pages
- [Decide what to log, measure and raise an alarm for](decide-what-to-log-measure-and-alert-on.md)
- [Find out why a page or query is slow and cut database calls](find-and-fix-slow-queries.md)
- [Talk with a voice assistant in real time](talk-with-a-voice-assistant-in-real-time.md)
- [Handle errors the same way in the whole application](handle-errors-consistently.md)

## How it fits together
Our summary, not evidence.
1. On an incoming request, read the trace header and validate it. Treat it as untrusted input.
2. If it is valid, continue that trace. Follow its sampling decision only from callers you trust. At the public edge, decide again, so outsiders cannot force tracing on. If it is absent, create a trace id and decide on sampling once.
3. A decision at the start cannot know that a request will fail. If you must keep all errors or slow requests, let a collector decide after the trace is complete. All spans must then be sent to it and held in memory for a while.
4. Start a server span and store it in the request's context.
5. Do not put passwords, tokens or personal data into span names, fields or headers. Many people can read traces, and headers also reach outside services. Remove the trace headers from calls to companies that do not need them.
6. When work moves to another thread or task, copy the context to it and clear it afterwards.
7. Before each outgoing call or message, start a client span and write its ids and the sampling flag into the headers.
8. Write the headers even when the trace is not sampled, so the next service does not start its own.
9. End every span on success, error, timeout and cancellation. Record the result.
10. Put sampled spans in a bounded buffer. Count exports still in progress against the limit. If it is full, drop spans and count the loss. Never wait.
11. Export in the background with a time limit. Report sent, failed and dropped spans as metrics.
12. On a planned stop, send what is left in the buffer within a time limit. A crash loses it.

## What must stay true
- **Every sampled hop of one trace has the same trace id and the correct parent.** Without correlation-id-propagation at one hop, the trace splits in two. The user sees a fast request with an unexplained gap, and an unrelated trace elsewhere.
- **The decision to sample covers the whole trace. Spans can still be lost later through a full buffer, a failed export or a crash, and drops are counted.** Without trace-sampling that follows the parent, each service rolls its own dice. At 10 percent over three services, only 1 in 1,000 requests gives a complete trace.
- **A slow or dead trace collector never slows or fails a user request.** Without bounded-queue and background export, spans pile up until the process runs out of memory, or requests wait for the collector.
- **One request's context never leaks into another.** Without correlation-id-propagation that also clears context, a reused thread adds one user's work to another user's trace.
- **No route or client is forgotten.** Without middleware, a new endpoint or client that skips the headers silently cuts the trace, and nobody notices until an incident.
- **Every span ends, including on failure, unless the process itself crashes.** Without distributed-tracing spans closed on every exit path, failed and timed-out requests, the ones you need most, are missing.

## Tests worth having
- **Whole path:** Send one sampled request through three services, a thread pool and a queue. Expect: One trace id, one root span, and each span's parent exists.
- **Unsampled parent:** From a trusted caller, send a request whose header says "not sampled" to a service that would otherwise sample everything. Expect: The service exports nothing and passes on the same trace id with "not sampled".
- **Collector down:** Block the collector for ten minutes at peak load. Expect: Request latency and errors do not change, memory stays bounded, and the dropped-span count rises.
- **Slow collector:** Make the collector accept connections but never reply. Expect: Exports end at their time limit, and spans are dropped without delaying requests.
- **Malformed header:** Send headers with the wrong length, bad characters, all-zero ids and very long state. Expect: Requests succeed. The bad value is not used as a parent.
- **Thread reuse:** Run two requests one after the other on a pool with one thread, the first ending with an exception. Expect: No span from the second request appears in the first trace.

## envoyproxy/envoy
Envoy, a proxy used at the edge and between services. The code is its OpenTelemetry tracer, which joins or starts a trace for each request. License: Apache-2.0.

**Limits of this example:** Envoy's own sampling decision can switch off a trace that the caller had sampled. Envoy then tells the next service "not sampled", so the trace stops there. If the parent header is malformed and no other accepted format is valid, it does not trace the request at all. The span limit (1,024 per worker by default) covers only spans waiting to be sent. Spans are flushed every 5 by default, so that limit is not normally reached, and exports in progress are not counted against it. Memory with a slow collector then depends on the export timeout, and a gRPC export has none unless you configure it. The tracer does not resend failed batches. The "sent" counter goes up before the result is known, and a failed gRPC export appears only in debug logs. The application behind the proxy must copy the headers to its own outgoing calls. Envoy cannot do that.

**Code and documents:**
- A valid incoming header becomes the parent. A malformed one is never trusted. https://github.com/envoyproxy/envoy/blob/016f3419e654/source/extensions/tracers/opentelemetry/opentelemetry_tracer_impl.cc#L286-L308
- The new span keeps the trace id, records the caller as its parent, and copies the caller's decision unless a sampler is configured. The calling code can afterwards switch sampling off, but not on. https://github.com/envoyproxy/envoy/blob/016f3419e654/source/extensions/tracers/opentelemetry/tracer.cc#L484-L505
- The outgoing header carries the trace id, this span's id and the sampling flag, including when the flag is "not sampled". https://github.com/envoyproxy/envoy/blob/016f3419e654/source/extensions/tracers/opentelemetry/tracer.cc#L163-L182
- A full buffer drops the newest span, counts it and flushes. With default settings the flush at 5 spans happens long before the limit. https://github.com/envoyproxy/envoy/blob/016f3419e654/source/extensions/tracers/opentelemetry/tracer.cc#L425-L443
- When an export cannot be started, the spans are counted as failed and the buffer is cleared anyway. The gRPC exporter always reports a successful start, so its failures are not counted here. https://github.com/envoyproxy/envoy/blob/016f3419e654/source/extensions/tracers/opentelemetry/tracer.cc#L411-L423

**What the authors wrote** (the part after the quote is our reading):
- 2022-06-22 (commit): "add OpenTelemetry tracer extension for exporting OTLP traces" First version. Its pull request lists header parsing, buffering and basic counters as the starting set. https://github.com/envoyproxy/envoy/commit/f7a8db059992
- 2022-07-11 (commit): "Only export OTLP trace span when sampled" The first version exported every finished span. Three weeks later the sampling flag was applied at export as well. https://github.com/envoyproxy/envoy/commit/d3fbd8907ea1
- 2024-08-15 (issue): "envoy still exports spans based on sample flag in parent context" An operator had set client sampling to zero, yet callers could still turn tracing on through their header. This shows the tension between trusting the parent and limiting cost. https://github.com/envoyproxy/envoy/issues/35721
- 2025-07-02 (commit): "Avoid trace span buffer becoming too large" The pull request points to a memory profile and says slow sending may be the cause. The authors added a limit on waiting spans. It does not cover exports already in progress, so we cannot tell whether it cured the reported growth. https://github.com/envoyproxy/envoy/commit/6baa92cce58a
- 2026-06-24 (commit): "Previously this was ignored and the parent sampling status was taken no matter the internal decision." The fix for the 2024 issue. Local policy can now switch tracing off but not on. We read this as choosing cost control over complete traces. https://github.com/envoyproxy/envoy/commit/d8aba31ca29d
- 2026-12-16 (pull request, merged): "configured timeouts had no effect" The gRPC exporter had ignored the time limit that operators set. With one of the two gRPC clients, an export to a silent collector could wait forever. The setting now works, but without a setting there is still no limit. https://github.com/envoyproxy/envoy/pull/50216

## apache/skywalking-java
The Java agent of Apache SkyWalking, a monitoring system. It is loaded into production Java services and traces them without code changes. License: Apache-2.0.

**Limits of this example:** It uses its own "sw8" header. An unsampled service has no trace context to send, only an empty "sw8" value, so the next service makes its own decision and may record a trace that starts in the middle. Sampling is a count per three seconds, off by default. Dropped segments appear only in debug logs in this class. By default, tracing pauses while the collector is disconnected.

**Code and documents:**
- A valid incoming header skips the local sampling limit. The request can still be ignored if the collector is disconnected or its name has an ignored suffix. https://github.com/apache/skywalking-java/blob/6681388a02ec/apm-sniffer/apm-agent-core/src/main/java/org/apache/skywalking/apm/agent/core/context/ContextManager.java#L106-L121
- Before a remote call, the trace id, the segment and the span id are written to the carrier that becomes the header. https://github.com/apache/skywalking-java/blob/6681388a02ec/apm-sniffer/apm-agent-core/src/main/java/org/apache/skywalking/apm/agent/core/context/TracingContext.java#L162-L183
- On another thread, a snapshot from an ignored parent makes the new context ignored too. https://github.com/apache/skywalking-java/blob/6681388a02ec/apm-sniffer/apm-agent-core/src/main/java/org/apache/skywalking/apm/agent/core/context/ContextManager.java#L163-L177
- The gap described above. An ignored request passes on only correlation data, with no trace id and no "not sampled" flag. https://github.com/apache/skywalking-java/blob/6681388a02ec/apm-sniffer/apm-agent-core/src/main/java/org/apache/skywalking/apm/agent/core/context/IgnoredTracerContext.java#L58-L66
- The application thread only offers the segment to a buffer. If the buffer refuses it, the segment is dropped and the request goes on. https://github.com/apache/skywalking-java/blob/6681388a02ec/apm-sniffer/apm-agent-core/src/main/java/org/apache/skywalking/apm/agent/core/remote/TraceSegmentServiceClient.java#L168-L178

**What the authors wrote** (the part after the quote is our reading):
- 2018-06-10 (commit): "to avoid OOM when collector is overloaded" The sender stopped waiting for a fixed time and now waits for the collector's reply before sending more. We read this as letting the bounded buffer absorb and drop the excess. Earlier history was moved in with a package rename in December 2017. https://github.com/apache/skywalking-java/commit/1b83b34401be
- 2019-07-03 (commit): "Set up 10 seconds deadline after gRPC client sending" Waiting for a reply needs a limit. Our interpretation is that without it, a silent collector could hold the sender forever. https://github.com/apache/skywalking-java/commit/01b963c1098b
- 2020-08-28 (commit): "Fix sampling and Kafka reporter conflicting." The change also removed a second sampling check, made when a segment with one span and no parent finished. We read this as moving to one decision, made at the start. https://github.com/apache/skywalking-java/commit/ca5e576c0466
- 2024-05-17 (commit): "IgnoredTracerContext can propagate the unsampled flag into the following tracing context through the invalid snapshot." Work handed to another thread used to start a new trace even when its parent was ignored. The "no" decision now travels between threads as well. https://github.com/apache/skywalking-java/commit/b608d74c158f

## Lessons
- Propagate the "no" as carefully as the "yes". SkyWalking added this between threads in 2024 and still sends no "not sampled" flag between services.
- Decide what wins when the caller's sampling choice and your own policy disagree. Envoy changed its answer after a user report.
- Apply the sampling decision at export too. Envoy's first version exported everything.
- Limit the span buffer from the start, and count exports in progress. Both projects changed their export code out of concern for memory, and Envoy's limit still covers only waiting spans.
- Give exports a deadline, test it with a collector that never answers, and accept losing spans. Envoy's gRPC exporter ignored its configured limit until December 2026. Neither exporter shown here retries a lost batch.
- A proxy or agent cannot connect calls inside an application that drops the context. Test the whole path.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/trace-a-request-across-services/
