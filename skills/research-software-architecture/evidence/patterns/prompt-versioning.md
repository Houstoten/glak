# Prompt Versioning

Treat each prompt as a versioned immutable artifact bundled with its model and sampling parameters, fetched at runtime by a mutable label so rollout, A/B testing, eval gating, and rollback happen without redeploying code.

Also called: Prompt Registry, Prompt Management, Prompt as Code, Prompt CMS, LLM Prompt Versioning

## Seen in these pages
- [Connect an application to a language model and keep the model replaceable](../connect-an-app-to-language-models.md): Gives each prompt a version that is stored with the result, so that a change can be found and undone.
- [Get data in a fixed form from a language model, and trust only what was checked](../get-reliable-structured-output-from-a-model.md): Stores which prompt, schema and model made a result, so that old results can be found and made again.
- [Find out whether a prompt or model change makes the answers better](../test-the-quality-of-model-answers.md): Records which prompt, model, cases and scoring rule made a number. Otherwise two numbers cannot be compared.
- [Generate and deliver scheduled reports written by an LLM](../write-scheduled-reports-with-an-llm.md): Keeps prompts in the repository, so that a change is reviewed and can be undone.

## Problem
Production LLM applications live or die by their prompts, yet most teams still ship them the way they shipped configuration in 2008 — string literals committed alongside application logic, mutated in place, and pushed live only when the next container image rolls out.

## How it works
Move prompts out of application code into a dedicated registry where every save creates a new immutable version with a monotonically increasing identifier or content hash. Each version captures the full behavioral contract — the template text, the model name, sampling parameters such as temperature and max tokens, few-shot examples, embedded tool schemas, and the expected output format — so the bundle is reproducible byte for byte.

## Fits when
- Multiple prompt versions are in active iteration and need to be compared on real traffic
- Non-engineer collaborators (product, content, support) own the wording and need to ship changes without engineering
- Incident response requires reproducing the exact prompt that produced a flagged output weeks or months ago
- A regression bar (golden dataset, judge scores) exists or is being built and should gate promotion

## Leave it out when
- A single prompt that has not changed in months — the registry overhead exceeds the benefit
- A prototype where prompt wording is changing hourly and the bottleneck is engineering judgment, not deployment
- Strict latency budgets that cannot tolerate even a cached registry lookup on the inference path
- Air-gapped or fully offline environments where no registry can be reached and no local cache is acceptable

## Costs
- Adds a registry service or platform dependency that becomes a soft single-point-of-failure for every model call unless a local fallback is in place
- A naive integration treats the registry as synchronous on the request path, adding network latency to every inference
- Versioning only the text and not the model or parameters leaks behavioral changes through the side door, producing silent regressions when a temperature is bumped
- A/B routing makes outputs non-deterministic across users, complicating debugging and analytics aggregation

## Instead of it
- [Canary Deployment](canary-deployment.md): Reduce release risk by routing a small percentage of production traffic to the new version, monitoring metrics, and incrementally promoting or rolling back based on observed health.
- [Model Registry](model-registry.md): Give every trained or downloaded model a fixed version with its files, origin and test results, and let a named pointer say which version is in use.

## Often used together in the pages
[LLM as Judge](llm-as-judge.md), [Structured Output](structured-output.md), [Retry](retry.md), [Timeout](timeout.md), [Agent Evaluation](agent-evaluation.md), [Guardrails](guardrails.md)
