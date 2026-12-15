# Structured Output

Force language model outputs to conform to a predefined schema by restricting token-level generation, guaranteeing machine-parseable, schema-compliant responses.

Also called: Constrained Decoding, Guided Generation, Grammar-Constrained Generation, Schema-Enforced Output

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
