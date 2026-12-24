# Read from database replicas without hiding a user's own changes

Move read traffic to replicas while making sure that anyone who has just written something sees it on the next read. Other users may see the change a moment later.

## In short

**Usual way:** Most teams use one primary database for all requests, and add a replica first for reports. That is our judgement; we found no survey. When a team sends normal reads to replicas, frameworks usually keep the user on the primary for a short time after a write, for example two seconds in Rails. You need to track the exact log position when replicas often lag for longer than such a window.

**Simpler option:** Keep all traffic on the primary and send only named, delay-tolerant queries (reports, counts, exports) to a replica. This needs no session tracking.

**Too much when:** The primary has spare capacity. Better indexes, query fixes or a cache usually come first. The replica serves only reports, exports or search, where delay is acceptable. Route those jobs explicitly and leave the rest alone.

**Traps:**
- **After a user's write is confirmed, that user's later reads include it.** The user saves a comment, the page reloads from a lagging replica, and the comment is missing. They post it again, or get a false "not found" or "no permission" error. Without a health-check on lag, the same happens later, when a replica is still behind after the write record has expired.
- **A read that decides a write runs on the primary.** read-replica with strict routing. read-your-writes-consistency alone is not enough, because the missing change may come from another user or process. For example, a job reads its next batch from a replica that still shows rows it has just deleted, and handles them again. Users see duplicate messages.
- **Replicas never accept writes or serve reads inside a write transaction.** read-replica with strict routing. A transaction cannot see its own uncommitted rows on another server, so the code acts on missing data or fails.

**Try first:** Pause replay on every replica. Save a change through the API, then fetch it at once as the same user in a new request. Expect: The new value is returned, from the primary or after a bounded wait.

**Sources:**
- Rails Guides, multiple databases: "By default the delay is set to 2 seconds." https://guides.rubyonrails.org/active_record_multiple_databases.html
- GitLab, a company with a code hosting product, 2017: GitLab looked at ready libraries and refused one that keeps a user on the primary for a fixed time. They built their own balancer. It stores the log position of the write for each user for a short time, so that one user's write does not send everybody to the primary. https://about.gitlab.com/blog/scaling-the-gitlab-database/
- wikimedia/mediawiki: After a write, the primary's position is merged into a per-client record under a lock. On failure the position is reported as unsaved. https://github.com/wikimedia/mediawiki/blob/516bddd2fded/includes/libs/Rdbms/ChronologyProtector.php#L342-L389
- mattermost/mattermost: The "read from primary" choice travels in the request context, so lower layers follow it without extra parameters. https://github.com/mattermost/mattermost/blob/0d64fc2f7d99/server/channels/store/context.go#L23-L38
- moodle/moodle: Routing by table. Transactions, temporary tables and recently written tables use the primary, and other SELECT queries use the replica. https://github.com/moodle/moodle/blob/a8cfae9d7aa3/public/lib/dml/moodle_read_replica_trait.php#L404-L461

## Fits when
- The primary database is limited by read load, and most reads do not follow a write by the same user.
- Replication is asynchronous, so replicas can be behind by milliseconds or by seconds under load.
- Users save something and are then shown a page or API response that reads it back.

## Too much when
- The primary has spare capacity. Better indexes, query fixes or a cache usually come first.
- The replica serves only reports, exports or search, where delay is acceptable. Route those jobs explicitly and leave the rest alone.
- Every read must reflect all committed writes from everyone. Use the primary for those reads.

## Simpler option
Keep all traffic on the primary and send only named, delay-tolerant queries (reports, counts, exports) to a replica. This needs no session tracking.

## What most teams do
Most teams use one primary database for all requests, and add a replica first for reports. That is our judgement; we found no survey. When a team sends normal reads to replicas, frameworks usually keep the user on the primary for a short time after a write, for example two seconds in Rails. You need to track the exact log position when replicas often lag for longer than such a window.

**The examples below:** Moodle is closest to what frameworks offer, with a fixed time window, although it protects only one request. MediaWiki's position tracking is special and serves a very large site with several data centres. Mattermost marks reads by hand.
- Rails Guides, multiple databases (official docs): "By default the delay is set to 2 seconds." Rails sends a user's reads to the primary for a short time after a write. It uses a time window, not a log position. https://guides.rubyonrails.org/active_record_multiple_databases.html
- Laravel documentation, read and write connections (official docs): "The sticky option is an optional value that can be used to allow the immediate reading of records that have been written to the database during the current request cycle." Laravel protects only the same request, so the next page can still show old data. https://laravel.com/docs/12.x/database
- Amazon RDS User Guide, read replicas (official docs): "Business reporting or data warehousing scenarios where you might want business reporting queries to run against a read replica, rather than your production DB instance." Reports are one of the standard uses of a replica, and they do not need this protection. https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_ReadRepl.html

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **GitLab, a company with a code hosting product, 2017:** GitLab looked at ready libraries and refused one that keeps a user on the primary for a fixed time. They built their own balancer. It stores the log position of the write for each user for a short time, so that one user's write does not send everybody to the primary. "if replication lag is greater than the TTL you may still end up running a query on a host that doesn't have the data you need" **For you:** A fixed time on the primary is easy but is a guess. If you use it, choose a time above your usual delay and watch the delay. https://about.gitlab.com/blog/scaling-the-gitlab-database/
- **Shopify, a large platform for online shops, 2021:** Shopify began to build tracking of log positions and stopped. They only make sure that related reads go to the same replica, so that time never jumps back between two queries. They say that a server outage can still give inconsistent reads that are hard to notice. "we decided that our use cases didn’t require this level of guarantee, and that the added level of complexity was unnecessary" **For you:** Two reads from two replicas can disagree even when nobody has just written. Sending related reads to one replica is a cheap answer, but it does not promise that users see their own write. https://shopify.engineering/read-consistency-database-replicas
- **GitHub, a code hosting company, 2017:** Large updates, clean-up jobs and schema changes made the replicas fall behind. GitHub splits such work into parts of about 50 to 100 rows and pauses between the parts when the delay is too high. One central service now measures the delay for all programs. "we routinely run massive updates to our databases" **For you:** Most of the delay may come from your own background jobs. Small batches with a pause are useful for every team with a replica; the central service is not needed at your size. https://github.blog/engineering/infrastructure/mitigating-replication-lag-and-reducing-read-load-with-freno/

## Patterns in it
- [Read Replica](patterns/read-replica.md): Serve reads from asynchronous copies. Writes, locks, transactions and reads that decide a write stay on the primary.
- [Read-Your-Writes Consistency](patterns/read-your-writes-consistency.md): Remember what a user, request or job has written, then read from the primary or from a replica that has reached that point.
- [Health Check](patterns/health-check.md): Measure reachability and lag, stop using a replica whose lag exceeds the lifetime of a write record, and bring it back when it recovers.
- [Optimistic Concurrency Control](patterns/optimistic-concurrency-control.md) (optional): Reject a write if the row has changed since it was read. Reading from the primary does not stop two writers from overwriting each other.
- [Eventual Consistency](patterns/eventual-consistency.md) (optional): State openly that other users may see a change late, and list the reads for which that is not acceptable.
- [Connection Pooling](patterns/connection-pooling.md) (optional): Keep separate, bounded pools for the primary and the replicas.
- [Task Queues](patterns/task-queues.md) (optional): Carry the write position, or a "read from primary" flag, to background jobs that act on fresh rows.
- [Pessimistic Locking](patterns/pessimistic-locking.md) (optional): Lock the row on the primary while a decision is made from it, when other users can change it. A version check (optimistic-concurrency-control) is the alternative.
- [Fail Open or Fail Closed](patterns/fail-open-or-closed.md) (optional): Decide what a read does when the write record cannot be loaded. Using the primary keeps the promise; using a replica keeps the site up but may show old data.

## Related pages
- [Run a scheduled job once when several servers are up](scheduled-jobs-across-servers.md)
- [Elect one leader among several servers](elect-one-leader.md)
- [Let other people extend your product without breaking it](extend-a-product-with-plugins.md)
- [Know when an item that passes through several services is finished](know-when-an-item-is-finished-across-services.md)

## How it fits together
Our summary, not evidence.
1. Send writes, locking reads and everything inside a write transaction to the primary.
2. After commit, record the write. Best is the primary's log position, stored per user in a fast shared store. The usual and simpler choice is a short time window, during which the user reads from the primary; Rails uses two seconds. It fails when the copy is further behind than the window, so watch the delay.
3. Give the client or job a way to find that record on its next request, such as a cookie, user id or job field.
4. If the record cannot be saved, tell the client itself, for example with a short-lived cookie that means "use the primary". Otherwise the next read finds no record and trusts a lagging replica.
5. On a read, look for a recent record. If there is none, use any healthy replica. If the record store cannot be reached, treat the write history as unknown and use the primary.
6. If there is one, use a replica that has reached the position, wait briefly for it, or fall back to the primary.
7. Pin reads that decide a write, such as permission checks and "does this exist" checks, to the primary. If others can change the same row, also use a lock or a version check.
8. Let the record expire so that traffic returns to the replicas, and take out of use any replica that lags by more than the record's lifetime.
9. Limit how much traffic may fall back to the primary when replicas fail or lag, and raise an alert when it happens.

## What must stay true
- **After a user's write is confirmed, that user's later reads include it.** The user saves a comment, the page reloads from a lagging replica, and the comment is missing. They post it again, or get a false "not found" or "no permission" error. Without a health-check on lag, the same happens later, when a replica is still behind after the write record has expired.
- **A read that decides a write runs on the primary.** read-replica with strict routing. read-your-writes-consistency alone is not enough, because the missing change may come from another user or process. For example, a job reads its next batch from a replica that still shows rows it has just deleted, and handles them again. Users see duplicate messages.
- **Replicas never accept writes or serve reads inside a write transaction.** read-replica with strict routing. A transaction cannot see its own uncommitted rows on another server, so the code acts on missing data or fails.

## Tests worth having
- **Write, then read during lag:** Pause replay on every replica. Save a change through the API, then fetch it at once as the same user in a new request. Expect: The new value is returned, from the primary or after a bounded wait.
- **Empty replica:** In a store-level test, point the replica connection at a separate empty database and run each read that must be fresh. Expect: The row is found. A failure shows that the read is not pinned.
- **Two tabs write at once:** Make two writes for one user in parallel and have the record of the older write saved last. Expect: The stored position is the later of the two and never moves backwards.
- **Long write:** Run an update that takes longer than the sticky time window, then read the same table immediately. Expect: The read uses the primary, because the window starts when the write or commit ends.
- **Lag longer than the write record:** Hold replay on one replica for longer than the record or time window lasts, write, wait for the record to expire, then read as the same user. Expect: The lagging replica is out of use, and the read returns the new value.
- **Position store is down:** Stop the store that holds write positions, then write and read. Expect: The write succeeds. The read uses the primary. If a design accepts stale reads here instead, as MediaWiki does, that is documented and logged.
- **All replicas are lost:** Make every replica unreachable under normal load. Expect: Reads move to the primary within its connection limit, an alert is raised, and replicas are used again after recovery.

## wikimedia/mediawiki
The wiki software that runs Wikipedia. GitHub hosts a mirror of the Gerrit repository, so discussion lives in Gerrit and Phabricator rather than in pull requests. License: GPL-2.0-or-later.

**Limits of this example:** It waits for a replica instead of falling back to the primary. If the wait times out, it marks the request as lagged and serves older data. Losing the position store also gives stale reads, which the class documents as acceptable. Protection depends on a cookie of about ten seconds and, with several data centres, on routing recent writers to the primary one.

**Code and documents:**
- After a write, the primary's position is merged into a per-client record under a lock. On failure the position is reported as unsaved. https://github.com/wikimedia/mediawiki/blob/516bddd2fded/includes/libs/Rdbms/ChronologyProtector.php#L342-L389
- The newest position, judged by the time it was recorded, wins, so parallel requests do not move it back. https://github.com/wikimedia/mediawiki/blob/516bddd2fded/includes/libs/Rdbms/ChronologyProtector.php#L488-L511
- The position is loaded before a replica is chosen, then the replica is made to catch up. A timeout sets lagged mode. https://github.com/wikimedia/mediawiki/blob/516bddd2fded/includes/libs/Rdbms/LoadBalancer/LoadBalancer.php#L461-L494
- Replicas likely to have the write already are preferred. If all lag, one is still used. https://github.com/wikimedia/mediawiki/blob/516bddd2fded/includes/libs/Rdbms/LoadBalancer/LoadBalancer.php#L516-L543

**What the authors wrote** (the part after the quote is our reading):
- 2015-11-12 (commit): "Use merge() to avoid rolling back master positions if" Positions moved out of login sessions. The authors name several tabs writing at once as the reason to merge instead of overwrite. https://github.com/wikimedia/mediawiki/commit/85c0f85e925e
- 2018-01-03 (commit): "It also is more correct in using" A write counter replaced a timestamp in the cookie. The message contrasts the counter with relying on wall clocks. https://github.com/wikimedia/mediawiki/commit/d5aa846d84e3
- 2018-06-02 (commit): "The cookie now tethers the client to the key that holds the" Identifying a client by IP address and browser failed when an internal service forwarded the cookies without them. An explicit id fixed it. https://github.com/wikimedia/mediawiki/commit/fb51330084b4
- 2022-08-20 (commit): "CP data is kept dc-local only, and we use a sticky-dc cookie" Waiting across data centres was dropped. The authors cite a revised multi-site plan. Our interpretation is that routing recent writers to one site gave a similar guarantee with less machinery. https://github.com/wikimedia/mediawiki/commit/6ca9ebaf7456

## mattermost/mattermost
Team messaging server used in self-hosted and cloud deployments, with clustered servers and read replicas. License: AGPL-3.0-only.

**Limits of this example:** There is no automatic tracking of writes. A developer must mark each read that needs the primary, so new code can miss one, and the fixes below span almost six years. Lag is exposed as a metric but does not remove a replica from use in GetReplica, which checks only whether it is online. Replicas need a licence. The source has other licence terms as well as the AGPL.

**Code and documents:**
- The "read from primary" choice travels in the request context, so lower layers follow it without extra parameters. https://github.com/mattermost/mattermost/blob/0d64fc2f7d99/server/channels/store/context.go#L23-L38
- Replicas are used in rotation, offline ones are skipped, and the primary is the last resort. https://github.com/mattermost/mattermost/blob/0d64fc2f7d99/server/channels/store/sqlstore/store.go#L476-L491
- An update reads the row that it will change from the primary. https://github.com/mattermost/mattermost/blob/0d64fc2f7d99/server/channels/app/post.go#L1002-L1018
- A background job reads its work list from the primary because it deletes rows between pages. https://github.com/mattermost/mattermost/blob/0d64fc2f7d99/server/channels/store/sqlstore/scheduled_post_store.go#L182-L186

**What the authors wrote** (the part after the quote is our reading):
- 2020-10-30 (pull request, merged): "introducing a context in the DB calls so that" The context flag began as a self-described temporary fix for one stale session bug, and became the standard tool. https://github.com/mattermost/mattermost/pull/16170
- 2021-02-08 (pull request, merged): "Adds test that simulate replication lag." After more cases, the project made lag reproducible in development. Our interpretation is that these bugs rarely appear on a single local database. https://github.com/mattermost/mattermost/pull/16888
- 2026-06-18 (pull request, merged): "a replica that lags behind master can still return already-processed posts on a later page" Lag is not only a display problem. Here it could make a job process the same posts twice. https://github.com/mattermost/mattermost/pull/37104
- 2026-09-22 (pull request, merged): "The edit handlers then report the resulting `store.ErrNotFound` as a permission error." A lagged read surfaced as a misleading 403. The PR description pins whole requests to the primary. https://github.com/mattermost/mattermost/pull/38714
- 2026-10-15 (commit): "forcing every read in the request to master is broader than" Review reversed the request-wide pin. Pinning the single read inside the update function also protected callers that the handlers never covered. https://github.com/mattermost/mattermost/commit/3f146efe8387

## moodle/moodle
Learning management system used by schools and universities, with optional read-only database replicas. License: GPL-3.0-or-later.

**Limits of this example:** The record of written tables lives in the memory of one database object, so it protects reads within a request or long process but not the next page load. It assumes that a replica has caught up after a fixed time (1 second by default) and never checks. It tries replicas in random order, uses the first that connects and does not watch its lag. The window restarts just before the commit runs, so a slow commit uses up part of it.

**Code and documents:**
- Routing by table. Transactions, temporary tables and recently written tables use the primary, and other SELECT queries use the replica. https://github.com/moodle/moodle/blob/a8cfae9d7aa3/public/lib/dml/moodle_read_replica_trait.php#L404-L461
- The time window is restarted just before the commit, so it is already set when code that reacts to the commit reads. https://github.com/moodle/moodle/blob/a8cfae9d7aa3/public/lib/dml/moodle_read_replica_trait.php#L471-L481
- An explicit override for code that needs primary reads although it has not written yet. https://github.com/moodle/moodle/blob/a8cfae9d7aa3/public/lib/dml/moodle_read_replica_trait.php#L320-L337

**What the authors wrote** (the part after the quote is our reading):
- 2020-05-19 (commit): "Functionality is triggered by supplying config dboption['readonly']." The first version was opt-in and placed inside the database layer, which suggests that the authors wanted existing application code to work unchanged. https://github.com/moodle/moodle/commit/46cfde3d9501
- 2022-03-23 (commit): "events that do database reads." Commit handlers were reading before the write time had been updated. The order of these two steps mattered. https://github.com/moodle/moodle/commit/8a386d68f692
- 2022-03-23 (commit): "In practice it is as if the feature was turned off most of the time." Before this, if no window was configured, a table once written stayed on the primary for the rest of the request. The new 1-second default lets long processes return to the replica. We read the quote as saying that short requests would see almost no difference. https://github.com/moodle/moodle/commit/d8baf2957393
- 2022-07-08 (commit): "long write operations cannot spill over the latency parameter." For writes outside a transaction, the window used to start when the write began, so a slow write could use it up. It now starts when the write ends. https://github.com/moodle/moodle/commit/bab70a42a05c

## Lessons
- Track positions if you can. MediaWiki compares log positions, while Moodle's fixed window has to guess and needed two timing fixes in 2022. Tracking has its own costs. MediaWiki had to correct how it identifies clients and matches their records.
- Manual pinning works but is never finished. Mattermost was still finding unpinned reads in 2026, six years after its first fix.
- Pin the read next to the write that depends on it. Mattermost's review found that this covered more callers than pinning in request handlers.
- Lag often appears as a wrong error, such as "not found" or "no permission", or as duplicate work, and not only as old data.
- Test with lag on purpose. Mattermost added lag simulation and a test with an empty replica, because an ordinary development database hides the bug.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/read-replicas-without-stale-reads/
