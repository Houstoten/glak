# Agentic RAG

Embed autonomous agents into the retrieval-augmented generation pipeline to iteratively plan queries, route across heterogeneous sources, validate context, and self-correct before generation.

Also called: Agentic Retrieval-Augmented Generation, Agentic Retrieval, Agent-Driven RAG, Self-Correcting RAG, Adaptive RAG

## Problem
Standard retrieval-augmented generation follows a rigid linear pipeline: embed the user query, retrieve top-K documents via similarity search, inject them into a prompt, and generate a response in a single pass. This one-shot architecture creates several critical failure modes for non-trivial queries.

## How it works
Replace the linear retrieve-generate pipeline with an agent-controlled reasoning loop that can plan, execute, evaluate, and iterate. The LLM agent receives the user query and enters a reasoning cycle: analyze the query and decide whether retrieval is needed, select appropriate tools and data sources, formulate optimized sub-queries, execute retrieval, evaluate the quality and relevance of returned context, decide whether to re-retrieve with refined queries or proceed to generation, and finally generate the response grounded in validated context.

## Fits when
- Complex queries requiring information from multiple heterogeneous sources such as SQL databases, document stores, and external APIs
- Multi-hop reasoning tasks where intermediate retrieval results inform subsequent queries
- Enterprise knowledge management spanning diverse data stores and formats where a single retrieval mechanism is insufficient
- Compliance and regulatory analysis requiring repeated fact verification against authoritative sources

## Leave it out when
- Simple FAQ-style queries answerable from a single knowledge base where naive RAG achieves adequate results
- Latency-critical applications where sub-second response times are required and multi-step reasoning is prohibitive
- Cost-constrained environments where multiple LLM calls per query exceed the budget for per-request inference
- Predictable rule-based retrieval scenarios where deterministic routing eliminates the need for agent reasoning

## Costs
- Increased latency from multiple LLM inference calls per query for planning, retrieval evaluation, and generation, adding two to ten times the response time of naive RAG
- Higher cost because token consumption scales with iteration count and number of agent calls, with each reflection and grading step consuming additional tokens
- Less predictable behavior since agent decisions are non-deterministic, making testing and debugging harder than deterministic pipelines
- Coordination complexity where multi-agent systems require careful orchestration, error handling, and fallback logic across specialized retrieval agents
