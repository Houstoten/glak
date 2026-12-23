# Vector Search (Embedding Similarity)

Retrieve semantically similar items from large collections by encoding data as dense vectors and traversing approximate nearest neighbor indexes in sub-linear time.

Also called: Embedding Search, Semantic Search, Approximate Nearest Neighbor Search, ANN Search, Similarity Search

## Seen in these pages
- [Answer questions from your own documents, with sources](../answer-questions-from-your-documents.md): Finds the passages whose vectors are closest to the question. It needs the same access filter as word search.

## In a real project: immich-app/immich
Immich, a self-hosted app for storing and searching photos.

- What it does: A text query is turned into a vector and compared with the stored vectors of the photos, inside PostgreSQL. Normal filters such as owner or date are part of the same query.
- Limits: Results are ordered by distance, so there is always a "nearest" photo, even when nothing fits. The code shown sets no limit on distance.
- One SQL query joins the filtered photos with their vectors and sorts by distance. https://github.com/immich-app/immich/blob/ca99c08a4eca/server/src/repositories/search.repository.ts#L337-L343
- The query text is encoded with the configured model, and the name of the model is part of the cache key. https://github.com/immich-app/immich/blob/ca99c08a4eca/server/src/services/search.service.ts#L339-L348
- 2023-12-08 (pull request, merged): "Remove typesense code" A separate search server was removed when vectors moved into PostgreSQL. The text gives no reason; we read it as one system less to run and keep in sync. https://github.com/immich-app/immich/pull/3605
- 2025-05-20 (pull request, merged): "the optimal index parameters depend on the number of vectors" An approximate index needs care as the data grows. The app checks at startup whether the settings are far from good. https://github.com/immich-app/immich/pull/18042

## Problem
Keyword-based search matches on exact tokens and fails to capture semantic meaning: a query for "automobile" misses documents about "car," synonyms are invisible, and the intent behind ambiguous queries is lost.

## How it works
The pattern operates in three phases. First, an embedding model (neural network) transforms raw data — text, images, audio, code — into dense vectors of fixed dimensionality (128 to 3072 dimensions), encoding semantic relationships so that similar concepts occupy nearby regions in the vector space.

## Fits when
- Semantic search over unstructured data such as documents, product descriptions, and support tickets where keyword matching is insufficient
- RAG pipelines requiring retrieval of relevant context chunks to ground LLM responses in domain-specific knowledge
- Recommendation systems based on content similarity for products, articles, music, or user profiles
- Image, audio, or video similarity search such as reverse image search or audio fingerprinting

## Leave it out when
- Exact-match lookups on structured data where traditional SQL or NoSQL indexes are simpler and faster
- Small datasets under 10K items where brute-force k-NN is fast enough and does not require ANN indexing overhead
- Applications requiring 100 percent recall guarantees where exact k-NN must be used instead of approximate search
- Pure keyword or faceted search without semantic needs where BM25 alone is simpler and sufficient

## Costs
- High memory consumption because HNSW requires all vectors and neighbor lists in RAM, scaling linearly with the M parameter and vector count
- Approximate results that do not guarantee finding the absolute nearest neighbors, with a system at 95 percent recall missing 1 in 20 relevant results
- Retrieval quality is bounded by the embedding model quality, and poor embeddings produce poor search regardless of index sophistication
- Index build time for large datasets can take hours, with the efConstruction parameter trading build time for recall quality

## Instead of it
- [Search Index](search-index.md): Take word search when users look for exact names, codes or phrases. It is easier to explain and needs no model.
- [Hybrid Search (Sparse + Dense)](hybrid-search.md): Combine sparse keyword retrieval and dense vector retrieval into a single query pipeline, fusing their ranked results to achieve both lexical precision and semantic recall.

## Needs
- [Embeddings](embeddings.md): Map unstructured data to dense numerical vectors where semantic similarity corresponds to geometric proximity, enabling machines to compare meaning through distance operations.

## Often used together in the pages
[Advanced RAG](advanced-rag.md), [Embeddings](embeddings.md), [Guardrails](guardrails.md), [Permission-Aware Retrieval](permission-aware-retrieval.md), [Retrieval-Augmented Generation](rag.md), [Re-ranking (Cross-Encoder)](re-ranking.md)
