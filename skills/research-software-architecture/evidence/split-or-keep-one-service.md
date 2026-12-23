# Split a service into several, or keep one with clear parts

Decide whether parts of a system should be deployed separately or stay in one program.

## In short

**Usual way:** For a new application and one team, one deployable program plus background workers is the usual start, and Microsoft's guide calls it the simplest model. Across existing systems the picture is mixed. In a 2026 survey of Java developers, microservices were named most often, but the survey covers one language and does not separate small teams here. The common sign that you need a split is that teams block each other's releases, or one part needs very different resources or access.

**Choices:**
- Keep one service and give it clear parts. Fits when: One team runs everything, all parts are released together, or one part causes most of the load.
- Split into separate services. Fits when: Different teams release on their own schedule, or parts need very different scaling, languages or security permissions.
- Build one program that can also run as separate parts. Fits when: Small and very large installations must both work.

**Traps:**
- **Each table has one part that writes it.** Two services that write the same table must be changed and released together. You pay for the split and get no independence.
- **Old and new versions of two services work together during a release.** Separate services are never updated at the same moment. Without compatible interfaces, each release causes errors for some minutes.
- **A part that is down or slow does not stop work that does not need it.** Without timeout, requests wait for the slow service until the caller has no free workers, and the whole product stops.

**Try first:** Deploy a new version of one service while the others stay on the old version. Then go back. Expect: No errors, and no other team has to act.

**Sources:**
- Microsoft, Common web application architectures: "This approach is the simplest deployment model and serves many internal and smaller public applications very well." https://learn.microsoft.com/en-us/dotnet/architecture/modern-web-apps-azure/common-web-application-architectures
- Segment, a product for customer data, now part of Twilio, 2018: A small team ran a separate service for each partner that receives data, over 140 in the end. Shared libraries drifted into different versions and the operations work grew with each new service. They joined all into one service, and one engineer can now deploy it in minutes. A crash in one part can now stop all parts. https://segment.com/blog/goodbye-microservices/
- istio/istio.io: Moved from separate services to one program, istiod. https://github.com/istio/istio.io/blob/38fae6b16323/content/en/blog/2020/istiod/index.md#L10
- grafana/loki: One program that runs everything together, or as separate services when the volume needs it. https://github.com/grafana/loki/blob/23f36ba68896/docs/sources/get-started/deployment-modes.md#L11
- gitlabhq/gitlabhq: Keeps the main application in one codebase and divides it into named areas. https://github.com/gitlabhq/gitlabhq/blob/d7b9a6176ab4/doc/development/software_design.md#L55-L61

## Choices
- **Keep one service and give it clear parts.** Fits when: One team runs everything, all parts are released together, or one part causes most of the load. Costs: A crash or a memory leak in one part can stop all of them, and the boundaries need discipline or a check.
- **Split into separate services.** Fits when: Different teams release on their own schedule, or parts need very different scaling, languages or security permissions. Costs: More to deploy, configure and watch. Calls between parts can now fail or be slow.
- **Build one program that can also run as separate parts.** Fits when: Small and very large installations must both work. Costs: Every part must work both in the same process and over the network.

## What most teams do
For a new application and one team, one deployable program plus background workers is the usual start, and Microsoft's guide calls it the simplest model. Across existing systems the picture is mixed. In a 2026 survey of Java developers, microservices were named most often, but the survey covers one language and does not separate small teams here. The common sign that you need a split is that teams block each other's releases, or one part needs very different resources or access.

**The examples below:** GitLab's one codebase with named areas is close to the usual way, although far larger. Istio and Loki are infrastructure that other people install, so their reasons only partly apply to a business application.
- Microsoft, Common web application architectures (official docs): "This approach is the simplest deployment model and serves many internal and smaller public applications very well." Microsoft describes one deployed unit as a good fit for many smaller applications. https://learn.microsoft.com/en-us/dotnet/architecture/modern-web-apps-azure/common-web-application-architectures
- JRebel, 2026 Java Developer Productivity Report (survey): "Usage fell from 64% in 2025 to 51% in 2026" A 2026 survey by a seller of Java tools: microservices are named most often but less than before, and people could name more than one style. https://www.jrebel.com/resources/java-developer-productivity-report-2026/application-architecture-trends

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Segment, a product for customer data, now part of Twilio, 2018:** A small team ran a separate service for each partner that receives data, over 140 in the end. Shared libraries drifted into different versions and the operations work grew with each new service. They joined all into one service, and one engineer can now deploy it in minutes. A crash in one part can now stop all parts. "with 3 full-time engineers spending most of their time just keeping the system alive" **For you:** Do not make one service for each customer, partner or plugin. If one team owns all of them, keep one program. First make the tests fast and independent of outside systems, as they had to. https://segment.com/blog/goodbye-microservices/
- **Ben Nadel, engineer at InVision, a design collaboration product, 2020:** The company split its program so that dozens of engineers could release without waiting for each other. Later, teams moved to a new platform and one small team inherited many of the old services. That team is merging them back one by one, and calls each merge a risk that needs careful tests. "fewer people but more repositories, more programming languages, more databases, more monitoring dashboards" **For you:** Services that fit today's teams become a burden when the teams change or shrink. Count the services per person who must look after them, and merge again when that number grows. https://www.bennadel.com/blog/3944-why-ive-been-merging-microservices-back-into-the-monolith-at-invision.htm
- **Khan Academy, a non-profit learning site, 2021:** They had to leave Python 2 and moved from one Python program to about twenty Go services. Each service owns its data, and others read it only through its API. Changes stayed within their limit for outages. Some calls had to be changed so that one user request did not become 1,000 calls between services. "moving small numbers of fields at a time and testing with real traffic as we progressed" **For you:** A split can work when there is a strong reason and each piece moves alone under real traffic. Their reason was a forced change of language. Most teams do not have it, and the first article is closer to them. https://blog.khanacademy.org/technical-choices-behind-a-successful-rewrite-project/

## Patterns in it
- [Modular Monolith](patterns/modular-monolith.md): The choice to keep one service and give it clear parts.
- [Microservices](patterns/microservices.md): The choice to split into services that are deployed separately.
- [Bounded Context](patterns/bounded-context.md): Decides where a line between parts goes. Each part owns one area of the business, as in GitLab's list of allowed areas.
- [Architecture Fitness Function](patterns/architecture-fitness-function.md): Checks the lines between parts in the build, so that one service with clear parts stays that way.
- [Strangler Fig](patterns/strangler-fig.md): Moves one part out at a time, with a way back, instead of splitting everything at once.
- [Database per Service](patterns/database-per-service.md): After a split, only one service writes a table. Without this the parts still cannot change or be released alone.
- [Timeout](patterns/timeout.md): Limits how long one service waits for another. Calls between parts did not need this in one process.
- [Monolith](patterns/monolith.md): The choice to keep one service. The page adds clear parts inside it.
- [Horizontal Scaling](patterns/horizontal-scaling.md): Is the first answer to load. Run more copies of the same program before splitting it.

## Related pages
- [Share one database, or let each part own its data](share-a-database-or-own-the-data.md)
- [Break a circular dependency between modules or services](break-a-circular-dependency.md)
- [Decide which part of the code may use which other part](limit-what-parts-may-import.md)
- [Merge duplicated code or leave the copies](merge-or-keep-duplicated-code.md)

## How it fits together
Our summary, not evidence.
1. Write down the problem and its cause, such as teams that wait for each other's releases, one part that needs much more memory, or a part that needs stricter access. "The code is messy" is not a reason to split. The mess moves with it.
2. Check each usual reason against your own system, as Istio did. If none applies, keep one service.
3. Make the parts clear inside the one service first. Give each part a public interface and its own tables, and check the imports in the build.
4. If only load or slow work is the problem, first run more copies of the same program, or run the same code as a separate worker process.
5. If a split is still needed, choose one part with few calls to the others and a clear owner. Look at real requests to see how often it is called, and which changes need one transaction across the line.
6. Before you move it, add a time limit, a plan for when it is down, a request id that is passed on, and separate deployment and alerts.
7. Move the calls first and keep a switch back. Then move the tables, so that only the new service writes them. Changes that used one transaction now need a safe repeat and a way to undo.
8. Release the part alone a few times. If it always has to be released together with the rest, join them again.

## What must stay true
- **Each table has one part that writes it.** Two services that write the same table must be changed and released together. You pay for the split and get no independence.
- **Old and new versions of two services work together during a release.** Separate services are never updated at the same moment. Without compatible interfaces, each release causes errors for some minutes.
- **A part that is down or slow does not stop work that does not need it.** Without timeout, requests wait for the slow service until the caller has no free workers, and the whole product stops.

## Tests worth having
- **Release one alone:** Deploy a new version of one service while the others stay on the old version. Then go back. Expect: No errors, and no other team has to act.
- **One service is down:** Stop the new service, then make it answer after 30 seconds. Expect: Pages that do not need it work at normal speed. The others show a clear message.
- **Crash in the middle of a change:** Stop a service after the first of two changes that used to be one transaction. Expect: The change is finished or undone later without manual work.
- **Forbidden shortcut:** In one service with clear parts, import an internal class of another part. Expect: The build fails and names the rule.

## istio/istio.io
The website of Istio, a service mesh. The linked post explains why its control plane went from several services to one. License: Apache-2.0.

**Chose:** Moved from separate services to one program, istiod.

**Limits of this example:** Four components were joined, and a small agent still runs beside each workload. Istio is installed and run by its users, so easy installation counted for more than it would in a service that one company runs for itself. The post is the project's own account and gives no measurements.

**Code and documents:**
- The reasons that would justify separate services, and the statement that none of them applied. https://github.com/istio/istio.io/blob/38fae6b16323/content/en/blog/2020/istiod/index.md#L10
- Separate services brought no independent releases. https://github.com/istio/istio.io/blob/38fae6b16323/content/en/blog/2020/istiod/index.md#L28
- Scaling the parts separately had little value, because one part caused most of the cost. https://github.com/istio/istio.io/blob/38fae6b16323/content/en/blog/2020/istiod/index.md#L30

**What the authors wrote** (the part after the quote is our reading):
- 2020-03-19 (pull request, merged): "Add the istiod launch blog." The explanation was published two weeks after Istio 1.5, the release with this change, so it gives the reasons of that time. https://github.com/istio/istio.io/pull/6915

## grafana/loki
Grafana Loki, a log storage and search system. License: AGPL-3.0-only.

**Chose:** One program that runs everything together, or as separate services when the volume needs it.

**Limits of this example:** Loki keeps its data in shared object storage, which makes changing the mode easier. A service whose parts share database tables cannot switch this simply.

**Code and documents:**
- The parts are separate in the code but are shipped as one program. https://github.com/grafana/loki/blob/23f36ba68896/docs/sources/get-started/deployment-modes.md#L11
- The project's own comparison. Separate services scale best and are the hardest to run. https://github.com/grafana/loki/blob/23f36ba68896/docs/sources/get-started/deployment-modes.md#L19-L25
- A stated size up to which one process is enough for this product. https://github.com/grafana/loki/blob/23f36ba68896/docs/sources/get-started/deployment-modes.md#L47
- In August 2025 the documentation still recommended a middle way, with separate groups of parts for reading, writing and background work. https://github.com/grafana/loki/blob/7fd9590e1326/docs/sources/get-started/deployment-modes.md#L33

**What the authors wrote** (the part after the quote is our reading):
- 2026-04-09 (pull request, merged): "This PR removes the targets `write`, `read`, and `backend`" The middle way with three groups of parts was removed less than a year later. What remained is one program, in one or several copies, and the fully split form. This broke existing installations of that kind. The request does not say why the mode was given up. https://github.com/grafana/loki/pull/21481

## gitlabhq/gitlabhq
GitLab, a large platform for source code and CI. License: MIT, except for the parts marked otherwise.

**Chose:** Keeps the main application in one codebase and divides it into named areas.

**Limits of this example:** The rule is about names and folders of classes. By itself it does not stop one area from using another. Controllers and API endpoints are left out.

**Code and documents:**
- The stated direction is one application with clear areas. https://github.com/gitlabhq/gitlabhq/blob/d7b9a6176ab4/doc/development/software_design.md#L55-L61
- A lint rule checks that new code belongs to an allowed area. Existing background workers, for example, are on a list of exceptions. https://github.com/gitlabhq/gitlabhq/blob/d7b9a6176ab4/doc/development/software_design.md#L163-L164

## Lessons
- Ask for the reason first. Istio's list of reasons for splitting is a good test, because the project checked each one against its own situation.
- A form between one service and many is one more form to maintain. Loki recommended one and then removed it.
- Clear parts inside one program keep the choice open. Loki can be split later without a rewrite.

## What this does not show
We have no example here of an ordinary business service that was split and got faster or more reliable. Do not claim that splitting, or keeping one service, improves speed without measuring this project. The flow, invariants and tests are our own summary.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/split-or-keep-one-service/
