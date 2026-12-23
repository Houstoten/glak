# Constitutional AI

Align LLM behavior by having the model critique and revise its own outputs against explicit natural-language principles, replacing human preference annotation with AI-generated feedback.

Also called: CAI, Principle-Based Alignment, RLAIF, Self-Critique with Principles, Constitutional Self-Revision

## In a real project: langchain-ai/langchain
LangChain, a widely used library for applications with language models.

- What it does: Its ConstitutionalChain checks an answer against a list of written principles. For each principle a model first writes a critique and then, if needed, a new version of the answer.
- Limits: It only corrects answers while the application runs and does not train a model. The class is deprecated, so take the idea, not the class.
- Critique and revision, one principle after another. Earlier principles are not checked again. https://github.com/langchain-ai/langchain/blob/eb1711ddbe53/libs/langchain/langchain_classic/chains/constitutional_ai/base.py#L269-L299
- 2023-08-14 (issue): "ConstitutionalChain may violate earlier principals when given more than one" A later principle can change the answer so that it breaks an earlier one. Our advice: check all principles again at the end, or put them in one check. https://github.com/langchain-ai/langchain/issues/9189
- 2024-08-12 (pull request, merged): "ConstitutionalChain: deprecate + add langgraph replacement example to API ref" The ready-made class was replaced by an example that users build themselves. https://github.com/langchain-ai/langchain/pull/25310

## Problem
Reinforcement learning from human feedback requires tens of thousands of manually annotated preference labels to train reward models, making alignment expensive, slow, and difficult to scale.

## How it works
Replace opaque human preference labels with a curated set of explicit natural-language principles (a "constitution") and a two-phase training pipeline that uses the model itself to generate both supervised training data and preference labels. In the first phase (supervised self-critique), the model generates responses to prompts, then critiques each response against a randomly sampled constitutional principle, and revises the response to better align with that principle.

## Fits when
- Training or fine-tuning LLMs that must balance safety with helpfulness and substantive engagement on sensitive topics
- When human preference annotation is too expensive or slow to scale across multiple safety dimensions, languages, or domains
- When alignment objectives need to be transparent, auditable, and updatable without re-collecting preference data
- When building AI systems that must explain their reasoning about safety decisions to users or compliance reviewers

## Leave it out when
- When ground-truth evaluation criteria exist and deterministic validation is feasible, making self-critique unnecessary
- For tasks where the base model lacks sufficient capability to perform meaningful self-reflection and critique
- When adversarial robustness against prompt injection is the primary concern, as external validators provide stronger guarantees
- In regulatory contexts requiring human-in-the-loop approval for every individual decision

## Costs
- Synthetic preference data is low-noise but high-bias, as the model's own tendencies systematically influence which responses it prefers during comparison
- Self-preference bias causes models to favor outputs similar to their own generation distribution during the RLAIF evaluation phase
- Requires a sufficiently capable base model for effective self-critique, as small or weak models produce critiques that fail to identify genuine safety violations
- Principle conflicts are difficult to resolve when multiple constitutional rules apply to the same situation with contradictory guidance

## Instead of it
- [Guardrails](guardrails.md): Take it when a rule must always hold. Code or a separate check can block an answer, while a critique only suggests a better one.
- [Generator-Critic](generator-critic.md): Take it when the goal is quality of the work and not a fixed list of principles.
- [Self-Correction Loop](self-correction-loop.md): Enable LLM agents to iteratively detect and fix errors in their own output by grounding the verification step in deterministic executable feedback rather than subjective self-critique.

## Needs
- [Chain of Thought](chain-of-thought.md): Elicit multi-step reasoning from large language models by structuring prompts with intermediate derivation steps, decomposing complex problems into auditable sub-computations before the final answer.
- [Prompt Chaining](prompt-chaining.md): Decompose a complex task into a fixed sequence of focused LLM calls where each step processes the previous output, trading latency for accuracy, controllability, and auditability.

## Special form of
- [Reflection](reflection.md): It is reflection in which the critique follows written principles.
