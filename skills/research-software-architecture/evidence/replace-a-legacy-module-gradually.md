# Replace a legacy module without a big-bang switch

Move callers from an old implementation to a new one in small steps, using production evidence that the new one is correct and keeping a quick way back, then delete the old one.

## In short

**Usual way:** For a small module, teams usually write the replacement, test it, switch over in one release and keep the old version for going back. For a large or risky system, step-by-step replacement (the strangler fig pattern) is the well-known advice of the large cloud providers. We found no survey that counts how many teams do this. Running old and new code side by side on real requests is less usual, and is worth it when a wrong answer is costly and tests cannot show it.

**Simpler option:** Put the new implementation behind the same interface, select it with one feature flag, and enable it for a small share of traffic while watching errors. Skip comparison and dual writes if the module stores no data and a wrong answer is cheap and easy to notice.

**Too much when:** The module is small, stateless and well tested. Replace it in one change. Few people use it and a short failure is acceptable.

**Traps:**
- **Every use of the module goes through the one place that makes the choice.** Without branch-by-abstraction, a forgotten caller keeps using the old module after the switch. Users see different answers on different screens, or edits that vanish.
- **A mistake affects one slice only.** Without strangler-fig, everything moves at once. One missed behaviour becomes an outage for all users, and going back undoes all the work.
- **Going back to the old result needs no deploy, for as long as you have promised that it is possible.** Without feature-toggle, users keep getting wrong results until a build and rollout finish.
- **Before the switch, the new path cannot change what a user receives, and its differences are known.** Without parallel-run, users are the first to find differences, as wrong counts or missing items after the switch.

**Try first:** During parallel running, make the new implementation throw, then make it never return. Expect: Users get the old result in normal time. The error is counted for that slice.

**Sources:**
- Azure Architecture Center, Strangler Fig pattern: "You migrate a small system and replacing the whole system is simple." https://learn.microsoft.com/en-us/azure/architecture/patterns/strangler-fig
- Khan Academy, a non-profit with a learning site, 2021: Khan Academy moved its Python 2 server to Go services, one small part of the API after another. They copied the old behaviour as closely as they could and did not try to improve every part. One larger piece could not be split, so it went first to 1% of users. At this point they estimated that 80% of the moving work was done, after more than two years. https://blog.khanacademy.org/technical-choices-behind-a-successful-rewrite-project/
- grafana/grafana: One factory returns the old store, the new store or both behind the same interface, for each resource. Only the "both" case checks the mode again on each request. https://github.com/grafana/grafana/blob/c1dd62687c58/pkg/storage/legacysql/dualwrite/storage_service.go#L49-L77
- getsentry/sentry: The intended order of work, from first comparison to deleting the old branch. https://github.com/getsentry/sentry/blob/3f59f736a653/src/sentry/utils/rollout.py#L41-L52

## Fits when
- The old module is in constant use and its full behaviour is not documented or tested.
- The new module has a different data store, query engine or algorithm, so small differences are likely.
- Work can be divided by resource type, endpoint, customer or call site.

## Too much when
- The module is small, stateless and well tested. Replace it in one change.
- Few people use it and a short failure is acceptable.
- The new behaviour is meant to differ, so comparing results tells you nothing.

## Simpler option
Put the new implementation behind the same interface, select it with one feature flag, and enable it for a small share of traffic while watching errors. Skip comparison and dual writes if the module stores no data and a wrong answer is cheap and easy to notice.

## What most teams do
For a small module, teams usually write the replacement, test it, switch over in one release and keep the old version for going back. For a large or risky system, step-by-step replacement (the strangler fig pattern) is the well-known advice of the large cloud providers. We found no survey that counts how many teams do this. Running old and new code side by side on real requests is less usual, and is worth it when a wrong answer is costly and tests cannot show it.

**The examples below:** Both examples are special. Grafana runs on many servers that it does not control, and Sentry compares two very large data stores; a team that runs one application can often leave out the comparison and the double writing.
- Azure Architecture Center, Strangler Fig pattern (official docs): "You migrate a small system and replacing the whole system is simple." Microsoft lists this as a case where the gradual pattern might not be suitable. https://learn.microsoft.com/en-us/azure/architecture/patterns/strangler-fig
- AWS Prescriptive Guidance, strangler fig pattern (official docs): "Large monoliths benefit the most from the strangler fig pattern." AWS recommends the pattern mainly for large systems and says that small ones may be cheaper to rewrite. https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/strangler-fig.html

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Khan Academy, a non-profit with a learning site, 2021:** Khan Academy moved its Python 2 server to Go services, one small part of the API after another. They copied the old behaviour as closely as they could and did not try to improve every part. One larger piece could not be split, so it went first to 1% of users. At this point they estimated that 80% of the moving work was done, after more than two years. "moving small numbers of fields at a time and testing with real traffic as we progressed" **For you:** Copy the behaviour first and improve later. Moving to another language and to services is a project for a large team, but the small steps suit every size. https://blog.khanacademy.org/technical-choices-behind-a-successful-rewrite-project/
- **GitHub, a code hosting company, 2015:** GitHub replaced the code that merges branches. It ran old and new code for 1% of requests, always returned the old result, and compared the two. Then it raised the share and fixed differences until none were left. "a majority of mismatches came from the old code timing out whilst the new code succeeded in time" **For you:** A difference is not always a fault of the new code, so look at the causes before you count. This works well for code that only calculates and does not save. https://github.blog/engineering/engineering-principles/move-fast/
- **Joel Spolsky, founder of Fog Creek Software, about the browser company Netscape, 2000:** Netscape rewrote its browser from the beginning instead of changing it in steps. The next beta came almost three years after the last major release, and its market share fell in that time. He names Borland as another company with this mistake. "They did it by making the single worst strategic mistake that any software company can make" **For you:** If you cannot release during the replacement, competitors move and you do not. It is the view of an outside observer and an old case, but the risk is the same for a small product. https://www.joelonsoftware.com/2000/04/06/things-you-should-never-do-part-i/

## Patterns in it
- [Branch by Abstraction](patterns/branch-by-abstraction.md): Put old and new implementations behind one interface, so callers do not know which one runs.
- [Strangler Fig](patterns/strangler-fig.md): Move one slice at a time, such as a resource or call site, and remove each old slice when it is finished.
- [Feature Toggle](patterns/feature-toggle.md): Choose per slice, at run time, whether the new path runs and whether its result is used. These are two separate switches.
- [Parallel Run](patterns/parallel-run.md) (optional): Run both paths on real requests, return the old result, and record differences, errors and time. A failure of the new path must not reach the user. Needed when a wrong answer is costly or hard to notice. It costs double work and a tool for comparing.
- [Dual Write](patterns/dual-write.md) (optional): Required when the module stores data and you need to go back after the switch. Keeps the store that is not yet authoritative up to date.
- [Reconciliation](patterns/reconciliation.md) (optional): Required when the module stores data. Copies old records and checks the new store before it becomes authoritative.
- [Anti-Corruption Layer](patterns/anti-corruption-layer.md) (optional): Translate between the old and new models when their shapes differ, so old concepts do not spread into the new module.
- [Database Backup and Restore](patterns/database-backup.md): A copy taken before the final move of data, so the old state can be restored.

## Related pages
- [Upgrade a major framework version or replace a dead dependency](upgrade-a-framework-or-replace-a-dependency.md)
- [Change a live database schema without stopping the application](zero-downtime-schema-change.md)
- [Add a feature to messy code, or split a huge file, without breaking it](add-a-feature-to-messy-code.md)
- [Add tests to code that nobody understands before changing it](add-tests-to-code-nobody-understands.md)

## How it fits together
Our summary, not evidence.
1. Put one interface in front of the old module and move every caller to it, including scripts and jobs. Change no behaviour.
2. Build the new implementation behind the same interface, for one slice.
3. Switch on parallel running for a small sample. Return the old result. Set a time limit on the new call and catch its errors. If the operation has side effects, such as sending mail, disable them in the new path so they do not happen twice.
4. Record the match rate per slice, with enough detail to explain each mismatch. Count missing results and errors as mismatches. Fix the cause, or write down why the difference is acceptable.
5. If the slice stores data, write to both stores, copy old records, and check the new store. Take a backup, then block old writes during the final copy and check.
6. Switch the slice to use the new result. Record that decision in one shared place that every server reads.
7. Keep comparing for a fixed period with the old path still available. Decide in advance how long going back stays possible. Going back must also correct the shared record of the switch, or a later migration will trust the wrong store.
8. Stop writing to the old store, and make late writes from old servers fail loudly.
9. Delete the old code, its flag, its comparison code and its tables. Then start the next slice.

## What must stay true
- **Every use of the module goes through the one place that makes the choice.** Without branch-by-abstraction, a forgotten caller keeps using the old module after the switch. Users see different answers on different screens, or edits that vanish.
- **A mistake affects one slice only.** Without strangler-fig, everything moves at once. One missed behaviour becomes an outage for all users, and going back undoes all the work.
- **Going back to the old result needs no deploy, for as long as you have promised that it is possible.** Without feature-toggle, users keep getting wrong results until a build and rollout finish.
- **Before the switch, the new path cannot change what a user receives, and its differences are known.** Without parallel-run, users are the first to find differences, as wrong counts or missing items after the switch.
- **When the module stores data, the new store is complete before it is used, and there is only one authoritative store at a time.** Without reconciliation, old records are missing after the switch. Without dual-write, going back hides everything written since the switch.

## Tests worth having
- **New path throws or hangs:** During parallel running, make the new implementation throw, then make it never return. Expect: Users get the old result in normal time. The error is counted for that slice.
- **Sampling after the switch:** Select the new result for a slice while the comparison sample rate is below 100 percent, and send many requests. Expect: Every request uses the new result. Lowering the sample rate must not send requests back to the old path.
- **One of two writes fails:** Make the write to the second store fail, then crash the process between the two writes. Expect: The authoritative store is correct, the difference is recorded, and reconciliation repairs it before the switch.
- **Old server during the switch:** Keep one server on the old version or old mode and send it a write after the switch. Expect: The write fails clearly or reaches the authoritative store. It is never accepted into the abandoned store.
- **Migration runs twice:** Run the final copy again on a system where the new store is already authoritative and has newer records. Expect: It refuses to run. No new record is lost.
- **Trial that was switched off:** Switch a slice to the new store, switch it back, change data in the old store for a while, then run the final migration. Expect: The newest data survives, or the migration stops and asks. It does not silently use the store from the trial.
- **Go back:** Switch a slice to the new path, write data, then switch back within the promised period. Expect: The old path returns correct results, including the new writes. If that is not supported, the tool says so before the switch.

## grafana/grafana
Grafana's dashboard and observability platform. The example moves resources such as playlists, folders and dashboards from separate SQL tables to one "unified storage" layer. License: AGPL-3.0-only.

**Limits of this example:** At the pinned commit, dual writing is a rehearsal and not a guarantee. In the tolerant mode, new-store errors are only logged and counted, and the old result is returned. Contents are not compared on each request; an earlier comparison was removed. Completeness comes from a later locked copy with count checks, where rejected items do not fail the migration. After the switch, writes go only to the new store, so going back loses later changes. Once the migration log records success, each server keeps the new store as its choice and the configured mode is ignored, so there is no quick switch back. A setting can turn off the table locks and the renaming, which its authors call safe only when a single server writes.

**Code and documents:**
- One factory returns the old store, the new store or both behind the same interface, for each resource. Only the "both" case checks the mode again on each request. https://github.com/grafana/grafana/blob/c1dd62687c58/pkg/storage/legacysql/dualwrite/storage_service.go#L49-L77
- The old result is returned while the new read runs in the background with its own time limit and error count. https://github.com/grafana/grafana/blob/c1dd62687c58/pkg/storage/legacysql/dualwrite/dualwriter.go#L61-L99
- A recorded successful migration selects the new store and overrides the setting. Without a record, or if the log cannot be read, the setting decides, and it can also select the new store. https://github.com/grafana/grafana/blob/c1dd62687c58/pkg/storage/unified/migrations/status_reader.go#L100-L154
- Old tables are locked, copied and checked, then renamed, so old servers cannot write to them. Both the locks and the renaming can be disabled. https://github.com/grafana/grafana/blob/c1dd62687c58/pkg/storage/unified/migrations/resource_migration.go#L148-L194
- The guard that skips the copy when an earlier version already moved the data. It covers only folders and dashboards. https://github.com/grafana/grafana/blob/c1dd62687c58/pkg/storage/unified/migrations/resource_migration.go#L97-L117

**What the authors wrote** (the part after the quote is our reading):
- 2024-04-04 (commit): "Set up skeleton dual writers for each mode" The first design had a separate writer for each numbered stage, so each stage could behave differently. https://github.com/grafana/grafana/commit/2232fe033b57
- 2024-11-06 (pull request, merged): "Downgrades should happen only for stop the bleeding situations." Nothing copied new-store data back to the old store, so the authors allowed going back but stated that data would be lost. https://github.com/grafana/grafana/pull/95968
- 2026-02-09 (pull request, merged): "we can finally remove the entire legacy playlist service and depend on unified storage only moving forward" Playlists, a small resource, reached the last step while larger ones were still moving. We read this as the benefit of working slice by slice. https://github.com/grafana/grafana/pull/117655
- 2026-03-10 (pull request, merged): "Simplifies modes to only 0,1, and 5" The authors say the other stages behaved the same as these. After two years, only old, both and new remained useful. https://github.com/grafana/grafana/pull/119908
- 2026-04-16 (pull request, merged): "We were re-running migrations after an instance was already migrated to unistore via git sync." Some installations had reached the new store by another route, which the migration did not recognise. The guard was added because the repeat copy could delete or revert dashboards. https://github.com/grafana/grafana/pull/122866
- 2026-05-05 (pull request, merged): "users have no signal that anything is wrong" The guard caused the opposite problem. Some users had tried the new store, switched it off and kept working in the old one. The migration trusted the old mark and skipped the copy, so their dashboards went back to the state of the trial. The authors added a warning but no automatic choice, because a wrong guess would delete data. https://github.com/grafana/grafana/pull/124116

## getsentry/sentry
Sentry's error tracking platform. The example is the shared comparison tool used to move event queries from the existing Snuba queries to a newer store called EAP, one call site at a time. License: FSL-1.1-ALv2.

**Limits of this example:** It covers reads only. The new call runs in the same request, one after the other, so it adds delay, and the tool does not catch its errors; the call site must. The use-new-result setting takes effect only on requests that are also chosen for comparison, so a sample rate below 100 percent sends the others to the old path. There is no shared interface in front of the two paths; each call site contains the branch. In the linked call site, new-store errors are caught and give fewer rows, and the "reasonable match" test accepts missing rows. A failed new query can therefore count as a reasonable match; only separate exact-match and empty-result labels show it.

**Code and documents:**
- The intended order of work, from first comparison to deleting the old branch. https://github.com/getsentry/sentry/blob/3f59f736a653/src/sentry/utils/rollout.py#L41-L52
- Two separate decisions. One is whether to run the new path, with a blocklist and sampling; the other is whether to use its result. https://github.com/getsentry/sentry/blob/3f59f736a653/src/sentry/utils/rollout.py#L302-L352
- Once both results exist, they are compared, and the allowlist alone decides which one is returned. The match metric itself is sampled by default. https://github.com/getsentry/sentry/blob/3f59f736a653/src/sentry/utils/rollout.py#L503-L516
- A real call site. It gets the old result first and defines what counts as close enough. Here the new result may be a subset of the old one. https://github.com/getsentry/sentry/blob/3f59f736a653/src/sentry/issues/escalating/escalating.py#L94-L118

**What the authors wrote** (the part after the quote is our reading):
- 2025-12-12 (pull request, merged): "Once you know that callsites are correct(-enough, if you choose), you can migrate them" The tool was generalised from one migration. The wording accepts that two real systems may never match exactly. https://github.com/getsentry/sentry/pull/104888
- 2026-01-27 (pull request, merged): "limit the percentage of requests that perform double-reads during EAP migration" Running both paths adds delay on busy call sites, so sampling was added about six weeks after the first version. The authors give no measurement. https://github.com/getsentry/sentry/pull/107115
- 2026-04-09 (pull request, merged): "to help account for race conditions of when events are actually persisted to either storage layer" Some differences came from timing and not from wrong logic. The authors relaxed this one call site. In the pinned code the limit is only an upper one, so a new count far below the old count still passes. https://github.com/getsentry/sentry/pull/112589
- 2026-08-25 (pull request, merged): "Sometimes a branch will error out before we get to complete the comparison" Requests on which the new path failed were not in the match rate, so the rate alone could look better than reality. The tool now offers an error metric, which each call site must call. https://github.com/getsentry/sentry/pull/122659

## Lessons
- Keep "run the new path" and "use the new result" as separate switches, and check how they interact. In Sentry's tool the second depends on the first.
- Define an acceptable match per call site and write down why. Exact equality is often impossible between two live stores.
- Count errors of the new path separately, or failed comparisons disappear from the match rate. A tolerant match rule can even count an empty result as a success, as in Sentry's linked call site.
- Write successes alone do not prove that a store is complete. Grafana finishes with a locked copy and a count check before the new store takes over.
- Record the switch where every server can read it, and make the final copy refuse to run twice. Grafana's migration could delete dashboards when it did not recognise an earlier switch, and later showed old ones when it trusted the mark of an abandoned trial.
- Decide early whether going back keeps new data. Grafana allowed going back but accepted data loss.
- Use few stages. Grafana started with a writer per mode and ended with old, both and new.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/replace-a-legacy-module-gradually/
