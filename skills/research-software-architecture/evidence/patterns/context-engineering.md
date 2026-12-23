# Context Engineering

Design dynamic systems that curate and deliver the right information, tools, and memory to an LLM's context window at the right time and format, enabling reliable multi-step agent behavior.

Also called: Context Window Management, Context Architecture, Context Curation, LLM Context Design

## Problem
Large language models operate within finite context windows that serve as their sole working memory during inference. As agents tackle complex multi-step tasks, several compounding failure modes emerge.

## How it works
Treat the LLM's context window as a scarce architectural resource and apply four complementary strategies to manage it across the agent lifecycle. Write strategies persist information outside the context window via scratchpads, structured notes files, and tiered memory stores that the agent can consult later without carrying the full payload in-context.

## Fits when
- Building AI agents that execute multi-step tasks autonomously over extended interactions spanning tens to hundreds of tool calls
- Production systems where hallucination, goal drift, or context confusion poses unacceptable risk to end users
- Applications requiring memory persistence and preference learning across multiple conversation sessions
- Agent architectures combining retrieval, reasoning, and real-world tool execution where input-to-output token ratios exceed fifty to one

## Leave it out when
- Simple single-turn question answering without tool use, memory, or multi-step reasoning requirements
- Stateless chatbots that reset context completely with each new conversation
- Demonstration-grade prototypes where reliability and coherence over many steps is not a concern
- Applications where the entire task including all relevant context fits comfortably within a single context window with substantial headroom

## Costs
- Introduces significant system complexity with multiple interdependent subsystems for memory, retrieval, compression, and orchestration that must be maintained in concert
- Adds latency from retrieval calls, context assembly pipelines, and memory lookups that run before each LLM inference turn
- Multi-agent isolation can increase total token consumption by an order of magnitude compared to single-agent approaches due to duplicated system prompts and context
- Compaction and summarization carry information loss risk where overly aggressive pruning discards subtle but critical context that only becomes important in later steps

## Instead of it
- [Retrieval-Augmented Generation](rag.md): Take it when the main problem is to find text in many documents.
- [Fine-Tuning](fine-tuning.md): Take it for a stable style or format. For facts that change, choose the context instead.

## Often used together in the pages
[Agent Evaluation](agent-evaluation.md), [Model Context Protocol](model-context-protocol.md), [Tool Use (Function Calling)](tool-use.md), [Plugin Architecture](plugin-architecture.md), [Semantic Versioning](semantic-versioning.md), [Least Privilege](least-privilege.md)
