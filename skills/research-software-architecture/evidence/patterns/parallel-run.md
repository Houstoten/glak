# Parallel Run

Run a new implementation on real requests beside the old one, return only the old result, and record how the two differ.

Also called: Shadow Traffic, Shadow Testing, Shadow Deployment, Traffic Mirroring

## Seen in these pages
- [Add tests to code that nobody understands before changing it](../add-tests-to-code-nobody-understands.md): Compares old and new code on real requests when stored inputs are not varied enough. The user still gets the old result. Actions such as payments or emails must not run twice.
- [Replace a legacy module without a big-bang switch](../replace-a-legacy-module-gradually.md): Run both paths on real requests, return the old result, and record differences, errors and time. A failure of the new path must not reach the user. Needed when a wrong answer is costly or hard to notice. It costs double work and a tool for comparing.

## Problem
A rewrite must behave like a system whose real behaviour nobody fully knows. Tests cover the cases that people thought of, not the strange data and request patterns of production. A canary-deployment shows errors and slowness, but users receive its wrong answers, and a wrong answer with status 200 raises no alarm.

## How it works
For a sample of real requests, run both implementations. The user gets the old result, in normal time, whatever the new one does. Compare the outcomes, and record matches, mismatches, failures and skipped comparisons for each slice. Fix or explain every kind of mismatch, then let the new result be used. "Run the new path" and "use the new result" are two separate decisions. There are two forms. In-process comparison calls both functions in the application and compares values. Shadow traffic copies requests at a proxy to a second deployment.

## Fits when
- Replacing an algorithm, query engine, store or service that should give the same results
- Wrong answers are costly or hard to notice, as in permissions, prices or billing

## Leave it out when
- The behaviour is meant to change; use canary-deployment or an experiment
- The operation has effects that cannot be isolated, such as sending mail or charging a card
- Traffic is too low to cover the cases; replay recorded requests in a test
- The change is small and well tested; release it behind a feature-toggle

## Costs
- Double work costs money and can overload shared databases
- Operations with side effects need isolation, which is often the hardest part
- Copied requests contain personal data and live credentials, so logs and the shadow system need the same protection

## Instead of it
- [Canary Deployment](canary-deployment.md): You want to see how the new version behaves with a few real users.

## Needs
- [Idempotent Operations](idempotent-operations.md): The second run must not repeat outside effects.

## Often used together in the pages
[Branch by Abstraction](branch-by-abstraction.md), [Adapter](adapter.md), [Dependency Injection](dependency-injection.md), [Strangler Fig](strangler-fig.md), [Database Backup and Restore](database-backup.md), [Dual Write](dual-write.md)
