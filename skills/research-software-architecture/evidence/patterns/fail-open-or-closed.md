# Fail Open or Fail Closed

Decide in advance, for each check, whether the guarded action proceeds or stops when the check cannot give an answer, and make that choice visible.

Also called: Fail-Closed Defaults, Fail-Safe Defaults, Failure Mode Policy

## Seen in these pages
- [Answer questions from your own documents, with sources](../answer-questions-from-your-documents.md): Hides a document while its permissions are unknown or still being copied.
- [Let other people extend your product without breaking it](../extend-a-product-with-plugins.md): Decides for each hook what a missing answer means. Make it required if any hook allows or denies an action; such a hook must deny.
- [Handle bad records and source data that changes](../handle-bad-records-and-changed-source-data.md): States for each fault whether the load stops or continues without the row.
- [Keep each customer's data separate in one shared application](../isolate-customer-data.md): Raise an error when the tenant is unknown, instead of running the query without a filter.
- [Let an AI agent run commands and change files without losing control](../let-an-ai-agent-use-tools-safely.md): Decides what happens when a check gives no answer. Here an unreadable command, a failed check or a missing person means "do not run".
- [Let support see what a customer sees](../let-support-see-what-a-customer-sees.md): Refuses a writing request that nobody has marked as safe.
- [Keep hidden instructions in outside text from causing harm or leaking data](../limit-prompt-injection-and-data-leaks.md): Decides for each check what happens when it cannot understand its input. Here the answer is to refuse.
- [Manage settings for development, test and production](../manage-configuration-across-environments.md): Decides for each setting whether a bad value stops the start or uses a safe default.
- [Rate-limit a public API](../rate-limit-a-public-api.md): Makes an explicit choice, per route, to allow or reject when the counter store cannot answer.
- [Read from database replicas without hiding a user's own changes](../read-replicas-without-stale-reads.md): Decide what a read does when the write record cannot be loaded. Using the primary keeps the promise; using a replica keeps the site up but may show old data.
- [Control what each user can do with roles](../role-based-permissions.md): Refuse when no rule matches, when the action is unknown, or when the lookup fails.
- [Roll out features gradually](../roll-out-features-gradually.md): Answers with the known-safe path when the flag is unknown, malformed or cannot be read.
- [Store secrets outside the code and change them without downtime](../store-and-rotate-secrets.md): Decides what happens when a key is missing, empty or a known default. Production must refuse to start, not store plain text.
- [Survive a failing dependency](../survive-a-failing-dependency.md): Decides what the breaker does when its own shared state store is unavailable.

## Problem
A check normally says yes or no. Sometimes it says nothing: its store is down, it times out, the rule is unknown, or the reply is malformed. If nobody chose what happens then, the client library or a catch block chooses. A permission lookup that returns null lets everyone in.

## How it works
Treat "unknown" as a third result, separate from yes and no, and require every guard to declare what it does with it. An answer that is known to be out of date is also unknown, such as document permissions that are still being copied. Fail closed means that the action stops. Use it when a wrong yes cannot be undone or exposes something: login, permissions, tenant scope, signatures, document visibility, payments, plugin hooks that approve an action. Here the absence of a matching rule also counts as no. Fail open means that the action proceeds without the check.

## Fits when
- A decision needs a remote store, a policy service, a plugin or a configuration that can be missing
- Rules can be absent, such as an undeclared route, an unknown action or a job without a tenant
- Different routes behind the same check carry different risk

## Leave it out when
- The check runs in the same transaction or process as the action and cannot fail separately; just let errors propagate
- The missing part is content and not a guard; use graceful-degradation

## Costs
- A fail-closed check needs the availability of the action that it guards
- A fail-open check can be off for weeks unnoticed

## Instead of it
- [Graceful Degradation](graceful-degradation.md): An optional part is missing, and the rest can go on.

## Often used together in the pages
[Audit Log](audit-log.md), [Task Queues](task-queues.md), [Timeout](timeout.md), [Middleware](middleware.md), [Secrets Management](secrets-management.md), [Guardrails](guardrails.md)
