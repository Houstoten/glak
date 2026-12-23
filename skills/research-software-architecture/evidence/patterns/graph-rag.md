# Graph RAG

Augment LLM generation by building knowledge graphs from source documents and traversing entity relationships for multi-hop reasoning and global summarization beyond flat vector retrieval.

Also called: GraphRAG, Knowledge Graph RAG, Graph-Based Retrieval-Augmented Generation, Graph-Enhanced RAG, KG-RAG

## Problem
Standard retrieval-augmented generation operates on a flat index of text chunks matched by vector similarity, creating several critical failure modes for complex queries.

## How it works
Replace or supplement flat vector retrieval with a knowledge-graph-based indexing and retrieval architecture operating in two phases. During the indexing phase, the system processes the source corpus through an LLM-driven extraction pipeline that identifies entities such as people, organizations, concepts, and events along with their pairwise relationships, assembling them into a knowledge graph. A community detection algorithm, typically the Leiden method, partitions the graph into hierarchical clusters of closely related entities at multiple granularity levels.

## Fits when
- Queries require multi-hop reasoning across entity relationships where the answer spans multiple connected entities or documents
- Corpus-wide summarization or thematic analysis is needed and no single document contains the complete answer
- Domain has rich entity-relationship structure such as legal case networks, medical knowledge bases, financial transaction graphs, or scientific citation corpora
- Explainability and provenance tracking are requirements for regulatory compliance, audit trails, or trust building

## Leave it out when
- Simple factual or keyword-based queries where vector similarity alone provides sufficient accuracy without the overhead of graph construction
- Domains with weak entity-relationship structure where documents are independent and connections carry little informational value
- Projects with insufficient resources for knowledge graph construction, community detection, and ongoing graph maintenance
- Rapidly changing data where the cost of periodic full reindexing exceeds the benefit of structured retrieval

## Costs
- Substantial upfront indexing cost from LLM-based entity extraction and community summarization, consuming significant tokens during the build phase
- Static community summaries require periodic full reindexing when source data changes, creating a freshness-cost tradeoff that penalizes rapidly evolving corpora
- Knowledge graph quality directly constrains generation quality because entity extraction errors propagate through community detection and summarization stages
- Higher architectural complexity compared to vector-only RAG, requiring graph database infrastructure, community detection algorithms, and multiple query routing strategies

## Instead of it
- [Hybrid Search (Sparse + Dense)](hybrid-search.md): Take it when the answer is in one passage. It needs no extraction of entities.
- [Advanced RAG](advanced-rag.md): Enhance naive RAG with query optimization, multi-strategy retrieval, and post-retrieval reranking to improve answer accuracy and reduce hallucination in production systems.
- [Agentic RAG](agentic-rag.md): Embed autonomous agents into the retrieval-augmented generation pipeline to iteratively plan queries, route across heterogeneous sources, validate context, and self-correct before generation.

## Needs
- [Embeddings](embeddings.md): Map unstructured data to dense numerical vectors where semantic similarity corresponds to geometric proximity, enabling machines to compare meaning through distance operations.

## Special form of
- [Retrieval-Augmented Generation](rag.md): It is RAG with a graph as the index.
