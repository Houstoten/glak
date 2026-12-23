# Fail Open or Fail Closed

Decide in advance, for each check, whether the guarded action proceeds or stops when the check cannot give an answer, and make that choice visible.

Also called: Fail-Closed Defaults, Fail-Safe Defaults, Failure Mode Policy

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
