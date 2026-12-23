# Tree of Thought

Explore multiple reasoning paths as a tree of intermediate thoughts, using LLM self-evaluation and classical search algorithms to enable backtracking and deliberate problem solving.

Also called: Tree of Thoughts, ToT, ToT Prompting, Tree-of-Thought Reasoning

## In a real project: promptfoo/promptfoo
promptfoo, a tool for testing applications that use language models.

- What it does: Its attack test "jailbreak:tree" searches a tree. A model writes several new versions of each attack, another model scores the answers, and only the best versions go to the next level.
- Limits: The branches are attack prompts tested on a real target, not steps of private reasoning, so this is a close relative of the pattern. It does not return to dropped branches. The default limit is 250 attempts, which shows the cost.
- Only the versions with the best scores survive a level. https://github.com/promptfoo/promptfoo/blob/456b558ed78a/src/redteam/providers/iterativeTree.ts#L461-L462
- Limits for attempts, depth, width and lack of progress. https://github.com/promptfoo/promptfoo/blob/456b558ed78a/src/redteam/providers/iterativeTree.ts#L112-L122
- 2026-12-10 (pull request, merged): "A new high could leave earlier misses in the count, stopping the search early." The rule for "no progress" used two different best scores. It could stop too early or pay for extra calls. Test the stop rule with fixed scores. https://github.com/promptfoo/promptfoo/pull/11963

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

## Instead of it
- [Chain of Thought](chain-of-thought.md): Take it first. One line of reasoning is much cheaper and often enough.
- [Self-Correction Loop](self-correction-loop.md): Take it when one attempt plus a clear error message leads to the solution.
- [Few-Shot Prompting](few-shot-prompting.md): Steer a language model toward desired output behavior by embedding a small number of input-output demonstration pairs directly in the prompt, enabling in-context learning without parameter updates.
- [Generator-Critic](generator-critic.md): Separate generation and evaluation into two decoupled LLM roles that iterate through structured feedback until outputs satisfy acceptance criteria or an iteration budget is exhausted.
- [Prompt Chaining](prompt-chaining.md): Decompose a complex task into a fixed sequence of focused LLM calls where each step processes the previous output, trading latency for accuracy, controllability, and auditability.
- [ReAct Agent](react-agent.md): Interleave explicit reasoning traces with tool-invoked actions in an iterative loop, enabling an LLM agent to plan, gather external data, and adapt its strategy from observed results.

## Needs
- [LLM as Judge](llm-as-judge.md): A model scores each branch, unless code can score it.

## Special form of
- [Chain of Thought](chain-of-thought.md): Elicit multi-step reasoning from large language models by structuring prompts with intermediate derivation steps, decomposing complex problems into auditable sub-computations before the final answer.
