# Embeddings

Map unstructured data to dense numerical vectors where semantic similarity corresponds to geometric proximity, enabling machines to compare meaning through distance operations.

Also called: Vector Embeddings, Dense Vector Representations, Neural Embeddings, Semantic Embeddings

## Problem
Machine learning systems and AI applications must process, compare, and retrieve unstructured data such as text documents, images, audio, and code, but computers operate on numbers, not meaning.

## How it works
Train or deploy a pre-trained neural network that maps input data to fixed-length dense vectors, typically ranging from 384 to 4096 dimensions. The network's internal representations, learned through training on large corpora, compress essential semantic features of each input into a numerical vector. Similar inputs produce vectors that are geometrically close as measured by cosine similarity, Euclidean distance, or dot product, while dissimilar inputs produce distant vectors. The mechanism operates in three stages.

## Fits when
- Semantic search over unstructured content where keyword matching is insufficient due to vocabulary mismatch or paraphrasing
- Retrieval-Augmented Generation pipelines that need to ground LLM responses in relevant context retrieved by similarity
- Recommendation systems where item similarity drives suggestions based on content rather than collaborative signals
- Near-duplicate detection and deduplication across large document or image collections

## Leave it out when
- Structured data requiring exact matching such as SQL queries, relational lookups, or boolean filters where embeddings add unnecessary approximation
- Numerical range comparisons for price, date, or quantity thresholds where traditional database queries are faster and more precise
- Combinatorial multi-constraint queries requiring simultaneous satisfaction of orthogonal conditions that single vectors mathematically cannot partition
- Small datasets under 1000 items where full-text search or brute-force comparison is sufficient and simpler

## Costs
- Inherently lossy compression discards information during encoding, causing ambiguous or domain-specific terms to lose precise meaning
- Single-vector representations cannot reliably handle multi-faceted queries requiring simultaneous satisfaction of orthogonal constraints such as color, size, and price
- All data must be re-embedded when switching models, making embedding model choice a high-switching-cost architectural decision
- Out-of-vocabulary words are decomposed into subword tokens with potentially unrelated semantic meanings, degrading representation quality for specialized terminology
