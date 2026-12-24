# Agent Cost Budgeting

Enforce hard and soft monetary or token budgets on LLM and agent traffic per tenant, feature, user, and model so that runaway loops cannot exhaust spend before alerts can react.

Also called: LLM Budget Enforcement, Token Spend Caps, Agent Cost Guardrails, Per-Tenant Token Quota, Cost Circuit Breaker

## Seen in these pages
- [Keep parallel jobs, their data and their costs apart](../keep-parallel-jobs-and-their-costs-apart.md): Limits spend per job or customer, based on the same records.
- [Let an AI agent run commands and change files without losing control](../let-an-ai-agent-use-tools-safely.md): Stops a run after a set number of steps or amount of money, also when the model repeats the same call. Make it required for runs that nobody watches.
- [Translate and dub video or audio](../translate-and-dub-video-or-audio.md): Counts the cost for each finished minute and stops a job that would become too expensive.

## Problem
Generative-agent traffic is uniquely prone to cost runaway. ReAct-style loops append every observation to the next prompt, so token consumption per run grows roughly quadratically in the number of steps, and a single misbehaving agent left unattended can burn through hundreds or thousands of dollars overnight.

## How it works
Sit a budget-enforcement component on the request path between the agent and the LLM provider — typically inside the model gateway or as middleware behind it — and refuse calls whose attributed key would exceed its cap. Every request carries attribution metadata along at least four dimensions: tenant, feature or product surface, user, and model, propagated as mandatory headers so there is no unknown bucket.

## Fits when
- Multi-tenant LLM products where one customer's spend must not consume another customer's quota and per-tenant pricing assumes a bounded blast radius
- Agentic systems that recurse, fan out into sub-agents, or run ReAct loops where token cost grows super-linearly in step count and a single broken run can dwarf a day's normal traffic
- CI/CD or background workloads that run without human pacing and cannot rely on a human cancelling a runaway pipeline before invoices arrive
- Regulated or fixed-price commercial offerings where per-customer cost SLAs are contractual and breach has legal or financial consequences beyond the overspend itself

## Leave it out when
- Single-developer prototypes where provider-side soft alerts and manual oversight are sufficient and the marginal cost of an outage exceeds the marginal cost of an overspend
- Air-gapped or self-hosted-only deployments where token cost is fixed compute capacity rather than a cash variable that needs to be bounded
- Latency-critical paths where the additional pre-flight check and shared-counter lookup cannot fit inside the service-level objective
- Services with a single tenant and a single feature where attribution-free observability and a provider-level cap cover the entire exposure

## Costs
- Pre-flight cost estimation diverges from actual usage when models stream long completions, so post-call reconciliation leaves brief over-quota windows during which a key's true spend exceeds its cap
- Hard caps can cut off paying customers mid-task; mis-calibrated thresholds turn a cost guardrail into a customer-visible incident worse than the over-spend would have been
- Multi-window enforcement (a 24-hour and a 30-day cap on the same key) creates non-obvious precedence behaviour that has shipped as bugs even in mature commercial gateways
- Distributed counter synchronisation across gateway replicas can permit brief over-quota bursts before the shared state converges, particularly under high request fan-out

## Needs
- [Trajectory Logs](trajectory-logs.md): Capture every step of an agent run as a structured, queryable, replayable artifact that drives debugging, evaluation, and downstream model training from a single instrumentation pass.

## Often used together in the pages
[Audit Log](audit-log.md), [Human-in-the-Loop (Approval Gate)](human-in-the-loop.md), [Checkpointing](checkpointing.md), [Model Gateway (LLM Gateway)](model-gateway.md), [Correlation ID Propagation](correlation-id-propagation.md), [Reconciliation](reconciliation.md)
