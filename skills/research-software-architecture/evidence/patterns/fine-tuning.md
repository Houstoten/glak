# Fine-Tuning

Adapt a pre-trained foundation model to a specific task or domain by continuing training on a curated dataset, modifying internal weights for consistently aligned outputs.

Also called: Model Fine-Tuning, LLM Fine-Tuning, Transfer Learning for LLMs, Domain Adaptation, Parameter-Efficient Fine-Tuning, PEFT

## Seen in these pages
- [Choose a ready-made model, adapt an open one, or train your own](../choose-a-model-or-train-your-own.md): Adapts an existing model with your own checked examples, once simpler steps have reached their limit.

## In a real project: blakeblackshear/frigate
Frigate, a video recorder for security cameras that recognises objects on the user's own computer.

- What it does: Users train a small image classifier for their own case, for example whether a gate is open. Frigate starts from a model that already knows general images, keeps it fixed, and trains only new last layers.
- Limits: This is a small image model, not a language model. Keeping most layers fixed needs little data and power, but the model can learn less.
- The ready model stays fixed, and new layers are added on top. https://github.com/blakeblackshear/frigate/blob/c7eb1ccd9b94/frigate/util/classification.py#L249-L266
- Training images are prepared in the same way as live images. https://github.com/blakeblackshear/frigate/blob/c7eb1ccd9b94/frigate/util/classification.py#L274-L284
- 2026-11-16 (pull request, merged): "Custom classification models are trained on images resized one way and run on images resized another way." This small difference gave wrong results in real use. Prepare the data for training and for live use with the same code. https://github.com/blakeblackshear/frigate/pull/24988

## Problem
General-purpose foundation models are trained on broad internet data and lack the specialized knowledge, terminology, tone, or behavioral patterns required for domain-specific production applications.

## How it works
Bridge the gap between general capabilities and domain-specific requirements by updating model parameters on a curated dataset of task-specific examples, teaching the model new behavioral patterns that persist across all future inferences. The process follows a multi-phase pipeline.

## Fits when
- The model has general knowledge but fails to execute tasks in the desired manner such as wrong tone, format, reasoning style, or behavioral pattern
- Domain-specific terminology, jargon, or classification schemas are critical for the application such as medical coding, legal analysis, or financial compliance
- Consistent output format or structured response patterns are required across all inferences without per-request prompt engineering
- Inference latency or per-request cost must be minimized by eliminating retrieval overhead and lengthy system prompts

## Leave it out when
- Requirements frequently change or the knowledge base is dynamic since fine-tuning bakes knowledge into weights that become stale quickly
- The model lacks necessary factual information entirely since retrieval-augmented generation is better for injecting facts at inference time
- Quick iteration and experimentation are priorities since prompt engineering provides faster feedback loops
- Limited computational budget with no access to GPU infrastructure or managed fine-tuning APIs

## Costs
- Aggressive fine-tuning causes catastrophic forgetting where the model overwrites pre-trained general knowledge, degrading capabilities outside the target domain
- Requires curated, high-quality labeled data which is costly and time-consuming to produce, with data quality directly determining model quality
- Fine-tuned models become stale as domain knowledge evolves, requiring retraining cycles that take days to weeks unlike retrieval-based approaches that update in real-time
- Small datasets cause overfitting where the model memorizes training examples rather than learning generalizable patterns

## Instead of it
- [Few-Shot Prompting](few-shot-prompting.md): Try it first with a language model. It needs no training and is easy to change.
- [Retrieval-Augmented Generation](rag.md): Take it when the model lacks facts, above all facts that change.
- [Automatic Prompt Optimization](automatic-prompt-optimization.md): Take it when you have a score and examples, but do not want to run your own model.
- [Chain of Thought](chain-of-thought.md): Elicit multi-step reasoning from large language models by structuring prompts with intermediate derivation steps, decomposing complex problems into auditable sub-computations before the final answer.
- [Context Caching](context-caching.md): Cache pre-computed attention KV tensors from repeated prompt prefixes so subsequent LLM requests skip redundant computation, reducing API cost and time-to-first-token latency.
- [Embeddings](embeddings.md): Map unstructured data to dense numerical vectors where semantic similarity corresponds to geometric proximity, enabling machines to compare meaning through distance operations.

## Often used together in the pages
[Agent Evaluation](agent-evaluation.md), [Dataset Tiering](dataset-tiering.md), [Knowledge Distillation](distillation.md), [Human-in-the-Loop (Approval Gate)](human-in-the-loop.md), [LoRA (Low-Rank Adaptation)](lora.md), [Model Cascade Routing](model-cascade-routing.md)
