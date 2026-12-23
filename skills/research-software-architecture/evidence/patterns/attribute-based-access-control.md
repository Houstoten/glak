# Attribute-Based Access Control (ABAC)

Decide access with rules over attributes of the user, the resource, the action and the situation, so one rule covers many cases that would otherwise need many roles.

Also called: ABAC, Policy-Based Access Control

## Seen in these pages
- [Control what each user can do with roles](../role-based-permissions.md): The page names this as the model to use instead when access depends on attributes such as document state or time, because roles alone would multiply.

## Problem
"Managers approve expenses of their own department below their limit, but never their own, and not while the period is closed." No role expresses that. With roles only, teams create one role for each department and amount, or they hide the real rule in scattered if statements. The first grows without end, and the second cannot be reviewed.

## How it works
Collect the facts that matter as named attributes: of the subject (department, clearance), the resource (owner, department, state), the action, and the environment (time, device). Write rules as conditions over them, and evaluate them in one place that returns allow or deny with the rule that decided. The code that guards the action enforces the answer. Start from no, let permits open access, and let any matching forbid win. A missing attribute never opens access: the permit that needs it does not match, and the forbid that needs it applies.

## Fits when
- Access depends on a comparison between user and resource, or on state, amount, time or device
- The number of roles grows with departments, projects or regions

## Leave it out when
- A few stable roles describe everyone; use rbac
- The only condition is ownership; compare owner_id in one function
- Attributes are missing, unreliable or edited by the users themselves; repair the data first

## Costs
- Listing everything a person can access may need an evaluation for every resource
- Whoever can edit an attribute can change access, often without knowing it

## Instead of it
- [Role-Based Access Control (RBAC)](rbac.md): Take roles when a few fixed job functions describe who may do what. They are easier to list and review.

## Often used together in the pages
[Role-Based Access Control (RBAC)](rbac.md), [Composite Index](composite-index.md), [Expand-Contract Migration](expand-contract-migration.md), [Snowflake ID](snowflake-id.md), [Cursor-Based Pagination](cursor-based-pagination.md), [Middleware](middleware.md)
