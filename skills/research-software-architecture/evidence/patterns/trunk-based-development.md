# Trunk-Based Development

Everyone merges small changes into one main branch at least about once a day, so that work is combined early and main can always be released.

Also called: Short-Lived Branches, GitHub Flow, Merge to Main Every Day, Small Pull Requests, Branching Strategy

## Seen in these pages
- [Roll out features gradually](../roll-out-features-gradually.md): Lets unfinished code go into main while its flag is off for users.
- [Upgrade a major framework version or replace a dead dependency](../upgrade-a-framework-or-replace-a-dependency.md): Merges the upgrade in small steps, so that main can be released every day and no long branch grows.

## In a real project: PostHog/posthog.com
The public website and handbook of PostHog, a product analytics application. The handbook describes how its engineers work.

- What it does: A pull request should be small enough for about one day, with review. Unfinished features go in behind feature flags. A merge to the main branch is deployed by itself.
- Limits: This is the company's written rule, not a measurement. The handbook does not use the name trunk-based development, and it says that some pull requests stay open for days.
- The size rule and its reasons, and flags for partial features. https://github.com/PostHog/posthog.com/blob/2bd8532aa219/contents/handbook/engineering/development-process.md#L97-L107
- Merging is allowed at any time, because tests and review should be good enough. https://github.com/PostHog/posthog.com/blob/2bd8532aa219/contents/handbook/engineering/development-process.md#L252-L262
- 2021-11-22 (pull request, merged): "Doesn't explicitly mandate hourly limits for PRs, but emphasizes cadence." This change added the advice on small pull requests. The authors preferred a steady rhythm to a hard limit. https://github.com/PostHog/posthog.com/pull/2477

## Problem
Work stays for weeks on separate branches. Each branch is correct alone, but merging brings conflicts and errors that nobody planned for. Reviews are huge, so they are slow and shallow. Before a release the team stops new work and repairs what does not fit together.

## How it works
Keep one shared branch, called main or trunk. A developer makes a short branch, opens a small pull request, gets a review and merges within a day or two. Very small teams may commit to main directly. Automatic checks run before and after each merge, and a broken main is repaired at once. Unfinished work is merged too, but hidden: not connected yet, behind a feature flag, or behind an interface with an old and a new version. Releases come from main. If an old version needs support, cut a release branch from main, fix the error on main first, and copy the fix over.

## Fits when
- A team releases a web application or service often
- Merge conflicts, long reviews or a repair phase before each release cost much time

## Leave it out when
- There are no automatic checks yet. First add a build and tests for every pull request, and keep branches short
- Contributions come from strangers, as in many open-source projects; their branches may stay open, but the core team can still merge small changes
- Several old versions are sold and repaired in parallel; you need release branches as well

## Costs
- A broken main stops everybody
- It needs quick tests and quick reviews; without them people collect work on branches again
- Hidden code and flags add paths that must be tested and cleaned up

## Often used together in the pages
[Expand-Contract Migration](expand-contract-migration.md), [Canary Deployment](canary-deployment.md), [Feature Toggle](feature-toggle.md), [Audit Log](audit-log.md), [Deterministic Bucketing](deterministic-bucketing.md), [Metrics Collection](metrics-collection.md)
