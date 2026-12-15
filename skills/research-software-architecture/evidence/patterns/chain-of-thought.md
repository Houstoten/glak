# Chain of Thought

Elicit multi-step reasoning from large language models by structuring prompts with intermediate derivation steps, decomposing complex problems into auditable sub-computations before the final answer.

Also called: CoT Prompting, Step-by-Step Reasoning, Chain-of-Thought Reasoning

## Problem
Large language models frequently produce incorrect outputs on tasks that demand multi-step reasoning, such as arithmetic word problems, symbolic manipulation, and multi-hop logical inference.

## How it works
Provide the model with exemplars (few-shot) or instructions (zero-shot) that demonstrate explicit step-by-step reasoning before the final answer. In the few-shot variant, the prompt contains four to eight question-answer pairs where each answer includes a natural-language derivation showing how intermediate results lead to the conclusion. In the zero-shot variant, the prompt appends a trigger phrase such as "Let's think step by step" and the model imitates the reasoning pattern without prior examples.

## Fits when
- Multi-step arithmetic and mathematical word problems requiring sequential calculations across several intermediate values
- Commonsense reasoning tasks where the model must chain factual knowledge across multiple inference hops to reach a conclusion
- Symbolic reasoning and manipulation such as letter concatenation, state tracking, and constraint satisfaction problems
- Complex decision-making where stakeholders need to audit the reasoning process for compliance, safety, or regulatory requirements

## Leave it out when
- Simple factual recall or lookup tasks where CoT adds latency without any accuracy benefit
- Single-step classification or computation tasks that do not involve multi-step reasoning
- Models with built-in reasoning capabilities such as OpenAI o-series or Gemini Flash Thinking that already perform internal chain-of-thought
- Small models below approximately one hundred billion parameters or equivalent capability where CoT produces incoherent reasoning

## Costs
- Increased latency and token cost since generating reasoning tokens before the answer multiplies output length by two to ten times, adding significant wall-clock time per query
- Reasoning traces may not faithfully reflect actual internal model computation, producing correct answers from flawed reasoning or plausible-sounding but incorrect chains
- Errors in early reasoning steps cascade through subsequent steps, potentially amplifying mistakes rather than correcting them across long derivation chains
- Effective only at large model scales of approximately one hundred billion parameters or equivalent instruction-tuned capability, with smaller models generating incoherent chains that degrade accuracy
