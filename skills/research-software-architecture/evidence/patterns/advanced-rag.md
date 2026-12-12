# Advanced RAG

Enhance naive RAG with query optimization, multi-strategy retrieval, and post-retrieval reranking to improve answer accuracy and reduce hallucination in production systems.

Also called: Advanced Retrieval-Augmented Generation, Enhanced RAG, Production RAG, Optimized RAG Pipeline, Multi-Phase RAG

## Problem
Naive RAG follows a rigid linear flow where the user query is embedded, top-K chunks are retrieved via similarity search, and the retrieved context is injected into a prompt for generation in a single pass. This architecture creates several failure modes that compound in production.

## How it works
Introduce three optimization phases that wrap the naive retrieve-generate pipeline. The pre-retrieval phase transforms the user query before it reaches the retriever: query rewriting expands abbreviations and resolves ambiguity, query decomposition splits compound questions into independent sub-queries executed in parallel, Hypothetical Document Embeddings generates a hypothetical answer and embeds that instead of the raw query to improve semantic alignment with indexed chunks, and step-back prompting abstracts the query to higher-level concepts that broaden retrieval coverage.

## Fits when
- Enterprise knowledge bases where answer accuracy directly impacts business decisions, regulatory compliance, or safety outcomes
- Multi-domain document collections spanning different formats, authority levels, and update frequencies
- Complex query patterns including compound questions, comparative analysis, and multi-hop reasoning that naive RAG handles poorly
- Production systems requiring measurable quality guarantees with continuous monitoring beyond prototype-stage retrieval

## Leave it out when
- Simple FAQ chatbots where naive RAG achieves acceptable accuracy on straightforward single-hop queries over uniform content
- Prototyping and proof-of-concept stages where optimization layer overhead is premature and delays iteration speed
- Latency-critical applications requiring sub-100ms response times where no additional processing budget exists
- Small homogeneous document collections where a single vector index provides adequate recall without multi-strategy retrieval

## Costs
- Each optimization layer adds latency as pre-retrieval LLM calls for query rewriting and reranking model inference multiply response time
- Infrastructure complexity grows substantially with multiple indexes, embedding models, rerankers, and query routers to operate and monitor
- Token consumption increases from query expansion, hypothetical document generation, and reranking model inference
- Requires golden datasets and evaluation pipelines to validate that optimizations genuinely improve quality rather than adding cost
