# Retrieval-Augmented Generation

Augment large language model generation with relevant information retrieved from external knowledge sources at inference time, producing factually grounded responses without retraining the model.

Also called: RAG, Retrieval-Augmented LLM, Grounded Generation, Knowledge-Augmented Generation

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
