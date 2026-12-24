# Back up data and prove that you can restore it

Keep copies of the database, uploaded files and keys, so that a mistake, a bug, a broken service or an attacker cannot destroy the data for good. Know from regular tests how much would be lost, how long a restore takes, and that the restored application really works.

## In short

**Usual way:** An ordinary team uses the automatic daily backups of its managed database and keeps them for one to a few weeks. Amazon turns such backups on by default, and the number of days depends on how the database was created. That most teams stay with this is our judgement. We also think that many teams never test a restore, but we found no neutral survey about either point. You need more when one stolen or wrong login could delete the database together with its backups, or when files are stored outside the database.

**Simpler option:** Use a managed database, turn on its automatic backups with recovery to a chosen minute, and keep them for 7 to 35 days. Turn on old versions for the file storage. Check whether the automatic backups disappear when somebody deletes the database or the account. Once a day, also copy a database dump (an export of all data) to a storage bucket in a separate account that the application cannot delete from. Every three months, and after big changes, restore into an empty place, start the application on it and write down the time. You need more when a daily copy or the measured restore time is not good enough, or when several databases must match each other.

**Too much when:** The data can be built again from another source, such as a cache or a search index. Test the rebuild and measure how long it takes. It is a test environment with made-up data.

**Traps:**
- **A backup counts only after a restore of the same kind has worked.** Without a restore test among the scheduled-jobs, the team learns during the outage that a permission, an extension or half of the file is missing.
- **No single account, person or program can destroy both the data and all of its backups.** Without a separate account and separate secrets-management, a stolen administrator login or a wrong script deletes the database and its copies together.
- **A failed or unfinished backup never looks like a good one and never pushes out the last good one.** Without a check inside the scheduled-jobs, seven nights of empty files replace the last useful copy.
- **Silence is reported.** Without an alarm on the age of the last success, scheduled-jobs that stopped starting produce no error, and nobody notices for months.

**Try first:** Give a person who did not build it only the written steps, an empty account and the backup. Expect: The application works within the promised time. Every missing step is added to the document.

**Sources:**
- Amazon RDS documentation, backup retention period: "If you create a DB instance using the console, the default backup retention period is seven days." https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_WorkingWithAutomatedBackups.BackupRetention.html
- GitLab, a code hosting service, 2017: An engineer deleted the data of the main database by mistake during a repair. The daily dumps had been failing because the dump tool was older than the database. The error emails were rejected by the mail server, so nobody knew. A copy made by hand some hours before saved most of the data. https://about.gitlab.com/blog/2017/02/10/postmortem-of-database-outage-of-january-31/
- immich-app/immich: The dump is written under a temporary name. It gets its final name only when all steps have succeeded. https://github.com/immich-app/immich/blob/bd79aa9afde9/server/src/services/database-backup.service.ts#L232-L263
- alphagov/govuk-helm-charts: On five nights a week, staging loads the production backup of one application, runs a script on it, and makes its own backup. https://github.com/alphagov/govuk-helm-charts/blob/d712328f5323/charts/db-backup/values.yaml#L578-L588
- alphagov/govuk-infrastructure: Production backups are locked for 120 days and copied to a second bucket. Deleting in the first bucket is not repeated in the second. https://github.com/alphagov/govuk-infrastructure/blob/87659a526221/terraform/deployments/govuk-publishing-infrastructure/db_backup_s3.tf#L57-L80

## Fits when
- The product stores data that users or the law would miss.
- You rely on automatic backups that nobody has ever restored.
- Several people, programs or suppliers have the rights to delete the data.

## Too much when
- The data can be built again from another source, such as a cache or a search index. Test the rebuild and measure how long it takes.
- It is a test environment with made-up data.

## Simpler option
Use a managed database, turn on its automatic backups with recovery to a chosen minute, and keep them for 7 to 35 days. Turn on old versions for the file storage. Check whether the automatic backups disappear when somebody deletes the database or the account. Once a day, also copy a database dump (an export of all data) to a storage bucket in a separate account that the application cannot delete from. Every three months, and after big changes, restore into an empty place, start the application on it and write down the time. You need more when a daily copy or the measured restore time is not good enough, or when several databases must match each other.

## What most teams do
An ordinary team uses the automatic daily backups of its managed database and keeps them for one to a few weeks. Amazon turns such backups on by default, and the number of days depends on how the database was created. That most teams stay with this is our judgement. We also think that many teams never test a restore, but we found no neutral survey about either point. You need more when one stolen or wrong login could delete the database together with its backups, or when files are stored outside the database.

**The examples below:** Immich and Discourse are ordinary applications with a simple scheduled dump. GOV.UK is special, with locked copies, a second region and a restore into test on most nights, although a small team can do the last part too.
- Amazon RDS documentation, backup retention period (official docs): "If you create a DB instance using the console, the default backup retention period is seven days." Automatic backups are on by default, but a database made through the API or command line keeps them for only one day. https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_WorkingWithAutomatedBackups.BackupRetention.html
- AWS Well-Architected, periodic recovery of the data (official docs): "Restoring a backup, but not querying or retrieving any data to check that the restoration is usable." A large cloud lists this as a common mistake, and recommends regular restore tests in a new location. https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/rel_backing_up_data_periodic_recovery_testing_data.html

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **GitLab, a code hosting service, 2017:** An engineer deleted the data of the main database by mistake during a repair. The daily dumps had been failing because the dump tool was older than the database. The error emails were rejected by the mail server, so nobody knew. A copy made by hand some hours before saved most of the data. "The S3 bucket was empty, and there was no recent backup to be found anywhere." **For you:** Check that a fresh backup of a normal size exists, from outside the job. Do not rely on an error email. https://about.gitlab.com/blog/2017/02/10/postmortem-of-database-outage-of-january-31/
- **Alexey Grigorev of DataTalks.Club, a small course platform, 2026:** An AI coding agent ran a Terraform command that destroyed the live system, and the automatic snapshots went with it. AWS support found a hidden snapshot, and the data was back after about 24 hours. Now a job restores the nightly backup into a new database every day and runs a query on it. "I did not expect snapshots to disappear together with the database." **For you:** Keep one copy that the tool managing your servers cannot delete. A daily restore test is possible even for a very small team. https://alexeyondata.substack.com/p/how-i-dropped-our-production-database
- **Bring, a Nordic delivery company, 2017:** Every day a job builds a database from the backup, connects it to the main server to check it, posts the result in Slack and deletes it. The tests showed a missing setting. The copy in the other place was not tested yet. "we actually know how long it would take us to recover from backup" **For you:** The test script is also the written restore procedure, and it stays correct because it runs daily. Test the copy in the second place too. https://developer.bring.com/blog/what-does-your-backup-do-sam/

## Patterns in it
- [Database Backup and Restore](patterns/database-backup.md): Keeps copies of the database outside its server and includes practising the restore.
- [Least Privilege](patterns/least-privilege.md): Gives the application and the backup job only the rights they need, so neither can delete old backups.
- [Scheduled Jobs](patterns/scheduled-jobs.md): Starts backups, clean-up and restore tests at set times.
- [Secrets Management](patterns/secrets-management.md): Keeps the keys that decrypt backups and stored credentials in a second safe place, apart from the backups and from the system that may be lost.
- [Write-Ahead Log](patterns/write-ahead-log.md) (optional): The database's own list of changes. Copying it all the time lets you restore to a minute just before a mistake, not only to last night.
- [Read Replica](patterns/read-replica.md) (optional): Keeps the service running when one server fails. It repeats a wrong delete within seconds, so it does not replace a backup.
- [Soft Delete](patterns/soft-delete.md) (optional): Marks a row as deleted and keeps it for some time. This solves the most common request, one record deleted by mistake, without a restore.
- [Orphan Cleanup](patterns/orphan-cleanup.md) (optional): After a restore, finds files without a database row and rows without a file. Its delay before deleting files must be longer than the age of the oldest backup you may restore. After a restore it must only report, because files uploaded since the backup have no row either.

## Related pages
- [Use a hosted service, or run ready-made open-source software on your own server](run-ready-made-software-on-your-own-server.md)
- [Build and release software through a fast and safe pipeline](build-a-deploy-pipeline.md)
- [Let an AI agent run commands and change files without losing control](let-an-ai-agent-use-tools-safely.md)
- [Keep hidden instructions in outside text from causing harm or leaking data](limit-prompt-injection-and-data-leaks.md)

## How it fits together
Our summary, not evidence.
1. Ask the owner of the product two questions for each kind of data. How many minutes or hours of new data may be lost (recovery point), and how long may the service be down (recovery time)? Write the answers down.
2. List everything that a restore needs: databases, uploaded files, encryption keys, settings, infrastructure code, container images, domain names, and accounts at outside services. Decide for each whether to copy it or to build it again.
3. Another server helps against a broken machine. Older versions help against a mistake or bug. A copy that nobody with normal rights can delete helps against a stolen account.
4. For the database, choose a daily dump, a full copy plus the continuous list of changes, or both. The first is simple, but it can lose a day and is slow to load when large. The second can restore to a chosen minute. A managed database usually offers it as a setting. If you run it yourself, use the database's own backup tool, because plain copies of the files of a running database can be unusable. The list of changes helps only together with an older full copy and without a gap.
5. Write a dump to a temporary name, check that every program in the chain succeeded, and only then give it the final name. Delete old backups only after a new one has succeeded. A storage rule that deletes by age does not know this and continues when backups have stopped, so keep them much longer than it takes you to notice and repair a failure.
6. Files and database rows must match. If you cannot pause the application, copy the database first and the files second. Then a few extra files may be copied, but no row points to a missing one. Do not delete files for good until every backup that points to them has expired.
7. Send one copy to another account or supplier. Let the backup job add files but not delete or replace them. Use a lock on the storage, where available, that nobody can shorten. Test the lock with a short period first, because a wrong long one costs money and cannot be undone. It must not be longer than the time after which you promise that personal data is gone.
8. Encrypt backups and limit who can read them. Keep the key in a second place, but not beside the backup. When you change the key, keep the old one until the last backup that needs it has expired.
9. Decide how many to keep, for example daily ones for a month and monthly ones for a year. Slow mistakes are found after weeks, but longer storage costs more.
10. Personal data that a user asked you to delete stays in old backups until they expire. Set a fixed end, tell users about it, keep a list of the deleted ids outside the database, and delete those users again after a restore, before the application opens. This is our advice, and none of the examples shows it. Ask a lawyer which rules apply to you.
11. Watch the backups from outside the job. Raise an alarm when the last success is too old, when the size drops or jumps, or when the copy in the other account is missing.
12. Restore automatically into a separate, closed place, for example every week. Its login must not be able to reach the live database, so that a wrong address cannot overwrite it. Before the application starts there, switch off emails, payments, webhooks and scheduled jobs. Remove or replace personal data if other people will use the copy.
13. Check more than the exit code. Compare row counts and the newest date with the source, open some files, log in, and read a value that needs the encryption key. Write down the time from the start to a working application.
14. For a real restore, decide first who may give the order. Stop writes, and stop every job that deletes files, rows or old backups. Keep a copy of the broken state. Never load a backup over the live database. Restore next to it, check, switch, and keep the old one until you are sure. Restoring one table or one customer from a side copy is often better than turning everything back.
15. After a real restore, compare with outside systems. Payments and sent emails from the lost period still exist there. Record them again without repeating their effects.

## What must stay true
- **A backup counts only after a restore of the same kind has worked.** Without a restore test among the scheduled-jobs, the team learns during the outage that a permission, an extension or half of the file is missing.
- **No single account, person or program can destroy both the data and all of its backups.** Without a separate account and separate secrets-management, a stolen administrator login or a wrong script deletes the database and its copies together.
- **A failed or unfinished backup never looks like a good one and never pushes out the last good one.** Without a check inside the scheduled-jobs, seven nights of empty files replace the last useful copy.
- **Silence is reported.** Without an alarm on the age of the last success, scheduled-jobs that stopped starting produce no error, and nobody notices for months.
- **The keys survive the loss of the main system.** Without a second copy under secrets-management, the rows come back but the encrypted parts stay unreadable.

## Tests worth having
- **Restore from nothing:** Give a person who did not build it only the written steps, an empty account and the backup. Expect: The application works within the promised time. Every missing step is added to the document.
- **Break the dump halfway:** In a test environment, kill the dump program or fill the disk during a backup. Expect: The job fails, no file with a normal name appears, the last good backup is still there, and an alarm arrives.
- **Backup job does not start:** Switch off the schedule in a test environment. Expect: An alarm about the age of the last success arrives within the time you chose.
- **Attempt to delete backups:** Log in with the application's rights, then with the backup job's rights, and try to delete and overwrite a test file in the backup storage. Expect: Deleting is refused. Overwriting is refused too, or the earlier version is still there and can be read.
- **Go back to a minute:** Delete a table in a copy of production, and restore to one minute before. Expect: The table is there. The measured loss and time are within the written goals.
- **Restored copy stays quiet:** Block outgoing connections, then start the application on a restored copy that contains waiting jobs and emails. Expect: The application does not even try to reach a customer or a payment service.
- **Deleted user stays deleted:** Delete a test user, restore a backup from the day before, and run the steps after a restore. Expect: The user is gone again.

## immich-app/immich
Immich, a photo application that people run on their own servers. A daily database dump and a restore button are built in. License: AGPL-3.0.

**Limits of this example:** The dump is stored in the same folder tree as the photos, and it does not contain the photos. The owner must copy both to another place. Up to a day of changes can be lost. The check after a restore looks for an administrator and a working server, not for missing data. We found no scheduled restore test. We read the code and did not run it.

**Code and documents:**
- The dump is written under a temporary name. It gets its final name only when all steps have succeeded. https://github.com/immich-app/immich/blob/bd79aa9afde9/server/src/services/database-backup.service.ts#L232-L263
- Old backups are removed only after the new one is complete. An error ends the job before the clean-up. https://github.com/immich-app/immich/blob/bd79aa9afde9/server/src/services/database-backup.service.ts#L96-L110
- Before a restore, the current data is saved. If the checks after the restore fail, that copy is loaded again. https://github.com/immich-app/immich/blob/bd79aa9afde9/server/src/services/database-backup.service.ts#L403-L456
- The documentation explains the order for people who cannot stop the server, and why the other order is worse. https://github.com/immich-app/immich/blob/bd79aa9afde9/docs/docs/administration/backup-and-restore.md#L316-L321

**What the authors wrote** (the part after the quote is our reading):
- 2024-10-28 (pull request, merged): "feat: built-in automatic database backups" Before this, owners had to set up the database backup themselves. The pull request gives no written reason. https://github.com/immich-app/immich/pull/13773
- 2026-03-31 (pull request, merged): "the restore flow rolled the database back, and the frontend showed" The author reports that a finished restore was undone because the check after it waited only 20 seconds. The merged change waits 180 seconds. The author did not repeat the whole case in a test. https://github.com/immich-app/immich/pull/27420
- 2026-10-08 (issue, comment): "manually restoring the database backup with PSQL was the only option that worked." This is one user report about both built-in ways to restore, in an issue that was still open when we checked. A second, manual way is useful. https://github.com/immich-app/immich/issues/26522#issuecomment-6067486336

## alphagov/govuk-helm-charts
The deployment settings of GOV.UK, the website of the British government. The code is the nightly database backup, which also refills the test environments. License: MIT.

**Limits of this example:** Restoring production data into a test environment proves that the file can be loaded, but it is not a test of the whole service or of the time it needs. One database is not copied to test, and a comment says that it still needs an automatic restore test. The alarms go to a chat channel.

**Code and documents:**
- On five nights a week, staging loads the production backup of one application, runs a script on it, and makes its own backup. https://github.com/alphagov/govuk-helm-charts/blob/d712328f5323/charts/db-backup/values.yaml#L578-L588
- The script replaces restricted texts before people use the copy. https://github.com/alphagov/govuk-helm-charts/blob/d712328f5323/charts/db-backup/scripts/whitehall.sql#L46-L50
- The database whose data does not go to test has no restore test yet. https://github.com/alphagov/govuk-helm-charts/blob/d712328f5323/charts/db-backup/values.yaml#L83-L90
- The alarm looks at the age of the last success, so it can also notice a job that did not run. https://github.com/alphagov/govuk-helm-charts/blob/d712328f5323/charts/monitoring-config/rules/production/database_backups_and_syncs_production_only_alerts.yaml#L48-L55
- A restore in production stops unless a person sets a special variable. The backup is loaded into a second database, which then takes the name of the old one. https://github.com/alphagov/govuk-helm-charts/blob/d712328f5323/charts/db-backup/scripts/backup-postgres#L127-L144

**What the authors wrote** (the part after the quote is our reading):
- 2026-01-21 (pull request, merged): "when pg_dump fails the command still exits successfully" The dump program was the first of several connected programs, and only the result of the last one counted. Failed backups were reported as good. The merged change makes any failure count. https://github.com/alphagov/govuk-helm-charts/pull/4017
- 2026-02-13 (pull request, merged): "Backups not completed overnight" The team added this alarm for production one day after the change above was merged, together with one for backups that take too long. https://github.com/alphagov/govuk-helm-charts/pull/4084

## alphagov/govuk-infrastructure
The cloud resources of GOV.UK. The code is the storage for the backups above. License: MIT.

**Limits of this example:** The second copy is in another region. We found no copy at another supplier or in an account used only for backups. The lock covers these database files, and we did not check how other data is protected. It was built for a large public service.

**Code and documents:**
- Production backups are locked for 120 days and copied to a second bucket. Deleting in the first bucket is not repeated in the second. https://github.com/alphagov/govuk-infrastructure/blob/87659a526221/terraform/deployments/govuk-publishing-infrastructure/db_backup_s3.tf#L57-L80
- The backup job may add files. Its rights do not include deleting them. https://github.com/alphagov/govuk-infrastructure/blob/87659a526221/terraform/deployments/govuk-publishing-infrastructure/db_backup_iam.tf#L46-L50

**What the authors wrote** (the part after the quote is our reading):
- 2026-01-21 (issue, comment): "we've been having some issues with db-backups failing without our knowledge" Alarms for backups had been on the list since August 2025. They became more urgent after unnoticed failures. https://github.com/alphagov/govuk-infrastructure/issues/2670#issuecomment-3778271975
- 2025-12-02 (issue): "so that** the lower environments always have working databases" The restore had used the newest file, even if it was incomplete. After this work the job writes the name of the last successful dump to a small file. If that file cannot be read, the restore still takes the newest dump. https://github.com/alphagov/govuk-infrastructure/issues/3298
- 2026-02-05 (issue): "so that** I can be sure that sensitive information isn't leaking into other environments" Personal data was removed only after the copy had reached the test environment. The team wants to remove it earlier. The issue was still open when we checked. https://github.com/alphagov/govuk-infrastructure/issues/3647

## discourse/discourse
Discourse, forum software that people run themselves. It chose differently, with one archive that holds the database and, usually, the uploaded files. License: GPL-2.0.

**Limits of this example:** With the default settings there is one backup a week on the same server, and five are kept. Files in S3 storage are not in the archive unless a hidden setting is on. An owner who reads only "backup succeeded" can miss this.

**Code and documents:**
- The defaults are the local disk, five backups and one backup every seven days. Restoring is switched off until an administrator allows it. https://github.com/discourse/discourse/blob/6693a3b5545d/config/site_settings.yml#L3799-L3815
- Files in S3 are left out by default, and the setting is hidden. https://github.com/discourse/discourse/blob/6693a3b5545d/config/site_settings.yml#L3839-L3842
- After a restore, the site does not send emails to ordinary users until somebody turns them on again. https://github.com/discourse/discourse/blob/6693a3b5545d/lib/backup_restore/restorer.rb#L126-L137
- The current tables are moved aside before the restore, and moved back if it fails. https://github.com/discourse/discourse/blob/6693a3b5545d/lib/backup_restore/database_restorer.rb#L19-L43

**What the authors wrote** (the part after the quote is our reading):
- 2026-07-10 (pull request, merged): "so backups can quietly become un-restorable on the server that created them." The dump program was newer than the database server and wrote a setting that the server did not know. Only a restore shows this kind of error. https://github.com/discourse/discourse/pull/41632
- 2026-08-04 (pull request, merged): "a site whose IAM policy missed its backup prefix reported "no backups"" A missing permission was shown as an empty list. The merged change shows the real error. https://github.com/discourse/discourse/pull/42328
- 2019-07-01 (pull request, merged): "restoring such a backup needs manual remapping of upload URLs." This is why files in S3 were left out by default when the setting was added. The authors called it experimental. https://github.com/discourse/discourse/pull/7835

## Lessons
- Make the backup job fail when any part of it fails, and raise an alarm on the age of the last success. GOV.UK added both after failed dumps that were reported as good.
- Use the restore for something you need anyway. GOV.UK refills its test environment from production backups, so a dump that cannot be loaded can be found within days. Remove personal data first.
- Know what is not in the backup. Immich leaves out the photos and Discourse leaves out files in S3 by default.
- Test the restore after upgrades of the database and its tools. Discourse had dumps that could not be loaded into the server they came from.
- Restore with realistic sizes. A user of Immich reported that a finished restore was undone because a time limit was too short.
- Take away the right to delete. The GOV.UK backup job has no right to delete files, and the storage keeps production backups locked for 120 days.

## What this does not show
None of the examples publishes a measured restore time or a rehearsal of a complete loss. None shows how users who were deleted before a restore are deleted again. The advice on that, on stopping clean-up jobs, on old keys, on a separate account, on two recovery goals and on checks with outside systems is ours. We did not compare the prices of backup services, and we did not test the continuous list of changes in any example.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/back-up-and-prove-you-can-restore/
