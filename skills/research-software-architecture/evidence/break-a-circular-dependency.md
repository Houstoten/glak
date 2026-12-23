# Break a circular dependency between modules or services

Two or more parts of a system need each other, directly or through others. Find the exact circle, decide which part may know about the other, move or turn around the few uses that point the wrong way, and stop the circle from coming back.

## In short

**Usual way:** Most teams avoid circles and repair one when it causes an error, usually by moving a piece of code, or by a delayed import when they are in a hurry. Go refuses import circles, and Spring Boot refuses circles between its objects by default since version 2.6. Python allows them and describes ways around them. How often teams add a check for circles is our estimate, not a number we found, and we think it is less common. You need one when circles return or the start fails only on some machines.

**Simpler option:** Look at what is really used across the wrong import. It is often one constant, type or small function in the wrong file. Move it to the part it belongs to, or to a small file that imports neither side, and update the callers. This solves most circles between files. It is not enough when each side really calls behaviour of the other, or when the two are separate services.

**Too much when:** The files in the circle are really one thing, such as a tree and its rows that draw each other. Put them in one file or module and stop. Only types are imported and the compiler removes them, so nothing happens at run time. Use a type-only import and fix the structure later.

**Traps:**
- **The code dependencies between the chosen parts have one direction, also through third parts.** Without architecture-fitness-function, A imports C, C imports B and B imports A. Everyone sees a clean pair, and the program still depends on loading order.
- **Every part can be loaded first, in a clean process.** A test suite happens to load the parts in a good order. A worker or a command loads another one first and crashes at start.
- **The effects that belonged together still succeed or fail together.** A direct call is replaced by domain-event delivered after the commit. The folder is deleted, the handler fails, and its alert rules keep firing. Keep one transaction, or accept the delay and add retry, outbox and a clean-up.
- **A missing registration is noticed at start-up.** With observer or dependency-injection the lower part cannot name who should be there. A module that forgot to register is silently skipped, and its records stay behind.

**Try first:** Start a new process for every part and import only that part. Expect: Every process ends without an error. One process for all parts hides failures, because parts already loaded are reused.

**Sources:**
- Spring Boot 2.6 release notes: "you are strongly encouraged to update your configuration to break the dependency cycle" https://github.com/spring-projects/spring-boot/wiki/Spring-Boot-2.6-Release-Notes
- CB Insights, a market data product, about its main web application, 2020: New tests passed alone and failed in the full run, because a file was part of a circle. The team counted 238 circles and let the build fail if the number grew. Then it repaired them little by little. Typical repairs moved constants to a third file, joined two files, or split a function that did too much. https://www.cbinsights.com/research/team-blog/circular-dependencies
- saleor/saleor: The moved function now stands beside the other code that sends webhooks and waits for the answer. https://github.com/saleor/saleor/blob/30e96205b5ec/saleor/webhook/transport/synchronous/transport.py#L449-L470
- grafana/grafana: The folder package declares what it needs from anything stored in a folder. It does not import those parts. https://github.com/grafana/grafana/blob/afa73bbc3b76/pkg/services/folder/registry.go#L9-L13
- home-assistant/core: Each component is imported in its own new Python process. https://github.com/home-assistant/core/blob/1df285db9e72/tests/test_circular_imports.py#L38-L54

## Fits when
- The program fails to start, or an imported value is empty, depending on which file is loaded first.
- One part cannot be tested, built or released without the other.
- Two services call each other, so each needs the other to start, deploy or answer.

## Too much when
- The files in the circle are really one thing, such as a tree and its rows that draw each other. Put them in one file or module and stop.
- Only types are imported and the compiler removes them, so nothing happens at run time. Use a type-only import and fix the structure later.
- Two classes inside one small module refer to each other, and nobody needs one without the other.

## Simpler option
Look at what is really used across the wrong import. It is often one constant, type or small function in the wrong file. Move it to the part it belongs to, or to a small file that imports neither side, and update the callers. This solves most circles between files. It is not enough when each side really calls behaviour of the other, or when the two are separate services.

## What most teams do
Most teams avoid circles and repair one when it causes an error, usually by moving a piece of code, or by a delayed import when they are in a hurry. Go refuses import circles, and Spring Boot refuses circles between its objects by default since version 2.6. Python allows them and describes ways around them. How often teams add a check for circles is our estimate, not a number we found, and we think it is less common. You need one when circles return or the start fails only on some machines.

**The examples below:** Saleor follows the usual way. Grafana and Home Assistant are large and add checks to the build, and ThingsBoard uses the setting that Spring Boot describes as the way out.
- Spring Boot 2.6 release notes (official docs): "you are strongly encouraged to update your configuration to break the dependency cycle" A widely used Java framework refuses circular references by default since 2021 and offers a setting to allow them. https://github.com/spring-projects/spring-boot/wiki/Spring-Boot-2.6-Release-Notes
- The Go Programming Language Specification, import declarations (standard): "It is illegal for a package to import itself, directly or indirectly" In Go the language itself forbids circles between packages. https://go.dev/ref/spec
- Python documentation, Programming FAQ (official docs): "It is sometimes necessary to move imports to a function or class to avoid problems with circular imports." Python allows circles, and its documentation accepts the delayed import as a repair. https://docs.python.org/3/faq/programming.html

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **CB Insights, a market data product, about its main web application, 2020:** New tests passed alone and failed in the full run, because a file was part of a circle. The team counted 238 circles and let the build fail if the number grew. Then it repaired them little by little. Typical repairs moved constants to a third file, joined two files, or split a function that did too much. "we were able to successfully remove all 238 circular dependencies within a quarter" **For you:** Stop new circles first, then repair the old ones in small pieces. Look for places that several circles share, because one repair there can remove many. https://www.cbinsights.com/research/team-blog/circular-dependencies
- **Shopify, an online shop platform, about its own tool that checks dependencies between parts, 2024:** Shopify made one basic part free of all wrong dependencies. This took many months. When the checker reported nothing, the part still did not start alone, because the checker did not see start-up files and some ways of loading code. "These changes introduced indirection that, while resolving the violations, often made code harder to understand." **For you:** Turning a dependency around has a price in readable code, so first ask if the code is in the wrong place. Prove the result by loading and testing the part alone. https://railsatscale.com/2024-01-26-a-packwerk-retrospective/
- **Hotjar, a website analytics product, with 20 and later up to 30 frontend engineers, 2024:** Hotjar split a large frontend into packages. The tool then showed 1800 circles, and taking out more shared parts first increased the number. The team accepted this for a time and tracked it. After three years the circles were gone. "Initially, NX reported a staggering 1800 circular dependency chains!" **For you:** The number of circles can grow while you are doing the right thing, so tell the team before. A small team should not plan a three-year project, but only the circles that hurt now. https://dev.to/erykpiast/the-guiding-light-of-a-north-star-bringing-long-term-vision-to-our-frontend-transformation-at-37ci

Not found: No report found about a circle between two network services that a company found and removed.

## Patterns in it
- [Dependency Injection](patterns/dependency-injection.md) (optional): The lower part declares a small interface and receives an implementation at start-up. The code dependency then points one way, although calls go both ways at run time.
- [Observer](patterns/observer.md) (optional): The lower part keeps a list of registered parts and calls each one, without knowing their names. Grafana's folder service does this when a folder is deleted together with its alert rules.
- [Domain Event](patterns/domain-event.md) (optional): The lower part announces that something happened and needs no answer. Not suitable when the caller needs a result or must stop on an error.
- [Outbox Pattern](patterns/outbox.md) (optional): Between services, saves the event in the same transaction as the change, so a crash cannot lose it.
- [Bounded Context](patterns/bounded-context.md) (optional): Helps to decide which part owns a rule or a piece of data, and so which way the dependency points.
- [Architecture Fitness Function](patterns/architecture-fitness-function.md) (optional): A check in the build that fails when a new circle appears. Many teams do without it. Add it when circles come back, or when the language and framework do not refuse them.
- [Timeout](patterns/timeout.md) (optional): Between services, limits how long each remaining call may wait.

## Related pages
- [Let parts of one application call each other directly, or through events](direct-calls-or-events.md)
- [Add a feature to messy code, or split a huge file, without breaking it](add-a-feature-to-messy-code.md)
- [Share one database, or let each part own its data](share-a-database-or-own-the-data.md)
- [Split a service into several, or keep one with clear parts](split-or-keep-one-service.md)

## How it fits together
Our summary, not evidence.
1. Print the full circle with a tool, not only the two files in the error message. Include imports inside functions, objects created by a framework, and for services the real calls from traces, queues and shared tables.
2. Write down for each arrow in the circle what is used, such as a constant, a type, a query or an action with effects. The arrow with the fewest and simplest uses is often the one to remove.
3. Choose the direction. The part that changes less often and makes sense alone should not know the other. An order may know a customer, but the customer part should not know orders.
4. Remove the arrow with the first step that fits. Move the misplaced piece to its owner. Extract the shared piece to a small part that imports neither side. Join the parts if they are one thing. Pass the needed value in as an argument.
5. If the lower part must start work in the upper one, declare an interface in the lower part and let the upper part register itself, or publish an event. Prefer the interface when a result, an order of steps or one transaction is needed.
6. Do not call a part "common" and move everything there. It soon imports others and closes a new circle. Give the extracted part a real name and few contents.
7. Use a delayed import or a lazily created object only to repair a broken start today. Write beside it which circle it hides, and count it as open work.
8. For two services, first ask whether they are one service. If not, let one call the other and return by event, or send the needed data in the first call. Move one use at a time, keep old and new paths working during the rollout, and give every remaining call a time limit.
9. Merge the move alone, without other changes. Check code that runs when a file is loaded, because its order may change. Text names of the old place, such as in test replacements, settings and queued jobs, must change too.
10. If circles come back, or loading order can break the start, add a check. If many circles exist, record today's list, reject new ones and reduce the list step by step. The page limit-what-parts-may-import explains such rules. Load and test the part alone as well, because a check without findings does not prove that it can stand alone.

## What must stay true
- **The code dependencies between the chosen parts have one direction, also through third parts.** Without architecture-fitness-function, A imports C, C imports B and B imports A. Everyone sees a clean pair, and the program still depends on loading order.
- **Every part can be loaded first, in a clean process.** A test suite happens to load the parts in a good order. A worker or a command loads another one first and crashes at start.
- **The effects that belonged together still succeed or fail together.** A direct call is replaced by domain-event delivered after the commit. The folder is deleted, the handler fails, and its alert rules keep firing. Keep one transaction, or accept the delay and add retry, outbox and a clean-up.
- **A missing registration is noticed at start-up.** With observer or dependency-injection the lower part cannot name who should be there. A module that forgot to register is silently skipped, and its records stay behind.
- **No request between services needs the answer of a service that is waiting for it.** Service A waits for B while B calls A. Under load both use all their connections for waiting, and neither recovers alone.

## Tests worth having
- **Load each part alone:** Start a new process for every part and import only that part. Expect: Every process ends without an error. One process for all parts hides failures, because parts already loaded are reused.
- **Put the circle back:** Add the removed import again, directly and through a third module, and run the check. Expect: Both versions fail with a message that shows the whole circle.
- **Optional part switched off:** Start the application with each optional feature disabled, as customers may do. Expect: It starts. A different set of loaded parts can uncover a hidden circle.
- **Handler fails:** Let one registered part or event handler return an error in the middle of the action. Expect: The action stops and undoes its changes, or the failed step is stored and repeated. It is not lost.
- **Cold start of both services:** Stop both services and start them in each order. Expect: Each one becomes ready without the other, or with a clearly reduced function.

## saleor/saleor
Saleor, an online shop server written with Django. The example is its webhook code. License: BSD-3-Clause.

**Limits of this example:** This is the usual repair, a function moved to where it belongs. Some circles were not removed but avoided with an import inside a function. We found no check for circles in the pull requests that we read, and did not run the code.

**Code and documents:**
- The moved function now stands beside the other code that sends webhooks and waits for the answer. https://github.com/saleor/saleor/blob/30e96205b5ec/saleor/webhook/transport/synchronous/transport.py#L449-L470
- Another circle is avoided by an import inside the function. The dependency still exists, but only when the function runs. https://github.com/saleor/saleor/blob/30e96205b5ec/saleor/webhook/observability/obfuscation.py#L191-L206

**What the authors wrote** (the part after the quote is our reading):
- 2024-12-10 (pull request, merged): "as this function is effectively responsible for sync webhook delivery; before, it was placed in "utils," which is not correct" The circle showed that a function was in the wrong place. It moved from a general "utils" file to the file with the same responsibility. https://github.com/saleor/saleor/pull/17159
- 2024-08-30 (pull request, merged): "splitting dataloaders in checkout and webhooks to avoid circular imports in feature fork" A file was split before a new feature needed both sides. The preparation was merged separately from the feature. https://github.com/saleor/saleor/pull/16619

## grafana/grafana
Grafana, a dashboard and monitoring application. The Go language of its server refuses import circles. Its browser code is TypeScript, which allows them. License: AGPL-3.0-only.

**Limits of this example:** The browser code still had about 155 circles in December 2026. Its check compares only the number, so one new circle can hide behind a removed one. On the server, the turned dependency is not complete. If alert rules must not be deleted, the folder service asks for two parts by name and finds dashboards through the search service. A comment there names circular dependencies as the reason. We read the code and did not run it.

**Code and documents:**
- The folder package declares what it needs from anything stored in a folder. It does not import those parts. https://github.com/grafana/grafana/blob/afa73bbc3b76/pkg/services/folder/registry.go#L9-L13
- This loop calls every registered part directly. The first error stops it and goes back to the caller. We saw nothing here that restores what earlier parts deleted. https://github.com/grafana/grafana/blob/afa73bbc3b76/pkg/services/folder/folderimpl/folder.go#L274-L283
- The loop runs only when alert rules are deleted too. The other path uses two registered parts by name and goes around the dashboard service. https://github.com/grafana/grafana/blob/afa73bbc3b76/pkg/services/folder/folderimpl/folder_unifiedstorage.go#L587-L621
- The dashboard service registers itself with the folder service at start-up, so the code dependency goes from dashboards to folders. https://github.com/grafana/grafana/blob/afa73bbc3b76/pkg/services/dashboards/service/dashboard_service.go#L446-L450
- The build counts circles on the main branch and on the pull request, and fails if the number rises. https://github.com/grafana/grafana/blob/afa73bbc3b76/.github/workflows/frontend-lint.yml#L344-L355

**What the authors wrote** (the part after the quote is our reading):
- 2023-03-20 (pull request, merged): "enable functionality such as counting and deleting all descendants of a given folder" The authors introduced the registry so that parts below a folder could be added easily. That it also keeps the import direction clean is our reading. https://github.com/grafana/grafana/pull/65033
- 2022-01-17 (issue): "This should increase the type safety of the backend and enable further refactoring." Earlier, services called each other through a shared message bus. The team replaced these hidden calls with direct method calls and dependency injection. A comment there explains that the bus was used both for calls to one receiver and for real events. The code that we read still offers events. https://github.com/grafana/grafana/issues/44130
- 2022-03-22 (pull request, merged): "it was generating some dependency cycles (as usual) in Enterprise" Removing the bus made real circles visible. The author left one function for later and used the database layer directly. https://github.com/grafana/grafana/pull/46840
- 2026-12-17 (pull request, merged): "The recursion is intended, and the cycle only exists because the three components live in separate files." Here the answer was to join three files. An automatic tool of the project wrote the change and a person approved it. One helper moved to a small file without such imports, because the join alone would have created another circle. https://github.com/grafana/grafana/pull/140822

## home-assistant/core
Home Assistant, a home automation server in Python with many optional integrations. License: Apache-2.0.

**Limits of this example:** The import test covers the core integrations and those loaded early or by default, not all of them. Some known circles between integrations stay in a list of exceptions with a comment.

**Code and documents:**
- Each component is imported in its own new Python process. https://github.com/home-assistant/core/blob/1df285db9e72/tests/test_circular_imports.py#L38-L54
- A second check follows the dependencies that integrations declare, also through other integrations, and prints the path. https://github.com/home-assistant/core/blob/1df285db9e72/script/hassfest/dependencies.py#L274-L298

**What the authors wrote** (the part after the quote is our reading):
- 2024-02-29 (pull request, merged): "Fix circular imports in core integrations" The same change moved shared web request classes to a helper module and added the import test. The description gives no reason, so this is what the changed files show. https://github.com/home-assistant/core/pull/111875
- 2026-11-28 (pull request, merged): "The skip was not a deliberate choice" The declared-dependency check had skipped a component because a list made for another check was reused. The check also had no tests of its own until then. https://github.com/home-assistant/core/pull/195165

## thingsboard/thingsboard
ThingsBoard, a server for devices and their data, written in Java with Spring Boot. It chose to keep its circles. License: BUSL-1.1 (source available) in the version we read, Apache-2.0 when the pull requests below were merged in 2022 and 2024.

**Limits of this example:** This is the different choice. Circles are allowed by a setting, and single failures are repaired with the @Lazy mark, which creates one object later. The application runs, but this repair was needed several times. We did not find a stated reason for keeping the circles.

**Code and documents:**
- The setting that turns off the protection of Spring Boot. https://github.com/thingsboard/thingsboard/blob/5b2d31e9b9ce/application/src/main/resources/thingsboard.yml#L1210-L1212
- The check of an asset needs the asset service, which itself uses this check. The delayed object lets both be created. https://github.com/thingsboard/thingsboard/blob/5b2d31e9b9ce/dao/src/main/java/org/thingsboard/server/dao/service/validator/AssetDataValidator.java#L31-L44

**What the authors wrote** (the part after the quote is our reading):
- 2022-07-25 (issue, comment): "does not reproduce either on our development environments or on the build machines" A user's server did not start because of a circle, although circles were allowed. A maintainer could not see the failure on the team's own machines. https://github.com/thingsboard/thingsboard/issues/6982#issuecomment-1193812980
- 2024-02-16 (pull request, merged): "Add @Lazy annotation to prevent circular dependency" The same kind of repair was needed again more than a year later. The pull request gives no longer explanation. https://github.com/thingsboard/thingsboard/pull/10208
- 2024-07-04 (issue): "Thingsboard does not startup due to circular dependencies when disabling Swagger-UI" Turning off an optional feature uncovered a circle and stopped the start. A comment says that it was fixed in the next release. https://github.com/thingsboard/thingsboard/issues/11145

## Lessons
- Treat a circle first as a sign that something is in the wrong place. In Saleor and in many Grafana repairs, one moved function or constant was enough.
- Turning the dependency around does not require asynchronous events. Grafana's folder service calls its registered parts directly and gets their errors. It still needs a plan for a failure in the middle.
- A message bus hides a circle and does not remove it. When Grafana replaced bus calls with direct calls, the circles became visible.
- Joining files is a valid repair when the parts have no use alone.
- Delayed creation keeps the application running and keeps the problem. ThingsBoard met new start failures on some machines and with some settings.
- Test loading in a clean process for each part, as Home Assistant does, and check that the check covers what you think.
- With many old circles, forbid new ones first. A list of exact circles is safer than a total number.

## What this does not show
['None of the examples shows a circle between two network services. The steps for services, the choice of direction and the test of a cold start are our advice.', 'We found no measurement of fewer failures or faster work after circles were removed.']

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/break-a-circular-dependency/
