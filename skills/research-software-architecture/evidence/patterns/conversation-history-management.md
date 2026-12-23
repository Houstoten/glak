# Conversation History Management

Manage how prior messages in multi-turn LLM sessions are stored, compressed, and selectively fed to the model, keeping token usage within the context window while preserving conversational coherence.

Also called: Chat History Management, Context Window Management, Conversation Memory, Chat Memory Management, Message History Reduction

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
