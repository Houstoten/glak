# Context Compression

Reduce tokens in an LLM context window by filtering, summarizing, or pruning content, lowering inference cost and latency while preserving information needed for accurate responses.

Also called: Prompt Compression, Context Pruning, Context Window Optimization, Contextual Compression, Context Condensation

## In a real project: google-gemini/gemini-cli
Gemini CLI, Google's coding agent for the terminal.

- What it does: When the history passes half of the model's limit, it replaces the older part with a structured summary and keeps the newest part as it is. A second model call checks the summary against the history and adds what is missing.
- Limits: Details can still be lost, and the check costs one more call with the long history. The values fit a coding agent, so test your own.
- The point at which compression starts. https://github.com/google-gemini/gemini-cli/blob/2c4e541ce7e0/packages/core/src/context/chatCompressionService.ts#L41-L45
- The second call that looks for missing details. https://github.com/google-gemini/gemini-cli/blob/2c4e541ce7e0/packages/core/src/context/chatCompressionService.ts#L836-L854
- 2025-12-30 (pull request, merged): "a second turn asks the model to critique its own summary against the original history" The authors added the check so that technical details and limits set by the user are not lost. https://github.com/google-gemini/gemini-cli/pull/15710
- 2026-12-03 (pull request, merged): "so implicit prompt caching is preserved across turns in long sessions" Shortening old tool results again on most turns changed the start of the prompt and broke the provider's cache. Now it waits until enough can be removed. https://github.com/google-gemini/gemini-cli/pull/30597

## Problem
Large language models process every token in their context window, making inference cost and latency directly proportional to input length.

## How it works
Interpose a compression layer between raw context sources and the LLM input that reduces token count while preserving semantic fidelity. The mechanism operates at three granularities. Document-level filtering removes entire irrelevant documents using embedding similarity against the query. Sentence-level extraction selects only passages that contain query-relevant information, using algorithms such as TextRank or cross-encoder scoring. Token-level pruning uses a small language model to identify and remove low-information tokens while maintaining the compressed text's utility for the target LLM.

## Fits when
- RAG pipelines retrieving multiple documents per query where retrieved chunks contain both relevant and irrelevant passages
- Long-running agentic workflows accumulating verbose tool output, failed experiment logs, and interaction history
- Cost-sensitive LLM deployments where per-token pricing makes context size a direct expense driver
- Applications approaching or regularly exceeding context window limits during normal operation

## Leave it out when
- Short single-turn interactions where context is already concise and compression overhead exceeds savings
- Safety-critical applications where any information loss is unacceptable and full context must be preserved verbatim
- System prompts and direct user queries that should never be compressed or altered
- Tasks requiring exact reproduction of prior conversation details such as legal proceedings or audit trails

## Costs
- Information loss is irreversible once compressed and re-fetching discarded content adds inference calls that may exceed the original savings
- Compression quality depends on the compressor model capability and a weak compressor introduces silent accuracy degradation
- The compression step itself adds latency and compute overhead that must be amortized across downstream savings
- Artifact tracking of specific details such as file paths, error messages, and code snippets remains weak across all known compression methods

## Instead of it
- [Context Caching](context-caching.md): Take it when the context fits and only its price or speed is the problem.
- [Agent Long-Term Memory](agent-long-term-memory.md): Take it when facts must survive after the session ends.

## Special form of
- [Context Engineering](context-engineering.md): It is one way to decide what the model sees: a shorter form of the old text.
