# Keep a growing HTTP API consistent

Make all endpoints of an API look as if one person had written them. Names, errors, filters, paging and dates follow the same rules, new endpoints cannot break the rules by accident, and old endpoints are treated by a plan.

## In short

**Usual way:** An ordinary team keeps the conventions of its web framework and lets the framework produce the OpenAPI description from the code. FastAPI does this by default and ASP.NET Core includes it in its project template, so we are fairly sure about this default. A written guide with automatic rules, and a description that is written before the code, are more common where several teams publish APIs. That last part is our judgement. The sign that you need more is that reviewers repeat the same remarks.

**Simpler option:** Take the defaults of your web framework for paging, errors and dates, set them once for the whole application, and let the framework produce the API description (an OpenAPI file) from the code. Commit that file, so that each change of the API is visible in review. Write one page with the names and forms you use, and add a good endpoint as an example to copy. Add automatic rules when reviewers repeat the same comments, or when more than one team adds endpoints.

**Too much when:** Only your own web page uses a few endpoints, and both are released together. Follow your framework's defaults and copy the nearest good endpoint. The API will be replaced soon. Fix what hurts clients and use the rules for the new one.

**Traps:**
- **Two endpoints that do the same kind of thing use the same names and forms.** Without shared code and a check (architecture-fitness-function), one list uses page, another offset, and a client that reads both skips data.
- **The published description matches what the server sends.** Without one openapi-contract as the source and a test of real answers, a generated client crashes on a field that the description calls required.
- **A tidy-up never breaks a client that worked yesterday.** Without api-versioning or a field beside the old one, a renamed field makes an installed app show nothing, and a new page limit makes a script miss half of the records without an error.
- **An internal change does not become a public one by accident.** Without a data-transfer-object, a new column with private data is sent to every client.

**Try first:** Add an endpoint with a wrong field style, no owner and no page limit in a test change. Expect: The build names each problem and points to the guide.

**Sources:**
- ASP.NET Core documentation, OpenAPI support: "The ASP.NET Core Web API template generates the following code that uses OpenAPI:" https://learn.microsoft.com/en-us/aspnet/core/fundamentals/openapi/overview
- Yuriy Yunikov, engineering manager at Primer, a product for online payments, 2026: The API description followed the code, and the two kept drifting apart. The team moved in steps: descriptions for internal services, written design rules, then automatic checks in the build. A small group reviews public APIs, and the checks find the mechanical errors so that people can look at the design. Making full server code from the description did not work well with the tools they tried. https://primer.io/blog/api-first-engineering-payments
- immich-app/immich: The description and the client code for the web and the mobile app come from the server code. https://github.com/immich-app/immich/blob/bd79aa9afde9/docs/docs/api.md#L24-L32
- openedx/openedx-platform: The reason for one error form. The old forms include status 200 for a failure. https://github.com/openedx/openedx-platform/blob/95de31d23835/docs/decisions/0029-standardize-error-responses.rst#L12-L15
- openmeterio/openmeter: The old API (versions 1 and 2) and the new one (version 3) are kept apart, each with its own conventions. https://github.com/openmeterio/openmeter/blob/19ce7e5a62c9/api/spec/README.md#L3-L8

## Fits when
- Several people or teams add endpoints, and clients must learn a new form of paging, errors or dates each time.
- You publish the API, generate client code from it, or let other teams build on it.
- The written description of the API and its real answers do not match.

## Too much when
- Only your own web page uses a few endpoints, and both are released together. Follow your framework's defaults and copy the nearest good endpoint.
- The API will be replaced soon. Fix what hurts clients and use the rules for the new one.

## Simpler option
Take the defaults of your web framework for paging, errors and dates, set them once for the whole application, and let the framework produce the API description (an OpenAPI file) from the code. Commit that file, so that each change of the API is visible in review. Write one page with the names and forms you use, and add a good endpoint as an example to copy. Add automatic rules when reviewers repeat the same comments, or when more than one team adds endpoints.

## What most teams do
An ordinary team keeps the conventions of its web framework and lets the framework produce the OpenAPI description from the code. FastAPI does this by default and ASP.NET Core includes it in its project template, so we are fairly sure about this default. A written guide with automatic rules, and a description that is written before the code, are more common where several teams publish APIs. That last part is our judgement. The sign that you need more is that reviewers repeat the same remarks.

**The examples below:** Immich follows the usual way, with the description made from the code. Open edX shows an ordinary old Django application that wrote its rules late. OpenMeter is special, because its API is its product and it writes the description first in its own language.
- ASP.NET Core documentation, OpenAPI support (official docs): "The ASP.NET Core Web API template generates the following code that uses OpenAPI:" A new project of a widely used framework already makes the description from the code. https://learn.microsoft.com/en-us/aspnet/core/fundamentals/openapi/overview
- FastAPI documentation, First Steps (official docs): "with all your API using the OpenAPI standard for defining APIs" The framework makes the description from the code without extra work. https://fastapi.tiangolo.com/tutorial/first-steps/
- Zalando RESTful API and Event Guidelines (guide): "MUST follow API first principle" A public handbook of a large company with many teams asks for the opposite order, description before code. https://opensource.zalando.com/restful-api-guidelines/

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Yuriy Yunikov, engineering manager at Primer, a product for online payments, 2026:** The API description followed the code, and the two kept drifting apart. The team moved in steps: descriptions for internal services, written design rules, then automatic checks in the build. A small group reviews public APIs, and the checks find the mechanical errors so that people can look at the design. Making full server code from the description did not work well with the tools they tried. "it protects consistency across our public surface, but it can become a bottleneck" **For you:** Write the rules and check them automatically first; a review group is worth its delay only for the API that customers use. https://primer.io/blog/api-first-engineering-payments
- **Slack, a chat product for companies, 2021:** An early endpoint returned every channel with all its members, because the team expected workspaces of a few hundred people. Later there were workspaces with tens of thousands, and Slack had to split it into two new endpoints. New APIs now start with a written description and an internal review. "even sometimes doubling down on being consistent with a past choice we would not agree with in the present" **For you:** Follow your old choice even if you would choose differently today, and put a limit on every list from the first day. https://slack.engineering/how-we-design-our-apis-at-slack/
- **The Jira team at Atlassian, a product for planning work, 2019:** With the code written first, comments in review were about classes and not about the API. For a new API with three outside partners and around eight weeks, the team wrote the description first and reviewed it as a pull request. Partners could start before the code was ready. "I often see framework concerns leaking into API design because it makes implementation easier" **For you:** Write the description first when outside partners wait for the API; for an API with one client of your own this matters less. https://www.atlassian.com/engineering/spec-first-api-development

Not found: A measured result, such as fewer support questions after rules were added. A known report by Plaid about its review group is on a site that refuses scripts.

## Patterns in it
- [REST](patterns/rest.md): Gives the base rules. Addresses name things, HTTP methods say what happens, and status codes say how it went.
- [Architecture Fitness Function](patterns/architecture-fitness-function.md) (optional): Needed when more than one team adds endpoints or outsiders use the API. Checks names, owners, descriptions and incompatible changes in the build, and allows today's exceptions only from a list.
- [OpenAPI Contract](patterns/openapi-contract.md): Describes the API in a file that programs can read, compare and use to make client code.
- [Data Transfer Object](patterns/data-transfer-object.md): Gives every request and answer a named type of its own, so that a change of a database column does not change the API by accident.
- [Problem Details](patterns/problem-details.md) (optional): One form for all errors.
- [Cursor-Based Pagination](patterns/cursor-based-pagination.md) (optional): One form for long lists that change while they are read. Page numbers are simpler and enough for short lists.
- [API Versioning](patterns/api-versioning.md) (optional): Keeps the old form for existing clients when an endpoint has to change to follow the rules.

## Related pages
- [Change a public API without breaking the programs that use it](change-a-public-api-without-breaking-clients.md)
- [Choose an API style: REST, GraphQL, gRPC or messages](choose-an-api-style.md)
- [Add types, a linter or strict checks to an old codebase step by step](add-types-or-strict-checks-gradually.md)
- [Structure a mobile app: modules, state, offline data and shared code](structure-a-mobile-app.md)

## How it fits together
Our summary, not evidence.
1. Read your own API first. List all endpoints with their names, paging, errors, dates and owners. Often one existing style is already the most common one, and it is the cheapest rule.
2. Write a short guide with one answer for each repeated question: plural nouns in addresses, one style for field names (snake_case or camelCase), ids as text when they can be larger than a browser number, amounts of money as whole cents or as text, never as a rounded decimal number, and with a currency, and enum values as words.
3. Fix the form of dates: text in the RFC 3339 form with a time zone, such as 2026-05-04T10:00:00Z. Keep a birthday or an invoice day as a plain date without time. Use the same ending for all time fields, such as created_at.
4. Fix how lists work: the names of the page size and position, a default and a largest page size, a fixed order that ends in a unique field, and the same outer object with the items and the next page. Never return a bare list, because you cannot add anything to it later. See paginate-large-lists.
5. Fix filters and search: one way to filter by a field, by several values and by a range, one parameter for free text, and one for sorting. Allow only listed fields. An unknown parameter should give an error, because a filter that is ignored returns too much.
6. Fix errors: one form, a stable code, and a status that is never 200 for a failure. See handle-errors-consistently.
7. Say what null, an empty value and a missing field mean, above all in updates.
8. Choose where the description is written. Code first means the program produces the OpenAPI file. It is the default of many frameworks and cannot fall behind the code easily. Schema first means that you write the description, and code is made from it. It suits several teams or languages that must agree before anybody writes code.
9. Whichever you choose, keep one source. Make the other side from it, and let the build fail when the committed file is out of date. Test real answers against the description, because generated text only knows what the types say.
10. Put the rules that a program can check into the build. Compare each change with the released description to find incompatible changes. Leave questions of meaning to a person, and ask for that review before the code is written.
11. Put paging, errors, dates and permission checks in shared code, so that the right way is also the shortest way.
12. Give each endpoint an owner and a state, such as internal, experimental, stable or deprecated. Only stable endpoints carry a promise.
13. Know which changes break clients: removing or renaming a field or address, another type, format, unit, default or order, a new required input, a stricter check, a smaller largest page, another status or error code, and null where a value always came. A new enum value breaks clients that accept only the known ones. A new endpoint, a new optional input and a new answer field are normally safe, if you tell clients to ignore fields that they do not know.
14. This also holds for the rules above. Refusing unknown parameters, adding a page limit or replacing status 200 for a failure breaks clients of an old endpoint. Use these rules from the first day on new endpoints only.
15. To change without a break, send the old and the new field together, or accept both inputs. Mark the old one as deprecated, count who still uses it, and remove it after an announced date. If both cannot exist together, make a new version of that one endpoint.
16. For old endpoints, do nothing by default. List them as exceptions so that no new ones appear. Correct one when you have to change it anyway, or when clients suffer. Add the right form beside the old one, and follow change-a-public-api-without-breaking-clients. A new version of the whole API only to make names pretty costs all clients work.

## What must stay true
- **Two endpoints that do the same kind of thing use the same names and forms.** Without shared code and a check (architecture-fitness-function), one list uses page, another offset, and a client that reads both skips data.
- **The published description matches what the server sends.** Without one openapi-contract as the source and a test of real answers, a generated client crashes on a field that the description calls required.
- **A tidy-up never breaks a client that worked yesterday.** Without api-versioning or a field beside the old one, a renamed field makes an installed app show nothing, and a new page limit makes a script miss half of the records without an error.
- **An internal change does not become a public one by accident.** Without a data-transfer-object, a new column with private data is sent to every client.
- **Every list has an upper limit.** Without a shared paging rule, one endpoint returns all rows. It works in tests and fails for the largest customer.

## Tests worth having
- **Endpoint that breaks the rules:** Add an endpoint with a wrong field style, no owner and no page limit in a test change. Expect: The build names each problem and points to the guide.
- **Old description:** Change an answer type and do not update the committed description. Expect: The build fails.
- **Incompatible change:** Remove a field, make an optional parameter required, and change a type. Then change only the default order. Expect: The comparison with the released description reports the first three, and somebody has to decide. It cannot see a change of meaning that the description does not mention, so a test or a reviewer must find the last one.
- **Real answers:** Call every list endpoint with an empty result, a missing object, a wrong filter and a huge page size. Expect: The outer form, the errors and the limit are the same everywhere and match the description.
- **Time zones:** Send and read a time while the server and the client use different zones, on the day of a clock change. Expect: The same moment comes back.
- **Generated client:** Make the client code from the description and call one endpoint of each kind. Expect: It compiles and reads the answers without manual corrections.

## immich-app/immich
Immich, a self-hosted photo application with a web page and a mobile app. It makes the API description from the code, which is the usual way. License: AGPL-3.0-only.

**Limits of this example:** An endpoint without a history only causes a message on the console, not a failed build. The comparison checks against the current main branch, not against the last release. The generated description was wrong in places, as the history shows. We found no written style guide for the API in the files we read.

**Code and documents:**
- The description and the client code for the web and the mobile app come from the server code. https://github.com/immich-app/immich/blob/bd79aa9afde9/docs/docs/api.md#L24-L32
- The build fails when somebody changed the code and did not commit the new description. https://github.com/immich-app/immich/blob/bd79aa9afde9/.github/workflows/test.yml#L1003-L1019
- Each change of the description is compared with the main branch. https://github.com/immich-app/immich/blob/bd79aa9afde9/.github/workflows/check-openapi.yml#L30-L36
- One shared function adds the state and the version history of an endpoint, and marks deprecated ones. https://github.com/immich-app/immich/blob/bd79aa9afde9/server/src/decorators.ts#L223-L239

**What the authors wrote** (the part after the quote is our reading):
- 2026-02-14 (pull request, merged): "we recently introduced a breaking change to the spec in v2.5.4" The comparison was added after a release had broken a client library outside the project. https://github.com/immich-app/immich/pull/26223
- 2026-12-10 (pull request, merged): "which is stricter than the server-side validation provided by our custom pattern" The description called a field an email address, so generated clients refused values that the server accepts. A description made from code can still be wrong. https://github.com/immich-app/immich/pull/34012

## openedx/openedx-platform
Open edX, a learning platform written in Python with Django. An old application whose API grew without common rules. License: AGPL-3.0-only.

**Limits of this example:** The rules were written in 2026, long after most endpoints, and are only partly applied. In the version we read, the common paging class is the default, but the new error handler is not. We did not find the planned check for incompatible changes among the workflow files. One change that made a new version of an endpoint was closed because the feature itself will be removed.

**Code and documents:**
- The reason for one error form. The old forms include status 200 for a failure. https://github.com/openedx/openedx-platform/blob/95de31d23835/docs/decisions/0029-standardize-error-responses.rst#L12-L15
- One paging class for all flat lists, and a new version where the old form cannot be kept. https://github.com/openedx/openedx-platform/blob/95de31d23835/docs/decisions/0032-standardize-pagination-usage.rst#L21-L29
- Old endpoints without a version need not move now. New work on them has to add versioned addresses. https://github.com/openedx/openedx-platform/blob/95de31d23835/docs/decisions/0037-api-versioning-strategy.rst#L56-L57
- Why an old field stays in the registration answer. https://github.com/openedx/openedx-platform/blob/95de31d23835/openedx/core/djangoapps/user_authn/views/register.py#L718-L721

**What the authors wrote** (the part after the quote is our reading):
- 2026-04-08 (pull request, merged): "others use limit/offset, and several return full unbounded result sets entirely" The author lists the paging forms that existed side by side. Every client had to write its own loading code for each. https://github.com/openedx/openedx-platform/pull/38300
- 2026-09-23 (pull request, merged): "The ADRs are applied to the" The cohorts API got a version 2 that follows the written decisions (ADRs). The code of version 1 was left alone and marked as deprecated. https://github.com/openedx/openedx-platform/pull/39140
- 2026-10-30 (pull request, closed without a merge on GitHub, comment): "We shouldn't be porting APIs that are going to be removed" This pull request was not merged. A maintainer stopped it, because an endpoint that will disappear does not need a clean new version. https://github.com/openedx/openedx-platform/pull/39238#issuecomment-6532051132

## openmeterio/openmeter
OpenMeter, a service for usage metering and billing in Go. It is the different choice, because the description is written first, in a language called TypeSpec. License: Apache-2.0.

**Limits of this example:** The API is the product here, and the tools (two sets of descriptions, own rules, several generators) are too much for an ordinary application. The naming rule that we link reports a warning. The linked rules are for the new version 3, and the old versions have a smaller set of their own. We read the code and did not run it.

**Code and documents:**
- The old API (versions 1 and 2) and the new one (version 3) are kept apart, each with its own conventions. https://github.com/openmeterio/openmeter/blob/19ce7e5a62c9/api/spec/README.md#L3-L8
- The project's own rules for names, descriptions, empty values and sorting. https://github.com/openmeterio/openmeter/blob/19ce7e5a62c9/api/spec/packages/aip/lib/index.js#L13-L25
- How small such a rule is. https://github.com/openmeterio/openmeter/blob/19ce7e5a62c9/api/spec/packages/aip/lib/rules/casing.js#L43-L52
- The build fails when the generated files do not match the description. https://github.com/openmeterio/openmeter/blob/19ce7e5a62c9/.github/workflows/ci.yaml#L70-L89

**What the authors wrote** (the part after the quote is our reading):
- 2026-04-03 (pull request, merged): "that would be breaking changes to restructure" Fields that clients already used kept their names, with a written exception from the rule. https://github.com/openmeterio/openmeter/pull/4079
- 2026-11-18 (pull request, merged): "so a client could load a whole collection in one page" The paging fields of version 3 had common names, but no common largest page size until this change. Larger values, which were accepted before, now get status 400, so the late limit can itself break a client. https://github.com/openmeterio/openmeter/pull/5572
- 2026-11-24 (pull request, merged): "unlike every other v3 error" One area still used the old error form although the rules existed. A rule in a document does not change what the code sends. https://github.com/openmeterio/openmeter/pull/5623

## Lessons
- Same names are not enough. OpenMeter had common paging fields and still no common upper limit.
- A generated description is as good as the types behind it. Test real answers and real generated clients.
- Compare the description with the last release before you publish. Immich added its comparison only after a break.
- Do not rebuild endpoints that will be removed. Open edX stopped such a change. Its written rules do ask for the other old lists to move, with a new version where needed. To leave most old endpoints alone is our advice for smaller teams.
- Accept written exceptions for names that clients already use.

## What this does not show
['We found no measurement of support work or client errors before and after such rules.', 'The rules about dates, money, unknown parameters and empty values, and the list of changes that break clients, are our advice. The linked files show only paging, errors, names and versions.']

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/keep-an-api-consistent/
