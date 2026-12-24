# Least Privilege

Give each person, program and token only the rights needed for its task, for as short a time as needed, so a mistake or a stolen login does little harm.

Also called: Principle of Least Privilege, PoLP, Minimum Permissions, Read-Only by Default, Scoped Permissions

## Seen in these pages
- [Give an AI agent your knowledge or tools](../give-an-ai-agent-knowledge-and-tools.md): Gives a tool or server only the rights of the current user, and read access unless it must write.
- [Share one database, or let each part own its data](../share-a-database-or-own-the-data.md): Gives each part a login that can reach only its own tables.
- [Back up data and prove that you can restore it](../back-up-and-prove-you-can-restore.md): Gives the application and the backup job only the rights they need, so neither can delete old backups.
- [Build and release software through a fast and safe pipeline](../build-a-deploy-pipeline.md): Jobs start without rights and get only what they need, and jobs for pull requests can only read.
- [Let an AI agent run commands and change files without losing control](../let-an-ai-agent-use-tools-safely.md): The agent gets a few narrow tools instead of a shell with all rights of the user.
- [Keep hidden instructions in outside text from causing harm or leaking data](../limit-prompt-injection-and-data-leaks.md): Gives the model only the data and tools that this task and this user need. This limit still holds when the model is fooled.
- [Organize infrastructure code for several environments](../organize-infrastructure-code.md): Gives the plan only reading rights, and the apply step only the rights for its own part.
- [Show who changed what, and undo it](../show-who-changed-what-and-undo-it.md): Takes the right to change or delete entries from the application's login. Needed when the history must serve as proof.

## In a real project: mastodon/mastodon
Social network server that people host themselves.

- What it does: The service files for Linux run the web process as its own user, without special system rights. The file system is read-only except for the application folder.
- Limits: The process can still write to its whole application folder and open network connections. These rules cover only the operating system, not the rights in the database.
- No capabilities (special system rights), no way to gain new ones, and a read-only system. https://github.com/mastodon/mastodon/blob/aa681189f3ef/dist/mastodon-web.service#L19-L26
- Groups of system calls are blocked, and one folder is opened for writing. https://github.com/mastodon/mastodon/blob/aa681189f3ef/dist/mastodon-web.service#L46-L50
- 2021-12-22 (pull request, merged): "will prevent `Read Only File System` errors when Mastodon is not installed into the standard path" Some installations met errors after the limits were added. Name the needed exception where people will look for it. https://github.com/mastodon/mastodon/pull/17178

## In a real project: django/django
Django, a Python web framework.

- What it does: The token that GitHub gives to each build can only read the repository, unless a workflow asks for more.
- Limits: This limits the token only. It does not limit what the test code can do on the build machine.
- One setting at the top applies to all jobs in the file. https://github.com/django/django/blob/bb4be85f88aa/.github/workflows/linters.yml#L17-L18
- 2022-08-04 (commit): "Restricted permissions for GitHub tokens." Six workflow files were changed together. The message gives no reason. https://github.com/django/django/commit/5f760025004b

## Problem
It is easy to run everything with administrator rights, because nothing is refused. Then one leaked build token can change production, a bug in a web page can delete every table, and nobody knows which rights are really used. Rights are added in a hurry and seldom removed.

## How it works
Start with no rights and add those that a task needs. Give each program its own identity, so its rights can differ from those of others. Limit three things: the actions (read, not write), the objects (one bucket, one table, one repository) and the time (tokens that expire, admin rights for one hour). Let the platform enforce it, for example with database roles, cloud policies, token scopes and operating system limits, so a bug in your code cannot go around it. Keep the rights as code, next to the thing that uses them, so a review sees each new one.

## Fits when
- Build pipelines, cloud roles, database users, API tokens and agents that run commands
- Third-party code or people outside the team get access

## Leave it out when
- A test project on one machine without real data; use the ready-made read-only or editor role and separate accounts for production first
- Splitting rights further inside one program that holds all of them anyway; separate the programs first

## Costs
- Work is needed to find the needed rights and to change them when the program changes
- Rules that are too tight lead people to ask for administrator rights again

## Often used together in the pages
[Secrets Management](secrets-management.md), [Audit Log](audit-log.md), [Model Context Protocol](model-context-protocol.md), [Tool Use (Function Calling)](tool-use.md), [Change Data Capture (CDC)](change-data-capture.md), [Expand-Contract Migration](expand-contract-migration.md)
