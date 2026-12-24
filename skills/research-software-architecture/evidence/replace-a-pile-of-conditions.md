# Replace a pile of conditions or business rules

Take a long chain of if and else, a big switch, or business rules spread over many places, and give it the lightest form that makes the next change easy and a missing case visible. Often that is a table or a tidier chain, and sometimes separate classes, explicit states or rules stored as data.

## In short

**Usual way:** A plain if or switch is the usual form, and language guides suggest a lookup table or separate functions only for many cases. In our judgement most teams add one class for each case when the same choice returns in several functions, and few need rules in data or a rule engine. The common sign that you need more is that each new case means editing several files.

**Simpler option:** Keep the if, but clean it. Return early for the special cases, give long conditions a name, remove cases that cannot happen, and end with an else that raises an error for an unknown value. First test the present behaviour and check stored data for values that reach the old else. If every branch only picks a value, use a lookup table. This is enough while the question is asked in one place. When the same question appears in a second and third function, use one object for each case. If the conditions only ask who is calling, the shared function may be the mistake. Copy its code back into each caller, delete the branches that this caller never uses, and then see what is really the same.

**Too much when:** There are a few cases, in one place, and they rarely change. A plain if or switch is the clearest form. Each condition checks something different, such as rights, dates and stock. A table or class for each case would only hide the order.

**Traps:**
- **Every input leads to exactly one stated result, and an unknown input to an error.** A new payment type falls into the last else and is treated as cash. Nobody notices for weeks.
- **The order of the rules is the same as before, or the change is on purpose.** Conditions that overlap are moved into a table without an order. A blocked customer now gets the discount, because that row is found first.
- **A rule exists once, or all copies are tested against the same table of cases.** The database query filters with one meaning of "not equal" and the program with another. Valid offers disappear before the program sees them.
- **Two requests cannot both make the same change of state.** Without optimistic-concurrency-control or a lock, both read "pending", both pass the check, and the customer is charged twice. A finite-state-machine that checks only the object in memory does not stop this.

**Try first:** Run the old and the new form on every row of the table and on a large sample of real past inputs. Expect: Equal results. Every difference is explained and accepted by someone who owns the rule.

**Sources:**
- Python documentation, Design and History FAQ: "For cases where you need to choose from a very large number of possibilities, you can create a dictionary mapping case values to functions to call." https://docs.python.org/3/faq/design.html
- Elastic, a company with search and monitoring products, 2025: A fast project had code for several kinds of data stream mixed in the same functions, and a new kind meant changes in many files. They gave each kind its own class with the same few steps. They feared that newer engineers would find this hard, and report that the code became easier to follow. https://www.elastic.co/observability-labs/blog/from-tangled-to-streamlined-how-we-made-streams-robust-by-using-reconciliation
- apache/airflow: One base class holds the normal behaviour and names what a driver must provide. https://github.com/apache/airflow/blob/dbd0a9c1034a/providers/microsoft/mssql/src/airflow/providers/microsoft/mssql/hooks/mssql.py#L46-L77
- medusajs/medusa: A new rule may use only the operators on a fixed list. https://github.com/medusajs/medusa/blob/db9f90550d73/packages/modules/promotion/src/utils/validations/promotion-rule.ts#L33-L44
- spree/spree: For payment sessions, one database statement checks the old status and sets the new one. The new status is never in the list of old ones, so only one of two requests can win. https://github.com/spree/spree/blob/31135f4c87cb/spree/core/app/models/concerns/spree/payment_session_transitions.rb#L87-L103

## Fits when
- The same question, such as which provider, which customer type or which status, is asked in many places, and each new case needs an edit in all of them.
- Nobody can say which rule wins when two apply, or what happens when none applies.
- People outside the development team need to change the rules often.

## Too much when
- There are a few cases, in one place, and they rarely change. A plain if or switch is the clearest form.
- Each condition checks something different, such as rights, dates and stock. A table or class for each case would only hide the order.
- The conditions refuse bad input at the start of a function. Return early and keep them.

## Simpler option
Keep the if, but clean it. Return early for the special cases, give long conditions a name, remove cases that cannot happen, and end with an else that raises an error for an unknown value. First test the present behaviour and check stored data for values that reach the old else. If every branch only picks a value, use a lookup table. This is enough while the question is asked in one place. When the same question appears in a second and third function, use one object for each case. If the conditions only ask who is calling, the shared function may be the mistake. Copy its code back into each caller, delete the branches that this caller never uses, and then see what is really the same.

## What most teams do
A plain if or switch is the usual form, and language guides suggest a lookup table or separate functions only for many cases. In our judgement most teams add one class for each case when the same choice returns in several functions, and few need rules in data or a rule engine. The common sign that you need more is that each new case means editing several files.

**The examples below:** Airflow's small table with one class for each driver is the usual next step. Medusa stores rules as data because shop staff must create promotions, and Spree and Solidus are shops with many payment states.
- Python documentation, Design and History FAQ (official docs): "For cases where you need to choose from a very large number of possibilities, you can create a dictionary mapping case values to functions to call." The documentation gives match and if as the normal forms, and a lookup table for very many cases. https://docs.python.org/3/faq/design.html
- Ruby Style Guide, case or if-else (guide): "Prefer case over if-elsif when compared value is the same in each clause." A style guide used by many Ruby teams asks for a clearer form of the same condition, not for new classes. https://rubystyle.guide/

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Elastic, a company with search and monitoring products, 2025:** A fast project had code for several kinds of data stream mixed in the same functions, and a new kind meant changes in many files. They gave each kind its own class with the same few steps. They feared that newer engineers would find this hard, and report that the code became easier to follow. "Logic for different types of streams was mixed together in shared code paths, often guarded by conditionals." **For you:** One class for each kind pays off when the same question about the kind is asked in many files. It was part of a larger rebuild, so do not expect the gain from classes alone. https://www.elastic.co/observability-labs/blog/from-tangled-to-streamlined-how-we-made-streams-robust-by-using-reconciliation
- **Sandi Metz, author and teacher of object-oriented design, about code she saw at many teams, 2016:** She describes a pattern: somebody shares repeated code, each new case adds a parameter and a condition, and in the end nobody understands it. Her way out is to copy the code back into every caller and delete there what that caller does not need. "instead become a condition-laden procedure which interleaves a number of vaguely associated ideas" **For you:** If the conditions depend on who calls the function, do not add classes. Go back to separate simple code first, and only then look for what is really common. https://sandimetz.com/blog/2016/1/20/the-wrong-abstraction
- **Martin Fowler, author on software design, about a few cases he saw, 2009:** Some teams used a rules engine product so that business people could write the rules themselves. He says this rarely works in practice. Such systems were easy to set up and hard to maintain, because one rule changes the result of others. He says himself that his cases are not a valid sample. "each time things don't seem to have worked out well" **For you:** Keep rules in code while developers are the ones who change them. If you store rules as data, keep them few and in one narrow area, and do not let one rule start another. https://martinfowler.com/bliki/RulesEngine.html

## Patterns in it
- [Strategy](patterns/strategy.md) (optional): One class or function for each case, with the same methods. The choice is made once. Fits when several operations differ by the same case.
- [Factory Method](patterns/factory.md) (optional): The single place that turns a stored name into the matching object and refuses unknown names.
- [Finite State Machine](patterns/finite-state-machine.md) (optional): Lists the allowed states and the changes between them. Fits when the question is what may happen next.
- [Optimistic Concurrency Control](patterns/optimistic-concurrency-control.md) (optional): Changes a status only if it still has the expected value, so two requests cannot both make the same step. A list of states in the program does not do this.
- [Chain of Responsibility](patterns/chain-of-responsibility.md) (optional): An ordered list of rules, where the first that fits decides. Fits when the order is part of the rule and must be visible.
- [Idempotent Operations](patterns/idempotent-operations.md) (optional): Makes a repeated outside call, such as a payment, have its effect only once.
- [Input Validation](patterns/input-validation.md) (optional): For rules stored as data, refuses unknown operators and wrong values when a rule is saved.
- [Audit Log](patterns/audit-log.md) (optional): For rules stored as data, records who changed which rule and which version decided a case.

## Related pages
- [Import a large file from a user in the background and report the bad rows](import-a-large-file-from-a-user.md)
- [Know when an item that passes through several services is finished](know-when-an-item-is-finished-across-services.md)
- [Stop two users from booking the same thing or overwriting each other's changes](prevent-double-booking-and-lost-edits.md)
- [Tell people about events without flooding them](notify-people-without-flooding-them.md)

## How it fits together
Our summary, not evidence.
1. Write the rules as a table with one row for each case. Fill in the inputs, the result and the reason. Include the empty value, the unknown value, and rows where two rules apply. Ask the business owner about each gap.
2. Before you change the form, protect today's behaviour with tests made from this table, also where it looks wrong. Fix wrong rules in a separate change, and tell the people who may rely on the old result.
3. Find every place that asks the same question, also in database queries, screens and reports. This number decides more than the length of one chain.
4. Clean the chain first. Return early, name the conditions and remove impossible branches. Then look again, because it may already be good enough.
5. Choose the form by what varies. For only a value, use a lookup table. For behaviour in several functions, use one object for each case. For steps in time, use states and allowed changes. For rules that others must edit, use data.
6. Make unknown cases loud. Let the compiler check that all cases are covered where the language can, or raise an error at the end. A silent default hides the next new case. This changes behaviour, so first log which real values reach the default today, and give them a stated result.
7. Decide on conflicts. Say whether the first rule, the most special rule or all rules apply, and test it.
8. Move one case or one function at a time, and compare old and new results on real inputs. Delete the old chain at the end. Two versions of one rule soon differ.
9. For states, check the current state in the same database statement that changes it. The new state must not be in the list of allowed old states, or two requests can both succeed. Do slow outside calls, such as a payment, outside the transaction, and use a key that makes repeating safe.
10. Put rules into data only when someone outside the team will really edit them, or there are very many. Then you need a checked list of operators, validation, a test run before saving, versions, history and a way back.
11. Use a separate rule engine only when many rules affect each other or must be explained case by case. It is a new language, with its own tests, releases and specialists. None of our examples needed one.

## What must stay true
- **Every input leads to exactly one stated result, and an unknown input to an error.** A new payment type falls into the last else and is treated as cash. Nobody notices for weeks.
- **The order of the rules is the same as before, or the change is on purpose.** Conditions that overlap are moved into a table without an order. A blocked customer now gets the discount, because that row is found first.
- **A rule exists once, or all copies are tested against the same table of cases.** The database query filters with one meaning of "not equal" and the program with another. Valid offers disappear before the program sees them.
- **Two requests cannot both make the same change of state.** Without optimistic-concurrency-control or a lock, both read "pending", both pass the check, and the customer is charged twice. A finite-state-machine that checks only the object in memory does not stop this.
- **For rules stored as data, an old decision can be explained.** Without audit-log or versions, a rule was edited in between, and nobody can say why the customer paid that price.

## Tests worth having
- **Whole table:** Run the old and the new form on every row of the table and on a large sample of real past inputs. Expect: Equal results. Every difference is explained and accepted by someone who owns the rule.
- **Unknown and empty:** Send a value that does not exist, an empty value, and wrong upper or lower case. Expect: A clear error that names the value and the allowed ones, not a default result.
- **Numbers and limits:** Test 9, 10 and 100, values exactly on the limit, one below and one above, and numbers that arrive as text. Expect: They are compared as numbers, and the direction of each comparison is right.
- **New case:** Add an invented case without finishing it. Expect: The compiler, a test or the start of the program reports each missing part.
- **Two at once:** Start the same change of state from two processes at the same moment, 100 times. Expect: One succeeds each time, and the effect happens once.
- **Wrong rule saved:** For rules in data, save an unknown operator, an empty rule and two rules that contradict each other. Expect: The first two are refused, and the third follows the written order.

## apache/airflow
Apache Airflow, a workflow scheduler. The code is its connection to Microsoft SQL Server, which supports two different driver libraries. License: Apache-2.0.

**Limits of this example:** Two cases are a small number for this form. What justified it was the number of places. The change is from November 2026, so there is little experience with it. We read the code and did not run it.

**Code and documents:**
- One base class holds the normal behaviour and names what a driver must provide. https://github.com/apache/airflow/blob/dbd0a9c1034a/providers/microsoft/mssql/src/airflow/providers/microsoft/mssql/hooks/mssql.py#L46-L77
- A lookup table from the stored name to the driver object. https://github.com/apache/airflow/blob/dbd0a9c1034a/providers/microsoft/mssql/src/airflow/providers/microsoft/mssql/hooks/mssql.py#L202-L204
- An unknown name gives an error with the list of allowed names. The choice is made in one place. https://github.com/apache/airflow/blob/dbd0a9c1034a/providers/microsoft/mssql/src/airflow/providers/microsoft/mssql/hooks/mssql.py#L242-L259

**What the authors wrote** (the part after the quote is our reading):
- 2026-11-21 (pull request, merged): "branched on `dbapi_driver` in eight places" The reason was the same question in eight places. Existing tests stayed unchanged to show equal behaviour. https://github.com/apache/airflow/pull/77423
- 2026-11-21 (pull request, merged, comment): "holds for `MsSqlHook` itself, not for every subclass" The first version called the parent class directly. A reviewer saw that classes written by users would behave differently, and asked for one home for the default behaviour. The existing tests had passed, so they did not cover this. https://github.com/apache/airflow/pull/77423#discussion_r4655166402
- 2026-11-21 (pull request, merged, comment): "a missing one shows up at call time" The reviewer also asked for a declared list of methods and for one list of drivers instead of two. The version that we read has both. https://github.com/apache/airflow/pull/77423#discussion_r4655166409

## medusajs/medusa
Medusa, an online shop server in TypeScript. Shop staff create promotions, and their conditions are stored as rows with an attribute, an operator and values. License: MIT, except for the parts marked otherwise.

**Limits of this example:** The meaning of the operators exists twice, in a database query that sorts out promotions early and in the program. A note for developers asks to keep both equal. An unknown operator returns "does not match" when a rule is checked, but it is refused when the rule is created.

**Code and documents:**
- A new rule may use only the operators on a fixed list. https://github.com/medusajs/medusa/blob/db9f90550d73/packages/modules/promotion/src/utils/validations/promotion-rule.ts#L33-L44
- The rules are data, but the few operators remain a plain switch in one function. We think this is the right place for one. https://github.com/medusajs/medusa/blob/db9f90550d73/packages/modules/promotion/src/utils/validations/promotion-rule.ts#L111-L161
- The written reminder that the query and the function must treat a missing attribute in the same way. https://github.com/medusajs/medusa/blob/db9f90550d73/packages/modules/promotion/AGENTS.md#L71

**What the authors wrote** (the part after the quote is our reading):
- 2025-01-11 (pull request, merged): "fix(promotion): eval conditions for rules are made accurate" The changed lines show the mistake. Values were compared as text, and "greater than" and "less than" were the wrong way round. The fix compares numbers. https://github.com/medusajs/medusa/pull/10915
- 2025-02-20 (issue): "promotion evaluation result may be completely reversed after v2.4.0" A shop had written its promotions for the old, wrong direction, and they stopped working. A maintainer said that the change was intended and offered help with moving the data. https://github.com/medusajs/medusa/issues/11548
- 2026-11-23 (pull request, merged): "dropped any promotion that had a rule on an attribute missing from the context, whatever the rule's operator" The query and the program disagreed about "not equal" when the value was missing, so valid promotions were never applied. https://github.com/medusajs/medusa/pull/17965

## spree/spree
Spree, an online shop built with Ruby on Rails. It removed the state machines from its payments in version 6. License: BSD-3-Clause.

**Limits of this example:** Code that writes the status directly is no longer refused, and the pull request accepts this openly. Not every status write checks the old value in the database. A payment that is already "processing" may be claimed again, so that claim alone does not stop two captures. The capture also locks the order and checks what is still owed. The change was new in August 2026, so there is little experience with it. We read the code and did not run it.

**Code and documents:**
- For payment sessions, one database statement checks the old status and sets the new one. The new status is never in the list of old ones, so only one of two requests can win. https://github.com/spree/spree/blob/31135f4c87cb/spree/core/app/models/concerns/spree/payment_session_transitions.rb#L87-L103
- The question whether a step is allowed is now a short list of statuses. https://github.com/spree/spree/blob/31135f4c87cb/spree/core/app/models/spree/payment.rb#L274-L282
- The project's written reasons, and one exception. A status without side effects may keep a state machine if its list of allowed changes does real work. https://github.com/spree/spree/blob/31135f4c87cb/docs/plans/6.0-service-workflows.md#L300-L324

**What the authors wrote** (the part after the quote is our reading):
- 2026-08-18 (pull request, merged): "Guards existed twice." The allowed steps were checked in the workflow and again in the state machine, and events came from both. https://github.com/spree/spree/pull/14460
- 2026-08-18 (pull request, merged): "the machine's guards were in-memory checks over unconditional saves" The state machine had not protected against two requests at once. The author describes two such races that existed before this change. https://github.com/spree/spree/pull/14460

## solidusio/solidus
Solidus, a shop system that began as a copy of Spree and is now developed separately. It discussed the same removal and kept the state machines. License: BSD-3-Clause.

**Limits of this example:** The payment states still allow a step from completed back to processing. Changes of state still depend on methods that the library creates, which a text search does not find.

**Code and documents:**
- All states and allowed steps of a payment stand together in about 30 lines. https://github.com/solidusio/solidus/blob/5d557534d137/core/app/models/spree/core/state_machines/payment.rb#L20-L49
- The comment lists the methods that the library creates. https://github.com/solidusio/solidus/blob/5d557534d137/core/app/models/spree/core/state_machines/payment.rb#L6-L16

**What the authors wrote** (the part after the quote is our reading):
- 2016-12-20 (issue, comment): "The payment state machine in particular provides us almost no value in being a state machine." A maintainer explains that nearly every step was allowed, so the list forbade little. https://github.com/solidusio/solidus/issues/1657#issuecomment-268345857
- 2019-09-27 (pull request, merged): "having different state-related logic implementations for different models could be confusing" Instead of removing the machines, the team moved them, first without the one for orders, into files that a shop can replace. The pull requests that removed them, such as 3038, were closed. https://github.com/solidusio/solidus/pull/3356
- 2020-03-06 (pull request, merged): "allowing us to reason more clearly about what the system is supposed to be doing and when" For orders, the team removed many allowed steps. A state machine is useful when it forbids something. https://github.com/solidusio/solidus/pull/3542

## Lessons
- Count the places that ask the question and not the lines of one chain. Eight places justified two classes in Airflow.
- Give the normal behaviour one home, and let each case state only its difference. The Airflow review shows what goes wrong without it.
- Rules in data move the difficulty into the operators. Medusa's mistakes were number comparison, direction and missing values. Test these for every operator. Correcting an operator also changes every rule that people already saved.
- If the same rule also exists as a database query, test both against one table of cases. A written note is weaker.
- A state machine is worth it when it forbids steps. It does not replace a check in the database, as the old Spree code shows.
- Keep payments, emails and other effects out of automatic callbacks of a state change. Spree moved them into named steps.
- Two projects with the same origin chose differently, so weigh your own cases. A plain status with a few named methods is a fair choice too.

## What this does not show
['We looked at no project that uses a separate rule engine. The advice about it is ours.', 'The order of the forms, from a cleaned if to rules in data, is our judgement. No example measured fewer bugs after such a change.']

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/replace-a-pile-of-conditions/
