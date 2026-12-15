# Tree of Thought

Explore multiple reasoning paths as a tree of intermediate thoughts, using LLM self-evaluation and classical search algorithms to enable backtracking and deliberate problem solving.

Also called: Tree of Thoughts, ToT, ToT Prompting, Tree-of-Thought Reasoning

## Problem
Standard large language model inference operates as token-level, left-to-right autoregressive generation. Each token is produced without the ability to explore alternative continuations, backtrack from dead ends, or perform strategic lookahead.

## How it works
Structure the problem-solving process as a tree search over coherent intermediate reasoning units called thoughts. Each thought represents a meaningful chunk of progress toward the solution, sized between a single token and a full answer. The framework requires four task-specific design decisions. First, thought decomposition determines the granularity of intermediate steps, such as a single arithmetic equation for Game of 24 or a paragraph plan for creative writing.

## Fits when
- Multi-step reasoning problems where early decisions critically affect outcomes and exploration of alternatives is essential
- Tasks where single-pass chain-of-thought prompting achieves below 20% success rate and the accuracy gap justifies increased computational cost
- Creative or open-ended tasks where diversity of approaches improves quality, such as story planning or strategic brainstorming
- Constraint satisfaction problems requiring backtracking, such as puzzle solving, scheduling, or planning tasks

## Leave it out when
- Real-time applications where multi-second latency from dozens of sequential LLM calls is unacceptable
- Simple sequential reasoning tasks where chain-of-thought already achieves high accuracy without branching
- Resource-constrained environments where the 10x to 100x increase in API calls and token consumption exceeds budget
- Tasks where the LLM cannot reliably evaluate intermediate solution quality, causing the search heuristic to misdirect

## Costs
- High computational cost requiring orders of magnitude more LLM calls than single-pass methods, with typical problems needing 50 to 100 separate generation and evaluation calls
- Increased latency from sequential tree traversal, especially depth-first search with backtracking, making the pattern unsuitable for real-time interactive applications
- Significant task-specific prompt engineering required for decomposition strategy, generation prompts, evaluation prompts, and hyperparameter tuning with no universal plug-and-play configuration
- Evaluation reliability depends entirely on the LLM's self-assessment capability, and unreliable evaluations can misdirect the entire search toward suboptimal branches
