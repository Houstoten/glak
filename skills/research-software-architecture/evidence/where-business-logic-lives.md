# Put business logic in controllers, services, models or the database

Decide where the rules of the product live, such as who may close an order and what else must happen then. The same rule should hold whether a web page, an API call, a background job or an import starts the action.

## In short

**Usual way:** Most teams follow their framework. Rails and Django put rules in models, while Spring and .NET applications usually have a service layer. For the service layer this is our judgement; the sources cover Rails and Django. Many projects also have rules in controllers, which is fine for a simple save. Add a service when one action changes several records or has a second caller.

**Choices:**
- Controllers (also called views or handlers). Fits when: The action is one simple read or save, only one entry point uses it, and the framework already does the work.
- Models with behaviour (rich or "fat" models). Fits when: Most actions change one main record and its close relations, and method names such as card.close read naturally. Works well when the team keeps each group of behaviour small and named.
- A service layer (one function or class per action). Fits when: One action checks permission, changes several records and then has other effects, or is started from several places such as a page, an API and a job.
- The database (constraints, such as unique, not null, foreign key and check). Fits when: A fact must always be true about stored data, even with two requests at once, a bulk write, a script or a bug. Use this together with any other choice, not instead of it.

**Traps:**
- **Every entry point applies the same rule.** The web page checks that a closed order cannot change, but the import does not. The rule then depends on the way in.
- **A fact that must hold for stored data is enforced by the database.** Two requests both check that a name is free, and both save it. A check in a service or a model cannot see the other unfinished transaction.
- **A background job adds no business rule of its own.** The rule can only be tested or repeated through the queue, and a user action that does the same thing behaves differently.
- **Related changes are saved together, and outside effects start only after they are saved.** A crash leaves half of the change, or a customer gets an email about an order that was rolled back.

**Try first:** Try a forbidden action through the page, the API, the job and the import. Expect: Each one refuses it for the same reason.

**Sources:**
- Rails Guides, Active Record basics: "the layer of the system responsible for representing data and business logic" https://guides.rubyonrails.org/active_record_basics.html
- 37signals, makers of Basecamp and HEY, with a small development team, 2022: Controllers and jobs call methods on models. Large actions are separate plain classes behind those methods, so the models stay readable. They report that this works for a codebase almost 9 years old with 400 controllers and 500 models. https://dev.37signals.com/vanilla-rails-is-plenty/
- go-gitea/gitea: A service layer between the request handlers and the models. The written rule says which layer may import which. https://github.com/go-gitea/gitea/blob/04fa0f038399/docs/guidelines-backend.md#L38-L47
- discourse/discourse: Service objects for actions, built from named steps for input, records, permission and transaction. Older code is being moved step by step. https://github.com/discourse/discourse/blob/ed0266b1db6b/docs/developer-guides/docs/03-code-internals/20-service-objects.md#L21-L25
- basecamp/fizzy: Thin controllers that call rich models directly, with no general service layer. Jobs only call a model method. https://github.com/basecamp/fizzy/blob/fe7292993ee7/STYLE.md#L155-L183

## Choices
- **Controllers (also called views or handlers).** Fits when: The action is one simple read or save, only one entry point uses it, and the framework already does the work. Costs: The rule cannot be reused by a job, a script or a second API without copying it. Tests need a full web request. Move the rule out when a second caller appears or when the action changes several records.
- **Models with behaviour (rich or "fat" models).** Fits when: Most actions change one main record and its close relations, and method names such as card.close read naturally. Works well when the team keeps each group of behaviour small and named. Costs: The most used classes attract everything. Rules that need several unrelated records, outside calls or the current user have no obvious home. Hooks that run on every save can surprise imports and scripts, and bulk writes skip them.
- **A service layer (one function or class per action).** Fits when: One action checks permission, changes several records and then has other effects, or is started from several places such as a page, an API and a job. Costs: One more file and one more call for each action. If every action gets a service, many only pass a call on. Services that call services can hide queries and transactions. Without rules about what may call what, logic is spread again.
- **The database (constraints, such as unique, not null, foreign key and check).** Fits when: A fact must always be true about stored data, even with two requests at once, a bulk write, a script or a bug. Use this together with any other choice, not instead of it. Costs: A constraint gives a poor message to users, so the application must translate it. Adding one to a large table with bad rows takes several steps. Triggers and stored procedures can hold more logic, but none of our examples shows them as the main place for rules.

## What most teams do
Most teams follow their framework. Rails and Django put rules in models, while Spring and .NET applications usually have a service layer. For the service layer this is our judgement; the sources cover Rails and Django. Many projects also have rules in controllers, which is fine for a simple save. Add a service when one action changes several records or has a second caller.

**The examples below:** Fizzy follows the Rails default of rich models. Gitea's service layer is also an ordinary choice, but Discourse's own service framework is special to a large, old codebase.
- Rails Guides, Active Record basics (official docs): "the layer of the system responsible for representing data and business logic" Rails places business logic in the model layer by default. https://guides.rubyonrails.org/active_record_basics.html
- Django documentation, models (official docs): "This is a valuable technique for keeping business logic in one place – the model." Django recommends model methods for rules about one record. https://docs.djangoproject.com/en/5.2/topics/db/models/

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **37signals, makers of Basecamp and HEY, with a small development team, 2022:** Controllers and jobs call methods on models. Large actions are separate plain classes behind those methods, so the models stay readable. They report that this works for a codebase almost 9 years old with 400 controllers and 500 models. "we don't default to create services, actions, commands, or interactors to implement controller actions" **For you:** You can grow far without a service layer if models pass big actions on to small classes. It needs developers who care about the design of models, and it fits frameworks such as Rails best. https://dev.37signals.com/vanilla-rails-is-plenty/
- **James Bennett, long-time Django developer, with over 15 years at companies big and small, 2020:** He says that teams add a service layer so that they can replace the database code later, and that in his experience this almost never happens. The layer then hides useful parts of the framework, and the team must maintain its own copies. He puts the rules on models and their query classes. "it's probably not what you want in Django apps" **For you:** Do not add services to be able to change the database library one day. He speaks of layers that wrap every query. One function for an action that changes several records is a different thing and still useful. https://www.b-list.org/weblog/2020/mar/16/no-service/
- **Derek Sivers, founder of CD Baby, about his own systems, 2015:** He used the same SQL data from 1997 while the code around it changed language or framework many times. He then moved the rules into PostgreSQL constraints, triggers and functions, so that the outside code only passes values on. "Each time I'd have to re-write all of the logic around the database" **For you:** Take the constraints from this, because they protect data from every program. Whole actions in database functions suit one person who knows SQL well. In a team they are harder to test, review and release. https://sive.rs/pg

## Patterns in it
- [Service Layer](patterns/service-layer.md): Gives each action one entry point that checks permission, sets the transaction and starts later effects.
- [Domain Model](patterns/domain-model.md): Keeps rules about one record, or a small group of records, next to their data.
- [Active Record](patterns/active-record.md): Lets a model load and save itself. This is what makes the rich model choice short to write.
- [Model-View-Controller](patterns/model-view-controller.md): Separates web input and output from the rules.
- [Task Queues](patterns/task-queues.md): Runs slow work later. The job loads data and calls the same service or model method that other callers use.
- [Aggregate Root](patterns/aggregate-root.md): The choice "models with behaviour" keeps rules about a small group of records next to their data. An aggregate root is the strict form, with one entry point for the group.
- [Transaction Script](patterns/transaction-script.md): The choice of one function per action. Gitea closes an issue this way for its web pages and its API.

## Related pages
- [Put nothing, a proxy, an API gateway or a backend per frontend between clients and services](choose-an-api-gateway-or-a-backend-per-frontend.md)
- [Choose an API style: REST, GraphQL, gRPC or messages](choose-an-api-style.md)

## How it fits together
Our summary, not evidence.
1. The controller reads the input, finds out who is asking, calls one method, and turns the result into a response.
2. The service or model method checks permission and business rules, because a job or a second API can call it too.
3. It changes all related records in one transaction. Rules that depend on current data are checked under a lock or enforced by a constraint.
4. After the commit it sends messages, emails and outside calls, often through a job. If one must never be lost, save it in the same transaction and send it from there, because a crash can come between the commit and the sending.
5. The job receives identifiers, loads the records, stops if they are gone, and calls one service or model method.
6. When the database refuses a write, the code turns the known constraint error into a normal answer.

## What must stay true
- **Every entry point applies the same rule.** The web page checks that a closed order cannot change, but the import does not. The rule then depends on the way in.
- **A fact that must hold for stored data is enforced by the database.** Two requests both check that a name is free, and both save it. A check in a service or a model cannot see the other unfinished transaction.
- **A background job adds no business rule of its own.** The rule can only be tested or repeated through the queue, and a user action that does the same thing behaves differently.
- **Related changes are saved together, and outside effects start only after they are saved.** A crash leaves half of the change, or a customer gets an email about an order that was rolled back.

## Tests worth having
- **Same action, every way in:** Try a forbidden action through the page, the API, the job and the import. Expect: Each one refuses it for the same reason.
- **Two at once:** Send 20 requests at the same time that create the same unique thing. Expect: One row exists. The others get a clear answer, not a server error.
- **Bulk write:** Insert a row that breaks an important rule with a bulk insert that skips model checks. Expect: The database refuses it.
- **Stop in the middle:** Raise an error after the first of several changes in one action. Expect: No change is saved and no message is sent.
- **Record deleted before the job runs:** Queue the job, delete the record, then run the job. Expect: The job ends quietly and does not retry forever.

## go-gitea/gitea
Gitea, an application for hosting code, written in Go. It has web pages and an API for the same actions. License: MIT.

**Chose:** A service layer between the request handlers and the models. The written rule says which layer may import which.

**Limits of this example:** The rule is not followed everywhere. For example, the API handler for an issue deadline calls the model directly. Handlers check who may close an issue, and the service does not check it again, so each new caller must do so. Some rules, such as open dependencies, live in model functions and not in the service. We read only a few actions.

**Code and documents:**
- Handlers call services, services call models, and never the reverse. The reason is that web and API should behave the same. https://github.com/go-gitea/gitea/blob/04fa0f038399/docs/guidelines-backend.md#L38-L47
- Closing an issue is one service function. It changes the records in one transaction and sends notifications only after it. https://github.com/go-gitea/gitea/blob/04fa0f038399/services/issue/status.go#L16-L46
- The model function refuses to close an issue with open dependencies. It updates the row only if it is still open, so two requests cannot both close it. https://github.com/go-gitea/gitea/blob/04fa0f038399/models/issues/issue_update.go#L61-L83
- The API handler calls the service to close an issue and translates the error. The deadline change just above it goes directly to the model. https://github.com/go-gitea/gitea/blob/04fa0f038399/routers/api/v1/repo/issue.go#L958-L982
- The web handler checks permission itself and then calls the same service function. https://github.com/go-gitea/gitea/blob/04fa0f038399/routers/web/repo/issue_comment.go#L76-L90

**What the authors wrote** (the part after the quote is our reading):
- 2026-07-04 (pull request, merged): "updated attachment names directly without validating the new filename" The API checked the allowed file types when an attachment was renamed, but the web form did not, so a user could get around the rule. The check was added to the service that the web form uses. https://github.com/go-gitea/gitea/pull/38314
- 2024-12-25 (pull request, merged): "The behaviors of closing issues and reopening issues are very different." One function with a flag became two actions, each with a transaction, because this is easier to maintain. https://github.com/go-gitea/gitea/pull/32467

## discourse/discourse
Discourse, a Ruby on Rails forum application. License: GPL-2.0.

**Chose:** Service objects for actions, built from named steps for input, records, permission and transaction. Older code is being moved step by step.

**Limits of this example:** Discourse built its own small service framework, which new developers must learn. Large models remain, with more than 2,500 lines each for topics and users. We found no measurement of fewer bugs or faster work after the change.

**Code and documents:**
- The reasons for services, which are controllers that grow and repeat, and models that do too much. The text also says that not every situation needs a service. https://github.com/discourse/discourse/blob/ed0266b1db6b/docs/developer-guides/docs/03-code-internals/20-service-objects.md#L21-L25
- One small service lists its steps in order. The change itself is still a method on the message model. https://github.com/discourse/discourse/blob/ed0266b1db6b/plugins/chat/app/services/chat/rebake_message.rb#L19-L57
- A larger action, where permission is checked for all users before any of them is suspended. https://github.com/discourse/discourse/blob/ed0266b1db6b/app/services/user/suspend.rb#L30-L36

**What the authors wrote** (the part after the quote is our reading):
- 2023-07-27 (commit): "was holding a lot of logic which should be in a service" Logic moved from a job to a service. The same change fixed an error from a unique constraint. The constraint had stopped a duplicate, and the code had not expected that. https://github.com/discourse/discourse/commit/05aa55e17231
- 2026-02-24 (commit): "This ordering allowed distinguishing whether a message existed in an inaccessible channel" The checks were spread over controller hooks in the wrong order and leaked information. In the service the order is visible. https://github.com/discourse/discourse/commit/13fd9a049768
- 2026-12-03 (commit): "wrote without locking the" Five actions already had services and could still overwrite each other. A service does not protect against two at once. The fix locks the row and checks access again. https://github.com/discourse/discourse/commit/01674364b84d

## basecamp/fizzy
Fizzy, a Ruby on Rails application for tracking work on cards, made by 37signals. License: O'Saasy License (source available, no competing hosted service).

**Chose:** Thin controllers that call rich models directly, with no general service layer. Jobs only call a model method.

**Limits of this example:** This is a smaller product than the other two. The card model includes more than 20 mixins (files whose methods are added to the class), so a reader must know which file holds a method. The style guide gives the rule and links to an article, but it does not compare results.

**Code and documents:**
- The rule, with one exception. Services and form objects are fine when justified, but get no special status. https://github.com/basecamp/fizzy/blob/fe7292993ee7/STYLE.md#L155-L183
- Closing a card is one model method. It removes one record, creates another and writes an event in one transaction. https://github.com/basecamp/fizzy/blob/fe7292993ee7/app/models/card/closeable.rb#L31-L39
- The controller calls that method and builds the response. https://github.com/basecamp/fizzy/blob/fe7292993ee7/app/controllers/cards/closures_controller.rb#L4-L13
- The rule for jobs. A job only calls a model method. https://github.com/basecamp/fizzy/blob/fe7292993ee7/STYLE.md#L185-L190
- A rule about the next card number uses a row lock inside the model. https://github.com/basecamp/fizzy/blob/fe7292993ee7/app/models/card.rb#L110-L112

**What the authors wrote** (the part after the quote is our reading):
- 2026-07-01 (commit): "two concurrent creates that both loaded `cards_count = N` each compute `N + 1` locally" The model rule failed when requests came at the same time. The unique index refused the duplicate numbers, so users saw errors and the data stayed right. The fix added a lock. https://github.com/basecamp/fizzy/commit/e9c30a0102c2
- 2026-02-18 (pull request, merged): "Without global uniqueness on" A migration had dropped a unique index by accident. A bulk import skips model checks, so a prepared import file could take over the public address of another customer's board after that customer stopped publishing it. The authors restored the index. https://github.com/basecamp/fizzy/pull/2568

## Lessons
- Choose services or rich models by the shape of your actions, and then be consistent. Large, maintained applications use each of them, so neither is wrong in itself.
- A service layer is worth it when an action has several callers, several records and several effects. For one simple save, call the model from the controller. Fizzy and Discourse both say that not everything needs a service.
- Keep jobs thin in every case. This is the written rule in Fizzy, and Discourse moved logic from a job to a service.
- Put facts that must never be false into the database as well. In Fizzy and Discourse, unique constraints stopped duplicates that the code had let through.
- Moving code into a service does not make it safe for two requests at once. Discourse still had to add row locks.
- Decide where permission is checked. Gitea does it in the handlers and Discourse in the service. If services can be called by jobs or other services, state which ones check it and which ones trust the caller.
- Watch the most used class. Fizzy splits its card model into many mixins. Decide whether your team finds a split class easier to read or only harder to search.
- To change an existing application, move one action at a time, starting with one that has two callers or a bug. First write tests for the current behaviour, including the order of checks. Then remove the old path.

## What this does not show
We read the code and documents and did not run them. Two of the three examples are Ruby on Rails applications, and the only one that prefers rich models is one of them. The balance may differ in a framework whose models only hold data. None of them measures speed, bugs or development time before and after. None of these three has its main logic in stored procedures or triggers. One author who works that way is under "What teams reported".

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/where-business-logic-lives/
