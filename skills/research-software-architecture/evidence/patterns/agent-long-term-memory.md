# Agent Long-Term Memory

Give LLM agents persistent memory across sessions by storing episodic, semantic, and procedural memories outside the context window with in-turn retrieval and post-turn consolidation.

Also called: Persistent Agent Memory, Cross-Session Agent Memory, Agentic Memory, Long-Term Memory Layer, Memory-Augmented Agent

## In a real project: openai/codex
Codex CLI, OpenAI's coding agent.

- What it does: It builds memory from past sessions in two background steps. First a model extracts notes from each idle session, many in parallel. Then one agent, under a global lock, merges them into files that later sessions can read.
- Limits: Memory is not updated live: a session must be idle for some time first. It is made for one user on one computer, not for a service with many users.
- What step one does with each session. Secrets are removed before the notes are stored. https://github.com/openai/codex/blob/46819280253e/codex-rs/memories/README.md#L54-L63
- Only one process at a time may change the shared memory files. https://github.com/openai/codex/blob/46819280253e/codex-rs/memories/write/src/phase2.rs#L81-L88
- 2026-02-28 (commit): "tighten Codex memory-read behavior around stale facts and conflicting memory" Saved facts become old. The commit tells the agent when to check a fact again and when to correct the memory file itself, not only the answer. https://github.com/openai/codex/commit/5f7c38baa909
- 2026-04-28 (commit): "Usage-count or timestamp changes can reshuffle otherwise unchanged memories, making the workspace diff noisy" The merge step looks at what changed since the last run. A changing order looked like new content, so the order had to be stable. https://github.com/openai/codex/commit/fa127be25ff5

## Problem
Hosted language models do not retain anything between API calls. Even when an application adds within-session message buffering, the agent forgets the user the moment the session ends, and every new conversation restarts from a blank slate.

## How it works
Build a dedicated memory subsystem outside the LLM context window with three structured memory stores and two cleanly separated execution paths. The three memory types each capture a different kind of recall. Episodic memory stores discrete past events as records with timestamps, session identifiers, and outcome metadata, typically indexed in a vector store keyed by owner. Semantic memory stores atomic facts and preferences as assertions with optional validity windows, often kept in a vector store and, for relationship-rich domains, mirrored into a knowledge graph.

## Fits when
- Long-lived assistants where the same user returns across days, weeks, or months and expects the agent to remember preferences and prior context
- Agents that perform multi-step tasks spanning multiple sessions, such as project assistants, coding agents on a long-running codebase, or support agents handling reopened tickets
- Personalized agents where retrieval of user-specific preferences and history materially improves response quality over generic responses
- Systems where audit, rollback, or time-travel against prior agent state is a contractual or regulatory requirement

## Leave it out when
- Single-turn or single-session applications where each request is fully independent of all prior interactions
- Applications where conversation history reliably fits within the context window and never spans sessions
- Prototypes where the operational cost of running a vector store, background worker, and consolidation pipeline is not yet justified by user-visible benefit
- Strict-privacy use cases where storing user data beyond the session is not legally permitted and only ephemeral in-memory processing is allowed

## Costs
- Operating a dedicated memory subsystem with vector store, optional knowledge graph, hot-path service, and cold-path worker is a significant operational burden compared to stateless or session-only agents
- Cold-path LLM extraction adds one or more extra inference calls per turn worth of consolidation, and extraction errors propagate silently into the long-term store where they are hard to detect after the fact
- Memory quality degrades when conflict resolution misclassifies a real contradiction as a duplicate or vice versa, and detection requires running explicit memory benchmarks rather than catching the problem in regular logs
- Stale or wrong memories are worse than no memories because the agent acts with high confidence on outdated information, and users find this harder to debug than blank-slate behavior

## Instead of it
- [Conversation History Management](conversation-history-management.md): Enough when the agent must remember only the current conversation.
- [Retrieval-Augmented Generation](rag.md): Take it when the knowledge is in documents that people maintain, not in past sessions.
- [Context Compression](context-compression.md): Reduce tokens in an LLM context window by filtering, summarizing, or pruning content, lowering inference cost and latency while preserving information needed for accurate responses.
