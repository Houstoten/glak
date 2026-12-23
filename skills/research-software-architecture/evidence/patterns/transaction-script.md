# Transaction Script

Write each business action as one function that checks the input, reads and changes the data, and commits, from top to bottom.

Also called: Use Case Function, Action Function, Procedural Business Logic, Service Function, Operation Script, Service Object

## Seen in these pages
- [Put business logic in controllers, services, models or the database](../where-business-logic-lives.md): The choice of one function per action. Gitea closes an issue this way for its web pages and its API.

## In a real project: zulip/zulip
Zulip, a team chat server written in Python with Django.

- What it does: Each change is a function in zerver/actions, such as renaming a user group. It changes the records and writes the audit entry in one transaction, and the event for clients is sent after the commit. The view checks the input first.
- Limits: The project does not use the name "transaction script"; that is our reading. Some views open the transaction themselves, because they call several actions.
- The written rule for the work of the view and of the action. https://github.com/zulip/zulip/blob/4351355c35c1/docs/tutorials/writing-views.md#L296-L310
- One whole action from top to bottom, with a clear error when the name exists. https://github.com/zulip/zulip/blob/4351355c35c1/zerver/actions/user_groups.py#L289-L310
- 2024-08-12 (commit): "collectively atomic" One view called two functions that write, and nothing made them succeed or fail together. The fix put one transaction around the whole view. https://github.com/zulip/zulip/commit/bae6188d92b1

## Problem
An action such as "cancel the order" needs several steps: check, read, calculate, save and tell others. If the steps are in a request handler, a job cannot use them. If they are spread over many classes and hooks that run on save, nobody can read in one place what happens.

## How it works
Give each action one function with a name such as cancel_order. It takes plain values, runs in one database transaction, uses SQL or the ORM directly, and returns a result. Handlers, jobs and scripts all call it. Shared steps, such as price calculation, are moved into helper functions. The records are mostly data, and the rules are in the functions. Most "service" functions in web applications are transaction scripts, although few teams use this name. If the same rules return in many functions, move those rules into the objects they concern, and the design grows toward a domain model.

## Fits when
- Actions are a series of steps with simple rules, as in most business web applications
- The same action is started from a page, an API and a job
- An agent or a new developer must find quickly what an action does

## Leave it out when
- The action is one simple save from one place; let the framework do it in the handler
- Many rules depend on each other and change often, such as pricing or insurance; use domain-model
- The action runs for hours or waits for people; use durable-execution

## Costs
- The same rule may be written in several functions, each a little different
- Functions grow long when more cases are added
- Any other code can still change the records and skip the rules

## Instead of it
- [Domain Model](domain-model.md): Take it when many rules depend on each other and the same rule returns in many functions.

## Often used together in the pages
[Model-View-Controller](model-view-controller.md), [Active Record](active-record.md), [Aggregate Root](aggregate-root.md), [Domain Model](domain-model.md), [Service Layer](service-layer.md), [Task Queues](task-queues.md)
