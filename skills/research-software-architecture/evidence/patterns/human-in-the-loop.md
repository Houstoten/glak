# Human-in-the-Loop (Approval Gate)

Insert human approval checkpoints into AI agent workflows at critical decision points, preventing high-risk or irreversible actions from executing without explicit human authorization.

Also called: HITL, Approval Gate, Human Checkpoint, Maker-Checker Gate

## Seen in these pages
- [Choose a ready-made model, adapt an open one, or train your own](../choose-a-model-or-train-your-own.md): Checks the test labels and takes the cases that no option answers with enough confidence.
- [Build a dataset for training or fine-tuning a model, and know when it is good enough](../build-a-dataset-for-training-a-model.md): People write the labelling rule, confirm the test rows and read a sample of every batch.
- [Get data in a fixed form from a language model, and trust only what was checked](../get-reliable-structured-output-from-a-model.md): Lets a person confirm results that failed a check or that are costly when wrong.
- [Let an AI agent run commands and change files without losing control](../let-an-ai-agent-use-tools-safely.md): Shows a person the exact command or change before a risky action runs, and waits for yes or no.
- [Keep hidden instructions in outside text from causing harm or leaking data](../limit-prompt-injection-and-data-leaks.md): Shows the exact action to a person before something is sent, published, paid or deleted. Required as soon as the model can start such an action.
- [Talk with a voice assistant in real time](../talk-with-a-voice-assistant-in-real-time.md): Asks the person to confirm names, numbers and actions that are hard to undo, and can hand the call to a colleague.
- [Find out whether a prompt or model change makes the answers better](../test-the-quality-of-model-answers.md): People write or confirm the expected results, read the misses, and mark a sample to test the judge.
- [Translate and dub video or audio](../translate-and-dub-video-or-audio.md): Lets a person correct the transcript and the translation before speech is made, and listen to the marked lines after it.

## Problem
Autonomous AI agents equipped with tool-calling capabilities can execute actions with real-world consequences that are difficult or impossible to reverse. An agent that misinterprets a prompt may delete production data, transfer funds to the wrong account, or deploy a broken configuration.

## How it works
Intercept proposed agent actions at a gating layer before execution, present them to a human reviewer with structured context, and resume only upon explicit authorization.

## Fits when
- Irreversible operations such as data deletion, financial transfers, production deployments, and permission grants that cannot be trivially undone
- Regulated domains including finance, healthcare, and government where documented human accountability is legally required
- High-consequence write operations like sending customer communications, publishing content, or executing trades
- Early deployment phases when agent reliability is unproven and trust has not been empirically established

## Leave it out when
- Read-only operations such as search, summarization, and analytics queries with no side effects
- High-frequency, low-stakes automation like log rotation, cache invalidation, and health check pings where gate cost exceeds error cost
- Fully reversible actions such as writing to staging environments or creating drafts with trivially low undo cost
- Deterministic rule-based operations where the decision is binary and human review adds no judgment value

## Costs
- Synchronous approval gates block workflow execution, creating user-perceived delays for real-time interactions and serialized throughput for batch operations.
- High-volume approval requests cause reviewer cognitive overload, with error rates increasing measurably after extended continuous review sessions.
- Human review capacity becomes the binding constraint in high-throughput systems, requiring priority queues and triage logic to prevent critical approvals from being buried.
- Reviewers may not understand the implications of complex proposed actions such as intricate SQL queries or infrastructure-as-code changes, providing an illusion of safety without genuine risk reduction.

## Instead of it
- [Guardrails](guardrails.md): The check can be written as a rule and must be fast.
- [Reflection](reflection.md): Improve LLM outputs through iterative generate-critique-refine cycles, enabling an agent to evaluate its own work against quality criteria and produce progressively better results without retraining.
- [Generator-Critic](generator-critic.md): Separate generation and evaluation into two decoupled LLM roles that iterate through structured feedback until outputs satisfy acceptance criteria or an iteration budget is exhausted.
- [LLM as Judge](llm-as-judge.md): Employ a capable large language model to assess the quality of outputs produced by another LLM system, using structured rubrics and scoring criteria to approximate human judgment at scale.

## Needs
- [Command](command.md): Encapsulate a request as a standalone object binding receiver, action, and arguments, enabling parameterized invocation, queued execution, undo/redo, and uniform cross-cutting decoration.

## Often used together in the pages
[Agent Evaluation](agent-evaluation.md), [Checkpointing](checkpointing.md), [Input Validation](input-validation.md), [Timeout](timeout.md), [Audit Log](audit-log.md), [Dataset Tiering](dataset-tiering.md)
