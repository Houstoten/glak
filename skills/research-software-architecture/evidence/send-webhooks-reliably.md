# Send webhooks to customers' servers reliably and safely

Tell customers' servers about events in your product over HTTP, keep trying through their outages, and avoid harming your own network or other customers when an address is slow, broken or malicious.

## In short

**Usual way:** Most teams send webhooks from background jobs with a signature, a timeout and several retries, and show failed deliveries to the customer. The open Standard Webhooks specification recommends the same. Practice still differs, and GitHub, for example, does not retry by itself. An outbox, limits per customer and automatic pausing are worth adding when customers depend on every event, or when one slow customer delays the others.

**Simpler option:** Offer an events API that customers read with a cursor. If you must send, save each delivery in a table and let one scheduled worker send due rows with a signature, a timeout, a few retries and an address check. A hosted or self-hosted webhook service such as Svix is another option.

**Too much when:** The receiver is your own service on the same network. Use a queue or message broker. Customers can fetch a list of events when they need it.

**Traps:**
- **Every committed event is eventually sent or visibly marked as failed.** outbox. A crash after commit means that the customer never hears about the event and no failed delivery is shown.
- **A worker crash does not lose a delivery.** task-queues with unfinished tasks returned. Deliveries in progress during a deployment disappear.
- **A receiver outage shorter than the retry period loses nothing.** retry. A customer's ten-minute maintenance window leaves gaps in their data.
- **The receiver can recognise a repeated event.** When a response is lost and the event is sent again, the customer's system handles it twice.

**Try first:** Let the receiver save the event, then close the connection before it replies. Expect: A second attempt arrives with the same event id and a valid new signature.

**Sources:**
- Standard Webhooks specification: "It's recommended to retry delivery following a retry schedule spanning multiple days, with an exponential backoff." https://raw.githubusercontent.com/standard-webhooks/standard-webhooks/main/spec/standard-webhooks.md
- Segment, a product that passes customer data on to other services, 2018: Segment sends events to the web APIs of partners, which is close to sending webhooks. One shared queue stopped for everybody when one receiver was slow. One queue for each receiver was better, but a large customer could still delay the others there. They moved the waiting messages into database tables, where the sender can choose whose message goes next, and give up on a message after 4 hours. https://segment.com/blog/introducing-centrifuge/
- svix/svix-webhooks: The message and body are saved in one transaction. The queue task is sent after it. https://github.com/svix/svix-webhooks/blob/bae4cd4092d9/server/svix-server/src/v1/endpoints/message.rs#L444-L473
- go-gitea/gitea: The delivery is saved in the database before its id is queued. https://github.com/go-gitea/gitea/blob/3b7a21e21b77/services/webhook/webhook.go#L195-L205
- gitlabhq/gitlabhq: The idempotency key is created before queueing, so it stays the same if the job runs again. https://github.com/gitlabhq/gitlabhq/blob/d7b9a6176ab4/app/services/web_hook_service.rb#L134-L140

## Fits when
- Customers register their own URLs and build automation on your events.
- Receivers are outside your control and will sometimes be slow, down or misconfigured.
- Customers need to see what was sent, why it failed, and send it again.

## Too much when
- The receiver is your own service on the same network. Use a queue or message broker.
- Customers can fetch a list of events when they need it.
- Messages are informal, such as chat notifications, and losing one does not matter.

## Simpler option
Offer an events API that customers read with a cursor. If you must send, save each delivery in a table and let one scheduled worker send due rows with a signature, a timeout, a few retries and an address check. A hosted or self-hosted webhook service such as Svix is another option.

## What most teams do
Most teams send webhooks from background jobs with a signature, a timeout and several retries, and show failed deliveries to the customer. The open Standard Webhooks specification recommends the same. Practice still differs, and GitHub, for example, does not retry by itself. An outbox, limits per customer and automatic pausing are worth adding when customers depend on every event, or when one slow customer delays the others.

**The examples below:** Gitea and GitLab, with a job and no real automatic retry, show a simpler form that is still in wide use. Svix is a product whose only job is sending webhooks, so its design is more than most teams should build.
- Standard Webhooks specification (standard): "It's recommended to retry delivery following a retry schedule spanning multiple days, with an exponential backoff." An open specification recommends long retries, signatures and an event id that stays the same. https://raw.githubusercontent.com/standard-webhooks/standard-webhooks/main/spec/standard-webhooks.md
- GitHub Docs, handling failed webhook deliveries (official docs): "GitHub does not automatically redeliver failed webhook deliveries" Even a very large sender leaves repeats to the receiver, so automatic retry is not universal. https://docs.github.com/en/webhooks/using-webhooks/handling-failed-webhook-deliveries

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Segment, a product that passes customer data on to other services, 2018:** Segment sends events to the web APIs of partners, which is close to sending webhooks. One shared queue stopped for everybody when one receiver was slow. One queue for each receiver was better, but a large customer could still delay the others there. They moved the waiting messages into database tables, where the sender can choose whose message goes next, and give up on a message after 4 hours. "One customer sending a significant amount of failing traffic shouldn’t slow down any other data delivery." **For you:** A table of deliveries lets you skip a slow customer, which a plain queue does not. Start with that and a limit for each address; the full system is for a much larger volume. https://segment.com/blog/introducing-centrifuge/
- **GitHub, a code hosting company, 2018:** GitHub stopped sending webhooks during a database incident, and over five million events waited. When sending started again, about 200,000 were deleted because they were older than an internal time limit. They stopped, raised the limit, and went on. "~200,000 webhook payloads that had outlived an internal TTL and were dropped" **For you:** Check how long a waiting message may live in each queue or cache, and compare it with your longest possible outage. Give customers a way to fetch what they missed. https://github.blog/news-insights/company-news/oct21-post-incident-analysis/
- **Brandur Leach, a developer then at the payment company Stripe, 2017:** He tells how one large customer with a broken address could fill the shared queues for everybody, and how the team had to write to such customers and ask them to repair it. The sender carries the cost of the receiver's faults. "webhooks are painful to run" **For you:** Ask whether customers can read a list of events instead. If you do send, plan from the start for the customer who is down for days. https://brandur.org/webhooks

## Patterns in it
- [Outbox Pattern](patterns/outbox.md) (optional): Saves the event in the same transaction as the business change, and later creates one delivery per matching endpoint. Needed when customers depend on every event. Without it, a crash between saving and sending loses the event.
- [Task Queues](patterns/task-queues.md): Sends from background workers. An unfinished task becomes available again if its worker dies.
- [Retry](patterns/retry.md): Schedules further attempts over hours or days, with growing delays, random variation and a limit.
- [Idempotent Operations](patterns/idempotent-operations.md): Gives each event one id that stays the same on every attempt, so that receivers can ignore repeats.
- [Webhook Signature Verification](patterns/webhook-signature-verification.md): Signs the event id, timestamp and exact body with a secret for each endpoint. Supports two secrets during a change.
- [SSRF Protection](patterns/ssrf-protection.md): Blocks private, loopback and cloud metadata addresses when connecting, including after DNS lookup and redirects.
- [Dead Letter Queue](patterns/dead-letter-queue.md): Keeps deliveries that ran out of attempts, visible to the customer and ready to replay.
- [Bulkhead](patterns/bulkhead.md) (optional): Limits concurrent sends per customer or endpoint, so that one slow endpoint cannot use every worker. Needed when many customers share the same workers. Start with a short timeout and a limit per endpoint.
- [Circuit Breaker](patterns/circuit-breaker.md) (optional): Pauses an endpoint that keeps failing, tells its owner, and tests or re-enables it later.
- [Audit Log](patterns/audit-log.md) (optional): Records each attempt with its time, status and shortened response, with secrets removed.
- [Webhooks](patterns/webhooks.md): The whole page is the sending side: store, sign, send, retry and switch off dead addresses.

## Related pages
- [Take a payment or order and reliably tell other services](pay-and-notify.md)
- [Accept webhooks from another company without losing, faking or repeating them](receive-webhooks-safely.md)
- [Run background jobs with retries](background-jobs-with-retries.md)
- [Delete everything about a user or customer, in every store, and be able to show it](delete-a-users-data-completely.md)

## How it fits together
Our summary, not evidence.
1. Save the business change and the event, with a permanent event id, in one transaction.
2. A worker finds the matching active endpoints and creates one delivery row for each. A unique constraint on event and endpoint makes this step safe to repeat.
3. A send worker claims a due delivery for a limited time, within the limit for that customer.
4. Build the body once, then sign the event id, current timestamp and body.
5. Do not promise an order, because retries change it. Put the event time or a version of the object in the body, so that a receiver can ignore older news.
6. Resolve the host and check the actual address at connection time. Allow only public addresses, and convert each address to one standard form first. If you send through a proxy, the proxy makes the connection, so it must block private addresses too. Do not follow redirects. Limit time and response size.
7. Treat only 2xx as success, and save every attempt.
8. On other results or a timeout, save the next attempt time with a growing, slightly random delay. Respect Retry-After within a limit.
9. After the last attempt, mark the delivery failed, show it to the customer, and offer replay with the same event id.
10. If an endpoint fails for a long period, pause it and notify its owner. Keep events from the pause visible and ready to replay.

## What must stay true
- **Every committed event is eventually sent or visibly marked as failed.** outbox. A crash after commit means that the customer never hears about the event and no failed delivery is shown.
- **A worker crash does not lose a delivery.** task-queues with unfinished tasks returned. Deliveries in progress during a deployment disappear.
- **A receiver outage shorter than the retry period loses nothing.** retry. A customer's ten-minute maintenance window leaves gaps in their data.
- **The receiver can recognise a repeated event.** When a response is lost and the event is sent again, the customer's system handles it twice.
- **The receiver can prove that you sent the event and that nobody changed it.** Anyone can send the customer a false "payment received" event.
- **A customer's URL cannot reach your private network.** An attacker registers an internal address and reads credentials or admin pages in the delivery log.
- **One slow or failing endpoint does not delay other customers.** bulkhead. One endpoint that hangs until the timeout occupies every worker, and all other customers receive their events late.
- **A delivery that used all its attempts can be found and sent again.** After a long outage, the customer asks for missed events and support has nothing to resend.

## Tests worth having
- **Lost response:** Let the receiver save the event, then close the connection before it replies. Expect: A second attempt arrives with the same event id and a valid new signature.
- **Worker killed while sending:** Kill the worker after the request leaves and before the result is saved. Expect: The delivery is sent again after the claim expires.
- **Crash after commit:** Kill the application between the business commit and queueing. Expect: The delivery is created and sent after restart.
- **Address changes after the check:** Use a host that first resolves to a public address and then to 127.0.0.1. Also try a redirect to a private address. Expect: The connection is refused, no internal request is made, and the attempt shows "blocked".
- **One slow customer:** Make one endpoint hang until the timeout while thousands of its events wait. Expect: Deliveries to other customers stay within their normal delay.
- **Long outage:** Return 503 until all attempts are used, then recover and press replay. Expect: The delivery is shown as failed, and replay succeeds with the original event id.

## svix/svix-webhooks
Open-source webhook sending service, with a server written in Rust and client libraries. It is also the base of a commercial product. License: MIT.

**Limits of this example:** The message is saved in a transaction and queued afterwards, so a crash between the two leaves a saved message without a queue task. An application that calls Svix also needs its own outbox to link the event to its business change. The first send handles all endpoints as one task, so if that task runs again, endpoints that already succeeded can receive a repeat. The worker's concurrency limit covers all customers together, with no separate limit for each one in the worker code. Retry-After is respected only up to about twice the normal delay. At the linked commit the address filter still let some private IPv4 addresses through when they were written in rarer IPv6 forms.

**Code and documents:**
- The message and body are saved in one transaction. The queue task is sent after it. https://github.com/svix/svix-webhooks/blob/bae4cd4092d9/server/svix-server/src/v1/endpoints/message.rs#L444-L473
- The signature covers the id, time and body, and there can be one signature for each valid key. https://github.com/svix/svix-webhooks/blob/bae4cd4092d9/server/svix-server/src/worker.rs#L174-L196
- A failed attempt is saved with its next time, then queued again with a delay. https://github.com/svix/svix-webhooks/blob/bae4cd4092d9/server/svix-server/src/worker.rs#L600-L646
- The HTTP client's own DNS resolver removes private addresses, so the checked address is the one used. https://github.com/svix/svix-webhooks/blob/bae4cd4092d9/server/svix-server/src/core/webhook_http_client.rs#L712-L745
- An endpoint that has failed for longer than the allowed period is disabled, and a notification webhook is sent to the Svix user's own system. https://github.com/svix/svix-webhooks/blob/bae4cd4092d9/server/svix-server/src/worker.rs#L675-L722

**What the authors wrote** (the part after the quote is our reading):
- 2022-05-25 (commit): "Disallow redirection from worker's HTTP client" The sender stopped following redirects. The authors give no reason; it also closes a way around address checks. https://github.com/svix/svix-webhooks/commit/ca98e6c2619c
- 2022-06-29 (commit): "servers receiving large numbers of webhook events at one moment are less likely to be overloaded" Random variation of 20% was added so that failed events do not all return together. https://github.com/svix/svix-webhooks/commit/399aa172c542
- 2022-07-18 (pull request, merged): "avoid flooding the queue with tasks to endpoints which only ever fail" Retries alone let dead endpoints use shared capacity, so long-failing endpoints are disabled. https://github.com/svix/svix-webhooks/pull/566
- 2025-07-16 (pull request, merged): "these should be filtered as if they were IPv4 addresses" An IPv4 address written in IPv6 form was not handled correctly by the filter. Address checks must first convert to one standard form. https://github.com/svix/svix-webhooks/pull/1961
- 2026-12-23 (pull request, merged): "addresses embedding private IPv4 targets passed" The conversion from 2025 covered only one of several ways to write an IPv4 address inside an IPv6 address. The filter now blocks the whole reserved range instead of listing forms. https://github.com/svix/svix-webhooks/pull/2917

## go-gitea/gitea
Self-hosted Git service, written in Go, that sends repository events to user-defined URLs. License: MIT.

**Limits of this example:** There is no outbox: for example, a new issue is committed first, and its webhook deliveries are created afterwards, so a crash in between loses them. Gitea chooses at most one automatic attempt. It marks the task as delivered before sending, so a crash during the request, a timeout or a 500 response is not retried. Users can replay a delivery by hand, but the replay gets a new delivery id, so a receiver cannot recognise it by that id. The signature covers only the body, not the delivery id or a time, so it does not help a receiver reject an old request that is sent again. At the linked commit, the address list was not applied to the target when a proxy is configured. A change on the same day added that check.

**Code and documents:**
- The delivery is saved in the database before its id is queued. https://github.com/go-gitea/gitea/blob/3b7a21e21b77/services/webhook/webhook.go#L195-L205
- At startup, saved deliveries that were never started are queued again. https://github.com/go-gitea/gitea/blob/3b7a21e21b77/services/webhook/deliver.go#L316-L344
- A conditional update lets one worker claim the task, before the request is sent. https://github.com/go-gitea/gitea/blob/3b7a21e21b77/services/webhook/deliver.go#L201-L212
- The address is checked when the connection opens, so a later DNS change cannot avoid the check. https://github.com/go-gitea/gitea/blob/3b7a21e21b77/modules/egress/policy/policy.go#L215-L224

**What the authors wrote** (the part after the quote is our reading):
- 2021-10-29 (pull request, merged): "the webhook should only send requests to allowed hosts" The safe default was a breaking change. Internal addresses now need explicit permission. https://github.com/go-gitea/gitea/pull/17482
- 2021-11-20 (commit): "otherwise the attackers can still bypass the allow/block list by a 302 redirection" The first version already checked at connection time, but took the host name from the request object. As we read the code, that is not reliable after a redirect, so the dialed host is now checked. https://github.com/go-gitea/gitea/commit/013fb7306828
- 2022-11-23 (commit): "ensure that tasks are marked as delivered when they are being delivered" Marking the task first stops double sends. In our reading, the cost is that a crash during a send loses that attempt. https://github.com/go-gitea/gitea/commit/787f6c32278f
- 2023-10-18 (commit): "the proxy could forward them to any hosts" With a proxy, the connection check saw only the proxy's address. The change also checked the target before forwarding. This did not last, because by July 2026 the settings file said that the proxy is responsible for the target. https://github.com/go-gitea/gitea/commit/4e98224a4501
- 2026-12-23 (commit): "The transport wrapper prechecks proxied targets before hand-off" The check of the target came back. The new settings text warns that the proxy looks up the name itself, so an address that changes between the two lookups is still the proxy's problem. https://github.com/go-gitea/gitea/commit/0f90cd849d08

## gitlabhq/gitlabhq
GitHub mirror of GitLab, a DevOps platform written in Ruby. Development happens on gitlab.com. Most mirror commits after 2019 have only an automatic message, so the history below covers the earlier period. License: MIT.

**Limits of this example:** The worker allows Sidekiq retries, but HTTP errors are caught and 5xx responses are only logged, so in both cases the job finishes without another automatic attempt. Failures instead count towards pausing the webhook, first for a growing period and then permanently, for project webhooks. A job that finds its webhook paused ends without sending or rescheduling the event. Events over the rate limit are logged and not sent. Documentation and any enterprise files have separate licences.

**Code and documents:**
- The idempotency key is created before queueing, so it stays the same if the job runs again. https://github.com/gitlabhq/gitlabhq/blob/d7b9a6176ab4/app/services/web_hook_service.rb#L134-L140
- The optional signature covers the id, timestamp and exact body. https://github.com/gitlabhq/gitlabhq/blob/d7b9a6176ab4/app/services/web_hook_service.rb#L227-L257
- Connection errors are caught, logged and returned, so the queue sees a finished job. https://github.com/gitlabhq/gitlabhq/blob/d7b9a6176ab4/app/services/web_hook_service.rb#L110-L126
- Repeated failures pause the whole endpoint for a growing period. https://github.com/gitlabhq/gitlabhq/blob/d7b9a6176ab4/app/models/concerns/web_hooks/auto_disabling.rb#L114-L135

**What the authors wrote** (the part after the quote is our reading):
- 2017-05-25 (commit): "implemented retry of logged webhook" The delivery log and manual resend arrived together. A saved request is what makes resending possible. https://github.com/gitlabhq/gitlabhq/commit/330789c23c77
- 2017-07-17 (commit): "These jobs may legitimately fail because the endpoint just isn't there any more." Customer endpoint failures were filling the shared dead-job queue. The change drops these jobs after their retries instead of moving them elsewhere. In our reading, the delivery log is then the place to look for them. https://github.com/gitlabhq/gitlabhq/commit/ae10151b4234
- 2017-07-27 (commit): "the hook execution fails and will be retried" The message describes a retry after a timeout. The change also catches the timeout error, which, as we read the code, lets the job finish and ends that retry. https://github.com/gitlabhq/gitlabhq/commit/a94e91a45b8f
- 2018-03-21 (commit): "Server Side Request Forgery in Services and Web Hooks" The message gives only the title. The branch name shows a security release, and the change adds a setting for local requests. We read it as address protection added after webhooks already existed. https://github.com/gitlabhq/gitlabhq/commit/95ced3bb5fa5

## Lessons
- Decide on purpose between "may repeat" and "may be lost". Svix marks success after sending and can repeat; Gitea marks before sending and can lose.
- Allowing retries in the job queue is not enough. If the sender catches the error, no retry happens (GitLab).
- Check the address when connecting, and keep tests for it. Gitea and Svix both had to close gaps several times, and Gitea lost its check behind a proxy for a while.
- Keep the event id the same on every attempt, including manual replay. GitLab's resend reuses the original key, but Gitea's replay creates a new one.
- Stop sending to an endpoint that keeps failing, in addition to limiting attempts for each event (Svix, GitLab).
- Keep customer endpoint failures apart from internal job failures (GitLab).

## What this does not show
The advice on order is our own, and so are the failure tests. No example has an outbox, a limit for each customer and automatic retries together. We read the code and did not run it.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/send-webhooks-reliably/
