# Permission-Aware Retrieval

Search only documents that the person asking may read now, and enforce it in code before any text reaches a model, a cache or the screen.

Also called: Security Trimming, Document-Level Access Control for RAG, ACL-Filtered Search

## Seen in these pages
- [Answer questions from your own documents, with sources](../answer-questions-from-your-documents.md): Applies the reader's current access inside the search, before any text reaches the model.
- [Keep hidden instructions in outside text from causing harm or leaking data](../limit-prompt-injection-and-data-leaks.md): Checks the rights of the current user before any text goes into the prompt.

## Problem
A search index for an assistant is usually filled by a service account that can read everything. If the search does not know who is asking, any employee can ask about salaries and get a summary of a private file. The answer may show no link, so nobody notices.

## How it works
Take the reader's identity from the verified session and load their current groups for each question. Pass them as a required filter in every search, so that the index returns the best permitted passages. If the index is separate from the main database, treat its access lists as a copy: before use, check each hit against the main database for current access and the current document version. Run the same check on earlier turns: an old answer also contains the text of its passages, so drop a turn when any passage behind it is no longer readable.

## Fits when
- Documents in one index have different readers
- An assistant or agent searches with more rights than the person using it

## Leave it out when
- Every user may read every document in the index
- A few fixed audiences never overlap; give each one its own index and choose it from the session
- The source system has a good search API that runs as the user; call that and keep no copy

## Costs
- Permissions must be copied from each source and kept up to date
- Filters can make vector search slower or return fewer results

## Instead of it
- [Tenant Isolation](tenant-isolation.md): The border runs between customers.

## Special form of
- [Retrieval-Augmented Generation](rag.md): It searches only in what the person may read.

## Often used together in the pages
[Guardrails](guardrails.md), [Red Teaming](red-teaming.md), [Fail Open or Fail Closed](fail-open-or-closed.md), [Advanced RAG](advanced-rag.md), [Embeddings](embeddings.md), [Retrieval-Augmented Generation](rag.md)
