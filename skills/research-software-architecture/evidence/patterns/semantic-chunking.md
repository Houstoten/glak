# Semantic Chunking

Split documents into variable-length segments by detecting topical transitions through embedding similarity, producing chunks that each capture a coherent semantic unit for retrieval and generation.

Also called: Embedding-Based Chunking, Meaning-Aware Text Splitting, Semantic Text Segmentation, Content-Aware Chunking

## Seen in these pages
- [Answer questions from your own documents, with sources](../answer-questions-from-your-documents.md): Splits documents at natural borders. Simple fixed-size splitting is a fair start.

## Problem
Document preprocessing pipelines for retrieval-augmented generation and large language model applications must partition long texts into chunks small enough to fit token limits and focused enough to produce meaningful embeddings.

## How it works
Replace static splitting rules with an embedding-driven algorithm that detects natural topical transitions within the document. The process operates in four phases. First, sentence segmentation: an NLP tokenizer such as spaCy or NLTK splits the raw document into individual sentences, preserving sentence boundaries as the atomic unit. Second, embedding generation: each sentence, optionally combined with its immediate neighbors in a sliding buffer window, is encoded into a dense vector using a sentence-level embedding model.

## Fits when
- Documents with frequent topic transitions that do not align with structural formatting or section boundaries
- Dense unstructured prose where logical arguments span variable numbers of sentences and fixed splits fragment meaning
- RAG systems where retrieval precision is the primary bottleneck and document ingestion volume is manageable
- Financial reports, clinical notes, legal filings, and regulatory documents with topical overlap throughout sections

## Leave it out when
- High-volume ingestion pipelines where per-sentence embedding cost is prohibitive at scale
- Documents with strong existing structure such as markdown headings, HTML sections, or API documentation with clear hierarchical organization
- Latency-sensitive real-time indexing where fixed-size splitting speed is required
- Simple question-answer datasets where fixed-size 200-word chunks perform comparably at a fraction of the cost

## Costs
- Requires generating an embedding for every sentence in the document, increasing preprocessing cost by an order of magnitude compared to fixed-size splitting
- Higher engineering effort for threshold tuning, sentence tokenization edge cases, and handling of non-prose content like tables and code blocks
- Recent peer-reviewed research demonstrates that fixed 200-word chunks match or beat semantic chunking across multiple retrieval and generation benchmarks, questioning consistent performance gains
- Threshold sensitivity creates non-deterministic behavior where small changes to percentile or standard deviation parameters produce dramatically different chunk counts and sizes

## Needs
- [Embeddings](embeddings.md): Map unstructured data to dense numerical vectors where semantic similarity corresponds to geometric proximity, enabling machines to compare meaning through distance operations.

## Often used together in the pages
[Advanced RAG](advanced-rag.md), [Embeddings](embeddings.md), [Guardrails](guardrails.md), [Permission-Aware Retrieval](permission-aware-retrieval.md), [Retrieval-Augmented Generation](rag.md), [Re-ranking (Cross-Encoder)](re-ranking.md)
