# Agentic RAG

Embed autonomous agents into the retrieval-augmented generation pipeline to iteratively plan queries, route across heterogeneous sources, validate context, and self-correct before generation.

Also called: Agentic Retrieval-Augmented Generation, Agentic Retrieval, Agent-Driven RAG, Self-Correcting RAG, Adaptive RAG

## In a real project: onyx-dot-app/onyx
Onyx, a self-hosted chat and search tool for the documents of a company.

- What it does: Search is a tool in the chat loop. The model decides whether to search, reads the result, and may search again with a new query. In the last allowed step the tools are taken away, so the model must answer.
- Limits: The number of steps is the only hard stop shown here. A model that searches too often still costs time and money before it reaches that limit.
- The model may choose tools freely until the last step. https://github.com/onyx-dot-app/onyx/blob/5069d9ee7a9c/backend/onyx/chat/agent.py#L864-L871
- After the first search, Onyx no longer adds its own versions of the query. https://github.com/onyx-dot-app/onyx/blob/5069d9ee7a9c/backend/onyx/chat/agent.py#L798-L804
- 2026-12-03 (pull request, merged): "Every way to ask for deep research now picks the skill, so nothing starts the old agent." Onyx removed its separate research agent. Deep research is now written instructions for the normal chat loop. https://github.com/onyx-dot-app/onyx/pull/19039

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

## Instead of it
- [Advanced RAG](advanced-rag.md): Take it when the search itself is weak, but one round is enough.
- [Retrieval-Augmented Generation](rag.md): Take it when one search answers most questions. It is cheaper, faster and easier to test.
- [Graph RAG](graph-rag.md): Augment LLM generation by building knowledge graphs from source documents and traversing entity relationships for multi-hop reasoning and global summarization beyond flat vector retrieval.

## Needs
- [Tool Use (Function Calling)](tool-use.md): The model must be able to call search as a tool.

## Special form of
- [Agentic Loop](agentic-loop.md): It is an agent loop in which the main tool is search.
- [Retrieval-Augmented Generation](rag.md): Augment large language model generation with relevant information retrieved from external knowledge sources at inference time, producing factually grounded responses without retraining the model.
