# Conversation History Management

Manage how prior messages in multi-turn LLM sessions are stored, compressed, and selectively fed to the model, keeping token usage within the context window while preserving conversational coherence.

Also called: Chat History Management, Context Window Management, Conversation Memory, Chat Memory Management, Message History Reduction

## Seen in these pages
- [Talk with a voice assistant in real time](../talk-with-a-voice-assistant-in-real-time.md): Saves the words that were really played, not the whole text that the model wrote.

## In a real project: onyx-dot-app/onyx
Onyx, a self-hosted chat and search tool for the documents of a company.

- What it does: For a long chat it sends a summary of the old part, the latest user question and the recent messages. It cuts only at safe places, so a tool call is never separated from its result.
- Limits: The summary can lose details, and making it is an extra model call. For short chats, sending all messages is simpler.
- What the model gets after the cut: system messages, summary, the current question and the recent part. https://github.com/onyx-dot-app/onyx/blob/5069d9ee7a9c/backend/onyx/agents/compaction.py#L229-L251
- The rule for places where a cut is allowed. https://github.com/onyx-dot-app/onyx/blob/5069d9ee7a9c/backend/onyx/agents/compaction.py#L254-L261
- 2026-11-07 (pull request, merged): "Follow-up questions can use the original evidence instead of receiving a placeholder or repeating the search." Earlier, old search results were replaced by a placeholder. Keeping them helps the next question. https://github.com/onyx-dot-app/onyx/pull/17294
- 2026-11-07 (pull request, merged): "Cold-cache calculations show why retention is not always cheaper." In the authors' tests, keeping old results was cheaper in long runs, but 4% dearer in one short run. It depends on the prompt cache, so measure your own case. https://github.com/onyx-dot-app/onyx/pull/17294

## Problem
Large language models are fundamentally stateless. They retain no memory between API calls, so the application layer must resupply the full conversation history with every request.

## How it works
Introduce a history management layer between the application and the LLM API that applies one or more reduction strategies before each call. The core mechanism treats the context window as a token budget with reserved allocations: system prompt and safety instructions receive the highest priority and are always preserved, tool definitions and retrieved context receive the next allocation, conversation history fills the remaining budget, and a response token reserve guarantees room for the model's output. Within the history allocation, strategies range from simple to sophisticated.

## Fits when
- Multi-turn chatbots or conversational agents where sessions routinely exceed five to ten exchanges
- Applications where API cost optimization matters because the LLM provider charges per input token
- Systems combining conversation history with RAG retrieval that must share a single token budget across history and retrieved documents
- Agent workflows where tool call outputs accumulate in the context across many reasoning steps

## Leave it out when
- Single-turn or stateless question-answering endpoints where no conversation history exists
- Applications where conversations are inherently short, under five turns, and always fit within the context window with room to spare
- Scenarios requiring perfect verbatim recall of every historical message such as legal transcripts or compliance audit logs
- Prototyping or development environments where simplicity outweighs cost optimization and context windows are large enough for all test conversations

## Costs
- Summarization strategies require additional LLM calls per turn, adding latency and cost that must be amortized over the tokens saved
- Information loss is inherent since no compression can fully replace verbatim messages, and critical details may be dropped or distorted in summaries
- Increased implementation complexity compared to the naive send-everything approach, with tuning required for window sizes, token limits, and summarization thresholds
- Summary quality depends on the summarization model's capability, and poor summaries compound errors across subsequent turns

## Instead of it
- [Agent Long-Term Memory](agent-long-term-memory.md): Take it when the agent must remember facts in later conversations.

## Special form of
- [Context Engineering](context-engineering.md): It decides which part of the conversation the model sees.

## Often used together in the pages
[Agent Evaluation](agent-evaluation.md), [Human-in-the-Loop (Approval Gate)](human-in-the-loop.md), [Tool Use (Function Calling)](tool-use.md), [Turn Detection](turn-detection.md), [Streaming Pipeline](streaming-pipeline.md), [Bounded Queue](bounded-queue.md)
