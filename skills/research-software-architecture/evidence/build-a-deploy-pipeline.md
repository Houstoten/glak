# Build and release software through a fast and safe pipeline

Take a merged change to production automatically. The program is built once, checked, and the same result moves from test to production. A bad release is noticed quickly and can be taken back.

## In short

**Usual way:** Most teams use the build service of their code host. It runs checks on each change, builds the main branch, and deploys it with a script or a hosting platform. Automated builds are common, and one stored package for all environments is standard advice, but we have no number for how many teams do that. You need approvals, signing or canary releases when a bad release is expensive or several teams share the pipeline.

**Simpler option:** Use one workflow that runs the checks and then deploys the main branch to a platform which keeps old releases. Protect the main branch, give the workflow only the rights it needs, run one test request after the deploy, and practise going back to the previous release once.

**Too much when:** It is a prototype without real users. Let the hosting platform deploy the main branch. One small service on a managed platform is released rarely. Tests, automatic deploy and the platform's rollback button are enough.

**Traps:**
- **What runs in production is exactly what was tested.** Without one stored build, a second build picks up a newer dependency or fails partly, and customers get something nobody tested.
- **The old and the new code both work with the database during and after the release.** Without expand-contract-migration, a removed column breaks the copies that still run, and going back to the old version breaks too.
- **A failed step leaves the working version in place.** Without health-check and a separate step for database changes, a bad change stops the only version that worked.
- **No single job, action or contributor can reach more than it needs.** Without secrets-management and small rights, one changed outside action in a format check can read the production key.

**Try first:** Compare the digest running in test and in production after a release. Expect: They are identical and lead back to one commit.

**Sources:**
- Stack Overflow Developer Survey 2024, professional developers: "Automated testing 56.3%" https://survey.stackoverflow.co/2024/professional-developers
- Intercom, a customer messaging product. It started this system with six people., 2015: Every merged change was tested and released without a person in between, generally in less than 10 minutes. Releases grew from about 10 to over 80 a day. New features were hidden behind flags and shown first to staff. https://www.intercom.com/blog/why-continuous-deployment-just-keeps-on-giving
- DFE-Digital/apply-for-teacher-training: The written rule is that the database must work for both versions, and that code and its database change are released separately. https://github.com/DFE-Digital/apply-for-teacher-training/blob/67907e18dbed/docs/infra/deployment.md#L9-L13
- alphagov/govuk-infrastructure: The reason for building once. Builds sometimes failed partly without stopping, so more builds would mean more bad results. https://github.com/alphagov/govuk-infrastructure/blob/87659a526221/docs/architecture/decisions/0019-restructure-cicd.md#L129-L145
- rust-lang/crates.io: Main goes to the test system automatically, and production is a decision by a person after the user-action test. https://github.com/rust-lang/crates.io/blob/40f9c00b5b47/docs/ARCHITECTURE.md#L81-L83

## Fits when
- More than one person changes the application, or releases happen every week or more often.
- Releases by hand differ from each other, or only one person can do them.
- The pipeline holds keys to production, so its own safety matters.

## Too much when
- It is a prototype without real users. Let the hosting platform deploy the main branch.
- One small service on a managed platform is released rarely. Tests, automatic deploy and the platform's rollback button are enough.
- Several test environments would exist, but nobody would look at them.

## Simpler option
Use one workflow that runs the checks and then deploys the main branch to a platform which keeps old releases. Protect the main branch, give the workflow only the rights it needs, run one test request after the deploy, and practise going back to the previous release once.

## What most teams do
Most teams use the build service of their code host. It runs checks on each change, builds the main branch, and deploys it with a script or a hosting platform. Automated builds are common, and one stored package for all environments is standard advice, but we have no number for how many teams do that. You need approvals, signing or canary releases when a bad release is expensive or several teams share the pipeline.

**The examples below:** The teacher training service and crates.io are close to the usual way, with tests, a test environment and then production. GOV.UK's plan with separate systems, signed images and strict rights fits a large organisation.
- Stack Overflow Developer Survey 2024, professional developers (survey): "Automated testing 56.3%" In 2024, 68.6 percent of respondents had continuous integration and delivery at work, and 56.3 percent had automated testing. https://survey.stackoverflow.co/2024/professional-developers
- DORA, deployment automation (guide): "Use the same packages for every environment." A widely used research programme recommends one package for all environments, with the settings kept apart. https://dora.dev/capabilities/deployment-automation/
- GitHub Docs, secure use reference for GitHub Actions (official docs): "This is the strongest protection available, and supersedes SHA pinning for repositories that adopt it." GitHub now recommends a lockfile for workflow dependencies first, and a full commit hash where a lockfile is not possible. https://docs.github.com/en/actions/reference/security/secure-use

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Intercom, a customer messaging product. It started this system with six people., 2015:** Every merged change was tested and released without a person in between, generally in less than 10 minutes. Releases grew from about 10 to over 80 a day. New features were hidden behind flags and shown first to staff. "make your deployment system fast and reliable enough so it’s always easier to use than to hack away in production" **For you:** Watch the time from merge to production. If it is 20 minutes, people will repair serious bugs around the pipeline. https://www.intercom.com/blog/why-continuous-deployment-just-keeps-on-giving
- **PostHog, a product analytics company with open code, 2025:** A small GitHub workflow that assigned reviewers ran code from outside contributors and had access to secrets. An attacker opened a pull request and closed it within one minute. That was enough to steal the token of a robot account, which was later used to get the npm key. Harmful versions of PostHog's packages were published. "only ensures the workflow is being run as defined in the PR target, not the code being run" **For you:** Check every workflow that starts by pull_request_target, also the harmless-looking ones. Give robot accounts rights to one repository only. https://posthog.com/blog/nov-24-shai-hulud-attack-post-mortem

Not found: We searched for a small company that told how a bad release was found and taken back by its pipeline. We found only guides and templates.

## Patterns in it
- [Rolling Deployment](patterns/rolling-deployment.md): Replaces old copies step by step, so old and new code run at the same time for a while.
- [Health Check](patterns/health-check.md): Stops the release when new copies do not start or do not answer.
- [Expand-Contract Migration](patterns/expand-contract-migration.md): Splits a breaking database change into several releases, so that the previous version keeps working and can be brought back.
- [Secrets Management](patterns/secrets-management.md): Gives each job short-lived access to one environment instead of a shared permanent key.
- [Feature Toggle](patterns/feature-toggle.md) (optional): Separates putting code on servers from showing it to users, and turns a feature off without a new release.
- [Canary Deployment](patterns/canary-deployment.md) (optional): Sends a small part of the traffic to the new version first. It is useful only with enough traffic and good measurements.
- [Code Signing](patterns/code-signing.md) (optional): Lets production check that an image came from your pipeline. It helps only if something refuses unsigned images.
- [Fan-Out / Fan-In](patterns/fan-out-fan-in.md): Splits the full tests into parallel groups of similar length.
- [Content-Addressable Storage](patterns/content-addressable-storage.md): The registry stores an image under a hash of its content. The digest names one exact package, so the package that was tested is the one that is released.
- [Automated Rollback](patterns/automated-rollback.md): Does by itself what the page describes as deploying the previous digest again after a failed check.
- [CI/CD Pipeline](patterns/ci-cd-pipeline.md): Is the subject of the page, from the first check to the return to an older build.
- [Containerization](patterns/containerization.md): Is the one build that is tested and then moved from test to production.
- [Immutable Infrastructure](patterns/immutable-infrastructure.md): Stores each build so that it cannot be overwritten. Going back starts an older one.
- [Least Privilege](patterns/least-privilege.md): Jobs start without rights and get only what they need, and jobs for pull requests can only read.

## Related pages
- [Remove code, jobs, endpoints and columns that look unused](remove-code-that-looks-unused.md)
- [Run models on your own or rented GPUs](run-models-on-your-own-gpus.md)
- [Manage settings for development, test and production](manage-configuration-across-environments.md)
- [Roll out features gradually](roll-out-features-gradually.md)

## How it fits together
Our summary, not evidence.
1. On a pull request, run the quickest checks first or in parallel (format, types, unsafe code, database changes, workflow files), then tests. Skip parts the change cannot affect.
2. Give jobs for pull requests read rights only. Never run code from an outside contributor in a job that has secrets or can write to a shared cache.
3. After the merge, build one image or package. Name it with the commit, store it where it cannot be overwritten, and record its digest, a fingerprint of the content.
4. Run the full tests against this result. Split them into parallel groups of similar length. Use a cache only to save time, so that an empty cache gives the same result.
5. Deploy the same digest to a test environment with that environment's settings, and run a few real user actions against it.
6. Before production, ask for approval only where a person has something to decide. Allow one deploy per environment at a time, and never let an older commit overtake a newer one. Cancel old test runs, but never a deploy or database change that has started.
7. Run a database change that adds something once, as its own step, before the new code. It must work with the old code, have a time limit for locks, and stop the release if it fails. A change that removes or renames something comes in a later release, after no running code uses the old form.
8. Replace copies gradually. Then repeat the user actions in production and compare errors and speed with the time before the release.
9. If this fails, deploy the previous digest again through the same pipeline. Do not reverse the database change. Write down who decides, and keep an emergency way that is logged.
10. Get cloud access with a short-lived identity limited to this repository, branch and environment. Fix the versions of outside actions and tools with a lockfile if your build service has one, as GitHub now recommends. Otherwise pin them to a full commit or digest. Let a bot propose updates for review.
11. Measure the time from merge to production, the slowest step and tests that fail by chance. Repair or remove such tests, because repeating them hides real errors.

## What must stay true
- **What runs in production is exactly what was tested.** Without one stored build, a second build picks up a newer dependency or fails partly, and customers get something nobody tested.
- **The old and the new code both work with the database during and after the release.** Without expand-contract-migration, a removed column breaks the copies that still run, and going back to the old version breaks too.
- **A failed step leaves the working version in place.** Without health-check and a separate step for database changes, a bad change stops the only version that worked.
- **No single job, action or contributor can reach more than it needs.** Without secrets-management and small rights, one changed outside action in a format check can read the production key.
- **The previous version can be deployed at any time without a new build.** Without stored builds, going back waits for a full build and fails if a package server is down.

## Tests worth having
- **Same result:** Compare the digest running in test and in production after a release. Expect: They are identical and lead back to one commit.
- **Broken database change:** In a test environment, release a database change that fails halfway. Expect: The release stops, the old version still answers, and the next correct release works.
- **Old code, new database:** Apply the database change and run the tests of the previous version against it. Expect: They pass.
- **Broken release:** Release a version that starts but fails on an important page. Expect: The check after the release fails, someone is told, and the previous version is back within your agreed time.
- **Two merges:** Merge two changes quickly, and make the first pipeline slow. Expect: The newer commit is live at the end.
- **Rights:** From a pull request job, list the available secrets and try to use the production identity. Expect: No production secret is visible and the identity is refused.
- **Empty cache:** Delete all caches and run the pipeline. Expect: It is slower but gives the same outcome.

## DFE-Digital/apply-for-teacher-training
The UK service for applying to teacher training, a Ruby on Rails web application. License: MIT.

**Limits of this example:** It releases to production without a visible approval step. The whole workflow has several write rights, not each job. Several actions follow a branch or a version tag, including the department's own. Every copy tries to run database changes when it starts, so there is no separate step before the new code. If the checks after a deploy fail, a message is sent, but we saw no automatic return to the old version. The shared build action is in another repository, so we did not confirm how it names images.

**Code and documents:**
- The written rule is that the database must work for both versions, and that code and its database change are released separately. https://github.com/DFE-Digital/apply-for-teacher-training/blob/67907e18dbed/docs/infra/deployment.md#L9-L13
- Production is deployed after the test environments succeed, by commit. https://github.com/DFE-Digital/apply-for-teacher-training/blob/67907e18dbed/.github/workflows/build-and-deploy.yml#L365-L385
- Each deploy is followed by a short test against the real address. The needed secret is read from a vault. https://github.com/DFE-Digital/apply-for-teacher-training/blob/67907e18dbed/.github/actions/deploy_v2/action.yml#L88-L115
- Going back means deploying an image that already exists. https://github.com/DFE-Digital/apply-for-teacher-training/blob/67907e18dbed/docs/infra/manual-deployment.md#L9-L15
- The authors explain why copies that start together ignore a conflict over database changes, and which risk they prefer. https://github.com/DFE-Digital/apply-for-teacher-training/blob/67907e18dbed/Dockerfile#L102-L114

**What the authors wrote** (the part after the quote is our reading):
- 2025-02-12 (commit): "Remove the need for Azure credentials and use OIDC to authorise workflows for each environment" Permanent cloud keys were replaced. OIDC lets the workflow prove who it is and get access for a short time. https://github.com/DFE-Digital/apply-for-teacher-training/commit/44e862d00b9e
- 2022-10-14 (commit): "It creates a lot of distracting dependabot PRs." The team once loosened versions because updates were noisy. In 2026 it pinned outside actions, so plan for the noise, for example with grouped updates. https://github.com/DFE-Digital/apply-for-teacher-training/commit/10a685a2d3e7
- 2026-04-23 (pull request, merged): "pin all 3rd party github actions at specific versions (for security)" The stated reason is security. Actions from GitHub, some vendors and the department still use tags or branches in the workflow we read. https://github.com/DFE-Digital/apply-for-teacher-training/pull/11860
- 2026-06-08 (commit): "It impacts how quickly we can deploy code." Tests that fail by chance blocked releases, so the number of repeats was raised. The authors say that this does not solve the cause. https://github.com/DFE-Digital/apply-for-teacher-training/commit/fb8c939c7bf7

## alphagov/govuk-infrastructure
Shared infrastructure and workflows for the many applications of GOV.UK. License: MIT.

**Limits of this example:** The decision record of 2025 describes a goal that needs at least a year of work, while the shared workflows we link still use GitHub Actions. It is a design for a large organisation. We saw where images are signed, but did not check whether production refuses unsigned ones. The deploy workflow still uses stored tokens.

**Code and documents:**
- The reason for building once. Builds sometimes failed partly without stopping, so more builds would mean more bad results. https://github.com/alphagov/govuk-infrastructure/blob/87659a526221/docs/architecture/decisions/0019-restructure-cicd.md#L129-L145
- The decision is that the central system builds, and each environment deploys itself. https://github.com/alphagov/govuk-infrastructure/blob/87659a526221/docs/architecture/decisions/0019-restructure-cicd.md#L115-L121
- The build job lists its few rights, and the outside action is fixed to a full commit. https://github.com/alphagov/govuk-infrastructure/blob/87659a526221/.github/workflows/build-and-push-image.yml#L32-L41
- A production deploy checks that the person belongs to the deploy team. https://github.com/alphagov/govuk-infrastructure/blob/87659a526221/.github/workflows/deploy.yml#L36-L48

**What the authors wrote** (the part after the quote is our reading):
- 2025-08-20 (commit): "instead of a mutable tag is the correct choice" A tag can later point to other code, and a commit hash cannot. A tool changed all places at once. https://github.com/alphagov/govuk-infrastructure/commit/fece71370bd6
- 2022-06-14 (pull request, merged): "This check will prevent those without permission for manually triggering a deploy" Being able to start a workflow was not the same as being allowed to release, so the right is checked separately. https://github.com/alphagov/govuk-infrastructure/pull/669
- 2025-12-03 (commit): "This change will unblock deploys for apps that deploy straight to staging" The permission check broke and also stopped releases to test environments. A gate needs an owner and should cover only what needs protection. https://github.com/alphagov/govuk-infrastructure/commit/cdf076aef853

## rust-lang/crates.io
crates.io, the public package registry for Rust. It runs on the managed platform Heroku. License: MIT or Apache-2.0.

**Limits of this example:** A person promotes the release from test to production, which is different from the first example. Heroku makes the build, separately from the tests in GitHub Actions, so the program that is shipped is not the one from the test job. The test with real user actions is started by hand and runs against the test system. The documents we read do not describe a rollback.

**Code and documents:**
- Main goes to the test system automatically, and production is a decision by a person after the user-action test. https://github.com/rust-lang/crates.io/blob/40f9c00b5b47/docs/ARCHITECTURE.md#L81-L83
- Database changes are a separate step before the new code, while the old code is still running. https://github.com/rust-lang/crates.io/blob/40f9c00b5b47/migrations/README.md#L7-L11
- Changed database scripts are checked for unsafe operations before the merge. https://github.com/rust-lang/crates.io/blob/40f9c00b5b47/.github/workflows/ci.yml#L94-L110
- Jobs start with no rights, a newer push cancels the older run, and a first job decides which other jobs are needed. https://github.com/rust-lang/crates.io/blob/40f9c00b5b47/.github/workflows/ci.yml#L11-L47
- Only the main branch writes this build cache. https://github.com/rust-lang/crates.io/blob/40f9c00b5b47/.github/workflows/ci.yml#L136-L138

**What the authors wrote** (the part after the quote is our reading):
- 2019-04-01 (commit): "If a migration fails in production (this has happened a few times)" Before this change, a failed database change took the site down until someone acted. Moving it before the switch means that only the release fails. https://github.com/rust-lang/crates.io/commit/e46a1a5798a9
- 2026-04-10 (pull request, merged): "secret with a short-lived token" The test after a deploy no longer needs a permanent key. The authors add that every run now also tests this login method. https://github.com/rust-lang/crates.io/pull/13381
- 2026-11-12 (commit): "a warning failed both jobs and prevented the test suite from running at all" The same check in two jobs gave no new information and hid the test result. Keep each check in one place. https://github.com/rust-lang/crates.io/commit/2ce16d540ecb

## Lessons
- Build once and move the result. GOV.UK kept this rule because builds of the same code sometimes gave broken results.
- Put the database change before the new code, let it stop the release, and make it work with the old code. crates.io learned this from real outages.
- Decide openly between automatic release and approval by a person. Both exist here, and both use a test environment first.
- Pin outside actions and plan the updates together. The teacher training team first dropped detailed pins because of the noise.
- Do not give one system rights to all environments. Separate building from deploying, as GOV.UK plans.
- Protect speed on purpose. The examples run tests in groups, skip unaffected jobs, cancel old runs and remove repeated checks. None of the sources we read reports the total time saved.
- A repeat for tests that fail by chance is a loan. It keeps releases moving, but the cause remains.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/build-a-deploy-pipeline/
