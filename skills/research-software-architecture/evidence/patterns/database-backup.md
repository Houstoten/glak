# Database Backup and Restore

Keep copies of the database outside its server and practise restoring them, so a deletion, a bad release or a lost machine costs minutes of data and not all of it.

Also called: Backups, Point-in-Time Recovery, PITR, pg_dump, Disaster Recovery, Restore Test

## Seen in these pages
- [Choose where to run an application: one server, managed platform, Kubernetes or functions](../choose-where-to-run-an-application.md): On your own server you make the backups, and practise a restore on a new machine.
- [Use a hosted service, or run ready-made open-source software on your own server](../run-ready-made-software-on-your-own-server.md): Copies the data to another account or supplier and proves it with a restore.
- [Back up data and prove that you can restore it](../back-up-and-prove-you-can-restore.md): Keeps copies of the database outside its server and includes practising the restore.
- [Remove code, jobs, endpoints and columns that look unused](../remove-code-that-looks-unused.md): The only way back after stored data was dropped. Test that the needed table can be restored from it.
- [Replace a legacy module without a big-bang switch](../replace-a-legacy-module-gradually.md): A copy taken before the final move of data, so the old state can be restored.

## In a real project: discourse/discourse
Forum software that many communities host themselves.

- What it does: The application makes a dump of its database on a schedule, deletes old ones and can store them in S3. Administrators get a message when scheduling fails. During a restore, the old tables are kept aside for going back.
- Limits: Changes after the last dump are lost. The dump runs inside the application, which suits a small site better than a very large database.
- The job looks at the age of the newest backup and starts another when it is due. https://github.com/discourse/discourse/blob/6693a3b5545d/app/jobs/scheduled/schedule_backup.rb#L8-L25
- Current tables are moved away before the restore, and moved back if it fails. https://github.com/discourse/discourse/blob/6693a3b5545d/lib/backup_restore/database_restorer.rb#L19-L43
- 2018-10-02 (commit): "Notify admins when scheduling of backup fails" A failed job must reach a person. https://github.com/discourse/discourse/commit/3a6ab0256385

## In a real project: zulip/zulip
Team chat server, hosted and self-hosted.

- What it does: For larger installations, a daily copy of the database files plus a continuous copy of the write-ahead log go to S3. Backups older than about 30 days are deleted.
- Limits: The documentation says that this covers only the database. Uploaded files and settings need another backup.
- PostgreSQL sends each finished log file to the backup store. https://github.com/zulip/zulip/blob/4351355c35c1/puppet/zulip/templates/postgresql/zulip.conf.template.erb#L68-L71
- Old copies are deleted without breaking newer ones that build on them. https://github.com/zulip/zulip/blob/4351355c35c1/puppet/zulip/files/postgresql/pg_backup_and_purge#L68-L81
- 2023-04-26 (commit): "Taking backups on the database primary adds additional disk load, which can impact the performance of the application." Copies are taken on a replica if there is one. https://github.com/zulip/zulip/commit/19a11c9556ea

## Problem
Data is lost by wrong commands, faulty releases, broken disks, closed accounts and attacks. A replica does not help against a wrong DELETE, because it copies the deletion within seconds. Many teams have a backup job and learn only during an incident that it stopped months ago or that a restore takes a day.

## How it works
First agree on two numbers: how much new data may be lost (the recovery point) and how long the system may be down (the recovery time). Then choose the kind of copy. A dump writes the content to a file at one moment. It is simple, can be loaded into a newer version, and loses all changes since the last run. Point-in-time recovery keeps a full copy of the files plus the write-ahead log, the database's record of every change. It can go back to a chosen minute, for example just before the mistake. Managed databases offer this as a setting.

## Fits when
- Every database whose content cannot be made again
- Before a risky migration, as an additional copy

## Leave it out when
- You already use a managed database; switch on its automatic backups and test a restore before you build your own scripts
- The data can be rebuilt from another source in acceptable time, such as a cache or search index
- The aim is to keep running when a server fails; use failover with a read-replica, in addition to backups

## Costs
- Storage, monitoring and regular practice cost time and money
- Each copy is another place with all customer data that must be protected

## Often used together in the pages
[Containerization](containerization.md), [Task Queues](task-queues.md), [Secrets Management](secrets-management.md), [Feature Toggle](feature-toggle.md), [Connection Pooling](connection-pooling.md), [Serverless](serverless.md)
