# Structured Output

Force language model outputs to conform to a predefined schema by restricting token-level generation, guaranteeing machine-parseable, schema-compliant responses.

Also called: Constrained Decoding, Guided Generation, Grammar-Constrained Generation, Schema-Enforced Output

## Seen in these pages
- [Connect an application to a language model and keep the model replaceable](../connect-an-app-to-language-models.md): Asks for a fixed shape when code reads the reply. Your code still checks it.
- [Get data in a fixed form from a language model, and trust only what was checked](../get-reliable-structured-output-from-a-model.md): Sends a schema, which is a description of the allowed fields and types, and asks the provider to keep the answer in that form.
- [Translate and dub video or audio](../translate-and-dub-video-or-audio.md): Gets the translation back with the number of each line, so that lines cannot be lost or moved without a sign.
- [Generate and deliver scheduled reports written by an LLM](../write-scheduled-reports-with-an-llm.md): Lets the model fill only its own fields. Numbers and fixed layout come from code.

## Problem
Language models generate text probabilistically, one token at a time, with no inherent awareness of downstream structural requirements. Free-form responses frequently produce malformed JSON with missing closing braces, trailing commas, or unexpected commentary that breaks parsers.

## How it works
Address output reliability through a hierarchy of increasingly strong enforcement mechanisms. At the weakest level, prompt engineering includes the desired schema in the system prompt or few-shot examples, achieving roughly 35-40 percent compliance on complex schemas. JSON mode provides a syntactic guarantee of valid JSON but does not enforce a specific schema. The core mechanism is schema-constrained decoding, where a JSON Schema or equivalent grammar is compiled into a finite-state machine or pushdown automaton.

## Fits when
- LLM outputs feed directly into code, APIs, databases, or downstream pipeline stages that require specific data types and field names
- Building agent systems where tool calls must exactly match function input schemas for reliable execution
- Extracting structured data from unstructured text such as emails, documents, or images into typed records
- Classification tasks where outputs must be one of a fixed set of enumerated values

## Leave it out when
- Open-ended creative writing, brainstorming, or conversational tasks where format flexibility is desired
- Complex multi-step reasoning tasks where format constraints measurably degrade accuracy, unless both approaches have been benchmarked first
- Simple queries where the natural response is plain text and no parsing is needed downstream
- Exploratory prototyping where schema requirements are still evolving and the overhead of schema design is not justified

## Costs
- Format constraints can reduce accuracy on complex multi-step reasoning tasks, with measured degradation of up to 27 percentage points on specific benchmarks depending on model and task complexity
- Designing effective JSON Schemas for complex domains with nested structures, optional fields, and recursive types adds upfront design overhead
- Long structured outputs can hit token limits, producing truncated and therefore invalid output because the schema guarantee only holds if generation completes
- Complex schemas incur one-time compilation overhead that can range from seconds to minutes depending on the engine and schema complexity

## Instead of it
- [Tool Use (Function Calling)](tool-use.md): The model should decide to call something.
- [Few-Shot Prompting](few-shot-prompting.md): Steer a language model toward desired output behavior by embedding a small number of input-output demonstration pairs directly in the prompt, enabling in-context learning without parameter updates.
- [Function-Calling Tuning](function-calling-tuning.md): Supervised fine-tuning of a small open-weights model on verified tool-call examples so it emits schema-conformant function calls at frontier-model reliability and a fraction of cost.

## Often used together in the pages
[Prompt Versioning](prompt-versioning.md), [Retry](retry.md), [Timeout](timeout.md), [Agent Evaluation](agent-evaluation.md), [Guardrails](guardrails.md), [LLM as Judge](llm-as-judge.md)
