# Agent Evaluation

Assess AI agent performance across multi-step trajectories by measuring tool call accuracy, reasoning quality, and task completion to ensure sound intermediate decisions.

Also called: Agent Evals, Trajectory Evaluation, Agentic Evaluation, Agent Testing, Multi-Step Agent Assessment

## Seen in these pages
- [Choose a ready-made model, adapt an open one, or train your own](../choose-a-model-or-train-your-own.md): Runs the same test cases against every option, including plain rules, before one is chosen.
- [Give an AI agent your knowledge or tools](../give-an-ai-agent-knowledge-and-tools.md): Tests with real questions whether the agent finds the right piece and gives a better result.
- [Connect an application to a language model and keep the model replaceable](../connect-an-app-to-language-models.md): Compares models and prompts on your own saved cases before a change is released.
- [Talk with a voice assistant in real time](../talk-with-a-voice-assistant-in-real-time.md): Replays recorded and simulated conversations and checks the finished task, the delay and the interruptions.
- [Find out whether a prompt or model change makes the answers better](../test-the-quality-of-model-answers.md): Runs the real feature on a fixed list of cases and gives each result a score. Such a run is often called an "eval".
- [Translate and dub video or audio](../translate-and-dub-video-or-audio.md): Measures text errors, lost meaning and timing on the same set of recordings when you change a model.

## Problem
AI agents operate through sequences of autonomous decisions — selecting tools, constructing parameters, interpreting intermediate results, and adapting plans — rather than producing single-shot responses.

## How it works
Implement a multi-layer evaluation architecture that assesses agents at three distinct granularity levels. Black-box evaluation treats the agent as an opaque function and scores only the final output against ground truth or LLM-as-judge rubrics, measuring task completion rate. Glass-box trajectory evaluation captures the complete execution trace — every tool invocation, parameter set, intermediate result, and reasoning step — and compares the actual path against expected reference trajectories using subsequence matching, precision, and recall metrics.

## Fits when
- Agents making multi-step tool call decisions where intermediate reasoning quality matters beyond final answers
- Production agent systems at scale where manual trace review cannot keep pace with traffic volume
- CI/CD pipelines gating agent deployments on quality metrics across trajectory and outcome dimensions
- Debugging agent failures that manifest as subtle reasoning degradation rather than obvious output errors

## Leave it out when
- Simple single-turn prompt-response systems where traditional output evaluation suffices
- Agents with trivially deterministic behavior where every run follows the exact same path with no tool selection variance
- Real-time inline validation requiring sub-hundred-millisecond latency incompatible with evaluation overhead
- Privacy-sensitive contexts where agent traces cannot be sent to external evaluation services or stored

## Costs
- Creating trajectory ground truth is labor-intensive because expected tool call sequences must be authored for each test scenario and may not cover all valid alternative paths
- LLM-as-judge scoring is non-deterministic — identical agent traces can receive different scores across evaluation runs due to sampling variance
- Agent-as-a-Judge evaluation incurs approximately sixteen times the cost of LLM-as-judge, making it suitable for pre-deployment audits rather than continuous monitoring
- Overly rigid trajectory matching penalizes creative valid solutions that differ from the reference path but produce correct outcomes

## Instead of it
- [Generator-Critic](generator-critic.md): Separate generation and evaluation into two decoupled LLM roles that iterate through structured feedback until outputs satisfy acceptance criteria or an iteration budget is exhausted.

## Needs
- [Structured Output](structured-output.md): Force language model outputs to conform to a predefined schema by restricting token-level generation, guaranteeing machine-parseable, schema-compliant responses.
- [Tool Use (Function Calling)](tool-use.md): Enable LLMs to invoke external functions and APIs at runtime by generating structured tool-call output, separating reasoning from execution through a validated dispatch layer.

## Special form of
- [LLM as Judge](llm-as-judge.md): Employ a capable large language model to assess the quality of outputs produced by another LLM system, using structured rubrics and scoring criteria to approximate human judgment at scale.

## Often used together in the pages
[Human-in-the-Loop (Approval Gate)](human-in-the-loop.md), [Graceful Degradation](graceful-degradation.md), [Dataset Tiering](dataset-tiering.md), [Production Regression Detection](production-regression-detection.md), [Adapter](adapter.md), [Tool Use (Function Calling)](tool-use.md)
