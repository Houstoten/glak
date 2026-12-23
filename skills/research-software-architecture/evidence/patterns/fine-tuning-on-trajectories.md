# Fine-Tuning on Trajectories

Distill logged production agent or LLM trajectories into supervised fine-tuning data, training a smaller student model that matches the teacher on a narrow task at a fraction of the cost.

Also called: Trajectory Distillation, Production-Log Distillation, Capture-Then-Distill, Stored-Completion Fine-Tuning, LLM Distillation from Production Traffic, Agent Trajectory Training

## In a real project: NousResearch/hermes-agent
Hermes Agent, an open-source agent from Nous Research, a lab that trains language models.

- What it does: A batch program runs the agent on many tasks and saves each full run with its tool calls as training data. It leaves out runs without reasoning, broken lines and runs with tool names that do not exist, and it hides secrets.
- Limits: These files prepare the data and do not train the model. A run with valid tool names can still have a wrong result, so you also need a check of success.
- Runs without reasoning are not used for training. https://github.com/NousResearch/hermes-agent/blob/383114b6842b/batch_runner.py#L341-L355
- The last filter, when all files are joined. https://github.com/NousResearch/hermes-agent/blob/383114b6842b/batch_runner.py#L717-L722
- 2026-11-14 (commit): "redact secrets before trajectory and batch dataset persistence" Tool results can contain keys and passwords. Without this step they go into the dataset. https://github.com/NousResearch/hermes-agent/commit/ba8715c46712
- 2026-08-24 (issue): "re-run at full token cost on every" Runs that were thrown away left no record, so each restart paid for them again. Now a small marker is saved. https://github.com/NousResearch/hermes-agent/issues/93527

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

## Instead of it
- [Few-Shot Prompting](few-shot-prompting.md): Take it when a few good runs shown in the prompt are enough.
- [Function-Calling Tuning](function-calling-tuning.md): Take it when only the choice of the tool and its values is wrong, not the whole way of working.
- [Context Caching](context-caching.md): Cache pre-computed attention KV tensors from repeated prompt prefixes so subsequent LLM requests skip redundant computation, reducing API cost and time-to-first-token latency.
- [Prompt Chaining](prompt-chaining.md): Decompose a complex task into a fixed sequence of focused LLM calls where each step processes the previous output, trading latency for accuracy, controllability, and auditability.
- [Retrieval-Augmented Generation](rag.md): Augment large language model generation with relevant information retrieved from external knowledge sources at inference time, producing factually grounded responses without retraining the model.
- [Role Prompting](role-prompting.md): Assign a persona to a language model via the system message, steering tone, vocabulary, reasoning depth, and domain focus toward the assigned role.

## Needs
- [Trajectory Logs](trajectory-logs.md): You need complete records of the runs, with tool calls and results.

## Special form of
- [Fine-Tuning](fine-tuning.md): It is fine-tuning in which each example is a full run of an agent.
