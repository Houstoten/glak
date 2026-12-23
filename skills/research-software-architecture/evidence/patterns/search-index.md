# Search Index

Answer text searches from a separate structure that maps words to documents, and keep it as a rebuildable copy of the main database.

Also called: Full-Text Search, Inverted Index, Secondary Search Store, Search Engine Projection

## Seen in these pages
- [Keep all data in one relational database, or move some of it to a different kind of store](../choose-where-to-store-data.md): Makes text search fast. It can be inside the relational database or in a separate search engine.
- [Answer questions from your own documents, with sources](../answer-questions-from-your-documents.md): Holds the passages for searching. It is a copy, so the main database decides what may be used.
- [Keep a search index in step with the database without losing or reversing changes](../keep-search-in-sync-with-the-database.md): Answers searches from a copy that can be deleted and built again. The database stays the only source of truth.

## Problem
Search runs LIKE '%word%' on the main table. It reads every row, finds "run" but not "running", and cannot put the best hit first. The team adds a search engine and writes to it after each database write. Weeks later the two differ.

## How it works
Split each text into terms and store for each term the list of documents that contain it. Queries go through the same or a matching analysis, look up a few lists and rank the hits. The main database stays the only source of truth, and the index can be deleted and built again at any time. Do not write to both from the request. Record in the same transaction that a record changed, through an outbox or change data capture, and let a worker update the index. The worker reads the current row and sends its version with it, and the index refuses a version that is not newer.

## Fits when
- Users search in long or many texts and expect relevance, word forms, typing errors or facets
- Search load disturbs the main database, or one search covers data from several stores

## Leave it out when
- Exact values, prefixes and sorting are enough; use a composite-index in the database
- The built-in text search of the database is good enough, such as tsvector with a GIN index in PostgreSQL; it changes in the same transaction
- Users ask by meaning and not by words; use vector-search, or hybrid-search for both
- The result must be complete and current, such as a balance or a check for duplicates; ask the database

## Costs
- A second system has to be run, secured and monitored, and it needs memory and disk
- Users may not find a record right after they saved it

## Instead of it
- [Polyglot Persistence](polyglot-persistence.md): Several kinds of data clearly need different stores.
- [Composite Index](composite-index.md): Order several columns in one index to match a query's filter and sort, so that the database reads one short range instead of scanning or sorting.
- [Vector Search (Embedding Similarity)](vector-search.md): Retrieve semantically similar items from large collections by encoding data as dense vectors and traversing approximate nearest neighbor indexes in sub-linear time.

## Needs
- [Idempotent Operations](idempotent-operations.md): Ensure an operation produces the same result regardless of how many times it executes, enabling safe retries and duplicate message handling in distributed systems.

## Often used together in the pages
[Change Data Capture (CDC)](change-data-capture.md), [Reconciliation](reconciliation.md), [Outbox Pattern](outbox.md), [Idempotent Operations](idempotent-operations.md), [Cache-Aside](cache-aside.md), [Polyglot Persistence](polyglot-persistence.md)
