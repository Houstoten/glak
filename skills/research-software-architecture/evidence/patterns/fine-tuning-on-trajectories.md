# Fine-Tuning on Trajectories

Distill logged production agent or LLM trajectories into supervised fine-tuning data, training a smaller student model that matches the teacher on a narrow task at a fraction of the cost.

Also called: Trajectory Distillation, Production-Log Distillation, Capture-Then-Distill, Stored-Completion Fine-Tuning, LLM Distillation from Production Traffic, Agent Trajectory Training

## Problem
Teams ship LLM-backed features behind a large frontier model and immediately collide with two limits. Per-token inference cost dominates the unit economics on any high-volume path, and the round-trip latency makes interactive UX feel slow.

## How it works
Treat production traffic as a continuously growing, in-distribution training set. Wrap LLM and agent calls behind an instrumented client that durably records the full trajectory — input messages, system prompt, tool calls and their results, intermediate state, final completion, and an outcome signal — and route the resulting trajectory store into a capture-curate-distill pipeline.

## Fits when
- A high-volume LLM or agent feature already runs in production behind a frontier model and inference cost or latency is the primary pain
- The task is narrow and stable — a single intent, document type, tool surface, or workflow — so a small specialist can plausibly match the generalist
- A clean success signal exists or can be cheaply derived per request such as tool returning expected result, user accepting the output, downstream business metric, or a judge model passing the response
- Trajectory volume is sufficient — at least a few hundred successful rollouts per training cycle, scaling into tens of thousands for production-quality classification or extraction

## Leave it out when
- The task is broad or open-ended and a smaller specialist will not match the teacher's generalization across the long tail of inputs
- Production traffic is too low to assemble a representative dataset within a useful timeframe and there is no feasible synthetic trajectory bootstrap
- Captured traffic contains regulated data such as PHI or payment data and the team cannot meet retention, redaction, or residency requirements for the trajectory store
- The teacher model itself is unreliable on the task — the student cannot exceed the teacher's ceiling, so it will inherit the same failure modes at lower quality

## Costs
- Student quality is bounded above by the teacher; bugs in the production prompt, tool layer, or grounding pipeline get encoded into the student's weights and become harder to remove than they were to ship
- Naive capture pollutes the dataset with failed runs, hallucinated tool calls, and edge-case detours, so success filtering is mandatory and adds an operational curation cost
- Logging full prompts and completions builds a sensitive data store containing PII, secrets, and customer content, raising retention, residency, redaction, and breach-blast-radius concerns
- Distribution drift silently degrades the student over time as user behavior shifts away from the captured snapshot, forcing periodic recapture and retrain cycles
