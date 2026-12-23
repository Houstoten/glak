# Zero-Shot Prompting

Instruct a language model to perform a task using only a natural language directive and no demonstration examples, relying on pre-trained knowledge to infer the correct response.

Also called: Direct Instruction Prompting, No-Example Prompting, Zero-Shot Learning, Instruction-Only Prompting

## Problem
Language model applications frequently require rapid task deployment across diverse use cases where curating high-quality demonstration examples is either infeasible, time-consuming, or unnecessary.

## How it works
Provide a clear, direct natural language instruction describing the task without embedding any input-output demonstration pairs. The instruction specifies the task objective, any output format constraints, scope boundaries, and optional role context. The model leverages knowledge acquired during pre-training, refined through instruction tuning and RLHF alignment, to infer the complete task specification from the directive alone.

## Fits when
- Simple, well-understood tasks where the model's pre-training already covers the domain such as sentiment analysis, summarization, translation, and general question answering
- Rapid prototyping and initial testing of new LLM applications before investing in demonstration curation or fine-tuning
- Token-constrained environments where example tokens would crowd out necessary input content or retrieved context
- When labeled training data or representative examples are unavailable, scarce, or impractical to collect

## Leave it out when
- Tasks requiring strict output format adherence to specific schemas where demonstrations are needed to show the expected structure
- Complex multi-step reasoning where chain-of-thought demonstrations are needed to guide the model through the logical decomposition
- Domain-specific classification with subtle boundary cases that are significantly easier to show through examples than to describe in instructions
- Production workflows with high accuracy requirements where the investment in few-shot example curation will amortize across thousands of requests

## Costs
- Accuracy degrades on complex, multi-step, or domain-specific tasks where instructions alone cannot convey the nuances that examples demonstrate
- Output format consistency is unreliable without demonstrations showing the expected structure, requiring post-processing or schema enforcement
- Heavily dependent on instruction phrasing quality where small wording changes can produce dramatically different results
- Cannot teach the model novel classification boundaries, formatting conventions, or domain-specific output patterns that are easier to show than describe

## Instead of it
- [Few-Shot Prompting](few-shot-prompting.md): Take it when the replies vary in form or the rules are hard to put into words.
- [Fine-Tuning](fine-tuning.md): Take it when there are many labelled cases and instructions no longer improve the result.
- [Chain of Thought](chain-of-thought.md): Elicit multi-step reasoning from large language models by structuring prompts with intermediate derivation steps, decomposing complex problems into auditable sub-computations before the final answer.

## Often used together in the pages
[Agent Evaluation](agent-evaluation.md), [Guardrails](guardrails.md), [LLM as Judge](llm-as-judge.md), [Model Gateway (LLM Gateway)](model-gateway.md), [Prompt Versioning](prompt-versioning.md), [Self-Correction Loop](self-correction-loop.md)
