# Store secrets outside the code and change them without downtime

Keep passwords, API keys and encryption keys out of code, builds and logs. Replace any of them while the application keeps running, including the key that encrypts credentials your customers gave you.

## In short

**Usual way:** Most small teams keep secrets in the secret settings of their host or build service, and the application reads them as environment variables. Framework guides show this way, although OWASP advises mounted files or a secret store where possible. Many teams change a secret only after a leak or when a person leaves; this is our judgement. You need a separate secret store when many services share secrets or you must show who read them.

**Simpler option:** Keep secrets in the hosting platform's secret settings and pass them as environment variables or mounted files. Use a different value in each environment, turn on secret scanning in the repository, and write down for each secret who issues it, who uses it and how to replace it. Add a separate secret store when you need access records, frequent changes or many services. Environment variables are the most common way. OWASP advises against them where you can avoid them, because child processes inherit them and crash reports may show them. Prefer mounted files or direct delivery from a store if your platform offers it with the same effort.

**Too much when:** The platform can give the application a short-lived identity for that service. Then there is no stored secret to rotate. You only need to check a value, not read it back. Store a password hash, or a hash of a long random token, and skip encryption.

**Traps:**
- **During a change, every running process accepts every value that another process may still send or have stored.** Without expand-contract-migration, a new server encrypts a credential with the new key and an older worker cannot read it. With a shared secret, requests between services fail until every one has restarted.
- **An old key is removed only after a count shows that nothing needs it.** Without expand-contract-migration and its count, one forgotten table still uses the old key. Those customer credentials are lost, and each customer must enter them again.
- **Production does not start with a missing key or a published default key.** Without fail-open-or-closed, an empty setting makes the application store credentials as plain text, or sign sessions with a key anyone can look up.
- **A secret does not appear in the repository, a build result, a log or an error report.** Without secrets-management and structured-logging, a password in a URL is copied to the log system, its backups and an outside error service. Changing the password is then the only repair.

**Try first:** Rotate a service secret with constant requests, and restart the servers one at a time. Expect: No request fails for authentication. After the last step the old value is refused.

**Sources:**
- Django documentation, deployment checklist: "Instead of hardcoding the secret key in your settings module, consider loading it from an environment variable" https://docs.djangoproject.com/en/stable/howto/deployment/checklist/
- Cloudflare, a network and hosting company, 2025: In a planned key change, engineers put the new key in the development environment by mistake, then deleted the old key. All writes and about 35% of reads to their file storage failed for 1 hour and 7 minutes. Now the service logs the last characters of the key's ID, and someone must confirm them before the old key is deleted. https://blog.cloudflare.com/cloudflare-incident-march-21-2025/
- PostHog/posthog: Receivers accept the current secret and a list of earlier ones. Senders use only the current one. https://github.com/PostHog/posthog/blob/91bf421c3992/posthog/settings/data_stores.py#L638-L640
- n8n-io/n8n: Each new value names its key. Values without a key id use the older key and format. https://github.com/n8n-io/n8n/blob/91a7bacd9065/packages/core/src/encryption/cipher.ts#L91-L123
- rails/rails: The reason given is that secrets change together with the code. The master key itself must not be committed. https://github.com/rails/rails/blob/0c9ce689a583/railties/lib/rails/commands/credentials/USAGE#L1-L23

## Fits when
- The application holds a secret that must stay valid while several servers, workers or other services use it.
- You store customer credentials, such as API keys or OAuth tokens, that you must be able to read again.
- A secret may have leaked, or nobody knows what would break if you changed it.

## Too much when
- The platform can give the application a short-lived identity for that service. Then there is no stored secret to rotate.
- You only need to check a value, not read it back. Store a password hash, or a hash of a long random token, and skip encryption.
- A short planned interruption is acceptable. Changing the value everywhere and restarting is simpler.

## Simpler option
Keep secrets in the hosting platform's secret settings and pass them as environment variables or mounted files. Use a different value in each environment, turn on secret scanning in the repository, and write down for each secret who issues it, who uses it and how to replace it. Add a separate secret store when you need access records, frequent changes or many services. Environment variables are the most common way. OWASP advises against them where you can avoid them, because child processes inherit them and crash reports may show them. Prefer mounted files or direct delivery from a store if your platform offers it with the same effort.

## What most teams do
Most small teams keep secrets in the secret settings of their host or build service, and the application reads them as environment variables. Framework guides show this way, although OWASP advises mounted files or a secret store where possible. Many teams change a secret only after a leak or when a person leaves; this is our judgement. You need a separate secret store when many services share secrets or you must show who read them.

**The examples below:** PostHog reads secrets from environment variables, which is the usual way. Rails with an encrypted file in the repository is a framework default. The encrypted customer credentials in n8n and Airflow are needed only if you must read other people's keys again.
- Django documentation, deployment checklist (official docs): "Instead of hardcoding the secret key in your settings module, consider loading it from an environment variable" A widely used framework suggests an environment variable or a file, and supports old keys during a change. https://docs.djangoproject.com/en/stable/howto/deployment/checklist/
- OWASP Secrets Management Cheat Sheet (guide): "Avoid passing secrets through environment variables where feasible" The security guide is stricter than common use. It prefers direct delivery from a store or files in memory. https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html
- Azure Well-Architected Framework, protecting application secrets (official docs): "If possible, avoid creating secrets." A large cloud provider recommends an identity from the platform before any stored secret. https://learn.microsoft.com/en-us/azure/well-architected/security/application-secrets

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Cloudflare, a network and hosting company, 2025:** In a planned key change, engineers put the new key in the development environment by mistake, then deleted the old key. All writes and about 35% of reads to their file storage failed for 1 hour and 7 minutes. Now the service logs the last characters of the key's ID, and someone must confirm them before the old key is deleted. "we didn't have proper visibility into which credentials were being used by the Gateway Worker" **For you:** Before you delete an old key, prove from the logs of the receiving system that production uses the new one. A successful deploy command is not proof. Log a key ID, never the key. https://blog.cloudflare.com/cloudflare-incident-march-21-2025/
- **Cloudflare, a network and hosting company, 2024:** After a leak at their login provider, they replaced leaked credentials but missed four out of thousands. An attacker used these to reach their internal wiki, bug tracker and source code. Afterwards they replaced more than 5,000 production credentials. "The one service token and three accounts were not rotated because mistakenly it was believed they were unused." **For you:** After a leak, replace or delete every credential on the list, including those that seem unused. A list of secrets with an owner for each, made before the leak, is what makes this possible. https://blog.cloudflare.com/thanksgiving-2023-security-incident/
- **CircleCI, a build service that stores its customers' secrets, 2023:** An attacker used an employee's access to production and copied customers' variables, tokens and keys. The company replaced tokens for its customers where it could, but customers had to replace all other secrets themselves. "If you stored secrets on our platform during this time period, assume they have been accessed" **For you:** Your build service holds many of your secrets, and you may have to replace them all in one day because of someone else's leak. Know what is stored there, and use short-lived identity tokens instead of stored keys where the target supports them. https://circleci.com/blog/jan-4-2023-incident-report/

Not found: A detailed report by a small team. The public incident reports we found are from large companies.

## Patterns in it
- [Secrets Management](patterns/secrets-management.md): Holds each secret outside the code, limits who can read it, and gives it an owner and a way to replace it.
- [Expand-Contract Migration](patterns/expand-contract-migration.md): Orders the change. First accept old and new, then use only the new one, then remove the old one.
- [Fail Open or Fail Closed](patterns/fail-open-or-closed.md): Decides what happens when a key is missing, empty or a known default. Production must refuse to start, not store plain text.
- [Structured Logging](patterns/structured-logging.md): Gives one place to remove secrets from logs, traces and error reports before they leave the process.
- [OAuth 2.0 / OpenID Connect](patterns/oauth2-oidc.md) (optional): Lets a build or a server prove who it is and receive a short-lived token, so no long-lived key is stored.
- [API Key Management](patterns/api-key-management.md) (optional): For keys you issue to others. Gives them a recognisable prefix, stores only a hash, and allows several active keys and quick removal.
- [Audit Log](patterns/audit-log.md) (optional): Records who read or changed a secret, without the value. After a leak this tells you what to check.

## Related pages
- [Manage settings for development, test and production](manage-configuration-across-environments.md)
- [Roll out features gradually](roll-out-features-gradually.md)
- [Let an AI agent run commands and change files without losing control](let-an-ai-agent-use-tools-safely.md)
- [Keep hidden instructions in outside text from causing harm or leaking data](limit-prompt-injection-and-data-leaks.md)

## How it fits together
Our summary, not evidence.
1. List the secrets. For each one note the issuer, every reader, what it can do, and whether two values can be valid at once. Use one secret per purpose and environment, with the smallest rights.
2. Choose the storage. Environment variables are simple, but child processes inherit them, crash reports may include them, and a running process keeps the old value. Mounted files can have permissions and be replaced while running, but the application must read them again. A secret store adds access rules, records and expiry, but it becomes a dependency at start, so decide what happens when it is down.
3. Prefer an identity from the platform with short-lived tokens for cloud services, databases and package publishing. Limit it to the exact repository, branch or service.
4. At start, check that each required secret exists, has the right length and is not a development default. Report the name, never the value. Do not make up a new encryption key when the stored one is missing.
5. To change a shared secret, let all receivers accept old and new, then switch the senders, then remove the old one when nobody uses it. For signed tokens, wait for the longest token lifetime. This overlap is for a planned change and not for a leaked secret. Before you remove the old one, prove from the receiver's records that production already uses the new one, and compare a key id or the last characters.
6. If the issuer allows only one valid value, create a second account or user and switch between the two.
7. To change an encryption key, first make every process able to read with the new key. Only then write with it. When every process writes with the new key, re-encrypt old rows in small batches under a row lock, count rows per key in every table and service, and remove the old key when the count is zero. Store a key id with each value, and use a maintained encryption library.
8. Remember copies of the old key and old data: backups, replicas, queues, caches and other services that decrypt the same rows. Keep the old key offline for as long as you need to restore old backups.
9. After a leak, do not keep accepting the old value, even if some requests fail or users must log in again. Anyone with a leaked signing key can make valid tokens for as long as it is accepted. Replace every value that may have leaked, also those that seem unused, and tick them off against the list.
10. If an encryption key leaked, new encryption does not protect data that was already copied. Also replace the customer credentials and other secrets that it protected, and treat old backups as readable by the attacker.
11. Keep secrets out of builds. A value passed as a build argument or copied into an image layer can be read later, even if a later step deletes it. Never put a secret in code sent to the browser.
12. Remove secrets from logs by field name and by known value, at the point where data leaves the process. Include URLs, headers, exceptions, traces and debug printing.
13. Never show a stored customer credential again. If someone changes the address it is sent to, ask for the credential again, or an editor can send it to their own server.
14. Scan before commit, in the build and in the full history. After a leak, revoke or replace first, then check use since the leak, then clean the history. Look for new users, keys and access rights that the attacker may have created, because they still work after the change. Deleting the commit does not make the secret safe.
15. For local development, generate random local values and use separate test accounts. Keep local files out of version control and never copy production secrets.

## What must stay true
- **During a change, every running process accepts every value that another process may still send or have stored.** Without expand-contract-migration, a new server encrypts a credential with the new key and an older worker cannot read it. With a shared secret, requests between services fail until every one has restarted.
- **An old key is removed only after a count shows that nothing needs it.** Without expand-contract-migration and its count, one forgotten table still uses the old key. Those customer credentials are lost, and each customer must enter them again.
- **Production does not start with a missing key or a published default key.** Without fail-open-or-closed, an empty setting makes the application store credentials as plain text, or sign sessions with a key anyone can look up.
- **A secret does not appear in the repository, a build result, a log or an error report.** Without secrets-management and structured-logging, a password in a URL is copied to the log system, its backups and an outside error service. Changing the password is then the only repair.
- **Someone can replace each secret quickly, following tested steps.** Without secrets-management, a leaked key stays valid while the team looks for who uses it.

## Tests worth having
- **Change under traffic:** Rotate a service secret with constant requests, and restart the servers one at a time. Expect: No request fails for authentication. After the last step the old value is refused.
- **Old and new versions together:** Write a credential from a server with the new encryption key, and read it from a worker not yet restarted. Expect: The worker can read it. If not, the reading step was not finished before writing began.
- **Interrupted re-encryption:** Kill the re-encryption halfway, change one of the rows through the application, then run it again. Expect: The newer value is kept, no row is encrypted twice, and the count for the old key reaches zero.
- **Remove the old key:** On a copy of production data, start without the old key and read every encrypted column. Then restore an old backup. Expect: Every value can be read, and the steps say where the key for the old backup is.
- **Marked secret:** Send a unique fake secret in a header, a URL, a nested field and a failing request. Expect: A search of logs, traces, error reports and build output finds no copy.
- **Missing or default key:** Start in production mode with the key empty, too short, and set to the development default. Expect: The process stops each time and names the setting without printing its value.
- **Practice a leak:** Treat a test key as leaked and follow the written steps, with a timer. Expect: The old value is refused everywhere in the time you promised, also by receivers that keep a list of old values. You can list where it was used.

## PostHog/posthog
PostHog, a product analytics application in Python, TypeScript and Rust. It has rotation for shared secrets, signed tokens and encrypted database fields. License: MIT outside the ee directory.

**Limits of this example:** Secrets are environment variables, so a changed value needs a restart. Encrypted values carry no key id, so each key is tried in turn. When no key works, reading a field returns the encrypted text instead of an error. We read the code and did not run it.

**Code and documents:**
- Receivers accept the current secret and a list of earlier ones. Senders use only the current one. https://github.com/PostHog/posthog/blob/91bf421c3992/posthog/settings/data_stores.py#L638-L640
- The server stops when production uses the default key. https://github.com/PostHog/posthog/blob/91bf421c3992/posthog/settings/access.py#L98-L105
- Re-encryption locks and reads each row again, so it does not overwrite a newer token. The command is a trial run by default and counts rows by the oldest key they need. https://github.com/PostHog/posthog/blob/91bf421c3992/posthog/management/commands/reencrypt_encrypted_fields.py#L121-L134
- The comment explains how reading an unreadable value and saving it encrypts it a second time. https://github.com/PostHog/posthog/blob/91bf421c3992/posthog/helpers/encrypted_fields.py#L75-L85
- A release job may request a short-lived identity token and passes no stored registry password to the publishing step. https://github.com/PostHog/posthog/blob/91bf421c3992/.github/workflows/publish-hogli.yml#L26-L93

**What the authors wrote** (the part after the quote is our reading):
- 2026-06-23 (pull request, merged): "every sender and receiver must change the value at once" This was the problem with one shared secret. The change lets receivers accept a list. https://github.com/PostHog/posthog/pull/65346
- 2026-06-05 (pull request, merged): "every in-flight token (exported assets live up to 30 days) fails verification" One key was used for several purposes and only one value was accepted. The authors added a separate signing key with fallbacks, to be removed after the longest token lifetime. https://github.com/PostHog/posthog/pull/61282
- 2026-06-30 (pull request, merged): "so a rotated credential never reached a running worker without a restart" Workers kept a mail password in memory for their whole life. The authors report about 27 days of silent mail failures in one region. They added a 60-second cache limit and a count of send results. https://github.com/PostHog/posthog/pull/66456
- 2026-11-30 (pull request, merged): "Capture logs can include credentials from incoming requests" The token, query string and login headers could reach logs. The change removes them and adds a test that fails if a key reaches the logs. https://github.com/PostHog/posthog/pull/144562
- 2026-01-14 (pull request, merged): "This is resulting in all lookups failing." PostHog receives alerts from GitHub about leaked PostHog keys. A different key type name in the alerts meant that no key was found or revoked. Test the whole path, not only the alert. https://github.com/PostHog/posthog/pull/45054

## n8n-io/n8n
n8n, a workflow automation application that stores its users' credentials for other services. License: Sustainable Use License, with separate terms for enterprise files.

**Limits of this example:** Data keys are in the database, encrypted with one instance key from the configuration. New data keys do not solve a leak of the instance key. If that key is changed, the code warns that data encrypted with the previous one stays unreadable. Rows without a key id still depend on it.

**Code and documents:**
- Each new value names its key. Values without a key id use the older key and format. https://github.com/n8n-io/n8n/blob/91a7bacd9065/packages/core/src/encryption/cipher.ts#L91-L123
- Another server may write with the previous key for up to five seconds. This is safe because both keys can still be read. https://github.com/n8n-io/n8n/blob/91a7bacd9065/packages/cli/src/encryption/key-manager.service.ts#L29-L35
- A setting can come from an environment variable or from a file named by a second variable. Extra white space from the file is removed with a warning. https://github.com/n8n-io/n8n/blob/91a7bacd9065/packages/@n8n/config/src/decorators.ts#L31-L49

**What the authors wrote** (the part after the quote is our reading):
- 2026-05-06 (pull request, merged): "those instances silently fell back to legacy CBC decryption" Only the main server had loaded the new keys, so workers could not read credentials it had written. https://github.com/n8n-io/n8n/pull/29912
- 2026-09-10 (pull request, merged): "whole fleet reads both formats, keys are seeded, and the key-lifecycle guard is in place" The authors turned on the new write format only after every process could read it. The setting can be turned back. https://github.com/n8n-io/n8n/pull/38319
- 2026-12-17 (pull request, merged): "sent events without scrubbing emails, tokens, credentials, or URL secrets" Error reports to an outside service were a second way out, besides logs. The change cleans them before sending. https://github.com/n8n-io/n8n/pull/46584

## rails/rails
Ruby on Rails, a web framework. It chose differently, with an encrypted secrets file kept in the repository. License: MIT.

**Limits of this example:** One master key opens the whole file. If it leaks, replace every secret in the file, because old versions remain in the repository history. A changed secret needs a commit and a deploy.

**Code and documents:**
- The reason given is that secrets change together with the code. The master key itself must not be committed. https://github.com/rails/rails/blob/0c9ce689a583/railties/lib/rails/commands/credentials/USAGE#L1-L23
- The image build uses a dummy value, so the real key is not needed there. https://github.com/rails/rails/blob/0c9ce689a583/railties/lib/rails/generators/rails/app/templates/Dockerfile.tt#L105-L115
- Local development gets a random secret in a file that only its owner can read. https://github.com/rails/rails/blob/0c9ce689a583/railties/lib/rails/application/configuration.rb#L731-L754

**What the authors wrote** (the part after the quote is our reading):
- 2022-12-17 (pull request, merged): "This will not give access to any of the real credentials or message verifiers" The build step only needed some value to be present, so the authors allowed a dummy one. https://github.com/rails/rails/pull/46760
- 2026-11-01 (commit): "try each key until it finds one that works" The master key setting now accepts several keys, which allows an overlap while the key is changed. https://github.com/rails/rails/commit/6d1e90484e61
- 2026-11-13 (commit): "so the key could end up in console output, logs or error pages" Printing an object for debugging showed the key inside it. The object now prints only file paths. https://github.com/rails/rails/commit/01e64d5e4f36

## apache/airflow
Apache Airflow, a workflow scheduler that stores connection passwords encrypted in its database. License: Apache-2.0.

**Limits of this example:** With an empty key it logs a warning and stores values unencrypted. The documented steps do not say how servers that still have only the old key read values written with the new one. The rotation command changes all rows in one transaction.

**Code and documents:**
- The three steps are to put the new key first, re-encrypt, then remove the old key. https://github.com/apache/airflow/blob/4c54c6586561/airflow-core/docs/security/secrets/fernet.rst#L54-L63
- Several keys separated by commas are accepted. An empty key turns encryption off. https://github.com/apache/airflow/blob/4c54c6586561/airflow-core/src/airflow/crypto.py#L109-L116
- Log masking works by field name and by known value. Short values are not masked. https://github.com/apache/airflow/blob/4c54c6586561/shared/secrets_masker/src/airflow_shared/secrets_masker/secrets_masker.py#L130-L135

**What the authors wrote** (the part after the quote is our reading):
- 2019-01-21 (pull request, merged): "manually re-enter each value to be encrypted via the web interface" This was the only way to change the key before the project accepted several keys and added a command. https://github.com/apache/airflow/pull/4225
- 2026-11-26 (pull request, merged): "that route stored trigger kwargs in a different form from every other trigger writer" Seven years later the rotation command could still fail on rows from one code path. Every new place that writes encrypted data must be covered by the rotation test. https://github.com/apache/airflow/pull/77614
- 2026-05-12 (pull request, merged): "the original value was returned unchanged instead of" Secrets nested deeper than a limit were shown in clear text. Masking is a second defence and does not replace keeping secrets out of the data. https://github.com/apache/airflow/pull/65912

## Lessons
- Build rotation before you need it. PostHog and Airflow first had one valid value and added a list of accepted values later.
- Make every process able to read the new key before any process writes with it. n8n had workers that could not read what the main server wrote.
- A key id on each value makes the count of old rows simple. Without it, as in PostHog, a program must try the keys on every row.
- Changing the stored value is not enough. PostHog workers kept the old mail password in memory, and mail failed for about 27 days without a visible error.
- Encryption in the database helps against a stolen database copy. It does not help when the attacker controls the application or has the key.
- Look for secrets in debug printing, error reports, URLs and nested fields. All four projects changed one of these after release.
- A leaked secret must be replaced. Removing it from the repository or the log is only cleaning.

## What this does not show
We found no measured comparison of environment variables, files and secret stores in these projects, so that part of the flow is our own reasoning. The steps after a leak are also our own advice, because no example shows a full recovery from one. None of the four examples shows a managed secret store that is changed on a schedule, or a recovery after its outage. We also did not check how often scanners miss a secret.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/store-and-rotate-secrets/
