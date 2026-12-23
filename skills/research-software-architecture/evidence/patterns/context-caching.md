# Context Caching

Cache pre-computed attention KV tensors from repeated prompt prefixes so subsequent LLM requests skip redundant computation, reducing API cost and time-to-first-token latency.

Also called: Prompt Caching, KV Cache Reuse, Prefix Caching, LLM Context Cache, Prompt Prefix Caching

## Problem
Applications that interact with large language models frequently resend identical content across requests. System instructions, few-shot examples, reference documents, tool definitions, and prior conversation turns appear verbatim at the start of every prompt.

## How it works
Intercept the prompt processing pipeline at the attention layer and persist the KV matrices produced for qualifying prompt prefixes. On subsequent requests, hash or match the incoming prefix against cached entries. On a cache hit, load the stored KV tensors directly into the attention mechanism, skipping tokenization and matrix multiplication for the cached portion. Only the new tokens appended after the cached prefix require fresh computation.

## Fits when
- Multi-turn conversational agents with stable system prompts and growing conversation history that is resent on each turn
- Document analysis pipelines querying the same large document repeatedly with different questions
- Agentic workflows making many sequential LLM calls against the same tool definitions and system instructions
- Few-shot prompting systems with large example sets that remain constant across diverse user inputs

## Leave it out when
- Prompts shorter than the provider minimum token threshold, typically 1024 to 4096 tokens
- Highly dynamic prompts where the prefix changes substantially on every request, preventing meaningful cache hits
- Infrequent requests spaced more than one hour apart, causing the cache to expire before reuse
- Scenarios requiring strict data isolation where shared cache infrastructure introduces compliance concerns

## Costs
- Strict prefix matching required — any modification to early tokens invalidates the entire cache, demanding disciplined prompt construction
- Cache TTL is limited, typically five to sixty minutes, requiring steady request volume to keep caches warm and amortize write costs
- Minimum token thresholds between 1024 and 4096 tokens depending on provider and model exclude short prompts from caching benefits
- Cache invalidation cascades hierarchically — changing tool definitions invalidates system prompt and message caches downstream

## Instead of it
- [Memoization](memoization.md): Take it when the same complete request repeats and you can reuse the answer itself.
- [Context Compression](context-compression.md): Take it when the context is too long. Caching makes a long context cheaper but not shorter.
- [Fine-Tuning](fine-tuning.md): Adapt a pre-trained foundation model to a specific task or domain by continuing training on a curated dataset, modifying internal weights for consistently aligned outputs.
- [Fine-Tuning on Trajectories](fine-tuning-on-trajectories.md): Distill logged production agent or LLM trajectories into supervised fine-tuning data, training a smaller student model that matches the teacher on a narrow task at a fraction of the cost.
- [Knowledge Distillation](distillation.md): Train a small student model to mimic a larger teacher model's output distribution, transferring task-specific quality into a faster, cheaper model.
- [GGUF Quantization](gguf-quantization.md): Package an LLM as a single quantized binary file consumable by llama.cpp-class runtimes so it fits on CPU, Apple Silicon, and consumer GPUs without losing meaningful quality.

## Special form of
- [Caching](caching.md): It is a cache of the already processed start of a prompt, kept by the model provider.
