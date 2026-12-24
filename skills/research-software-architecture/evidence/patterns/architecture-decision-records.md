# Architecture Decision Records

Write each important technical decision, with its reason and results, in a short numbered file next to the code, so that later readers know why it was made.

Also called: ADR, ADRs, Architectural Decision Record, Decision Log, Decision Record, Design Decision Document

## Seen in these pages
- [Adopt a language, framework or library, or write it yourself](../adopt-a-framework-or-library.md): Records which library is the standard for a need and why, so that teams do not each add their own.
- [Choose a ready-made model, adapt an open one, or train your own](../choose-a-model-or-train-your-own.md): Records the test results, prices with their date, licences, and what would make you decide again.
- [Decide which part of the code may use which other part](../limit-what-parts-may-import.md): Open edX wrote its rule for calls between apps, and the reason, as a decision record in the repository.

## In a real project: backstage/backstage
Backstage, a framework for internal developer portals, first made at Spotify.

- What it does: Numbered records in the main repository, added by pull request from a template. A replaced record stays and links to the new one.
- Limits: A number is given only near the end of the review, which avoids two proposals with the same number. A small team can number the file at the start.
- The rules for adding and replacing a record. https://github.com/backstage/backstage/blob/c0844327254f/docs/architecture-decisions/index.md#L12-L37
- An old decision that still tells its reason and points to its replacement. https://github.com/backstage/backstage/blob/c0844327254f/docs/architecture-decisions/adr013-use-node-fetch.md#L7-L18
- 2024-11-29 (pull request, merged): "Now that node 20 is the minimum, we should move to using the native (undici) fetch in the backend." The situation behind record 13 had changed, so record 14 replaced it. The pull request added the new file and marked the old one. https://github.com/backstage/backstage/pull/27925

## Problem
The code shows what was built, not why. A new person, or a coding agent, sees an unusual choice and either keeps it without understanding or changes it and brings an old problem back. The reasons are in chats and in the heads of people who have left, and the team repeats the same discussion.

## How it works
For each decision that is costly to change, write one short text file, usually one or two pages of Markdown, in the same repository. The common format has a title, a status, the context (the situation and limits), the decision, and the consequences, both good and bad. Many teams add the options they rejected. The file is reviewed like code, in a pull request. An accepted record is not rewritten when the team changes its mind. A new record is added, and the old one is marked as "superseded", with links in both directions. The files together are a history of the system.

## Fits when
- Choosing a database, a framework, a main library, an API style, a service border or a rule for all code
- Several people or agents work on the same code over months

## Leave it out when
- The choice is small or easy to reverse; a good commit message, pull request text or code comment is enough
- The question is still open and needs a long design; write a design document first, then record the result
- A short experiment that will be thrown away

## Costs
- Records that nobody links or reads are wasted work
- A record can say one thing while the code does another
- It can become a slow approval step if every small choice needs one

## Often used together in the pages
[Adapter](adapter.md), [Architecture Fitness Function](architecture-fitness-function.md), [Branch by Abstraction](branch-by-abstraction.md), [Agent Evaluation](agent-evaluation.md), [Dataset Tiering](dataset-tiering.md), [Knowledge Distillation](distillation.md)
