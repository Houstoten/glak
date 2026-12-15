# LLM as Judge

Employ a capable large language model to assess the quality of outputs produced by another LLM system, using structured rubrics and scoring criteria to approximate human judgment at scale.

Also called: LLM-as-a-Judge, LLM Evaluator, AI Judge, Model-Based Evaluation

## Problem
Evaluating LLM-generated text is fundamentally difficult because many valid responses exist for any given prompt, and no single reference answer captures the full range of acceptable outputs.

## How it works
Submit the LLM system's output, along with the original input, evaluation criteria expressed as a rubric, and optionally a reference answer, to a separate judge LLM that is typically more capable than the system under evaluation. The judge produces a structured assessment containing a numerical score, a categorical label, or a preference ranking, accompanied by chain-of-thought reasoning that explains the verdict. Three primary paradigms exist. Pointwise scoring evaluates a single prompt-response pair against a rubric on a defined scale, typically one to five.

## Fits when
- Evaluating subjective qualities where traditional metrics fail, including tone, helpfulness, coherence, safety, and creativity
- Production monitoring of LLM systems at scale with hundreds to thousands of outputs per day requiring quality signals
- Development-time evaluation for comparing model versions, prompt variations, or RAG pipeline configurations
- Regression testing after system changes where exact-match assertions are too brittle for non-deterministic outputs

## Leave it out when
- Tasks with clear deterministic correct answers where exact match or traditional metrics suffice
- Real-time guardrails requiring sub-hundred-millisecond validation latency incompatible with LLM judge inference time
- Privacy-sensitive data that cannot be sent to external LLM APIs for evaluation
- Severely constrained evaluation budgets where per-evaluation LLM API call costs are prohibitive

## Costs
- Position bias where judges favor responses based on prompt position, with GPT-4 preferring first position and ChatGPT preferring second
- Verbosity bias producing strong preference for longer responses regardless of quality, with some models favoring verbose outputs over ninety percent of the time
- Self-enhancement bias where models favor their own outputs, with self-selection rates significantly exceeding human preference baselines
- Non-determinism from identical inputs producing different scores across runs due to LLM sampling variance
