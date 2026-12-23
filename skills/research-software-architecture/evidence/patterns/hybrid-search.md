# Hybrid Search (Sparse + Dense)

Combine sparse keyword retrieval and dense vector retrieval into a single query pipeline, fusing their ranked results to achieve both lexical precision and semantic recall.

Also called: Hybrid Retrieval, Multi-Signal Search, Keyword-Vector Fusion Search, Sparse-Dense Retrieval

## Seen in these pages
- [Answer questions from your own documents, with sources](../answer-questions-from-your-documents.md): Combines word search and vector search, so that names, codes and exact terms are also found.

## Problem
Keyword-based sparse retrieval (BM25, TF-IDF) matches on exact tokens and excels at precision for product codes, proper names, dates, and specialized jargon, but it cannot bridge vocabulary gaps: a query for "automobile" misses documents about "car," and synonym blindness produces systematically low recall on intent-driven queries.

## How it works
Execute sparse and dense retrieval in parallel within a single query request, then merge their independently ranked result lists through a fusion algorithm that operates on ordinal rank positions rather than raw scores. The sparse retriever uses an inverted index scored by BM25 (or a learned sparse model such as SPLADE or ELSER that performs neural term expansion). The dense retriever encodes the query through a transformer-based embedding model and traverses an approximate nearest neighbor index (HNSW, IVF) to find semantically similar documents.

## Fits when
- Search applications that must handle both exact keyword queries and natural language intent within the same system
- RAG pipelines where retrieval quality directly determines generation accuracy and grounding fidelity
- E-commerce search combining product codes, SKUs, and brand names with descriptive or exploratory queries
- Enterprise knowledge bases with mixed structured and unstructured content spanning technical documentation, policies, and correspondence

## Leave it out when
- Pure exact-match scenarios such as ID lookups or structured database queries where BM25 or SQL indexes alone are sufficient and simpler
- Extremely latency-sensitive applications where the additional retrieval path and fusion overhead exceed acceptable response time budgets
- Small corpora under approximately 1000 documents where brute-force approaches produce adequate results without index infrastructure
- Purely semantic search domains where all queries are intent-driven and keyword precision adds no value, making dense-only retrieval sufficient

## Costs
- Increased query latency from executing two retrieval paths in parallel, bounded by the slower retriever plus fusion overhead
- Higher storage and memory requirements from maintaining both inverted indexes and vector indexes alongside embedding data
- Operational complexity of managing embedding models, vector indexes, keyword indexes, and fusion configuration simultaneously
- Fusion parameter tuning (alpha weights, RRF k constant, retriever weights) requires experimentation per dataset and query distribution

## Instead of it
- [Graph RAG](graph-rag.md): Augment LLM generation by building knowledge graphs from source documents and traversing entity relationships for multi-hop reasoning and global summarization beyond flat vector retrieval.
- [Vector Search (Embedding Similarity)](vector-search.md): Retrieve semantically similar items from large collections by encoding data as dense vectors and traversing approximate nearest neighbor indexes in sub-linear time.

## Needs
- [Embeddings](embeddings.md): Map unstructured data to dense numerical vectors where semantic similarity corresponds to geometric proximity, enabling machines to compare meaning through distance operations.

## Often used together in the pages
[Advanced RAG](advanced-rag.md), [Embeddings](embeddings.md), [Guardrails](guardrails.md), [Permission-Aware Retrieval](permission-aware-retrieval.md), [Retrieval-Augmented Generation](rag.md), [Re-ranking (Cross-Encoder)](re-ranking.md)
