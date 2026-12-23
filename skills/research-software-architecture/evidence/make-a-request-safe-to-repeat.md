# Make a request safe to repeat

Let a client send the same request again, or a job run again, without doing the work twice. This covers a button that is pressed twice, a client that tries again after a timeout, and a job that a queue delivers twice. "Idempotent" means that repeating an operation has no further effect.

## In short

**Usual way:** Our judgement is that most ordinary applications start with a unique rule in the database and a disabled button, and add keys sent by the client only for payments and public APIs. We found no survey that measures this. Among APIs, a header with a random key, as made known by Stripe, is the common form, and a standard for it is still a draft. The sign that you need keys is a duplicate that costs money or trust, or a client or queue that tries again by itself.

**Simpler option:** Let the client create a random id once for each thing the user wants to do, and send the same id with every attempt. Store the id in a column of the row that the request creates, with a unique rule on account plus id. If the insert hits the rule, load the existing row, check that it has the same content, and return it. In PostgreSQL use "on conflict do nothing", because a failed insert ends the whole transaction. This needs no extra table and no lock, and the id is saved exactly when the row is saved. It stops being enough when one request changes several things, when it calls another service, when the answer cannot be rebuilt from the row, or when the same protection is needed on many endpoints. Then use a table of keys as described in the flow.

**Too much when:** The request only reads, or sets a value to a fixed state, such as "mark as read". Repeating it is already harmless. A natural unique rule already covers the case, such as one vote for each user and poll. Use that rule and no extra key.

**Traps:**
- **One key has at most one effect, also when two attempts arrive at the same moment.** Without atomic-read-modify-write, both attempts look, both find nothing, and the customer gets two orders.
- **The key is remembered if and only if the work was done.** Without a shared transaction for idempotent-operations, a crash between saving the order and saving the key lets the next attempt create a second order.
- **A key never returns another account's data and never hides a different request.** If idempotent-operations uses the key alone, two customers with the same key see each other's answers. Without a content check, an order for five items returns the old order for one item.
- **A crashed attempt does not block its key forever, and an expired claim does not start the work twice.** Without heartbeat-lease, the client gets "in progress" for ever. With a lease shorter than the work, a second attempt starts while the first still runs.

**Try first:** Send 20 equal requests with one key at the same moment, to several servers. Expect: One row and one outside effect. Every other answer is the same result, or a clear "still running".

**Sources:**
- Stripe API reference, idempotent requests: "The idempotency layer compares incoming parameters to those of the original request and errors if they’re not the same to prevent accidental misuse." https://docs.stripe.com/api/idempotent_requests
- A developer at Shopify, a product for online shops, 2022: Shopify’s payment service stores which steps an attempt has finished under one key. A repeated request with the same key first restores that state and then goes on. In one busy system, keys that sort by time gave a 50 percent decrease in INSERT duration compared with random ones. https://shopify.engineering/building-resilient-payment-systems
- mastodon/mastodon: A lock for each account and key. Inside it, the code looks for a stored result, does the work, and stores the new post's id for 3600 seconds. https://github.com/mastodon/mastodon/blob/aa681189f3ef/app/services/post_status_service.rb#L246-L256
- novuhq/novu: The key is claimed with "set if not exists", together with a hash of the body. The caller that wins does the work. https://github.com/novuhq/novu/blob/6f8cfa329e20/apps/api/src/app/shared/framework/idempotency.interceptor.ts#L100-L114
- saleor/saleor: The database allows each key only once for each payment app. https://github.com/saleor/saleor/blob/30e96205b5ec/saleor/payment/models.py#L216-L221

## Fits when
- A repeated request would create a second order, post, message, booking or payment.
- Clients, proxies, mobile apps or job queues try again after a timeout, when nobody knows whether the first attempt worked.
- Your API is used by other programs, and their authors ask when it is safe to try again.

## Too much when
- The request only reads, or sets a value to a fixed state, such as "mark as read". Repeating it is already harmless.
- A natural unique rule already covers the case, such as one vote for each user and poll. Use that rule and no extra key.
- A rare duplicate is cheap and the user can delete it. Disabling the button while the request runs may be enough, but it does not stop retries from the network.

## Simpler option
Let the client create a random id once for each thing the user wants to do, and send the same id with every attempt. Store the id in a column of the row that the request creates, with a unique rule on account plus id. If the insert hits the rule, load the existing row, check that it has the same content, and return it. In PostgreSQL use "on conflict do nothing", because a failed insert ends the whole transaction. This needs no extra table and no lock, and the id is saved exactly when the row is saved. It stops being enough when one request changes several things, when it calls another service, when the answer cannot be rebuilt from the row, or when the same protection is needed on many endpoints. Then use a table of keys as described in the flow.

## What most teams do
Our judgement is that most ordinary applications start with a unique rule in the database and a disabled button, and add keys sent by the client only for payments and public APIs. We found no survey that measures this. Among APIs, a header with a random key, as made known by Stripe, is the common form, and a standard for it is still a draft. The sign that you need keys is a duplicate that costs money or trust, or a client or queue that tries again by itself.

**The examples below:** Saleor and Mastodon are ordinary web applications that protect one important action. Novu protects its whole API because other programs call it. Mattermost is special, because it accepts a short window for the sake of speed.
- Stripe API reference, idempotent requests (official docs): "The idempotency layer compares incoming parameters to those of the original request and errors if they’re not the same to prevent accidental misuse." A widely used payment API works with client keys, compares the content, and keeps keys of its first API version for at least 24 hours. https://docs.stripe.com/api/idempotent_requests
- IETF draft, The Idempotency-Key HTTP Header Field (standard): "If there is an attempt to reuse an idempotency key with a different request payload, the resource SHOULD reply with an HTTP 422 status code" The proposed standard uses 422 for other content and 409 for a request that still runs. In November 2026 it was still a draft, not a finished standard. https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **A developer at Shopify, a product for online shops, 2022:** Shopify’s payment service stores which steps an attempt has finished under one key. A repeated request with the same key first restores that state and then goes on. In one busy system, keys that sort by time gave a 50 percent decrease in INSERT duration compared with random ones. "An idempotency key needs to be unique for the time we want the request to be retryable, typically 24 hours or less." **For you:** Store the finished steps and not only the key, and decide how long a retry is allowed; the kind of key matters only with many writes. https://shopify.engineering/building-resilient-payment-systems
- **Segment, a product for customer data, 2017:** Mobile clients send again when the connection breaks before the answer arrives. Each message gets an id from the client. Segment first kept the ids in Memcached, which ran out of memory and sometimes failed, and then moved them to local databases that remember four weeks. "approximately 0.6% of events that are ingested within a 4-week window are duplicate messages that we’ve already received" **For you:** Let the client make the id, and do not keep the ids only in a cache that can lose them; you do not need the rest of this system at normal size. https://segment.com/blog/exactly-once-delivery/

Not found: A first-hand report by a small company with numbers before and after it added keys. The ones we found gave no details of the case or were composites.

## Patterns in it
- [Idempotent Operations](patterns/idempotent-operations.md): Gives every intended action one key. The same key leads to one effect and the same answer.
- [Atomic Read-Modify-Write](patterns/atomic-read-modify-write.md): Claims the key in one step, with an insert under a unique rule or "set if absent". Looking first and writing later lets two attempts through.
- [Upsert](patterns/upsert.md) (optional): Claims the key with "insert, on conflict do nothing" in one statement, when the keys are in the database.
- [Retry](patterns/retry.md) (optional): Needed when the client tries again by itself. It tries again with the same key after a timeout, waits longer each time, and stops at a limit.
- [Heartbeat and Lease](patterns/heartbeat-lease.md) (optional): Lets a claim expire, so that a crash in the middle does not block the key forever.
- [At-Least-Once Delivery](patterns/at-least-once-delivery.md) (optional): The reason why a queued job can arrive twice. The job needs the same protection as a request.
- [Distributed Lock](patterns/distributed-lock.md) (optional): Makes a second attempt wait for the first for a short time, as Mastodon does. It needs the stored result as well, because the lock ends.
- [Outbox Pattern](patterns/outbox.md) (optional): Saves the wish to call another service together with the change, so that a worker can send it later with a fixed key.

## Related pages
- [Run background jobs with retries](background-jobs-with-retries.md)
- [Run a long workflow that survives crashes](long-running-workflow-that-survives-crashes.md)
- [Accept webhooks from another company without losing, faking or repeating them](receive-webhooks-safely.md)
- [Take a payment or order and reliably tell other services](pay-and-notify.md)

## How it fits together
Our summary, not evidence.
1. Name the action that must happen once, such as "this checkout is paid". Prefer a natural unique rule in the database. Use a client key when two equal requests can both be intended, such as two equal orders.
2. The client creates the key when the user starts the action, not when it sends the request. It keeps the key through retries and restarts, and makes a new one for a new action. A key made inside the retry loop protects nothing.
3. On the server, limit the key's length and store it together with the account and the operation. The key must not contain personal data such as an email address. Check permission on every attempt, also before returning a stored answer.
4. Store a hash of the important input next to the key. If the same key arrives with other content, refuse it, for example with status 422. Do not return the old answer silently.
5. Claim the key in one atomic step. Of two attempts at the same moment, one wins. The other waits a short time or gets status 409 with a hint to try again.
6. Put the claim, the change and the stored answer into one database transaction when they are in the same database. Then a crash undoes all three. Note that a second insert of the same key waits until the first transaction ends.
7. If the work calls another service, do not keep a transaction open during the call. Save the claim as "started", commit, call with a key derived from your own key, then save the result.
8. After a crash or a lost answer during such a call the result is unknown. Ask the other service, or call it again with the same key, but only while it still remembers that key. If neither is possible, stop and let a person check. See pay-and-notify. This is for an unknown result. After a definite refusal, such as a declined card, a new attempt needs a new key, because a provider such as Stripe can answer the old key with the stored failure (API version 1).
9. Give a started claim a time limit that is longer than the work. After that, let exactly one attempt take it over, with a conditional update, and continue from the last saved step. Run a job that looks for old started claims, because the client may never come back.
10. Decide which answers to store. Store success and final refusals. Release the key when nothing was done, for example after failed validation or a rate limit, so that a corrected request can use it. Never release it after a timeout or an unknown error, and do not tell the client to use a new key then, because the first attempt may have worked.
11. Return the stored status and body, and mark the answer as a repeat, for example with a header. Send emails, events and counters only for the first run.
12. Keep keys longer than the longest possible retry. One day is a common value for an API. A queue whose failed jobs are replayed after a week needs more than a week. Delete old keys in small batches.
13. In a job, use an id that stays the same on each delivery, such as the order id plus the step. Save "done" in the same transaction as the effect. See background-jobs-with-retries, and receive-webhooks-safely for incoming webhooks.

## What must stay true
- **One key has at most one effect, also when two attempts arrive at the same moment.** Without atomic-read-modify-write, both attempts look, both find nothing, and the customer gets two orders.
- **The key is remembered if and only if the work was done.** Without a shared transaction for idempotent-operations, a crash between saving the order and saving the key lets the next attempt create a second order.
- **A key never returns another account's data and never hides a different request.** If idempotent-operations uses the key alone, two customers with the same key see each other's answers. Without a content check, an order for five items returns the old order for one item.
- **A crashed attempt does not block its key forever, and an expired claim does not start the work twice.** Without heartbeat-lease, the client gets "in progress" for ever. With a lease shorter than the work, a second attempt starts while the first still runs.

## Tests worth having
- **Two at once:** Send 20 equal requests with one key at the same moment, to several servers. Expect: One row and one outside effect. Every other answer is the same result, or a clear "still running".
- **Lost answer:** Let the server finish, but cut the connection before the answer arrives. Send the request again. Expect: The client gets the first result. No second email or event is sent.
- **Crash at each step:** Stop the process after the claim, after the change, and after the outside call. Then try again. Expect: The work is done once. An unknown outside result is checked or reported, not guessed.
- **Same key, other content:** Send the key again with a different amount. Expect: A clear refusal. Nothing changes.
- **Same key, other account:** Use one customer's key from another customer's account. Expect: It is treated as a new request. No data of the first customer appears.
- **Late retry:** Replay a job or request after the keys have expired. Expect: The behaviour is the one you documented. For money, a permanent unique rule still stops the duplicate.
- **Repeat of a repeat:** Send the same request three times, one after the other. Expect: The path for duplicates returns the stored result and does not fail. Mastodon had an error in this path.

## mastodon/mastodon
Mastodon, a social network server in Ruby on Rails. The code creates a post. License: AGPL-3.0-only.

**Limits of this example:** The key is kept in Redis for one hour, apart from the database row. A crash between saving the post and saving the key can still allow a duplicate. The content is not compared, so the same key with another text returns the old post. Only posting supports the key. An open request (issue 21075) asks for it on other API methods.

**Code and documents:**
- A lock for each account and key. Inside it, the code looks for a stored result, does the work, and stores the new post's id for 3600 seconds. https://github.com/mastodon/mastodon/blob/aa681189f3ef/app/services/post_status_service.rb#L246-L256
- For a duplicate, the method returns the first post and skips the later steps, such as sending it out. https://github.com/mastodon/mastodon/blob/aa681189f3ef/app/services/post_status_service.rb#L60-L78

**What the authors wrote** (the part after the quote is our reading):
- 2017-04-24 (issue): "The server would then return the already existing status instead of creating duplicates." The original request. The client sends a random text in a header and keeps it for retries after a network failure. https://github.com/mastodon/mastodon/issues/2402
- 2022-11-29 (pull request, merged): "significantly reducing the window in which the status could be created but the idempotency key not yet stored" On a slow server, the proxy gave up and clients tried again before the key was stored, so posts appeared twice. The key is now stored right after the post. The window became smaller but did not disappear. https://github.com/mastodon/mastodon/pull/21840
- 2026-02-16 (pull request, merged): "would not do its job if the second query came before the first one finished processing" Nearly nine years after the first version, a lock was added for two requests at the same moment. https://github.com/mastodon/mastodon/pull/37879
- 2026-09-07 (issue): "But the client is told the request failed, so users try again, which reproduces the error." The lock from the entry above had caused a new error. The duplicate was found, but the code then went on as if a new post existed and returned status 500. The current code raises a special error that skips the rest. https://github.com/mastodon/mastodon/issues/40399

## novuhq/novu
Novu, a service for sending notifications, in TypeScript. One shared layer protects POST and PATCH requests of the API. License: MIT, with enterprise parts under a separate license.

**Limits of this example:** Keys and answers live in a Redis cache, not in the transaction of the work. The "in progress" mark ends after five minutes, so a longer request, or one that crashed halfway, could be started again from the beginning. Errors, also unexpected server errors, are stored for 24 hours, so a client needs a new key to try again after them. For callers with an API key the feature depends on a flag that is off by default in the code.

**Code and documents:**
- The key is claimed with "set if not exists", together with a hash of the body. The caller that wins does the work. https://github.com/novuhq/novu/blob/6f8cfa329e20/apps/api/src/app/shared/framework/idempotency.interceptor.ts#L100-L114
- A repeat gets a conflict error while the first still runs, an "unprocessable" error when the body differs, and otherwise the stored answer with a header that marks it as a repeat. https://github.com/novuhq/novu/blob/6f8cfa329e20/apps/api/src/app/shared/framework/idempotency.interceptor.ts#L229-L264
- The key includes the organization, and for members also the user, because two members may be allowed to see different data. https://github.com/novuhq/novu/blob/6f8cfa329e20/apps/api/src/app/shared/framework/idempotency.interceptor.ts#L157-L167

**What the authors wrote** (the part after the quote is our reading):
- 2023-10-17 (pull request, merged, comment): "this avoids a situation where a client expecting idempotency has their request processed without it" The reviewers chose to answer 503 when the key cannot be checked, instead of doing the work without protection. https://github.com/novuhq/novu/pull/4531#issuecomment-1766557580
- 2023-10-17 (pull request, merged, comment): "importantly allows server hosts more time to resolve production incidents affecting idempotent requests" One of two reasons for keeping keys for 24 hours instead of 6. The other is that leading APIs do the same. https://github.com/novuhq/novu/pull/4531#issuecomment-1766557580
- 2026-01-18 (pull request, merged): "Cannot build idempotency cache key without user" A shared layer also met requests that had no logged-in user, and failed with a server error. The description speaks of a general skip, but the merged change only took one such endpoint out of the layer. Check how the key is built for every kind of caller. https://github.com/novuhq/novu/pull/9845

## saleor/saleor
Saleor, an online shop backend in Python and Django. The code starts a payment. License: BSD-3-Clause.

**Limits of this example:** The unique rule stops a second payment record, but an equal repeat still calls the payment app again. The same key is passed on, so the app must recognise it. The key has no expiry in this code. It protects payment actions, not every request.

**Code and documents:**
- The database allows each key only once for each payment app. https://github.com/saleor/saleor/blob/30e96205b5ec/saleor/payment/models.py#L216-L221
- An equal repeat finds the existing records. The same key with another order, amount or kind of payment action breaks the unique rule and becomes a clear error. https://github.com/saleor/saleor/blob/30e96205b5ec/saleor/payment/utils.py#L1881-L1913
- The key goes along to the payment app. https://github.com/saleor/saleor/blob/30e96205b5ec/saleor/payment/utils.py#L1915-L1936

**What the authors wrote** (the part after the quote is our reading):
- 2023-10-18 (issue): "can be triggered by customer / staff member multiple times by accident" The authors name network errors, bugs in the shop pages and a wrong click as causes. https://github.com/saleor/saleor/issues/14358
- 2023-12-07 (pull request, merged): "used to block the possibility of recording the same transaction twice" The unique rules were added for equal requests that arrive close together. The change was split into several steps that could be released safely, first the columns and indexes, then the rules and the logic. https://github.com/saleor/saleor/pull/14948
- 2026-09-21 (pull request, merged): "so an app could receive the same refund request several times with nothing in the payload to recognise the duplicate" Saleor's own delivery to payment apps is repeated after errors. The key existed inside Saleor for years before it was sent along for these requests. A key helps only if it reaches the last service in the chain. https://github.com/saleor/saleor/pull/19811

## mattermost/mattermost
Mattermost, a team chat server in Go. The code creates a chat message and chose a much lighter protection. License: Mixed, see LICENSE.txt (server source AGPL-3.0 or commercial, some directories Apache-2.0).

**Limits of this example:** Ids are remembered for only 30 seconds. The cache is read and then written in two calls, so by our reading two very close attempts might both pass, although a comment in the code calls this step atomic. A duplicate that arrives while the first is still being saved gets an error.

**Code and documents:**
- The id from the client is looked up in a cache. A known id returns the first message, if the user may read it. https://github.com/mattermost/mattermost/blob/2b8ad742a8e5/server/channels/app/post.go#L124-L169
- After a failure the id is released, so that the client can try again. https://github.com/mattermost/mattermost/blob/2b8ad742a8e5/server/channels/app/post.go#L201-L220

**What the authors wrote** (the part after the quote is our reading):
- 2018-12-14 (pull request, merged): "Duplicate posts outside the 30 second window will not be de-duplicated." The limit was known and accepted. The authors considered a column on the posts table and called it too heavy. https://github.com/mattermost/mattermost/pull/10006
- 2018-12-14 (pull request, merged): "In an HA cluster consisting of more than one app server, sticky load balancing" HA means several servers that replace each other. In this first version each server had its own memory, so the protection worked only if a user always reached the same server. https://github.com/mattermost/mattermost/pull/10006

## Lessons
- Test the path for duplicates. Mastodon needed fixes for slow writes, for two requests at once, and for an error in the duplicate path itself.
- A separate cache leaves a gap between the work and the key. A unique rule in the same transaction does not. Mastodon could only make its gap smaller.
- Decide what happens when the key store is down. Novu refuses the request. That is safer for work that must not happen twice, but it makes the store necessary for every such request.
- Pass the key on to the next service. Saleor's payment apps could not recognise a repeated refund request until the key was in the message.
- Match the effort to the harm. Mattermost accepts 30 seconds of protection for chat messages. That would be too little for payments.

## What this does not show
No example stores the key, the change and the full answer in one transaction, which is our advice for work inside one database. Saleor comes closest with its unique rule. No project reports how many duplicates remain. We read the code and did not run it. The flow, invariants and tests are our own summary. A shared key layer also stores answers that may hold personal data, so the rules for deleting data apply to it.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/make-a-request-safe-to-repeat/
