# Zero-Shot Prompting

Instruct a language model to perform a task using only a natural language directive and no demonstration examples, relying on pre-trained knowledge to infer the correct response.

Also called: Direct Instruction Prompting, No-Example Prompting, Zero-Shot Learning, Instruction-Only Prompting

## Seen in these pages
- [Connect an application to a language model and keep the model replaceable](../connect-an-app-to-language-models.md): The Karakeep example asks for tags with instructions only and shows why the allowed values must also be checked in code.

## In a real project: karakeep-app/karakeep
Karakeep, a bookmark application that lets a model suggest tags and write summaries.

- What it does: The tagging prompt has a task, a list of rules, the marked page text and the reply format, but no sample answers. Users can add their own rules in plain words.
- Limits: It works for a common task where a wrong tag does little harm. Rules in a prompt are requests: code must still check the shape of the reply and any list of allowed values.
- The whole instruction for text. There is no example of input and output. https://github.com/karakeep-app/karakeep/blob/8be59b31c01e/packages/shared/prompts.ts#L107-L128
- The summary prompt is even shorter. https://github.com/karakeep-app/karakeep/blob/8be59b31c01e/packages/shared/prompts.ts#L140-L144
- 2026-08-01 (commit): "loosen the captcha rejection in the prompt a bit" The rules had been made stricter four weeks earlier. The message gives no details; we read it as a rule that rejected too much. Keep saved cases to test each change of words. https://github.com/karakeep-app/karakeep/commit/8550eb09e702
- 2026-11-11 (issue): "The curated list only reaches the model as a prompt instruction" A user got tags outside the allowed list. The issue was open when we checked. https://github.com/karakeep-app/karakeep/issues/3354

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
