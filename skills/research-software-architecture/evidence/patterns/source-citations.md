# Source Citations

Link parts of a generated answer to the passages that the model was given, using identifiers that code checks, so that readers can open the source.

Also called: Inline Citations, Grounded Citations, Answer Attribution

## Seen in these pages
- [Answer questions from your own documents, with sources](../answer-questions-from-your-documents.md): Numbers the passages given to the model and links only numbers that exist in that list. It does not prove that a passage supports the sentence.

## Problem
Readers need to check a generated answer. If the model is asked to write its sources, it can invent titles, links and numbers that look real. Even good numbers go wrong later: results are merged or sorted again, a new turn starts at 1, or the document is edited. A wrong source is worse than none, because it makes the answer look checked.

## How it works
Code owns the list of sources, and the model only points into it. Give each passage a short number in the prompt and keep a map from number to passage id, document id and version. The model writes a marker with the number. Code finds markers in the output, also when a marker is split across stream pieces, links those in the map, and drops and counts the rest. Titles and links come from your data, never from the model. Save the map with the answer.

## Fits when
- Answers are based on documents, search results or tool results that the reader can open
- Someone must be able to check the answer later

## Leave it out when
- The model answers from general knowledge; a source would be invented
- There is one short source and it is already on the screen; name it once above the answer
- Readers need exact text; show the passages themselves as search results

## Costs
- A valid link can still be next to a statement that it does not support
- Streaming needs a parser that holds back unfinished markers
- Old answers need the version of the document that was used

## Instead of it
- [Hallucination Detection](hallucination-detection.md): A program must stop a wrong answer before anyone reads it.

## Often used together in the pages
[Advanced RAG](advanced-rag.md), [Embeddings](embeddings.md), [Guardrails](guardrails.md), [Permission-Aware Retrieval](permission-aware-retrieval.md), [Retrieval-Augmented Generation](rag.md), [Re-ranking (Cross-Encoder)](re-ranking.md)
