# Manage settings for development, test and production

Run the same build in every environment with different settings. Find a wrong or missing setting before it reaches users, and know where each value comes from, who may change it and when it can be removed.

## In short

**Usual way:** The usual way is one build, with environment variables for the values that differ, and a local file that is not committed. Popular frameworks support this directly, so we are fairly sure of it. Checking all settings at start is good and cheap, but often missing in practice; that last point is our experience, not a measured fact. You need settings in a database only when somebody must change them while the application runs.

**Simpler option:** Read all environment variables in one file, check their types at start, and stop with a list of problems if something is wrong. Pass the resulting object to the rest of the code. Commit an example file with safe local values. Change a setting by deploying again.

**Too much when:** There is one environment and a few settings. One small file that reads and checks them is enough. The value is the same everywhere and changes only with the code. Make it a constant.

**Traps:**
- **The application does not take traffic with a missing or invalid required setting.** Without fail-open-or-closed, the deploy looks successful, and the first customer who uploads a file finds that the bucket name is missing.
- **When a setting is ignored or replaced by a default, the operator can see it.** Without fail-open-or-closed, a space at the end of a value makes the application use its default. The operator believes the opposite option is active.
- **The same build runs in test and production.** Without twelve-factor-config, production gets a separate build that was never tested.
- **A run-time change reaches every process within a known time, including processes started later.** Without publish-subscribe or a regular read, half of the servers use the old limit, and users see different behaviour on each request.

**Try first:** For each required setting, start with it missing, empty, of the wrong type and out of range. Expect: The process stops before taking traffic and names every wrong setting. No secret value is printed.

**Sources:**
- The Twelve-Factor App, config: "The twelve-factor app stores config in environment variables" https://12factor.net/config
- Transloadit, a service that processes uploaded files, 2018: New environment variables for production named machine images and security groups that did not exist. Tests passed, because the values were different in development and staging. The system could not start new servers and ran on one machine per region for a time. Full capacity came back about an hour after the first alert. https://transloadit.com/blog/2018/12/december-6-outage-post-mortem/
- langfuse/langfuse: The worker checks types first and then combinations. An error is thrown when the settings are loaded. https://github.com/langfuse/langfuse/blob/4d9327a1013c/worker/src/env.ts#L955-L967
- n8n-io/n8n: Blank numbers count as not set, because they would become zero. Other bad values cause a warning and the default is used. https://github.com/n8n-io/n8n/blob/91a7bacd9065/packages/@n8n/config/src/decorators.ts#L79-L105
- discourse/discourse: Each stored setting is declared in a file with a default, limits, a check and a mark for secrets. https://github.com/discourse/discourse/blob/ed0266b1db6b/config/site_settings.yml#L1-L12

## Fits when
- The same application runs in development, test and production, or customers host it themselves.
- Settings are read in many places, and nobody knows which ones exist or still matter.
- Some values must change while the application is running, such as a limit during an incident.

## Too much when
- There is one environment and a few settings. One small file that reads and checks them is enough.
- The value is the same everywhere and changes only with the code. Make it a constant.
- You want a central configuration service only to share a few values. It adds something that can fail at start.

## Simpler option
Read all environment variables in one file, check their types at start, and stop with a list of problems if something is wrong. Pass the resulting object to the rest of the code. Commit an example file with safe local values. Change a setting by deploying again.

## What most teams do
The usual way is one build, with environment variables for the values that differ, and a local file that is not committed. Popular frameworks support this directly, so we are fairly sure of it. Checking all settings at start is good and cheap, but often missing in practice; that last point is our experience, not a measured fact. You need settings in a database only when somebody must change them while the application runs.

**The examples below:** Langfuse is closest to the usual way. n8n has hundreds of settings and Discourse a settings page because other people install and run them. PostHog is moving fixed values back to the environment.
- The Twelve-Factor App, config (guide): "The twelve-factor app stores config in environment variables" A well-known guide that made environment variables the common choice for settings that differ between deploys. https://12factor.net/config
- Spring Boot reference, externalized configuration (official docs): "Spring Boot lets you externalize your configuration so that you can work with the same application code in different environments." A widely used framework supports the same code with different outside settings by default. https://docs.spring.io/spring-boot/reference/features/external-config.html
- Next.js documentation, environment variables (official docs): "Next.js comes with built-in support for environment variables" The framework loads local environment files and warns against committing them. https://nextjs.org/docs/app/guides/environment-variables

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Transloadit, a service that processes uploaded files, 2018:** New environment variables for production named machine images and security groups that did not exist. Tests passed, because the values were different in development and staging. The system could not start new servers and ran on one machine per region for a time. Full capacity came back about an hour after the first alert. "they weren’t testing for it because the staging environment differs from the production environment" **For you:** A check of the format is not enough: before traffic moves, test with the production values that the things they name really exist. https://transloadit.com/blog/2018/12/december-6-outage-post-mortem/
- **Damien Mathieu, a developer at Heroku, a hosting service, 2020:** Setting a value and sending it to the servers were two separate steps. The new code went out without the new value, and users got 401 errors. The team decided to make one step of changing settings and deploying. "I set the new configuration variable in production, but didn’t apply it to the instances" **For you:** Deliver settings and code in one step, or stop the deploy when the servers do not have the newest settings. https://www.heroku.com/blog/how-i-broke-git-push-heroku-main/
- **Be My Eyes, an app that connects blind people with volunteers, 2025:** The wrong value was rolled out at 11:14 UTC, and calls and chat stopped working. The rollback was complete at 11:18 UTC. The team said it would add a check of such values before each rollout. "An incorrectly formatted environment variable in our production environment caused application errors and degraded service availability." **For you:** Check the format of every setting before the rollout, and keep a fast way back, which made this outage short. https://support.bemyeyes.com/hc/en-us/articles/35895614277137-Service-incident-2025-06-04-Call-and-chat-features-unavailable

Not found: A report by a team that moved settings into a database or a configuration service and regretted it.

## Patterns in it
- [Twelve-Factor Config](patterns/twelve-factor-config.md): Keeps values that differ between environments outside the code, so one build runs everywhere.
- [Fail Open or Fail Closed](patterns/fail-open-or-closed.md): Decides for each setting whether a bad value stops the start or uses a safe default.
- [Expand-Contract Migration](patterns/expand-contract-migration.md): Renames or removes a setting in steps, so old and new versions of the application both work during a deploy.
- [Secrets Management](patterns/secrets-management.md): Keeps passwords and keys apart from ordinary settings, with their own access rights.
- [Feature Toggle](patterns/feature-toggle.md) (optional): Turns behaviour on for some users and has an end date. It is a different thing from a setting of the installation.
- [Publish-Subscribe](patterns/publish-subscribe.md) (optional): Tells every running process that a stored setting changed, so it can read the value again.
- [Audit Log](patterns/audit-log.md) (optional): Records who changed a run-time setting, when, and the old and new value. Leave out the value of secrets.
- [GitOps](patterns/gitops.md) (optional): Keeps the settings of each environment in a repository, so changes are reviewed and can be undone.

## Related pages
- [Roll out features gradually](roll-out-features-gradually.md)
- [Store secrets outside the code and change them without downtime](store-and-rotate-secrets.md)
- [Let an AI agent run commands and change files without losing control](let-an-ai-agent-use-tools-safely.md)
- [Keep hidden instructions in outside text from causing harm or leaking data](limit-prompt-injection-and-data-leaks.md)

## How it fits together
Our summary, not evidence.
1. Sort each value. The same everywhere means code. Different for each installation means environment. Changed by an administrator while running means database. Different for some users means a feature switch. Sensitive means a secret store.
2. Read settings in one place. Give each a name, type, unit, allowed range, default, description and owner. Do not read the environment directly elsewhere.
3. Check everything at start, before taking traffic. Report all problems together, with the setting name but not a secret value. Also check combinations, such as a storage mode that needs a bucket name. A value can have the right form and still name something that does not exist, so test the important ones with a harmless call, such as opening the storage bucket.
4. Environment variables are text. Decide how to read true and false, empty text, quotes, spaces and lists. The text false counts as true in many languages if you only test whether it is empty.
5. Choose defaults for the person who sets nothing. A default may be convenient in development, but in production it must not weaken security, lose data or cost money. Require the value when there is no safe default.
6. Name behaviour, not environments. A setting such as send real email is clearer than checking whether the environment is production, and it can be tested anywhere.
7. Build once and give the same result different settings. Values placed in browser code during the build cannot change later and are public.
8. Write down one order of priority, for example environment, then database, then default. Show administrators the value in use, where it came from, and whether the environment blocks editing. For a secret, show only whether it is set.
9. For run-time settings, check the value when it is saved, record the change, inform all processes, and also read again at intervals in case a message is lost. Keep the last good value if the database is unavailable. Use one consistent copy for one request.
10. Compare environments by setting name before each release. Differences should be intended and explained. Test with production-like settings, but never with production data stores or real customer messages.
11. Release configuration changes like code: review, one environment or a few servers first, a check of the result, and a way back. Add the new setting everywhere before the code that requires it.
12. To rename a setting, accept both names, warn about the old one, then remove it in an announced version. After removal, tell people who still set it. Search regularly for settings that no code reads.

## What must stay true
- **The application does not take traffic with a missing or invalid required setting.** Without fail-open-or-closed, the deploy looks successful, and the first customer who uploads a file finds that the bucket name is missing.
- **When a setting is ignored or replaced by a default, the operator can see it.** Without fail-open-or-closed, a space at the end of a value makes the application use its default. The operator believes the opposite option is active.
- **The same build runs in test and production.** Without twelve-factor-config, production gets a separate build that was never tested.
- **A run-time change reaches every process within a known time, including processes started later.** Without publish-subscribe or a regular read, half of the servers use the old limit, and users see different behaviour on each request.
- **Code and settings can be deployed or rolled back one step at a time.** Without expand-contract-migration, a renamed setting makes the previous version fail to start, so the rollback fails too.
- **A test environment cannot reach production data or send to real customers by mistake.** Without secrets-management and separate credentials, one copied address is enough for a test job to delete production rows.

## Tests worth having
- **Bad values at start:** For each required setting, start with it missing, empty, of the wrong type and out of range. Expect: The process stops before taking traffic and names every wrong setting. No secret value is printed.
- **Text formats:** Set a true or false setting to TRUE, 1, false, empty text, a quoted value and a value with a new line at the end. Expect: Each has the documented meaning or a clear error. None silently gives the opposite.
- **Conflicting settings:** Choose each mode without the settings it needs. Expect: The start fails with a message that names both settings.
- **No settings:** Start in production mode with only the required values. Expect: Debug pages, open access and test accounts are off.
- **Change while running:** Change a stored setting with several processes running, drop the change message for one, and restart another. Expect: All use the new value within the promised time.
- **Rollback:** Deploy the version with a renamed setting, then return to the previous version without changing the settings. Expect: Both versions start.
- **Compare environments:** Remove one setting from the test environment and run the comparison. Expect: The release check reports the missing name.

## langfuse/langfuse
Langfuse, a web application and worker for tracing AI applications. Customers can host it themselves. License: MIT outside the enterprise directories.

**Limits of this example:** The web application and the worker have separate lists of settings, so a shared value can differ between them. Checking is skipped during the image build, because real values are not present then. We read the code and did not run it.

**Code and documents:**
- The worker checks types first and then combinations. An error is thrown when the settings are loaded. https://github.com/langfuse/langfuse/blob/4d9327a1013c/worker/src/env.ts#L955-L967
- Settings that are valid alone but dangerous together are refused, with a reason in the message. https://github.com/langfuse/langfuse/blob/4d9327a1013c/worker/src/env.ts#L910-L937
- The session secret is required in production and optional in development. https://github.com/langfuse/langfuse/blob/4d9327a1013c/web/src/env.mjs#L49-L52

**What the authors wrote** (the part after the quote is our reading):
- 2025-07-31 (pull request, merged): "Langfuse fails to validate the env var LANGFUSE_INIT_PROJECT_RETENTION when configured" The check expected a number, but environment values are always text. The rule needed a conversion, and until then a correct value prevented the start. Test the rules with text input. https://github.com/langfuse/langfuse/pull/8103
- 2026-09-17 (pull request, merged): "An empty value is easy to hit by accident" A missing password became the text "undefined" and was sent to the server. The effect was only extra log messages, but it shows why empty and missing need one clear meaning. https://github.com/langfuse/langfuse/pull/17094
- 2026-08-28 (pull request, merged): "on web and worker ECS task definitions in every region before this ships" The authors removed a default provider. The application still starts without the setting, but its AI features stay off. They note that the setting must be in every environment before the code. https://github.com/langfuse/langfuse/pull/16766
- 2026-11-20 (pull request, merged): "that no code reads anymore" Old settings had stayed in the list after their code was removed, and some were never read at all. https://github.com/langfuse/langfuse/pull/20599

## n8n-io/n8n
n8n, a workflow automation application that many people host themselves. It chose differently, with a warning and a default for most bad values. License: Sustainable Use License, with separate terms for enterprise files.

**Limits of this example:** Most invalid values do not stop the start. The application warns and uses the default, so an operator who does not read the logs runs with a different setting. Only selected cases, such as a missing storage bucket, stop the start.

**Code and documents:**
- Blank numbers count as not set, because they would become zero. Other bad values cause a warning and the default is used. https://github.com/n8n-io/n8n/blob/91a7bacd9065/packages/@n8n/config/src/decorators.ts#L79-L105
- The name, range, unit, default and explanation of a setting are together in the code. https://github.com/n8n-io/n8n/blob/91a7bacd9065/packages/@n8n/config/src/configs/expression-engine.config.ts#L42-L57
- The process exits when file storage is chosen without its bucket name. https://github.com/n8n-io/n8n/blob/91a7bacd9065/packages/cli/src/commands/base-command.ts#L445-L459
- A list of old settings, each with advice, is used for warnings to people who still set them. https://github.com/n8n-io/n8n/blob/91a7bacd9065/packages/cli/src/deprecation/deprecation.service.ts#L22-L38

**What the authors wrote** (the part after the quote is our reading):
- 2026-08-20 (pull request, merged): "could silently end up running the opposite of what they configured" A space or quote around a value made it invalid, and the default was used instead. Values are now cleaned before the check. https://github.com/n8n-io/n8n/pull/36644
- 2026-08-31 (pull request, merged): "instead of failing every binary data write at runtime" For this setting the authors decided that stopping at start is better than failing later. https://github.com/n8n-io/n8n/pull/37337
- 2026-10-14 (pull request, merged): "makes those comments user-facing documentation" The team is starting to make the public list of settings from the comments in the code. The authors found 49 of 657 settings without a description. https://github.com/n8n-io/n8n/pull/41053
- 2026-10-15 (pull request, merged): "The team chose an environment variable over a PostHog flag for this rollout." The reason given is that each installation can turn the feature on itself, and every process reads the same value. A switch from an outside service did not fit. https://github.com/n8n-io/n8n/pull/41143

## discourse/discourse
Discourse, forum software. Administrators change most settings in the web interface, and the database stores them. License: GPL-2.0.

**Limits of this example:** Values are kept in memory in each process, so correct behaviour depends on change messages and reloads. Global environment settings are converted by the look of the text, true, false or a whole number, without a declared type.

**Code and documents:**
- Each stored setting is declared in a file with a default, limits, a check and a mark for secrets. https://github.com/discourse/discourse/blob/ed0266b1db6b/config/site_settings.yml#L1-L12
- Defaults come first, then stored values, then values fixed by the server's own configuration. https://github.com/discourse/discourse/blob/ed0266b1db6b/lib/site_setting_extension.rb#L669-L679
- A process listens for changes before it reads all settings again, so a change in between is not missed. https://github.com/discourse/discourse/blob/ed0266b1db6b/lib/site_setting_extension.rb#L745-L772
- The old configuration file is not ignored. The start fails with instructions. https://github.com/discourse/discourse/blob/ed0266b1db6b/app/models/global_setting.rb#L352-L358

**What the authors wrote** (the part after the quote is our reading):
- 2026-07-22 (pull request, merged): "The wrong value remained in use until another setting changed or Discourse was restarted." A restarted background worker copied old settings from its long-running parent process. Messages reached running processes, but new ones also need a fresh read. https://github.com/discourse/discourse/pull/41856
- 2026-11-17 (pull request, merged): "This had a custom parser which had a number of parsing/escaping bugs." The project removed its own file format. Global settings can now be overridden only by environment variables. https://github.com/discourse/discourse/pull/46317
- 2023-08-29 (pull request, merged): "which searches for unused site settings" A command finds settings that no code uses, so they can be removed. https://github.com/discourse/discourse/pull/23326

## PostHog/posthog
PostHog, a product analytics application. It is moving most settings out of the database and back to environment variables. License: MIT outside the ee directory.

**Limits of this example:** The change is not finished, and older settings are still in the database. A change there can take up to about a minute to reach all processes.

**Code and documents:**
- The rule for the database is written next to the list. Secrets and everything else are environment variables. https://github.com/PostHog/posthog/blob/91bf421c3992/posthog/settings/dynamic_settings.py#L6-L12
- Stored values are kept in memory for 60 seconds. The comment explains the earlier fault. https://github.com/PostHog/posthog/blob/91bf421c3992/posthog/models/instance_setting.py#L36-L62

**What the authors wrote** (the part after the quote is our reading):
- 2026-12-01 (pull request, merged): "keeping them in the database hides the real config from deploy files" The authors moved 28 values that did not need live changes. They compared the values in each region before the merge and found an old mail password. https://github.com/PostHog/posthog/pull/143611
- 2026-10-22 (pull request, merged): "A per-team rollout or a team allowlist is a feature flag." The rule separates three things. The database is for live operation, the environment for fixed values and secrets, and feature switches for groups of customers. https://github.com/PostHog/posthog/pull/122136
- 2026-06-30 (pull request, merged): "The send path swallowed the exception and never re-raised" The authors report about 27 days of failed mail in one region. Workers kept an old setting, and the error was hidden. A correct start check would not have found this, so watch the result as well. https://github.com/PostHog/posthog/pull/66456
- 2026-05-19 (pull request, merged): "Any string value typed into the UI passed through unchanged" A list typed by a person was stored as text and failed later in a query. Settings saved while running need the same checks as settings read at start. https://github.com/PostHog/posthog/pull/58308

## Lessons
- Decide for each setting whether a bad value stops the start. Langfuse stops, n8n mostly warns and continues, and n8n's own report shows the risk of the warning.
- Test the checks with text, empty values, spaces and quotes. Langfuse and n8n both had correct-looking values handled wrongly.
- Check combinations as well as single values. Langfuse refuses pairs that would lose data.
- Use the database only for settings that must change while running. PostHog had put fixed values and secrets there and then moved them out.
- A run-time setting needs a way to reach every process, including one that starts later. Discourse and PostHog both had processes with old values.
- Removing a setting is work too. Langfuse, n8n and Discourse each cleaned up unused or old ones, and n8n warns people who still set them.
- Give a feature switch an owner and an end date. Keep a setting only while installations really need different values.

## What this does not show
We found no measured result, such as fewer failures after adding start checks. None of the examples shows a central configuration service, or an automatic comparison of development, test and production. The advice on those points is our own reasoning.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/manage-configuration-across-environments/
