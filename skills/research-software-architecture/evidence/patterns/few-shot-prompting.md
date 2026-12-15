# Few-Shot Prompting

Steer a language model toward desired output behavior by embedding a small number of input-output demonstration pairs directly in the prompt, enabling in-context learning without parameter updates.

Also called: In-Context Learning, Multishot Prompting, Example-Based Prompting, k-Shot Prompting

## Problem
Language models operating without task-specific examples frequently produce outputs that lack the desired format, tone, or domain accuracy.

## How it works
Include two or more representative input-output demonstration pairs directly in the prompt preceding the actual query. Each demonstration consists of a structured input and its corresponding correct output, maintaining consistent formatting so the model detects the underlying pattern. The model exploits in-context learning to condition its generation on the demonstration tokens, extrapolating the input-to-output mapping without any gradient update or weight modification. Demonstrations should be diverse, covering typical cases, edge cases, and negative examples where appropriate.

## Fits when
- Output must conform to a specific format, schema, or structure that is difficult to convey through instructions alone
- Classification tasks with fixed label sets where showing boundary cases improves accuracy at decision margins
- Domain-specific terminology, conventions, or jargon must be demonstrated rather than explained
- Zero-shot performance is insufficient and fine-tuning is infeasible due to data scarcity, cost, or deployment constraints

## Leave it out when
- The model already achieves acceptable accuracy and format adherence in zero-shot mode for the target task
- The task requires deep multi-step reasoning that demonstrations alone cannot teach without chain-of-thought scaffolding
- Context window space is severely constrained and examples would crowd out necessary input content or retrieved context
- Available examples are noisy, contradictory, or not representative of the actual input distribution encountered in production

## Costs
- Consumes context window tokens proportional to the number and length of demonstrations, reducing space available for the actual task input
- Increases per-request latency and token cost, which compounds at high throughput scales where every additional token multiplies infrastructure spend
- Can induce spurious pattern learning where the model latches onto incidental correlations in example distributions such as label frequency bias or positional ordering effects
- Ineffective alone for complex multi-step reasoning tasks where demonstrations cannot teach the required logical decomposition without explicit chain-of-thought scaffolding
