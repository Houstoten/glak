# Measure what each item, request or customer costs

Find out what one item, request or customer costs when several services and paid outside services take part, and show that the parts add up to the bill.

## In short

**Usual way:** In our judgement, most small teams read the provider's bill and divide it by customers or items. Many use a separate key or project per feature. The next step is a usage row per paid call with a price list. You need more when customers differ much in use, when you charge by use, or when your sum and the bill do not match.

**Simpler option:** Use one key or project per feature at each provider, and divide the monthly bill by the items. When you need the cost per customer, add one table with one row per paid call, written by the one function that makes the call, and compare its daily total with the provider.

**Too much when:** The bill is small, or a separate key or project per feature already answers the question. You need only the average per item.

**Traps:**
- **Each paid attempt has one row, whatever its result.** Without an audit-log row before the call, a crash leaves a charge that nobody can find.
- **Two workers do not pay for the same step at the same time.** Without idempotent-operations and a claim before the call, both call the provider. A unique key on the result removes the second result, but the money is spent.
- **No paid call goes around the wrapper.** Without adapter as the only holder of the key, a script calls directly. Only the bill shows the gap.
- **An old amount does not change when a price changes.** Without the price version in the audit-log, a new price rewrites last month's cost.

**Try first:** Start two workers on one item together, with a slow fake provider that counts calls. Expect: The provider gets one call. Both workers end with the same result.

**Sources:**
- PostHog handbook, per-product cost and margin analysis: "For early-stage products, don't bother. Ship first, optimize later." https://posthog.com/handbook/product/per-product-cost-margin-analysis
- Discord, a chat service, 2026: The cloud bill showed the cost of each deployment, but one deployment serves many features. An equal share per request was too inexact, and the duration of a request mostly measures waiting. They gave every endpoint and background task a feature name, sampled which feature was using the processor, and divided the hourly bill by these shares. https://discord.com/blog/cost-attribution-in-discords-api
- calcom/cal.diy: After delivery, the code asks Twilio for the price. If there is none yet, the amount stays empty, not zero. https://github.com/calcom/cal.diy/blob/648ad72a54fa/apps/web/pages/api/twilio/webhook.ts#L146-L158
- langgenius/dify: The model adapter records usage in a step that also runs after an error or cancellation. https://github.com/langgenius/dify/blob/92c6a6ed66a6/dify-agent/src/dify_agent/adapters/llm/model.py#L258-L265
- langfuse/langfuse: An amount sent with the call wins over a calculated one. https://github.com/langfuse/langfuse/blob/6e96cfb3bb70/packages/shared/src/server/pricing-tiers/calculateModelUsageCosts.ts#L91-L110

## Fits when
- One item passes through several paid services, such as text messages, language models or maps.
- You set prices or limits, or some customers may cost more than they pay.

## Too much when
- The bill is small, or a separate key or project per feature already answers the question.
- You need only the average per item.

## Simpler option
Use one key or project per feature at each provider, and divide the monthly bill by the items. When you need the cost per customer, add one table with one row per paid call, written by the one function that makes the call, and compare its daily total with the provider.

## What most teams do
In our judgement, most small teams read the provider's bill and divide it by customers or items. Many use a separate key or project per feature. The next step is a usage row per paid call with a price list. You need more when customers differ much in use, when you charge by use, or when your sum and the bill do not match.

**The examples below:** Cal.com is closest to an ordinary application, with one table and a job for late prices. Dify stores the cost beside each answer. Langfuse and OpenCost are special, because measuring cost is their product.
- PostHog handbook, per-product cost and margin analysis (guide): "For early-stage products, don't bother. Ship first, optimize later." One company's public handbook starts with total cost divided by volume, and only for products with meaningful revenue. It shows a simple method, not how many teams use it. https://posthog.com/handbook/product/per-product-cost-margin-analysis
- Twilio documentation, Message resource (official docs): "The price is populated after the message has been sent/received" A widely used paid service gives the price of one message, but later than the reply to the call. https://www.twilio.com/docs/messaging/api/message-resource
- OpenAI help, reviewing API usage and costs (official docs): "If several applications or integrations share the same project or API key, the total alone may not identify which one sent a request." The provider's own view splits cost by project and key, so separate keys are the simple first step. It shows days in UTC. https://help.openai.com/en/articles/10478918-api-platform-billing

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Discord, a chat service, 2026:** The cloud bill showed the cost of each deployment, but one deployment serves many features. An equal share per request was too inexact, and the duration of a request mostly measures waiting. They gave every endpoint and background task a feature name, sampled which feature was using the processor, and divided the hourly bill by these shares. "the duration of most requests is dominated by waiting on calls to downstream services" **For you:** Divide a shared cost by the resource that you pay for, not by request count or duration. Put the feature name on the work where it enters. Sampling is for shared servers; a paid outside call can be recorded directly. https://discord.com/blog/cost-attribution-in-discords-api
- **mParticle, a product for customer data, 2022:** Many customers shared the same queues and servers. A common library in every service recorded customer, resource, amount and time, and a daily job joined this with the bill. The table grew to billions of rows, so they added daily totals. One part that cost more each month was found, and its cost was cut by five times. "This accounting table has grown very large over time - billions of rows" **For you:** One small shared library with the same fields everywhere is worth copying. Plan daily totals from the start; a small team does not need their data warehouse tools. https://sia.hackernoon.com/using-data-aggregation-to-understand-cost-of-goods-sold
- **Mixpanel, a product for analysing user behaviour, 2018:** They knew the monthly bills but not the cost per customer. Data volume was a good measure for intake and storage, but not for queries. For large projects they gave the cost of each two-minute peak to the project that caused most of it. For small ones they kept dividing by volume. "the volume-based approach fails because of Mixpanel’s query flexibility" **For you:** Choose the measure for each kind of cost. An even or simple split is fine for small customers and wrong for a few large ones. The author sells something here: Mixpanel, which the team used to store and show the numbers. https://mixpanel.com/blog/how-we-use-mixpanel-to-put-a-price-on-our-data-usage/

Not found: A report by a named team about two workers that paid for the same call, or about a month in which its own rows did not match the bill of an outside service. We found only articles by sellers and personal posts without details that can be checked.

## Patterns in it
- [Adapter](patterns/adapter.md): One function or small proxy per paid service makes the call and records usage, so business code cannot forget it.
- [Audit Log](patterns/audit-log.md): Keeps one row per paid attempt. Later price corrections are added beside the first amount.
- [Idempotent Operations](patterns/idempotent-operations.md): One key per item and step stops a second paid call, and one key per attempt stops a second cost row.
- [Reconciliation](patterns/reconciliation.md): Compares the rows with the provider's bill and shows the difference as its own line.
- [Heartbeat and Lease](patterns/heartbeat-lease.md) (optional): Lets a claim end after a crash, so that another worker can continue.
- [Fencing Token](patterns/fencing-token.md) (optional): Numbers the owners of a claim, so that a late worker cannot overwrite a newer result.
- [Scheduled Jobs](patterns/scheduled-jobs.md) (optional): Fetches late prices, finds unfinished rows and builds daily totals.

## Related pages
- [Run a scheduled job once when several servers are up](scheduled-jobs-across-servers.md)
- [Delete everything about a user or customer, in every store, and be able to show it](delete-a-users-data-completely.md)
- [Run background jobs with retries](background-jobs-with-retries.md)
- [Build pipeline steps that can run again and fill in past days](build-pipeline-steps-that-can-run-again.md)

## How it fits together
Our summary, not evidence.
1. Write down the question: cost of what, for whom, how exact. List each paid service with its unit (message part, token, page, second) and when it charges: per attempt, per success or per started unit.
2. Create the item id where work enters. Pass item, customer, feature and step to the wrapper. Book calls without them to a visible "unassigned" line.
3. Make repeats harmless before you add retries. Before the call, insert a claim with a unique key (item, step, version of the input) and commit it. Only the worker whose insert succeeded may call; the other waits for the result or leaves. A check followed by an insert is not enough: two workers can both see nothing and both pay.
4. Let the claim end after the full deadline of the call, and give each new owner a higher number. Store a result only if its number is still current.
5. After a crash, the claim cannot tell whether the call was paid. Ask the provider by your reference, or send the same idempotency key if it supports one. Otherwise you may pay twice; record both attempts.
6. Write the attempt as "started" before the call. Complete it with the provider's request id, units by kind, status and time, also for errors, timeouts and cancelled calls. Unknown stays unknown, never zero.
7. Keep usage and price apart. Usage is a fact. Price is a table with product, unit, scale (per 1, per 1,000), currency and start date. Store the price version and the amount in the row. Raise an alarm for a unit without a price. Discounts and special rates make your amount an estimate until the bill arrives.
8. For a call that serves many items, store one row for the call and one share per item. Divide by a measured unit such as tokens, otherwise evenly. Give the rounding rest to one item. Failed items keep their share. Show rent and idle servers as a separate shared line.
9. Fetch late prices with a job. After the provider's final date, mark the row as unresolved. Alarm on the number and age of started, unpriced and unassigned rows.
10. Compare with the provider per day and unit, in the time zone of the bill: first usage, then money. List tax, credits, discounts and fixed fees. Put the rest in a "not explained" line with a limit, and search for missing calls when it is passed.
11. Keep what the customer pays in separate fields: units charged, your offer price, credits given. Customers normally do not pay for your retries, but your internal cost includes them. Correct an invoice with a new row.
12. Build daily totals. Keep raw rows until the bill is closed and the time for disputes is over, then delete by month. Keep totals and prices longer. Ask your accountant about rows behind an invoice.

## What must stay true
- **Each paid attempt has one row, whatever its result.** Without an audit-log row before the call, a crash leaves a charge that nobody can find.
- **Two workers do not pay for the same step at the same time.** Without idempotent-operations and a claim before the call, both call the provider. A unique key on the result removes the second result, but the money is spent.
- **No paid call goes around the wrapper.** Without adapter as the only holder of the key, a script calls directly. Only the bill shows the gap.
- **An old amount does not change when a price changes.** Without the price version in the audit-log, a new price rewrites last month's cost.
- **The shares equal the call, and the rows plus the "not explained" line equal the bill.** Without reconciliation, each of 100 items is charged for the whole batch, or a clean total counts only what it knows.

## Tests worth having
- **Two workers, one item:** Start two workers on one item together, with a slow fake provider that counts calls. Expect: The provider gets one call. Both workers end with the same result.
- **Crash after payment:** Stop the worker after the provider accepted the call and before the result is stored. Expect: The attempt stays visible as unknown. The next worker asks the provider or records a second attempt.
- **Late first worker:** Let A run past the end of its claim, let B finish, then let A return. Expect: The result of B stays. Both costs are recorded.
- **Failed but paid:** Return usage and then break the connection. In another case, time out without usage. Expect: The first row has a cost. The second is unknown and raises the alarm.
- **Price change and new unit:** Change a price, build last month's report again, and send a kind of unit without a price. Expect: Last month is unchanged. The new row is marked as not fully priced.
- **Batch with a bad item:** Send three items in one call with a cost of 0.10, and let one fail. Expect: The three shares add up to 0.10 exactly.

## calcom/cal.diy
Cal.com, an application for booking meetings. Teams pay credits for text messages sent through Twilio, a paid service. License: AGPL-3.0 at the commit shown.

**Limits of this example:** We read the last version before April 2026, when this code left the public repository. It stores the credits charged, not the provider's price, and zero for messages that are free to the customer, so internal cost is lost. It ignores the status "failed", although Twilio announced a fee for failed messages from September 2024. An error while fetching a price writes zero. The message id is not unique, so a repeated callback can add a second row.

**Code and documents:**
- After delivery, the code asks Twilio for the price. If there is none yet, the amount stays empty, not zero. https://github.com/calcom/cal.diy/blob/648ad72a54fa/apps/web/pages/api/twilio/webhook.ts#L146-L158
- A job looks for rows without an amount, but only those of the last hour. https://github.com/calcom/cal.diy/blob/648ad72a54fa/apps/web/app/api/cron/checkSmsPrices/route.ts#L23-L37
- The cost row belongs to the booking. Deleting the booking deletes its cost row. https://github.com/calcom/cal.diy/blob/648ad72a54fa/packages/prisma/schema.prisma#L687-L702

**What the authors wrote** (the part after the quote is our reading):
- 2025-04-17 (pull request, merged, comment): "Twilio doesn't have a status callback for when the price of a message is set." The author explains why a job must fetch the price. https://github.com/calcom/cal.diy/pull/20126#discussion_r2049068112
- 2025-06-23 (pull request, merged): "Also saves the number of SMS segments to each expense log entry." The number of message parts, which explains the amount, was added a month after the first version. https://github.com/calcom/cal.diy/pull/21771

## langgenius/dify
Dify, an application for building assistants with language models. License: Modified Apache-2.0 with extra conditions.

**Limits of this example:** It stores one total per answer, not one row per attempt. If saving the usage fails, the code shown only writes a warning. If no usage arrived before the break, nothing is recorded. We saw no comparison with a bill.

**Code and documents:**
- The model adapter records usage in a step that also runs after an error or cancellation. https://github.com/langgenius/dify/blob/92c6a6ed66a6/dify-agent/src/dify_agent/adapters/llm/model.py#L258-L265
- Tokens, price, scale of the price, total and currency are stored together. https://github.com/langgenius/dify/blob/92c6a6ed66a6/api/core/app/apps/agent_app/app_runner.py#L1362-L1369

**What the authors wrote** (the part after the quote is our reading):
- 2026-08-18 (pull request, merged): "Failed and cancelled terminal events therefore had no usage." Usage was read only after success. In November 2026 a second gap for stopped calls was closed (pull request 45300). https://github.com/langgenius/dify/pull/40937
- 2026-08-13 (pull request, merged): "Prevent the Agent App message-created hook from charging the same hosted usage a second time." Two places could charge the customer for one use. The change also gives billing a fixed id per call. https://github.com/langgenius/dify/pull/40613

## langfuse/langfuse
Langfuse, a specialised tool that records model calls and calculates their cost from a price table. License: MIT, with some folders under a commercial license.

**Limits of this example:** It sees only what is sent to it. In the code shown, usage without a price is left out of the total.

**Code and documents:**
- An amount sent with the call wins over a calculated one. https://github.com/langfuse/langfuse/blob/6e96cfb3bb70/packages/shared/src/server/pricing-tiers/calculateModelUsageCosts.ts#L91-L110
- A kind of unit without a price adds nothing and gives no error here. https://github.com/langfuse/langfuse/blob/6e96cfb3bb70/packages/shared/src/server/pricing-tiers/calculateModelUsageCosts.ts#L118-L138

**What the authors wrote** (the part after the quote is our reading):
- 2026-07-01 (issue, comment): "The total we see in Langfuse is only about 65% of what we see in GCP billing" A user compared with the bill of Google's cloud. A maintainer later named a likely fix; the thread does not confirm it. https://github.com/langfuse/langfuse/issues/14144#issuecomment-4853807275
- 2026-07-14 (pull request, merged): "Those normalized reasoning tokens were therefore omitted from calculated cost for affected integrations." This is that fix. The same tokens arrived under another name, which had no price. https://github.com/langfuse/langfuse/pull/15082

## Lessons
- A total of your own rows proves only that you added correctly. A Langfuse user found the gap in the bill.
- Unknown is not zero. Cal.com stores an empty amount first, but turns errors into zero.
- Save usage on every way out of a call. Dify repaired this twice.
- Check that every kind of unit has a price. New names appear without warning.
- Do not tie cost rows to data that users can delete. Keep a customer id, but no names or content.

## What this does not show
The claim, the shares of a batch, the "not explained" line, the time to keep rows and the failure tests are our own advice; no project here shows them. We read the code and did not run it. See also keep-parallel-jobs-and-their-costs-apart, connect-an-app-to-language-models (retries), trace-a-request-across-services (traces may be dropped, so do not add up costs from them) and ingest-events-without-double-counting.

Links checked on 2026-12-24. No person has reviewed this page yet.

Online: https://glak.dev/architectures/measure-what-each-item-or-customer-costs/
