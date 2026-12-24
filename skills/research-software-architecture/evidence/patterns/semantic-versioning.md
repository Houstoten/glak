# Semantic Versioning

Give each release of a library a number in three parts that tells users whether an update may break their code.

Also called: SemVer, Major.Minor.Patch, Version Numbers of a Library, Breaking Change Version Bump, Package Versioning

## Seen in these pages
- [Give an AI agent your knowledge or tools](../give-an-ai-agent-knowledge-and-tools.md): Tells users whether a change can break them.
- [Let other people extend your product without breaking it](../extend-a-product-with-plugins.md): Tells plugin authors which versions of the product their plugin fits.
- [Keep players in sync in a multiplayer game](../keep-players-in-sync.md): Compares the protocol and content versions before a player joins. For lockstep and rollback the whole rules code must match.
- [Upgrade a major framework version or replace a dead dependency](../upgrade-a-framework-or-replace-a-dependency.md): Shows where breaking changes are expected. The page goes through one major version at a time.

## In a real project: eslint/eslint
ESLint, a tool that checks JavaScript code for problems.

- What it does: It follows semantic versioning and adds its own written list of cases. The list is needed because a correct repair can report new errors and stop a user's build.
- Limits: A minor version may break a build, which is looser than many users expect. The project therefore advises accepting only patch updates automatically.
- Which change is patch, minor or major, what counts as the public interface, and the advice to use the tilde. https://github.com/eslint/eslint/blob/ba07225babaf/README.md#L180-L211
- 2016-05-23 (issue): "that made it obvious when something should be a breaking change or not" The authors looked at the written policy of a similar tool and wanted the same. The number alone did not settle such questions. https://github.com/eslint/eslint/issues/6244
- 2026-07-03 (pull request, merged): "include other kinds of bug fixes that result in more linting errors" Ten years later the list was made clearer. A policy needs updates when new cases appear. https://github.com/eslint/eslint/pull/21048

## Problem
A program uses many libraries, and each one publishes new versions. Without a common rule, a small-looking update can remove a function, and an important security repair looks as risky as a redesign. Users then either never update or are surprised.

## How it works
First say what the public interface is, for example the exported functions, command-line options and configuration. Then number each release MAJOR.MINOR.PATCH. Raise PATCH for a repair that keeps the interface, MINOR for an addition that keeps old uses working, and MAJOR for a change that can break users. Smaller parts go back to zero. A published version is never changed; a repair is a new version. Package managers use these numbers. In npm, ^1.4.0 accepts later 1.x versions and ~1.4.0 accepts only later 1.4.x versions.

## Fits when
- You publish a library, command-line tool, plugin interface or shared module that others install
- Teams in one company use each other's packages at their own speed

## Leave it out when
- A website or service that you deploy yourself. A commit id or date is enough, because nobody chooses a version
- All code is in one repository and changes together; a shared version brings only work
- You change a web API; use api-versioning, because clients cannot stay on an old release you no longer run

## Costs
- The number depends on human judgement and is sometimes wrong
- Nothing is promised for versions that begin with 0
- It says nothing about how large or good a change is

## Instead of it
- [API Versioning](api-versioning.md): For a web API that you run, clients choose a version in the request. Package numbers do not help them.

## Often used together in the pages
[Plugin Architecture](plugin-architecture.md), [Agent Evaluation](agent-evaluation.md), [Context Engineering](context-engineering.md), [Model Context Protocol](model-context-protocol.md), [Tool Use (Function Calling)](tool-use.md), [Least Privilege](least-privilege.md)
