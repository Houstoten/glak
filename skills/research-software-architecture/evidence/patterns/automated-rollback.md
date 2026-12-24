# Automated Rollback

Let the deployment system notice that a new version is unhealthy and return to the last good version by itself, without waiting for a person.

Also called: Auto Rollback, Rollback on Failure, Deployment Circuit Breaker, Roll Back a Bad Deploy, helm --atomic

## Seen in these pages
- [Build and release software through a fast and safe pipeline](../build-a-deploy-pipeline.md): Does by itself what the page describes as deploying the previous digest again after a failed check.
- [Run models on your own or rented GPUs](../run-models-on-your-own-gpus.md): Returns to the last good version when errors, speed or test answers get worse.
- [Change a live database schema without stopping the application](../zero-downtime-schema-change.md): Is safe only if the old code can still work with the changed database.

## In a real project: tuist/tuist
Tuist, a build and test service for app developers. Its server runs on Kubernetes.

- What it does: Helm, a tool that installs a group of Kubernetes parts as one release, waits until all of them are ready. If one is not ready in time, it puts the previous release back.
- Limits: The release has many parts and a limit of 60 minutes, so a rollback is slow. The database change that ran before it is not taken back.
- The option --atomic turns on the automatic return. Newer Helm documentation calls it --rollback-on-failure. https://github.com/tuist/tuist/blob/dbe6bc432497/.github/workflows/server-deployment.yml#L2755-L2763
- A trial run on the server comes first, because a rollback also removes good changes and leaves the new database. https://github.com/tuist/tuist/blob/dbe6bc432497/.github/workflows/server-deployment.yml#L2520-L2528
- 2026-09-03 (pull request, merged): "reverted the server Deployment carrying the signup fix that was the whole point of the deploy, so a live incident stayed live" One refused network rule took back everything, also a repair made by hand. The team kept the rollback and added the trial run. https://github.com/tuist/tuist/pull/12839
- 2026-10-16 (pull request, merged): "one NotReady processor holds every server deploy for 60 minutes and then rolls the whole release back" A part that can fail alone got its own release. Keep the group that is rolled back together small. https://github.com/tuist/tuist/pull/14270

## Problem
A new version does not start, or starts and returns errors. Until somebody notices, finds the right command and dares to use it, users are affected or the release hangs halfway. At night this takes longer.

## How it works
Before the release, write down what a good version looks like. The simplest signs are that the new copies start and pass their health check in a set time. Stronger signs are the error rate and response time during some minutes after the switch, called the bake time. The deployment tool watches these signs. If one fails, it stops, puts the last version that finished well back in place, marks the release as failed and tells the team. This works only if the old version can still run, so its image is kept and the database works with both versions.

## Fits when
- Releases happen often or without a person watching
- Old and new versions can run on the same database
- The health check fails when the program is really unusable

## Leave it out when
- Releases are rare and watched. A practised command or button that deploys the previous version is enough
- The fault is in one new feature; turn it off with feature-toggle, which is faster
- The release changed data in a way the old version cannot read; repair forward instead

## Costs
- It returns the program, not the data. Database changes, sent messages and outside calls stay
- If many parts are one release, one broken part takes back all the others
- A wrong signal can block all releases, including an urgent repair

## Instead of it
- [Feature Toggle](feature-toggle.md): If only one new feature is bad, turning it off is faster and leaves the rest of the release in place.

## Needs
- [Health Check](health-check.md): The tool needs a sign that the new version works. Without one, it can only see that the process started.

## Often used together in the pages
[Expand-Contract Migration](expand-contract-migration.md), [Canary Deployment](canary-deployment.md), [Feature Toggle](feature-toggle.md), [Health Check](health-check.md), [Idempotent Operations](idempotent-operations.md), [Fan-Out / Fan-In](fan-out-fan-in.md)
