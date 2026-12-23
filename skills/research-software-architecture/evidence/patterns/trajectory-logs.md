# Trajectory Logs

Capture every step of an agent run as a structured, queryable, replayable artifact that drives debugging, evaluation, and downstream model training from a single instrumentation pass.

Also called: Agent Trajectories, Agent Trace Capture, GenAI Tracing, Agent Run Recording, Production Trace Replay, Trajectory Tracing

## Seen in these pages
- [Find out whether a prompt or model change makes the answers better](../test-the-quality-of-model-answers.md): Keeps the steps and tool calls of a run, so that a person can see why it failed.

## In a real project: SWE-agent/SWE-agent
SWE-agent, an agent that repairs problems in code repositories.

- What it does: Each run is saved as one file with every step: the exact input of the model, its answer, the action, the result and the time. A command can run the saved actions again without a model, for debugging and for making examples.
- Limits: It is a JSON file per run, not a searchable store with shared trace ids. It keeps full texts, so secrets and private code can end up in it.
- The fields that are saved for each step. https://github.com/SWE-agent/SWE-agent/blob/3ea751c087f3/sweagent/agent/agents.py#L1220-L1233
- What replay does and what it is for. https://github.com/SWE-agent/SWE-agent/blob/3ea751c087f3/sweagent/run/run_replay.py#L5-L11
- 2026-10-20 (pull request, still open): "The recorded actions then execute wherever the file says they should" A log that can be run again is also a program. The author warns about files from strangers. The change was still open when we checked. https://github.com/SWE-agent/SWE-agent/pull/1613
- 2026-11-14 (issue): "A failed save can destroy the previous complete `.traj` checkpoint." The file is written in place. Write a new file first and then rename it. The issue was open when we checked. https://github.com/SWE-agent/SWE-agent/issues/1639

## Problem
Agents built on language models are non-deterministic, multi-step, and opaque from the outside. A single user request can fan out into a tree of prompt completions, tool invocations, retrieval calls, intermediate reasoning passes, and silent retries that finally collapse into one response.

## How it works
Instrument every agent run to emit a hierarchical trace where a top-level invoke_agent span owns child spans for each LLM completion, tool invocation, retrieval call, and nested sub-agent. Each span records vendor-neutral attributes following the OpenTelemetry GenAI semantic conventions — request model, input and output messages, token usage, finish reasons, tool names, tool call IDs, and structured arguments — together with the session, user, and feature tags needed for downstream filtering.

## Fits when
- Production agents that take more than one step per request, combining tool calls, retrieval, or sub-agent delegation where failures cannot be reconstructed from a single response payload
- Systems where reproducing user-reported failures requires the full conversation context, tool outputs, and intermediate reasoning that were never visible to the user
- Teams planning to distill, fine-tune, or reinforcement-learn a smaller or cheaper model from served production traffic rather than synthetic benchmarks
- Regulated or audit-sensitive deployments demanding traceability and rationale for every automated agent decision over a multi-year retention window

## Leave it out when
- Single-turn classification or extraction services with no tool use or retrieval, where a simple request and response log line carries everything needed for debugging
- Strict zero-content environments where no opt-in content capture is permissible and the residual attribute-only trace would not justify the operational overhead
- Latency-bound paths where even asynchronous span emission and exporter back-pressure would breach hard real-time service-level objectives
- Throwaway prototypes and one-off experiments that will not be debugged, evaluated, or used as a training data source

## Costs
- Captured prompt bodies and tool arguments can leak personally identifiable information, secrets, and proprietary document contents if content recording is enabled without redaction or scrubbing rules
- Storage explosion as a single agent run can emit dozens of spans containing multi-kilobyte payloads, pushing production trajectory stores into terabyte ranges within weeks at moderate traffic
- Per-call instrumentation overhead adds latency on the hot path through span creation, attribute serialization, and exporter contention, even when export itself is asynchronous
- Cardinality blowup in downstream metrics backends when per-trace attributes such as session id, user id, or trace id are projected onto metric labels without aggregation

## Instead of it
- [Audit Log](audit-log.md): Take it when you must prove who did what. It keeps fewer details for longer.

## Needs
- [OpenTelemetry Instrumentation](opentelemetry.md): Instrument applications with the vendor-neutral OpenTelemetry framework to emit correlated traces, metrics, and logs through a unified pipeline decoupled from backend storage.

## Special form of
- [Structured Logging](structured-logging.md): It is a structured log with one entry per step of an agent.
- [Distributed Tracing](distributed-tracing.md): Provide end-to-end visibility into request flow across service boundaries by propagating trace context and recording span timing through every hop.

## Often used together in the pages
[Agent Evaluation](agent-evaluation.md), [Dataset Tiering](dataset-tiering.md), [Human-in-the-Loop (Approval Gate)](human-in-the-loop.md), [LLM as Judge](llm-as-judge.md), [Production Regression Detection](production-regression-detection.md), [Prompt Versioning](prompt-versioning.md)
