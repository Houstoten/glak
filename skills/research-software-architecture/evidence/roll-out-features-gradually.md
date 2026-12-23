# Roll out features gradually

Ship new code switched off, then turn it on for chosen accounts and a growing share of users. Keep each user's experience stable, and be able to turn it off without a deploy.

## In short

**Usual way:** Most ordinary changes go out with a normal deploy, without a flag. For a risky change, a team usually adds an on/off setting or a flag from a library or service, and opens it first to staff or a few customers. This is our judgement; the sources show the recommended method, not how many teams use it. Percentages and comparison of groups are worth the work when you have enough users to see a difference.

**Simpler option:** Use one on/off setting plus an allowlist of account ids, read through a short cache, with "off" as the answer when the setting is missing or cannot be read. Add percentages once the allowlist becomes a burden.

**Too much when:** The change is small and a normal deploy rollback takes a few minutes. There are too few users for a percentage to tell you anything. Use an allowlist.

**Traps:**
- **The same user keeps the same answer while the rules, the user's targeting data and the bucketing id stay the same and the rules can be read. During an outage the safe default may override it.** Without deterministic-bucketing, a random choice on each request makes the feature appear and disappear as the user clicks.
- **Raising the percentage only adds users. It never swaps them, as long as the hash inputs do not change.** Without deterministic-bucketing on a fixed id, each increase picks a new group. Users lose a feature they already used.
- **Turning the flag off restores the old code path without a deploy, within a known time. Data already written by the new path stays.** Without feature-toggle around the whole change, or with the old path already deleted, users keep hitting the fault until a rollback finishes.
- **A broken flag system never turns on unfinished code or fails the request.** Without fail-open-or-closed, a flag store outage or a typing error shows users an error page, or exposes the new path to everyone.

**Try first:** Check a 20 percent flag 1,000 times for one user, from several servers and after restarts. Expect: Every answer is the same.

**Sources:**
- Azure Well-Architected Framework, safe deployment practices: "Feature flags can help you control the exposure of new code and quickly roll back deployment if issues arise." https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments
- OpenAI, a company with an AI service and API, 2023: A feature flag was raised in three steps and broke an important service. Nobody saw the errors during the steps. All APIs were down for 7 minutes until the cause was found and the change was taken back. https://status.openai.com/incidents/ggd2rt03tpck
- gitlabhq/gitlabhq: Each check looks up a default from the flag's definition file. It is used when the database does not exist yet or a check calls itself. It is not a handler for a database outage. https://github.com/gitlabhq/gitlabhq/blob/d7b9a6176ab4/lib/feature.rb#L141-L156
- getsentry/sentry: The bucket id is a hash of chosen identity fields, sorted so their order does not matter. https://github.com/getsentry/sentry/blob/67edf74c4737/src/flagpole/evaluation_context.py#L43-L57
- PostHog/posthog: The flag key is part of the hash, so each flag picks a different group. The empty id case is visible here too. https://github.com/PostHog/posthog/blob/91bf421c3992/rust/feature-flags/src/flags/flag_matching.rs#L3017-L3038

## Fits when
- A change is risky enough that you want a few users to meet it first.
- You need to turn a feature off faster than you can deploy or roll back.
- Different customers must get the feature at different times, such as staff, then beta testers, then everyone.

## Too much when
- The change is small and a normal deploy rollback takes a few minutes.
- There are too few users for a percentage to tell you anything. Use an allowlist.
- The risk is in the new build itself, not in one code path. Use canary-deployment.
- The change is a database migration. Use the zero-downtime-schema-change composition.

## Simpler option
Use one on/off setting plus an allowlist of account ids, read through a short cache, with "off" as the answer when the setting is missing or cannot be read. Add percentages once the allowlist becomes a burden.

## What most teams do
Most ordinary changes go out with a normal deploy, without a flag. For a risky change, a team usually adds an on/off setting or a flag from a library or service, and opens it first to staff or a few customers. This is our judgement; the sources show the recommended method, not how many teams use it. Percentages and comparison of groups are worth the work when you have enough users to see a difference.

**The examples below:** GitLab wraps an existing library, which is the usual start. Sentry's own flag engine and PostHog's flag service exist because of their size or because flags are the product.
- Azure Well-Architected Framework, safe deployment practices (official docs): "Feature flags can help you control the exposure of new code and quickly roll back deployment if issues arise." A large cloud provider recommends flags as a normal tool for gradual release. https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments
- OpenFeature, evaluation API (official docs): "In the case of any error during flag evaluation, the default value will be returned" The open interface for flag tools makes a default value for errors part of every check. https://openfeature.dev/docs/reference/concepts/evaluation-api
- GitLab development documentation, feature flags (guide): "It is not recommended to use percentage of time rollout, as each call may return inconsistent results." A public team guide prefers a stable user, group or request over a random choice for each call. https://docs.gitlab.com/development/feature_flags/

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **OpenAI, a company with an AI service and API, 2023:** A feature flag was raised in three steps and broke an important service. Nobody saw the errors during the steps. All APIs were down for 7 minutes until the cause was found and the change was taken back. "Despite a steady rollout from 1% -> 50% -> 100%, the failure was not identified until critical systems went offline." **For you:** Steps protect you only if somebody or something looks at errors between them. Decide before the start which number stops the rollout. https://status.openai.com/incidents/ggd2rt03tpck
- **GitHub, a code hosting company, 2021:** GitHub puts risky changes behind a flag and turns them on for staff, chosen customers, or a share of accounts. They can turn one off in seconds. If a change affects how data is stored, the flag is set for the repository and not for the person, so that all its users write the same form. Old flags cost work, and they wrote a script to remove them. "Once a feature flag is fully enabled, it leaves a lot of dead code and old tests in the repository that need to be deleted." **For you:** Choose what the flag is tied to: the person for a visual change, the shared record for a data change. Plan the removal together with the flag. https://github.blog/engineering/infrastructure/ship-code-faster-safer-feature-flags/
- **Cloudflare, a large network company, 2025:** A change went out in steps. Then a second change switched off an internal test tool through a system that reaches all servers within seconds. The off switch met a case that nobody had tried, and about 28% of the web traffic they serve was affected for about 25 minutes. "we have never before applied a killswitch to a rule with an action of “execute”" **For you:** Turning something off is also a change. Test the off state, and do not assume that a switch which works at once everywhere is safe. https://blog.cloudflare.com/5-december-2025-outage/

## Patterns in it
- [Feature Toggle](patterns/feature-toggle.md): Chooses the old or new code path at run time, from a named flag that has an owner and a removal date.
- [Deterministic Bucketing](patterns/deterministic-bucketing.md): Hashes the flag name and a stable id into a fixed bucket, and compares the bucket with the percentage.
- [Fail Open or Fail Closed](patterns/fail-open-or-closed.md): Answers with the known-safe path when the flag is unknown, malformed or cannot be read.
- [Caching](patterns/caching.md): Keeps flag rules close to the code for a short, known time, so checks do not flood the flag store.
- [Structured Logging](patterns/structured-logging.md): Records which flags a request saw and their values, so errors can be compared between the two groups.
- [Audit Log](patterns/audit-log.md) (optional): Records who changed a flag, when and to what, so an incident can be matched with a change.
- [Expand-Contract Migration](patterns/expand-contract-migration.md) (optional): Keeps stored data readable by both code paths when the new path changes what is written, so turning the flag off stays safe.
- [Canary Deployment](patterns/canary-deployment.md) (optional): Limits the risk of the build itself, which a flag cannot do.
- [Metrics Collection](patterns/metrics-collection.md): Compares errors and response time between the old and the new way at each step.
- [Trunk-Based Development](patterns/trunk-based-development.md): Lets unfinished code go into main while its flag is off for users.

## Related pages
- [Change a public API without breaking the programs that use it](change-a-public-api-without-breaking-clients.md)
- [Manage settings for development, test and production](manage-configuration-across-environments.md)
- [Remove code, jobs, endpoints and columns that look unused](remove-code-that-looks-unused.md)
- [Upgrade a major framework version or replace a dead dependency](upgrade-a-framework-or-replace-a-dependency.md)

## How it fits together
Our summary, not evidence.
1. Define the flag in code with a name, owner, type, safe default and planned removal date. Never use the name of an old flag again, because old servers or stored rules may still react to it. Merge the new path switched off. Make sure the old path can read anything the new path writes.
2. Pick what gets bucketed (user, account or device). Choose the account if colleagues must see the same thing.
3. Check permissions on the server as usual. A flag that hides a button in the browser does not protect the function behind it.
4. On each check, apply explicit rules first, such as the off switch, opt-outs and allowlists.
5. Otherwise hash the flag name with the stable id and compare the bucket with the percentage.
6. If anything fails, return the safe default and report the error.
7. Evaluate once per request or job, reuse the answer, and record it.
8. Raise the percentage in steps. At each step compare errors and latency between the two groups.
9. On trouble, set the flag to off. Expect it to take as long as the longest cache lifetime plus the longest request or job already running. Test the off switch itself before you need it, with the old path under real conditions.
10. At 100 percent, wait for a quiet period, then delete the old path, the check and the flag.

## What must stay true
- **The same user keeps the same answer while the rules, the user's targeting data and the bucketing id stay the same and the rules can be read. During an outage the safe default may override it.** Without deterministic-bucketing, a random choice on each request makes the feature appear and disappear as the user clicks.
- **Raising the percentage only adds users. It never swaps them, as long as the hash inputs do not change.** Without deterministic-bucketing on a fixed id, each increase picks a new group. Users lose a feature they already used.
- **Turning the flag off restores the old code path without a deploy, within a known time. Data already written by the new path stays.** Without feature-toggle around the whole change, or with the old path already deleted, users keep hitting the fault until a rollback finishes.
- **A broken flag system never turns on unfinished code or fails the request.** Without fail-open-or-closed, a flag store outage or a typing error shows users an error page, or exposes the new path to everyone.
- **Checking flags does not become the main load on the flag store.** Without caching, every request repeats the same queries. The store slows down and every page slows with it.
- **You can tell whether the new path caused a problem.** Without structured-logging of flag values, a fault that hits 1 percent of users disappears in the average, and the rollout continues.

## Tests worth having
- **Stable answer:** Check a 20 percent flag 1,000 times for one user, from several servers and after restarts. Expect: Every answer is the same.
- **Growing share:** Record who is enabled at 10 percent, then raise the flag to 30 percent. Expect: Everyone enabled at 10 percent is still enabled, and about 30 percent of ids are enabled in total.
- **Edges of the percentage:** Evaluate 100,000 ids, including an empty id, at 0, 1 and 100 percent. Expect: 0 enables nobody, 1 enables close to 1 percent, and 100 enables everyone.
- **Independent flags:** Compare who is enabled for two different flags, both at 10 percent. Expect: About 1 percent of ids are in both groups, not all 10 percent.
- **Flag store down:** Block the flag store, clear the caches, and send requests. Expect: Requests succeed on the safe path, and the failure is reported.
- **Emergency off:** Turn the flag off under load and time the last use of the new path on every server. Expect: It stops within the documented cache lifetime plus the longest request or job, and the old path can read data the new path wrote.
- **Login during a rollout:** Load the page signed out, then sign in as a user whose id falls in another bucket. Expect: The answer follows your stated rule. It does not change by accident.

## gitlabhq/gitlabhq
GitLab, a DevOps platform. This is the read-only GitHub mirror of the community code. The flag wrapper runs on GitLab.com and in self-managed installs. License: MIT.

**Limits of this example:** The hashing for "percentage of actors" is in the Flipper library, not in this repository. The wrapper also offers "percentage of time", which is random and not stable per user. A flag without a definition defaults to off, but this file does not catch flag store errors. The local cache lasts one minute and cannot be cleared everywhere at once, so an off switch can take that long, plus the rest of any request that already read the flag. The licence covers code outside ee/, jh/ and doc/. Since September 2019 this file's history in the mirror consists of generic sync commits, so the entries below stop there.

**Code and documents:**
- Each check looks up a default from the flag's definition file. It is used when the database does not exist yet or a check calls itself. It is not a handler for a database outage. https://github.com/gitlabhq/gitlabhq/blob/d7b9a6176ab4/lib/feature.rb#L141-L156
- An explicit opt-out beats any rule that would enable the flag for that actor. https://github.com/gitlabhq/gitlabhq/blob/d7b9a6176ab4/lib/feature.rb#L406-L421
- Reads go through one minute of local memory, then one hour of Redis, then the database. Values are also kept for the length of a request. https://github.com/gitlabhq/gitlabhq/blob/d7b9a6176ab4/lib/feature.rb#L472-L488
- A definition is rejected if it defaults to on and its type forbids that. The wip, experiment and gitlab_com_derisk types forbid it. The beta and ops types allow it. https://github.com/gitlabhq/gitlabhq/blob/d7b9a6176ab4/lib/feature/definition.rb#L70-L78

**What the authors wrote** (the part after the quote is our reading):
- 2017-05-31 (commit): "Add feature toggles through Flipper" First version. The authors wrapped an existing library instead of writing their own. https://github.com/gitlabhq/gitlabhq/commit/671284ba3751
- 2017-06-27 (commit): "This allows to enable/disable a feature flag for a given user" Targeting single users and groups followed within a month. We read this as a sign that a global switch was too coarse. https://github.com/gitlabhq/gitlabhq/commit/b4d325c80c63
- 2018-09-05 (commit): "This allows you to default a feature flag to 'on'" Our interpretation is that finished features needed to be on in new installs while still having an off switch. https://github.com/gitlabhq/gitlabhq/commit/3aea946e7f59
- 2019-06-18 (commit): "peaked at 2300 times per second" Reading the list of flag names had become a very frequent database query, so the authors cached it in Redis. https://github.com/gitlabhq/gitlabhq/commit/1b0c71ef8423
- 2019-07-03 (commit): "Since these flags are hit with every request, the overhead becomes significant." Checks were now loading Redis itself, so a local memory layer was added in front of it. We read the short lifetime as the price of being unable to clear it everywhere. https://github.com/gitlabhq/gitlabhq/commit/2db7c5762b41

## getsentry/sentry
Sentry, an error tracking and performance monitoring platform. The code is its feature manager and Flagpole, the flag engine it used from 2024 to 2026. License: FSL-1.1-ALv2.

**Limits of this example:** Flagpole was deleted from this repository in September 2026 in favour of the separate sentry-options project, so two links point to an earlier commit. The handler that called it was in Sentry's private code. The percentage check uses "less than or equal" on buckets 0 to 99, so 1 percent admits two buckets and 99 percent admits everyone. The hash does not include the flag name, so the same ids go first for every flag with the same identity fields. Error reports are sampled, so a mistyped flag name is off and may never be reported.

**Code and documents:**
- The bucket id is a hash of chosen identity fields, sorted so their order does not matter. https://github.com/getsentry/sentry/blob/67edf74c4737/src/flagpole/evaluation_context.py#L43-L57
- A segment first matches on conditions, then applies its percentage. Zero is handled separately, so it can exclude a group. https://github.com/getsentry/sentry/blob/67edf74c4737/src/flagpole/conditions.py#L352-L369
- Any exception during a check is caught, reported at a sampled rate, and answered with "off". Each result is also recorded for error reports. https://github.com/getsentry/sentry/blob/3f59f736a653/src/sentry/features/manager.py#L356-L378

**What the authors wrote** (the part after the quote is our reading):
- 2024-06-11 (pull request, merged): "generate a stable object ID that can be used for partial rollout checks" Two months after the first version, the authors let callers name the fields that decide the bucket. Before that, and still when none are named, all context fields are hashed, so we infer that a change in any of them could move an organization to another bucket. https://github.com/getsentry/sentry/pull/72533
- 2024-06-20 (commit): "turned off for individual users/orgs with a rollout=0 segment" Existing flags used zero percent to exclude customers. The new engine had to stop at that segment instead of trying the next one. https://github.com/getsentry/sentry/commit/94e165daec4d
- 2024-08-06 (commit): "errors should not bubble up to the application logic" The batch check could still raise. The fix brought it in line with the single check, which already contained errors. https://github.com/getsentry/sentry/commit/687086f17480
- 2024-09-11 (commit): "Collects feature flag evaluations and adds them on the context of an error event." Each error now shows which flags the request had seen. The list is a fixed-size buffer, which keeps memory bounded. https://github.com/getsentry/sentry/commit/f631e432cc18
- 2026-09-28 (commit): "no flagpole handler is registered so it falls back like normal" The engine was replaced, but the callers kept the same feature manager. We read this as a benefit of one narrow interface for flag checks. https://github.com/getsentry/sentry/commit/4824c0695c1b

## PostHog/posthog
PostHog, a product analytics platform with a feature flag service. The code is the Rust service that evaluates flags for customers' applications. License: MIT.

**Limits of this example:** An empty id, such as a missing group key, gets the value 0.0, and the check is "less than or equal". The code's own comment says this matches every threshold, including 0 percent. Keeping a user's bucket across login is optional and needs a database lookup. If that lookup fails, the flag is returned as failed, and the client decides whether to keep its last value. The licence covers code outside the ee/ directory.

**Code and documents:**
- The flag key is part of the hash, so each flag picks a different group. The empty id case is visible here too. https://github.com/PostHog/posthog/blob/91bf421c3992/rust/feature-flags/src/flags/flag_matching.rs#L3017-L3038
- At 100 percent the hash is skipped, so a full rollout works even when the id cannot be resolved. https://github.com/PostHog/posthog/blob/91bf421c3992/rust/feature-flags/src/flags/v1_bucketing.rs#L3-L10
- With experience continuity on, a user keeps the bucket they had before signing in. https://github.com/PostHog/posthog/blob/91bf421c3992/rust/feature-flags/src/flags/flag_matching.rs#L2989-L3009
- If the stored bucket key cannot be read, flags with the continuity option (in the v1 filter format) are marked as failed instead of being computed from the wrong id. https://github.com/PostHog/posthog/blob/91bf421c3992/rust/feature-flags/src/flags/flag_matching.rs#L1402-L1413

**What the authors wrote** (the part after the quote is our reading):
- 2020-06-15 (pull request, merged): "Make /decide endpoint dynamic" First version, in the original Python application. The endpoint returned the flags enabled for one user id. https://github.com/PostHog/posthog/pull/1017
- 2023-03-23 (pull request, merged): "the merging logic can sometimes choose persons that don't exist yet, or have already been deleted" Keeping a bucket across login depends on merging two identities, which races with evaluation. The authors stored the bucket key for every matching person. https://github.com/PostHog/posthog/pull/14878
- 2025-09-24 (pull request, merged): "This is better than storing a bad evaluation." A failed lookup used to fall back to the wrong id and could switch a user's variant. The authors chose a retry, then an explicit error. https://github.com/PostHog/posthog/pull/38613
- 2026-06-25 (pull request, merged): "Turning continuity off does not delete the `FeatureFlagHashKeyOverride` rows written while it was on" Old stored buckets kept steering users after the option was off. The check now looks at the current setting before using the stored row. https://github.com/PostHog/posthog/pull/65991
- 2026-09-14 (pull request, merged): "the flag owner had no way to see why from the flag editor" A flag was set to 100 percent for a group, but it bucketed on a device id that server-side callers do not send. They all got "off". A condition at 100 percent no longer needs the id. A partial rollout without the id still stays off, on purpose. https://github.com/PostHog/posthog/pull/100512
- 2026-10-01 (pull request, merged): "A cookieless visitor who logs in gets the same experiment variant as every other cookieless visitor" Visitors without cookies shared one placeholder id, and it was used as the hash key. Those who then logged in all landed in one group, which made experiment results wrong. The placeholder is no longer used for hashing. https://github.com/PostHog/posthog/pull/110316

## Lessons
- Bucket on a stable id that you choose on purpose. Sentry moved from hashing all context to named identity fields.
- Put the flag name in the hash. PostHog does. Flagpole did not, so the same ids tended to go first.
- Test 0, 1 and 100 percent and an empty id. Both hash checks shown here use "less than or equal". In Flagpole that admits an extra 1 percent. In PostHog it lets an empty id through at 0 percent.
- Look for ids that are missing or shared by many users, such as a placeholder for visitors without cookies. In PostHog a missing id switched a full rollout off for some callers, and a shared one put many visitors into the same group.
- Contain errors on every path, including batch checks. Sentry fixed the batch path separately.
- A wrong answer can be worse than an error when it changes what a user sees. PostHog returns an explicit failure for this reason.
- Plan for flag reads on every request. GitLab first moved the load from the database to Redis, then had to add local memory.
- Attach flag values to error reports, so a small rollout's faults are visible. Sentry built this in.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/roll-out-features-gradually/
