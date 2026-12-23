# Re-ranking (Cross-Encoder)

Refine a first-stage candidate set by scoring each query-document pair through a cross-attention transformer, promoting the most relevant results to the top.

Also called: Cross-Encoder Re-ranking, Neural Re-ranking, Two-Stage Retrieval, Semantic Re-ranking, Second-Stage Ranking, Passage Re-ranking

## Seen in these pages
- [Answer questions from your own documents, with sources](../answer-questions-from-your-documents.md): Reorders the candidates with a stronger model. Apply the score limit after this step.

## Problem
First-stage retrievers, whether lexical (BM25) or embedding-based (bi-encoder), operate under fundamental accuracy constraints that limit the quality of results delivered to downstream consumers.

## How it works
Insert a second-stage scoring model between the first-stage retriever and the downstream consumer. The cross-encoder receives the raw query text and each candidate document as a single concatenated token sequence, runs full bidirectional cross-attention through every transformer layer, and outputs a scalar relevance score. Because both inputs flow through the same attention layers simultaneously, the model captures token-level interactions that independent encoding discards, including synonymy, negation, coreference, contextual disambiguation, and multi-hop reasoning chains.

## Fits when
- RAG pipelines where first-stage retrieval quality is insufficient for downstream LLM generation accuracy
- Search applications requiring high-precision ranking over large corpora where subtle relevance distinctions matter
- Scenarios where bi-encoder embedding dimensionality limits semantic fidelity and important nuances are lost in compression
- Multi-stage retrieval systems with latency budgets allowing 50 to 500 milliseconds of additional scoring time

## Leave it out when
- Ultra-low-latency applications with total retrieval budgets under 10 milliseconds where any additional scoring overhead is prohibitive
- Systems where the candidate set is the entire corpus and no first-stage retriever exists to bound the scoring workload
- Simple keyword matching use cases such as exact ID lookups or boolean filter queries where semantic scoring adds no value
- Resource-constrained environments without GPU access for transformer inference at query time

## Costs
- Adds query-time latency proportional to the candidate set size since each query-document pair requires a full transformer forward pass
- Cannot replace first-stage retrieval because cross-encoders do not produce embeddings suitable for indexing or approximate nearest neighbor search
- GPU or accelerator resources needed at inference time increase operational cost compared to vector similarity alone
- Creates a recall ceiling where documents not retrieved by the first stage can never appear in the final results regardless of their true relevance

## Instead of it
- [LLM as Judge](llm-as-judge.md): Employ a capable large language model to assess the quality of outputs produced by another LLM system, using structured rubrics and scoring criteria to approximate human judgment at scale.

## Often used together in the pages
[Advanced RAG](advanced-rag.md), [Embeddings](embeddings.md), [Guardrails](guardrails.md), [Permission-Aware Retrieval](permission-aware-retrieval.md), [Retrieval-Augmented Generation](rag.md), [Red Teaming](red-teaming.md)
