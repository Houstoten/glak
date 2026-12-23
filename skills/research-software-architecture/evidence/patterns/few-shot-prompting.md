# Few-Shot Prompting

Steer a language model toward desired output behavior by embedding a small number of input-output demonstration pairs directly in the prompt, enabling in-context learning without parameter updates.

Also called: In-Context Learning, Multishot Prompting, Example-Based Prompting, k-Shot Prompting

## In a real project: acon96/home-llm
Home LLM, a Home Assistant integration that controls a house with a local language model. The project also trains its own small models.

- What it does: It can put example requests and tool calls into the prompt. It picks only examples for the kinds of device the user has, and fills in names of real devices and rooms.
- Limits: The examples are picked at random, not by similarity to the question. They also make every prompt longer.
- Examples for devices that the house does not have are left out. https://github.com/acon96/home-llm/blob/83531a95fc4b/custom_components/llama_conversation/entity.py#L532-L539
- Real names replace the placeholders in the example. https://github.com/acon96/home-llm/blob/83531a95fc4b/custom_components/llama_conversation/entity.py#L546-L565
- 2024-04-19 (issue): "the integration will parse examples from .csv that don't reflect the types of entities actually exposed." A user asked for examples that match the devices in the house. https://github.com/acon96/home-llm/issues/118
- 2026-05-24 (pull request, closed without a merge on GitHub): "examples are loaded into memory and then silently discarded" Not merged. The author found that the setting has no effect when the prompt template has no place for the examples. Check the final prompt text, not only the setting. https://github.com/acon96/home-llm/pull/374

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

## Instead of it
- [Fine-Tuning](fine-tuning.md): Take it when the examples needed no longer fit in the prompt.
- [Zero-Shot Prompting](zero-shot-prompting.md): Try it first. Add examples only when the format or the choice is often wrong.
- [Structured Output](structured-output.md): Take it when only the format is the problem and the provider can enforce a schema.
- [Knowledge Distillation](distillation.md): Train a small student model to mimic a larger teacher model's output distribution, transferring task-specific quality into a faster, cheaper model.
- [Tree of Thought](tree-of-thought.md): Explore multiple reasoning paths as a tree of intermediate thoughts, using LLM self-evaluation and classical search algorithms to enable backtracking and deliberate problem solving.
- [Fine-Tuning on Trajectories](fine-tuning-on-trajectories.md): Distill logged production agent or LLM trajectories into supervised fine-tuning data, training a smaller student model that matches the teacher on a narrow task at a fraction of the cost.
