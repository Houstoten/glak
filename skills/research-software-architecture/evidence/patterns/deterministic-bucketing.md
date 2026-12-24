# Deterministic Bucketing

Put each user or account into a fixed numbered bucket by hashing a stable id with the flag's name, so that a percentage always selects the same ones and a higher percentage only adds more.

Also called: Percentage Rollout, Sticky Percentage Rollout, Hash-Based Assignment, Hash and Partition

## Seen in these pages
- [Build a dataset for training or fine-tuning a model, and know when it is good enough](../build-a-dataset-for-training-a-model.md): Chooses the split from a hash of the group id, so a group stays there when rows are added. A saved list of ids also works.
- [Roll out features gradually](../roll-out-features-gradually.md): Hashes the flag name and a stable id into a fixed bucket, and compares the bucket with the percentage.

## Problem
A rollout to 10 percent needs a rule for who is in it. A random choice on each request makes a feature appear and disappear for the same person. Storing a choice for every user needs a lookup on every check. Using the id itself, for example its last two digits, selects the same people first for every feature.

## How it works
Join a salt, normally the flag's name, with the id, hash the result with a specified function, and reduce it to a bucket from 0 to N - 1. The unit is in when its bucket is below percentage x N / 100. The bucket never depends on the percentage, so raising it only adds units and lowering it removes the last ones added. Every server and language gets the same answer without shared storage. A different salt gives an independent order. Three choices fix the result: the id, the salt and the algorithm. Changing any of them moves almost everyone, so treat them as stored data.

## Fits when
- Percentage rollouts, A/B tests and sticky canary routing
- Several services or languages must agree on the same choice

## Leave it out when
- There are few units; use an explicit list of accounts
- The choice must survive a change of weights, rules or id; store the assignment
- Requests have no lasting identity and mixed answers are harmless; a random choice is enough
- The choice protects access or money; use a permission check, because users can often change a device id

## Costs
- A mistake in id, salt or algorithm is hard to repair without moving users
- The share is exact only on average, not for few or very unequal units
- It cannot remember earlier choices when the rules or weights change

## Instead of it
- [Feature Toggle](feature-toggle.md): Everybody, or a named group, gets it at once.
- [Seeded Randomness](seeded-randomness.md): Take all random choices from generators that start from a recorded number, the seed, so that a run can be repeated exactly while different seeds still give variety.

## Often used together in the pages
[Human-in-the-Loop (Approval Gate)](human-in-the-loop.md), [LLM as Judge](llm-as-judge.md), [Synthetic Data Generation](synthetic-data-generation.md), [Checkpointing](checkpointing.md), [Reconciliation](reconciliation.md), [Input Validation](input-validation.md)
