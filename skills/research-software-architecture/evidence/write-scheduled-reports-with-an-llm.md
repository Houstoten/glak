# Generate and deliver scheduled reports written by an LLM

Produce a report per customer and period with several model calls, and deliver it once, with correct numbers, even when a step fails or is repeated.

## In short

**Usual way:** We found no survey of this exact task. In our judgement, most teams start with an ordinary scheduled job that loads the data, makes one or a few model calls, saves the text and sends it. Providers advise the simplest solution first, and a fixed reply shape when code reads the answer. You need separate stages with saved results when a run is long, expensive or has many recipients.

**Simpler option:** Keep one process and split the function into load, generate, store and deliver. Save the finished text in a table row for customer and period before sending, and let a retry start from that row. A workflow engine is not needed until runs are long or often interrupted.

**Too much when:** One model call writes a short summary for internal use. A plain function and a retry are enough. A person reads and sends every report by hand.

**Traps:**
- **A delivery retry never calls the model again.** Without checkpointing, an email error repeats all model calls. The customer pays or waits twice, and the second text differs from the first.
- **Numbers in the report come from code, not from the model.** Without structured-output that separates numbers from prose, the model can state a plausible but wrong value, and no error is raised.
- **One recipient gets one report per period, unless a person asks to send it again.** Without idempotent-operations, a worker that dies after sending makes the next one send again.
- **A failed or incomplete report is visible as such.** Without a separate status, an error message or a half-finished text is delivered as if it were the report.

**Try first:** Let generation succeed and make sending fail twice, then recover. Expect: One report arrives. The number of model calls does not grow.

**Sources:**
- Anthropic, building effective agents: "we recommend finding the simplest solution possible, and only increasing complexity when needed" https://www.anthropic.com/research/building-effective-agents
- Zalando, an online fashion shop, 2025: A chain of model calls turns thousands of incident reports into one report about repeated causes. Each step has one task and a result that people can read. Early small models invented facts in up to 40% of cases. With a stronger model about 10% of causes were still wrongly named. People first checked every output, later 10 to 20%. https://engineering.zalando.com/posts/2025/09/dead-ends-or-data-goldmines-ai-powered-postmortem-analysis.html
- PostHog/posthog: The whole job as five coarse stages, each a workflow step. https://github.com/PostHog/posthog/blob/91bf421c3992/posthog/temporal/ai_observability/eval_reports/workflow.py#L287-L295
- apache/superset: A send that may have arrived is not repeated. A connection that never opened is. https://github.com/apache/superset/blob/b8dd877c208d/superset/reports/notifications/webhook.py#L65-L85

## Fits when
- Reports are created on a schedule and people act on them or pay for them.
- One report needs several slow, paid model calls.
- One long function loads data, calls the model, assembles, renders and sends, so a late failure repeats everything.

## Too much when
- One model call writes a short summary for internal use. A plain function and a retry are enough.
- A person reads and sends every report by hand.
- The steps cannot be known in advance. Then an agent loop writes the content, but storing and sending stay separate steps.

## Simpler option
Keep one process and split the function into load, generate, store and deliver. Save the finished text in a table row for customer and period before sending, and let a retry start from that row. A workflow engine is not needed until runs are long or often interrupted.

## What most teams do
We found no survey of this exact task. In our judgement, most teams start with an ordinary scheduled job that loads the data, makes one or a few model calls, saves the text and sends it. Providers advise the simplest solution first, and a fixed reply shape when code reads the answer. You need separate stages with saved results when a run is long, expensive or has many recipients.

**The examples below:** PostHog's five stages in a workflow engine fit a product that sends reports for many customers. Superset, with a scheduler and a job queue, shows the usual way to send reports, but no model writes its text.
- Anthropic, building effective agents (guide): "we recommend finding the simplest solution possible, and only increasing complexity when needed" A provider advises a simple design first. It speaks about applications with a model in general, not about reports. https://www.anthropic.com/research/building-effective-agents
- OpenAI documentation, structured outputs (official docs): "We recommend always using Structured Outputs instead of JSON mode when possible." A fixed reply shape is the provider's normal advice when code reads the answer. https://developers.openai.com/api/docs/guides/structured-outputs
- Apache Superset documentation, alerts and reports (official docs): "must contain schedule for reports.scheduler" A widely used reporting tool uses an ordinary job scheduler and queue to send reports. https://superset.apache.org/admin-docs/configuration/alerts-reports/

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Zalando, an online fashion shop, 2025:** A chain of model calls turns thousands of incident reports into one report about repeated causes. Each step has one task and a result that people can read. Early small models invented facts in up to 40% of cases. With a stronger model about 10% of causes were still wrongly named. People first checked every output, later 10 to 20%. "We are still using human expertise to proofread the final report" **For you:** Save a readable result after each step and check all of them at the start. Reduce the checks only when you have counted the errors. This report is for their own engineers and is not sent on a schedule, so it says nothing about delivery. https://engineering.zalando.com/posts/2025/09/dead-ends-or-data-goldmines-ai-powered-postmortem-analysis.html
- **StewArt Media, a small agency, about an assistant for one client, 2026:** A model worked out the staff's hours from an appointment schedule. It mixed up records and sounded sure, and a stronger model was not enough. They moved the calculation to normal code, which refuses to give a total when the data is unclear. The model now only fetches and explains the result. "The calculation itself belongs in ordinary software with tests." **For you:** Calculate every number in code and let the model write only the text around it. Stop with a clear message when the data is unclear. This was a chat assistant for finished pay periods, not a scheduled report, and it was still being tested. https://buttondown.com/media/archive/i-stopped-letting-the-ai-do-the-payroll-maths/

Not found: A company that reports on generating and sending reports by a model to customers on a schedule, including double sending or missed reports. We found only guides, demonstrations and pages by sellers.

## Patterns in it
- [Durable Execution](patterns/durable-execution.md) (optional): Runs the few coarse stages, each with its own timeout and retry rule. A plain job with a saved state per stage also works.
- [Data Transfer Object](patterns/data-transfer-object.md): Typed input and output for each stage, so that a stage can be tested and replaced alone.
- [Checkpointing](patterns/checkpointing.md): Saves the result of the expensive stage, so that a retry does not pay for it again.
- [Idempotent Operations](patterns/idempotent-operations.md): A stored fact for report, period and recipient, so that a repeated run does not send twice.
- [Structured Output](patterns/structured-output.md): Lets the model fill only its own fields. Numbers and fixed layout come from code.
- [Production Regression Detection](patterns/production-regression-detection.md) (optional): Tests prompt and model changes on past cases, and watches real reports afterwards.
- [Scheduled Jobs](patterns/scheduled-jobs.md): Creates one run for each customer and period, also when several servers or schedulers are up.
- [Retry](patterns/retry.md): Repeats a failed stage alone. A send whose result is unclear follows your written rule instead.
- [Timeout](patterns/timeout.md): Limits each stage and each model call.
- [Prompt Versioning](patterns/prompt-versioning.md): Keeps prompts in the repository, so that a change is reviewed and can be undone.
- [Reconciliation](patterns/reconciliation.md) (optional): Compares promised with delivered reports, so that a missing one is noticed.
- [Fan-Out / Fan-In](patterns/fan-out-fan-in.md) (optional): Gathers facts for several sections in parallel before one writing step.
- [LLM as Judge](patterns/llm-as-judge.md) (optional): Checks quality with a model, after its marks have been compared with those of your experts.
- [Feature Toggle](patterns/feature-toggle.md) (optional): Switches between the old and new version for a short time.
- [Guardrails](patterns/guardrails.md) (optional): Treats customer data as untrusted text. Required if the data contains text that other people wrote.
- [Hallucination Detection](patterns/hallucination-detection.md): The check before storing asks whether each number belongs to the right metric, period and customer. This is a narrow form of the pattern that code can do.
- [Plan-and-Execute](patterns/plan-and-execute.md): In the PostHog AI subscriptions, a model plans the queries, code runs them, and a saved plan can be used again for the next report.
- [Prompt Chaining](patterns/prompt-chaining.md): Separates planning the queries from writing the text in the PostHog AI subscriptions, with checks in code between them.

## Related pages
- [Connect an application to a language model and keep the model replaceable](connect-an-app-to-language-models.md)
- [Delete everything about a user or customer, in every store, and be able to show it](delete-a-users-data-completely.md)
- [Know when an item that passes through several services is finished](know-when-an-item-is-finished-across-services.md)
- [Get data in a fixed form from a language model, and trust only what was checked](get-reliable-structured-output-from-a-model.md)

## How it fits together
Our summary, not evidence.
1. Create the run for customer and period, with its time zone and exact dates. If it exists, continue it.
2. Load the data and compute every number in code.
3. Call the model for the prose only, through one wrapper with a time limit, retries in one layer only, and cost recording. Give each run its own state object.
4. Gather facts per section in parallel if that saves time, but let the writing step see the whole outline or the other sections, or the parts repeat and contradict each other.
5. Keep prompts in the repository, in their own module. Use one pipeline with a table of report types, their sections and prompts, and pass one settings object to every stage. An unknown type is an error.
6. Check the result: required parts, allowed length, and that each number belongs to the right metric, period and customer. If it fails, store a status, never an error text as the report.
7. Treat text in the data as untrusted, because it can contain instructions for the model. Escape the text of the model when you render it, and remove images and links that your code did not add. They can send data out.
8. Store the finished report as structured content.
9. Render each format from the stored content. Do not send a partial file.
10. Send the stored version to each recipient and record each success. A retry sends the same content and never calls the model.
11. Compare promised with delivered reports and tell a person about gaps.
12. For quality, read real failures first and write a plain pass or fail check for each kind. Use a model as a judge only after comparing it with the marks of your own experts.
13. To replace an old version, put the new one behind a short-lived switch, try the way back once, and delete the old path soon. Never let a comparison run send, save or charge.

## What must stay true
- **A delivery retry never calls the model again.** Without checkpointing, an email error repeats all model calls. The customer pays or waits twice, and the second text differs from the first.
- **Numbers in the report come from code, not from the model.** Without structured-output that separates numbers from prose, the model can state a plausible but wrong value, and no error is raised.
- **One recipient gets one report per period, unless a person asks to send it again.** Without idempotent-operations, a worker that dies after sending makes the next one send again.
- **A failed or incomplete report is visible as such.** Without a separate status, an error message or a half-finished text is delivered as if it were the report.
- **Code moves and prompt or model changes are released separately.** If both change together, nobody can tell which one changed the text.

## Tests worth having
- **Mail server down:** Let generation succeed and make sending fail twice, then recover. Expect: One report arrives. The number of model calls does not grow.
- **Crash after sending:** Kill the worker after the send and before the success is recorded. Expect: The run continues by the rule you wrote down: a stable key at the mail service, or a person is told. It is not decided by chance.
- **Refactoring check:** Run old and new code on the same recorded model replies for several real periods and report types, and also compare the outgoing prompts. Expect: Text, prompts, number of calls and cost are the same. A changed prompt fails the test, even if the recorded reply still fits.
- **Two reports at once:** Generate reports for two customers together, with different data. Expect: Each contains only its own data, numbers and cost.
- **Clock change:** Schedule Friday 18:00 in a time zone far from UTC, across a daylight saving change. Expect: It arrives on Friday at 18:00 local time, once.

## PostHog/posthog
PostHog, a product analytics platform. Two features write scheduled reports with a model in Python: evaluation reports and AI subscriptions, sent by email or Slack. License: MIT, with the ee directory under its own license.

**Limits of this example:** The generate stage is one long step. In evaluation reports we saw no saved state inside it, so a crash there repeats its model calls. We read the code and did not run it, and we found no published results on quality or cost.

**Code and documents:**
- The whole job as five coarse stages, each a workflow step. https://github.com/PostHog/posthog/blob/91bf421c3992/posthog/temporal/ai_observability/eval_reports/workflow.py#L287-L295
- Numbers are a separate field, filled by code. https://github.com/PostHog/posthog/blob/91bf421c3992/posthog/temporal/ai_observability/eval_reports/report_agent/schema.py#L3-L8
- Delivery receives only ids and loads the stored report. https://github.com/PostHog/posthog/blob/91bf421c3992/posthog/temporal/ai_observability/eval_reports/delivery.py#L581-L594
- If an earlier attempt already produced the report, it is reused. https://github.com/PostHog/posthog/blob/91bf421c3992/products/subscriptions/backend/temporal/ai_subscription/activities.py#L266-L272
- Sending reads the stored text, so a send retry never writes a new one. https://github.com/PostHog/posthog/blob/91bf421c3992/products/subscriptions/backend/temporal/ai_subscription/activities.py#L379-L381

**What the authors wrote** (the part after the quote is our reading):
- 2026-11-15 (pull request, merged): "It started after #134096 and the gpt-6-luna switch in #134851." A formatting change and a model switch came close together, and reports lost their layout. The fix was tested with 30 model runs. https://github.com/PostHog/posthog/pull/136058
- 2026-12-07 (pull request, merged): "The synthesis model retypes the layout on every delivery, so the drift recurs." Fixing the prompt was not enough. For fixed layouts, code now fills the values and the model is skipped on later deliveries. https://github.com/PostHog/posthog/pull/149489

## apache/superset
Apache Superset, a business intelligence tool that sends dashboards and charts on a schedule. No model writes the text; the example is about rendering and sending. License: Apache-2.0.

**Limits of this example:** The rule covers only delivery to a web address (webhook). A lost reply counts as failed and is not sent again, so a receiver may miss a report. After a server error reply the report is still sent again. For a paid report you may prefer to tell a person. Users have reported reports that were sent several times.

**Code and documents:**
- A send that may have arrived is not repeated. A connection that never opened is. https://github.com/apache/superset/blob/b8dd877c208d/superset/reports/notifications/webhook.py#L65-L85
- The rule is part of the retry of the send step. https://github.com/apache/superset/blob/b8dd877c208d/superset/reports/notifications/webhook.py#L254-L259

**What the authors wrote** (the part after the quote is our reading):
- 2023-01-10 (issue): "Some reports are sent out multiple times at random" A daily report arrived several times. A schedule alone does not promise a single delivery. https://github.com/apache/superset/issues/22664
- 2023-02-21 (issue, comment): "if reports take too long, they are not registered as finished, and the report is triggered again" The reporter's explanation of the repeated reports. Later users solved it with a longer time limit in the job queue, which had handed a slow job to a second worker. https://github.com/apache/superset/issues/22664#issuecomment-1438181104
- 2025-07-24 (issue, comment): "had 2 Celery Beat instances running" Another user found a different cause, two schedulers at once. The project then added this to its documentation. We conclude that the send step needs its own protection, whatever caused the second run. https://github.com/apache/superset/issues/22664#issuecomment-3112623993
- 2026-12-04 (pull request, merged): "There is no idempotency key, so the target can receive the same report two or more times in one execution." The authors chose to miss a delivery rather than repeat it, and wrote the trade-off down. https://github.com/apache/superset/pull/46924

## Lessons
- Split where the failure rule, the saved result or the side effect changes, not by number of lines. PostHog uses five stages, and one of them is still long.
- Store first, then send. In PostHog this also protects against paying for the model twice.
- Let code own numbers and fixed layout. PostHog moved layout into code after prompt fixes did not hold.
- Decide what an unclear send means before it happens. Superset prefers a missing report to a double one.
- Treat a model or prompt change as a release of its own.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/write-scheduled-reports-with-an-llm/
