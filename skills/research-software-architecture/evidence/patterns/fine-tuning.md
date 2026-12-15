# Fine-Tuning

Adapt a pre-trained foundation model to a specific task or domain by continuing training on a curated dataset, modifying internal weights for consistently aligned outputs.

Also called: Model Fine-Tuning, LLM Fine-Tuning, Transfer Learning for LLMs, Domain Adaptation, Parameter-Efficient Fine-Tuning, PEFT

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
