# Hallucination Detection

Verify that LLM-generated content is faithful to provided source material and factually grounded by decomposing output into atomic claims and evaluating each claim against available evidence.

Also called: Faithfulness Verification, Groundedness Checking, LLM Output Fact-Checking, Claim Verification Pipeline

## Problem
Large language models generate fluent, confident text regardless of whether the underlying claims are true or supported by the context provided to them. Hallucinations manifest as fabricated facts, invented citations, incorrect attributions, distorted source material, and entities that do not exist.

## How it works
Interpose a post-generation verification layer that decomposes LLM output into atomic claims and evaluates each claim against available evidence using one or more complementary detection strategies. The pipeline operates in three phases. First, claim extraction breaks the generated response into discrete, independently verifiable statements using either an LLM prompt or a lightweight constituency parser.

## Fits when
- RAG pipelines where generated responses must be faithful to retrieved context and hallucinated content poses user or business risk
- Customer-facing AI assistants in healthcare, finance, or legal domains where factual accuracy has regulatory or liability implications
- Agentic AI systems where hallucinated tool parameters, API endpoints, or action sequences could trigger incorrect real-world side effects
- Content generation pipelines producing articles, summaries, or reports that will be published or consumed without human review

## Leave it out when
- Creative writing, brainstorming, or ideation applications where novel content generation is the desired behavior
- Internal prototyping or experimentation where latency overhead from verification is unacceptable and outputs are reviewed manually
- Applications with extremely tight latency budgets (sub-100ms end-to-end) that cannot tolerate any post-generation verification overhead
- Simple classification or extraction tasks where the output space is constrained and hallucination risk is negligible

## Costs
- Adds latency to every generation, with NLI-based verification taking 50-200ms per claim and self-consistency requiring N additional model samples
- Self-consistency detection multiplies inference cost by the sample count, making it expensive for high-throughput production workloads
- NLI models have inherent accuracy limitations and may produce false positives on valid paraphrases or false negatives on plausible-sounding fabrications
- Claim extraction quality directly bounds detection accuracy — poorly segmented claims merge multiple facts into single units that cannot be individually verified
