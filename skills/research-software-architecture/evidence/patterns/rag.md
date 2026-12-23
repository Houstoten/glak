# Retrieval-Augmented Generation

Augment large language model generation with relevant information retrieved from external knowledge sources at inference time, producing factually grounded responses without retraining the model.

Also called: RAG, Retrieval-Augmented LLM, Grounded Generation, Knowledge-Augmented Generation

## Seen in these pages
- [Answer questions from your own documents, with sources](../answer-questions-from-your-documents.md): Finds relevant passages for each question and tells the model to answer from them.

## Problem
Large language models encode knowledge as frozen parameters during training, creating several critical failure modes once deployed. First, knowledge staleness: the training data has a fixed cutoff date, rendering the model unable to reference events, regulations, or discoveries that occurred afterward.

## How it works
Decouple knowledge storage from model parameters through a two-phase architecture operating at build time and inference time. At build time, a data pipeline loads documents from authoritative sources, splits them into semantically coherent chunks, optionally enriches each chunk with metadata such as titles, summaries, and category tags, converts chunks into high-dimensional vector embeddings, and stores both vectors and original text in a search index.

## Fits when
- Applications requiring current information beyond model training cutoff dates, such as news, market data, or regulatory updates
- Domain-specific applications with specialized knowledge in medicine, law, finance, or engineering
- Enterprise systems needing access to proprietary or confidential data without exposing it during model training
- Systems requiring source citations for compliance, audit trails, or building user trust

## Leave it out when
- Simple generalized queries well within the model's existing training knowledge where retrieval adds unnecessary latency
- Real-time latency-critical applications where retrieval overhead of 100-500ms per query is prohibitive
- Small contained knowledge domains easily captured through fine-tuning or few-shot prompt examples
- Scenarios lacking reliable structured external knowledge bases to retrieve from

## Costs
- Retrieval failures propagate directly to generation since irrelevant or missing retrievals produce confident but incorrect answers
- Infrastructure burden requiring vector databases, embedding models, indexing pipelines, and orchestration frameworks
- Chunk size sensitivity where poor chunking strategy loses semantic coherence or produces overly general segments
- Knowledge base maintenance overhead with continuous updates, re-indexing, and stale document removal

## Instead of it
- [Knowledge Distillation](distillation.md): Train a small student model to mimic a larger teacher model's output distribution, transferring task-specific quality into a faster, cheaper model.
- [Fine-Tuning on Trajectories](fine-tuning-on-trajectories.md): Distill logged production agent or LLM trajectories into supervised fine-tuning data, training a smaller student model that matches the teacher on a narrow task at a fraction of the cost.
- [Fine-Tuning](fine-tuning.md): Adapt a pre-trained foundation model to a specific task or domain by continuing training on a curated dataset, modifying internal weights for consistently aligned outputs.
- [Advanced RAG](advanced-rag.md): Enhance naive RAG with query optimization, multi-strategy retrieval, and post-retrieval reranking to improve answer accuracy and reduce hallucination in production systems.
- [Agent Long-Term Memory](agent-long-term-memory.md): Give LLM agents persistent memory across sessions by storing episodic, semantic, and procedural memories outside the context window with in-turn retrieval and post-turn consolidation.
- [Agentic RAG](agentic-rag.md): Embed autonomous agents into the retrieval-augmented generation pipeline to iteratively plan queries, route across heterogeneous sources, validate context, and self-correct before generation.

## Often used together in the pages
[Advanced RAG](advanced-rag.md), [Embeddings](embeddings.md), [Guardrails](guardrails.md), [Permission-Aware Retrieval](permission-aware-retrieval.md), [Re-ranking (Cross-Encoder)](re-ranking.md), [Red Teaming](red-teaming.md)
