# Keep related projects in one repository, or in several

Decide whether related projects live in one repository or in several.

## In short

**Usual way:** A single application with its frontend, backend and jobs usually fits in one repository; this is our judgement. Teams with several services more often use several repositories. In a 2022 survey, 60 percent of the microservice developers who answered did so. Consider joining repositories when one feature often needs pull requests in two of them.

**Choices:**
- Put the projects in one repository. Fits when: The projects often change together, the same people maintain them, and one set of build and test tools can serve all of them.
- Give each project its own repository. Fits when: Different teams or outside groups own the parts, release them on their own schedule, or replace them with their own versions.
- Work in one repository and publish parts of it to others. Fits when: The parts are developed together, but outside users need to import one part without the rest.

**Traps:**
- **Each piece of code has exactly one place where people edit it.** A fix goes into the copy, the next publication overwrites it, and the error returns. Kubernetes ignores requests on its published copies for this reason.
- **A change to shared code is tested with everything that uses it, before users get it.** In several repositories the break shows only when each project updates, often weeks later. In one repository it shows only if the build knows which parts are affected.
- **People can read only the code that they are allowed to read.** After joining repositories, a contractor for one project can read all of them, including old secrets in the history.

**Try first:** Rename a function in a shared library that three projects use. Expect: You can say how many pull requests and releases it takes, and old versions keep working in between.

**Sources:**
- JetBrains, The State of Developer Ecosystem 2022, microservices: "we see an increase of Multiple VCS repositories’ usage from 53% in 2021 to 60% in 2022" https://www.jetbrains.com/lp/devecosystem-2022/microservices/
- Ente, a company with an encrypted photo app, 2024: The team joined a dozen or so repositories into one and looked back nine months later. A change through several parts became one pull request instead of several. It needed no special technical setup and had found no disadvantages so far. https://ente.io/blog/monorepo-retrospective/
- babel/babel: One repository for the officially maintained packages. https://github.com/babel/babel/blob/82e6e99b5d33/doc/design/monorepo.md#L9-L19
- openedx/openedx-proposals: Keep each frontend application in its own repository, but combine the shared libraries into one. https://github.com/openedx/openedx-proposals/blob/eaded034430e/oeps/architectural-decisions/oep-0065-arch-frontend-composability.rst#L374-L381
- kubernetes/kubernetes: Develop the core and its libraries in one repository, and publish the libraries to separate repositories that take no code changes directly. https://github.com/kubernetes/kubernetes/blob/e44457dc020f/staging/README.md#L3-L5

## Choices
- **Put the projects in one repository.** Fits when: The projects often change together, the same people maintain them, and one set of build and test tools can serve all of them. Costs: The repository is large and harder to find your way in. Builds and tests need tools that understand many packages.
- **Give each project its own repository.** Fits when: Different teams or outside groups own the parts, release them on their own schedule, or replace them with their own versions. Costs: A change across projects needs several pull requests and releases in the right order. Shared dependencies must be kept in step in every repository.
- **Work in one repository and publish parts of it to others.** Fits when: The parts are developed together, but outside users need to import one part without the rest. Costs: You need a publishing tool, rules about what each part may import, and a way to send contributors to the right repository.

## What most teams do
A single application with its frontend, backend and jobs usually fits in one repository; this is our judgement. Teams with several services more often use several repositories. In a 2022 survey, 60 percent of the microservice developers who answered did so. Consider joining repositories when one feature often needs pull requests in two of them.

**The examples below:** Open edX, with one repository per application, follows the more common way for separately released parts. Babel is a typical set of small packages in one repository, and Kubernetes publishing parts to other repositories is special.
- JetBrains, The State of Developer Ecosystem 2022, microservices (survey): "we see an increase of Multiple VCS repositories’ usage from 53% in 2021 to 60% in 2022" In 2022, 60 percent of the surveyed microservice developers used several repositories; the question was not asked of teams with one application. https://www.jetbrains.com/lp/devecosystem-2022/microservices/
- Advantages and Disadvantages of a Monolithic Codebase, Google Research (study): "In both cases, the related tooling is also a significant factor" A survey of engineers at one large company; it found benefits on both sides and does not show what most teams use. https://research.google/pubs/advantages-and-disadvantages-of-a-monolithic-codebase/

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Ente, a company with an encrypted photo app, 2024:** The team joined a dozen or so repositories into one and looked back nine months later. A change through several parts became one pull request instead of several. It needed no special technical setup and had found no disadvantages so far. "Moving to a monorepo didn’t change much, and what minor changes it made have been positive." **For you:** A small team can join its repositories without special tools, but should expect a small gain and not a new way of working. https://ente.io/blog/monorepo-retrospective/
- **Segment, a product for customer data, 2018:** One broken test stopped every deploy, so the team gave each integration its own repository. The tests still failed, nobody repaired them, and versions of the shared libraries drifted apart. The team went back to one repository, used one version of each dependency and made the tests independent of the network. "Recall that the original motivation for separating each destination codebase into its own repo was to isolate test failures." **For you:** Do not split a repository to escape bad tests; repair the tests, because after the split you have the same tests and many library versions. https://segment.com/blog/goodbye-microservices/
- **Leonardo Losoviz, a developer with an open-source PHP project and paid extensions, 2021:** He split his code into over 200 packages with a repository each and found them hard to manage. One repository made work faster. Later he needed private code next to the public code, and added a second, private repository that contains the public one. "there is an issue that the monorepo cannot help me with: hosting both public and private code together" **For you:** Who may read the code is a real reason for a second repository; the number of packages is not. https://css-tricks.com/from-a-single-repo-to-multi-repos-to-monorepo-to-multi-monorepo/

Not found: A report by a company that went from one repository back to several. The best-known critical article is on a site that refuses scripts.

## Patterns in it
- [Monorepo](patterns/monorepo.md): The choice to keep several projects in one repository, with shared tools and changes that span projects.
- [Polyrepo](patterns/polyrepo.md): The choice to give each project its own repository, history and release.
- [Architecture Fitness Function](patterns/architecture-fitness-function.md): An automatic check of what each part may import. It keeps parts separable while they share a repository.
- [Expand-Contract Migration](patterns/expand-contract-migration.md): Changes something shared across several repositories in safe steps. Add the new form, move each user, then remove the old form.

## Related pages
- [Merge duplicated code or leave the copies](merge-or-keep-duplicated-code.md)
- [Share one database, or let each part own its data](share-a-database-or-own-the-data.md)
- [Change a public API without breaking the programs that use it](change-a-public-api-without-breaking-clients.md)
- [Upgrade a major framework version or replace a dead dependency](upgrade-a-framework-or-replace-a-dependency.md)

## How it fits together
Our summary, not evidence.
1. List the projects. For each one write down who owns it, who releases it, who outside uses it, and who may read it.
2. Look through the last few months of changes. Count how many needed a pull request in more than one project, and how often versions did not fit together.
3. Decide per group of projects. Projects that change together and have the same owners are good candidates for one repository.
4. Check access before anything else. In most hosting services, everyone who can read a repository can read all of it, including its history. Keep code with different readers apart, and search the history for secrets before you join or publish it.
5. Try one small project first. Move it with its history, and clean up tags, build steps, issues and links, as Babel did.
6. In one repository, build and test only what a change affects, name an owner for each folder, and check which part may import which.
7. In several repositories, publish versioned packages, update them automatically, and change shared interfaces in steps that keep old users working.
8. After a move, make the old repository read-only and point to the new place. Two places where people can edit the same code will drift apart.

## What must stay true
- **Each piece of code has exactly one place where people edit it.** A fix goes into the copy, the next publication overwrites it, and the error returns. Kubernetes ignores requests on its published copies for this reason.
- **A change to shared code is tested with everything that uses it, before users get it.** In several repositories the break shows only when each project updates, often weeks later. In one repository it shows only if the build knows which parts are affected.
- **People can read only the code that they are allowed to read.** After joining repositories, a contractor for one project can read all of them, including old secrets in the history.

## Tests worth having
- **Change across projects:** Rename a function in a shared library that three projects use. Expect: You can say how many pull requests and releases it takes, and old versions keep working in between.
- **Break a user of the library:** Make a change to the library that breaks only one of its users. Expect: The build of that user fails before the change is released.
- **Edit in the wrong place:** Open a pull request in the old or the published copy. Expect: It is refused, with a link to the right place.

## babel/babel
Babel, a JavaScript compiler made of many npm packages. License: MIT.

**Chose:** One repository for the officially maintained packages.

**Limits of this example:** The explanation dates from 2015 and is a short list of points without measurements. Babel is a set of small packages in one language, kept by one team, which suits this choice. It does not show how one repository works for many teams.

**Code and documents:**
- The project's own reasons. They are one process for build, test and release, easier changes across packages, and one place for issues. https://github.com/babel/babel/blob/82e6e99b5d33/doc/design/monorepo.md#L9-L19
- The costs the project names, including a bigger repository. https://github.com/babel/babel/blob/82e6e99b5d33/doc/design/monorepo.md#L21-L26
- One root file lists the folders whose packages are managed together as workspaces. https://github.com/babel/babel/blob/82e6e99b5d33/package.json#L90-L96

**What the authors wrote** (the part after the quote is our reading):
- 2017-10-14 (pull request, merged): "The history has been completely preserved, by merged the two unrelated git histories together." Babel's parser moved in from its own repository. The request gives no reason. Its task list shows the work involved, such as changing test tools, cleaning up tags and moving issues. https://github.com/babel/babel/pull/6484
- 2025-03-26 (pull request, merged): "We can integrate it in our monorepo, and fully take over maintenance." Babel took in a dependency whose own repository had been archived. The author expects improvements that are possible once everything is in one repository, and leaves them for later changes. https://github.com/babel/babel/pull/17205

## openedx/openedx-proposals
The design decisions of Open edX, a platform for online courses with many separate web frontends. License: CC-BY-SA-4.0.

**Chose:** Keep each frontend application in its own repository, but combine the shared libraries into one.

**Limits of this example:** These are design documents, not the code, so they show the reasons and not the result. The project admits that one repository would help to keep dependency versions the same. Outside groups run their own frontends, which counts for less in a company that owns all its code.

**Code and documents:**
- One repository was considered and rejected. It would be a lot of work and would help only the official projects. https://github.com/openedx/openedx-proposals/blob/eaded034430e/oeps/architectural-decisions/oep-0065-arch-frontend-composability.rst#L374-L381
- The cost of this choice. Every repository declares its own dependency versions, and these must stay compatible. https://github.com/openedx/openedx-proposals/blob/eaded034430e/oeps/architectural-decisions/oep-0065-arch-frontend-composability.rst#L221
- The shared libraries are combined, so that applications update one dependency instead of a chain of them. The applications stay separate. https://github.com/openedx/openedx-proposals/blob/eaded034430e/oeps/architectural-decisions/oep-0065/decisions/0001-unified-platform-library.rst#L62-L70

**What the authors wrote** (the part after the quote is our reading):
- 2024-04-04 (pull request, merged): "Adding monorepos to the Rejected Alternatives section." The option was written down while the proposal was still being discussed, so later readers can see why it was not taken. https://github.com/openedx/openedx-proposals/pull/575
- 2024-06-26 (pull request, merged): "This ADR describes a decision to create a unified platform library, combining frontend-build, frontend-platform" About six weeks after the main proposal was accepted as provisional, the shared libraries got a different answer from the applications. We read this as deciding per group of projects, not once for everything. https://github.com/openedx/openedx-proposals/pull/598

## kubernetes/kubernetes
Kubernetes, a system that runs containers on many machines. License: Apache-2.0.

**Chose:** Develop the core and its libraries in one repository, and publish the libraries to separate repositories that take no code changes directly.

**Limits of this example:** This needs a publishing bot, import rules and approval for each new part, which is a lot for a small project. Not all of Kubernetes works this way. The code for individual cloud providers, for example, was moved out to its own repositories.

**Code and documents:**
- The libraries sit in one folder of the main repository and are copied to their own repositories. https://github.com/kubernetes/kubernetes/blob/e44457dc020f/staging/README.md#L3-L5
- The code in the main repository is the one people edit, and Kubernetes itself uses these local copies. https://github.com/kubernetes/kubernetes/blob/e44457dc020f/staging/README.md#L43-L51
- A list states what each part may import. Of the project's own packages, the API types may use only themselves and two others. https://github.com/kubernetes/kubernetes/blob/e44457dc020f/staging/publishing/import-restrictions.yaml#L50-L54
- Contributors must be sent from the published copy back to the main repository. https://github.com/kubernetes/kubernetes/blob/e44457dc020f/staging/src/k8s.io/client-go/CONTRIBUTING.md#L3-L5

**What the authors wrote** (the part after the quote is our reading):
- 2017-02-17 (issue): "what we have today is a weird in-between thing that is utterly incomprehensible" A maintainer suggested real separate repositories, and named the cost, such as an API change that needs several steps in order. Others in the discussion feared late and difficult integration. https://github.com/kubernetes/kubernetes/issues/41629
- 2021-03-26 (issue, comment): "the current staging/ isn't SO bad and more or less captures the main points here" Four years later the same maintainer closed the idea. The parts stayed in the main repository. https://github.com/kubernetes/kubernetes/issues/41629#issuecomment-808343837
- 2022-12-02 (issue): "it's not possible to import API extensions APIs or clients without pulling in the rest of the API extensions API server" The reason to split off a part is that importing it brings in too much other code. The issue asks for another published part, not for separate development. It was closed automatically in July 2026 after a long time without activity. https://github.com/kubernetes/kubernetes/issues/114253
- 2026-10-06 (pull request, merged): "which brings the server libraries (etcd, grpc, otel, cel-go, k8s.io/apiserver) into the module graph" The part was split off after all in October 2026, almost four years after the issue. The old import paths stay as deprecated names, so users can move later. https://github.com/kubernetes/kubernetes/pull/142746

## Lessons
- Ask which projects change together and who releases them. Babel's reasons are about changing packages together. Open edX's are about independent teams and outside users.
- The answer can differ per group. Open edX keeps its applications apart and combines its libraries.
- Where people edit code and where others get it are two questions. Kubernetes answers them differently.
- One repository does not make the parts independent by itself. Kubernetes keeps a list of allowed imports for that.

## What this does not show
We have no example here with measurements of build time, review time or defects before and after a move. We also have no company with private code and many teams. Do not claim that either choice makes work faster without measuring this project. The flow, invariants and tests are our own summary.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/one-repository-or-several/
