# Cache expensive reads without leaving stale data behind after a write

Serve hot, expensive reads from a cache, and make sure that a write removes the old copy for good. The hard part is not deleting the key. It is stopping a slow reader from putting the old value back afterwards.

## In short

**Usual way:** Most teams read from the cache first, store the result with an expiry time, and delete the key after the database was changed. This is called cache-aside, and we are sure that it is the usual form. A rare old value until the expiry time is normally accepted. You need the stronger protection on this page when an old value would break access rights or money, or when the cache is filled from a replica that lags.

**Simpler option:** The usual way is an expiry time of some minutes, plus deleting the key after the change is saved. A reader can still put back an old value in a rare moment, and the expiry time limits how long it stays. Most data can live with that. Do not cache what must never be old, such as rights or balances. Other simple ways: Cache with a short TTL and no purging, or put a revision id or updated_at value in the key so that a change produces a new key. The key change helps only if readers already know the current id or timestamp cheaply. Add purging only when the TTL that users would accept is too short to help.

**Too much when:** A few seconds or minutes of staleness is acceptable. A short TTL alone is enough. The value never changes for a given key, for example when the key contains a content hash or revision id.

**Traps:**
- **A fill that read data older than a write, whether it started early or read a lagging replica, never becomes the current cached value after that write's purge.** cache-invalidation, its protection against late fills. A reader loads the old row, the writer commits and deletes the key, then the reader stores the old row. Users see the old name, role or permission until the TTL ends, although the database is correct and the purge worked.
- **Every write path issues a purge for every key derived from the rows it changes.** A write path that forgets a derived key, such as a list or a count, leaves that view showing the old data while the detail page shows the new data. A purge can still be lost in a crash after commit. The TTL limits that damage, and the optional outbox closes the gap.
- **No entry is trusted for longer than its TTL, whatever happened to its purge.** cache-aside with a TTL. One dropped purge message then leaves a wrong value in place until somebody clears the cache by hand.

**Try first:** Pause a fill after it reads the old row. Commit an update and purge the key. Then let the fill store its value and read the key again. Expect: The read returns the new row. The old value is rejected, or sits under a generation that nobody reads.

**Sources:**
- Azure Architecture Center, Cache-Aside pattern: "Update the data store before removing the item from the cache." https://learn.microsoft.com/en-us/azure/architecture/patterns/cache-aside
- Tigris, a file storage service for developers, 2026: The code deleted an object in the database and cleared the cache afterwards. If clearing failed, this was only written to a log, and readers got the deleted object until its time limit ended. Normal tests did not find it. A test tool that makes parts fail on purpose found it in its first run. https://www.tigrisdata.com/blog/antithesis/
- wikimedia/mediawiki: The race that the tombstone exists to stop, the lag bound it relies on, and why to purge just before commit in long transactions. https://github.com/wikimedia/mediawiki/blob/516bddd2fded/includes/libs/ObjectCache/WANObjectCache.php#L892-L932
- getsentry/sentry: The version is read first and becomes part of the cache key. A fill that started before the purge lands under an old version that later readers do not request. https://github.com/getsentry/sentry/blob/3f59f736a653/src/sentry/hybridcloud/rpc/caching/impl.py#L29-L70
- mattermost/mattermost: Team membership, which is cached inside the session, is always loaded from the primary. https://github.com/mattermost/mattermost/blob/0d64fc2f7d99/server/channels/store/sqlstore/session_store.go#L87-L124

## Fits when
- The same rows or computed values are read far more often than they change.
- Users notice, or access control breaks, when an old value survives a change (roles, sessions, settings, published content).
- Cache fills may read from a lagging replica, or may take long enough to overlap a write.

## Too much when
- A few seconds or minutes of staleness is acceptable. A short TTL alone is enough.
- The value never changes for a given key, for example when the key contains a content hash or revision id.
- The query is already fast and the database is not under pressure.

## Simpler option
The usual way is an expiry time of some minutes, plus deleting the key after the change is saved. A reader can still put back an old value in a rare moment, and the expiry time limits how long it stays. Most data can live with that. Do not cache what must never be old, such as rights or balances. Other simple ways: Cache with a short TTL and no purging, or put a revision id or updated_at value in the key so that a change produces a new key. The key change helps only if readers already know the current id or timestamp cheaply. Add purging only when the TTL that users would accept is too short to help.

## What most teams do
Most teams read from the cache first, store the result with an expiry time, and delete the key after the database was changed. This is called cache-aside, and we are sure that it is the usual form. A rare old value until the expiry time is normally accepted. You need the stronger protection on this page when an old value would break access rights or money, or when the cache is filled from a replica that lags.

**The examples below:** None of the examples shows only the simple form. MediaWiki, Sentry and Mattermost added their protections because they run many servers, use replicas or keep values for a long time.
- Azure Architecture Center, Cache-Aside pattern (official docs): "Update the data store before removing the item from the cache." The normal order is to change the database first and then delete the key. The example on that page also sets an expiry time of five minutes. https://learn.microsoft.com/en-us/azure/architecture/patterns/cache-aside
- Django documentation, cache framework (official docs): "This argument defaults to 300 seconds (5 minutes)." A cached value in Django expires after five minutes unless the team chooses another time. https://docs.djangoproject.com/en/5.2/topics/cache/
- Rails Guides, caching (official docs): "This is a common convention and has the benefit of invalidating the cache whenever the product is updated." Putting the update time of a record in the key is the other common way, and it needs no delete. https://guides.rubyonrails.org/caching_with_rails.html

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Tigris, a file storage service for developers, 2026:** The code deleted an object in the database and cleared the cache afterwards. If clearing failed, this was only written to a log, and readers got the deleted object until its time limit ended. Normal tests did not find it. A test tool that makes parts fail on purpose found it in its first run. "The DELETE succeeded but the next GET returned what was just deleted" **For you:** Test the case where the database change works and the cache call fails. Keep a time limit on every entry, because it was the only protection left here. https://www.tigrisdata.com/blog/antithesis/
- **Okta, a large login service, 2026:** After a change of a security rule the cache was cleared, but the next read could come from a database copy that was still behind. The old rule went back into the cache. Okta now stores a short-lived mark for each change, and reads go to the main database while the mark exists. "This results in the policy cache being populated with stale data." **For you:** If you read from replicas, clearing the cache is not enough. A short mark that sends reads to the main database is a small solution that also fits a small team. https://www.okta.com/blog/product-innovation/okta-smart-dbri-consistency/
- **David Heinemeier Hansson of 37signals, the small company that makes Basecamp, 2012:** Clearing by hand was easy to forget, so Basecamp put the time of the last change into the cache key. A change creates a new key, and the cache removes old entries when it is full. A changed item also updates the time of its parents. "You never update the content after it’s been written and you never try to expire it either." **For you:** For parts of web pages this avoids clearing completely. You still read the record to know the key, and every parent must get the new time. https://signalvnoise.com/posts/3113-how-key-based-cache-expiration-works

## Patterns in it
- [Cache-Aside](patterns/cache-aside.md): Read the cache first, load from the source on a miss, then store the result with a TTL. The TTL is the backstop for a lost purge.
- [Cache Invalidation](patterns/cache-invalidation.md): Every write path purges, or moves to a new generation of, each key built from the changed rows, and does so once the change is committed or about to commit. It also stops late fills. Reject or isolate a fill that started from data older than the purge, using a short tombstone, a generation number in the key, or a lease token. Generations and leases order fills against purges, but a fill that starts after the purge must also read a source that has the write.
- [Cache Stampede Prevention](patterns/cache-stampede-prevention.md) (optional): After a purge or expiry of a hot key, let one caller rebuild while the others reuse a recent value or wait briefly.
- [Outbox Pattern](patterns/outbox.md) (optional): Record the purge in the same transaction as the write, so that a crash after commit cannot lose it. Use it when the TTL is too long to be the only backstop.
- [Publish-Subscribe](patterns/publish-subscribe.md) (optional): Broadcast purges when each server or region holds its own copy.
- [Distributed Cache](patterns/distributed-cache.md) (optional): Hold one shared copy, so that a purge reaches all servers at once.
- [Read Replica](patterns/read-replica.md) (optional): If fills read from replicas, their lag decides how long a purge must hold off new values. Otherwise fills must read the primary.

## Related pages
- [Keep all data in one relational database, or move some of it to a different kind of store](choose-where-to-store-data.md)
- [Delete everything about a user or customer, in every store, and be able to show it](delete-a-users-data-completely.md)
- [Choose how application data reaches a warehouse for reports](move-app-data-to-a-warehouse.md)
- [Take a payment or order and reliably tell other services](pay-and-notify.md)

## How it fits together
Our summary, not evidence.
1. Read the key. On a valid hit, return it.
2. On a miss, note the current generation or lease BEFORE reading the source. With tombstones, the marker left in the cache plays this role.
3. Load the value from the source. If replicas can lag, use the primary, or a tombstone that outlives the lag. A generation number alone does not help here, because a fill that starts after the purge can still read an old row from a replica.
4. Store the value conditionally. Do nothing if a tombstone is present, or write under the generation noted earlier.
5. Always set a TTL, even when purging is expected to work.
6. On a write, change the database first, then purge. Purge with a tombstone that outlives replica lag plus the longest normal fill, or increase the generation.
7. Purge when a row is created too, if "not found" answers or lists are cached.
8. Deliver the purge to every place that holds a copy, and retry if delivery fails.
9. For hot keys, take a short lock for the rebuild so that a purge does not send every request to the database.

## What must stay true
- **A fill that read data older than a write, whether it started early or read a lagging replica, never becomes the current cached value after that write's purge.** cache-invalidation, its protection against late fills. A reader loads the old row, the writer commits and deletes the key, then the reader stores the old row. Users see the old name, role or permission until the TTL ends, although the database is correct and the purge worked.
- **Every write path issues a purge for every key derived from the rows it changes.** A write path that forgets a derived key, such as a list or a count, leaves that view showing the old data while the detail page shows the new data. A purge can still be lost in a crash after commit. The TTL limits that damage, and the optional outbox closes the gap.
- **No entry is trusted for longer than its TTL, whatever happened to its purge.** cache-aside with a TTL. One dropped purge message then leaves a wrong value in place until somebody clears the cache by hand.

## Tests worth having
- **Slow reader races a writer:** Pause a fill after it reads the old row. Commit an update and purge the key. Then let the fill store its value and read the key again. Expect: The read returns the new row. The old value is rejected, or sits under a generation that nobody reads.
- **Refill from a lagging replica:** Stop replay on a replica, update a row, purge, and read at once so that the miss is served by that replica. Resume replay, wait for the hold-off to end, and read again. Expect: The last read returns the new row. The lagging value was never stored as a normal long-lived entry.
- **Crash between commit and purge:** Kill the writer straight after the database commit and before it purges. Expect: The purge is delivered on recovery if an outbox is used. Otherwise the old value disappears no later than the TTL.
- **Slow fill outlives the tombstone:** Make a fill take longer than the tombstone lifetime, with a write in the middle. Expect: The value is not cached, or is cached with a short TTL. If this fails, use generations instead of tombstones, with fills that read the primary.
- **Hot key purge (when stampede prevention is included):** Send 200 concurrent reads for one key immediately after it is purged. Expect: The source sees a small, bounded number of rebuilds, not 200, and no response contains a value from before the purge.

## wikimedia/mediawiki
The wiki software that runs Wikipedia. GitHub hosts a mirror of the Gerrit repository, so discussion lives in Gerrit and Phabricator rather than in pull requests. License: GPL-2.0-or-later.

**Limits of this example:** Uses tombstones, not generations, so safety depends on time. The code states that replica lag must stay below the 11-second hold-off or the database must already be read-only. Until August 2026 it also shortened or refused caching of data read long ago or from a lagged replica. That logic was removed on purpose, so the current set path has no check for a fill that began before a purge and finishes after its tombstone expires, although a leftover code comment still describes one. It would fail the "Slow fill outlives the tombstone" test. Callers must also remember to call delete() themselves.

**Code and documents:**
- The race that the tombstone exists to stop, the lag bound it relies on, and why to purge just before commit in long transactions. https://github.com/wikimedia/mediawiki/blob/516bddd2fded/includes/libs/ObjectCache/WANObjectCache.php#L892-L932
- delete() writes a short-lived marker over the value instead of removing the key. https://github.com/wikimedia/mediawiki/blob/516bddd2fded/includes/libs/ObjectCache/WANObjectCache.php#L954-L987
- The store step is conditional. A miss uses add and other fills use merge, so neither replaces a tombstone. https://github.com/wikimedia/mediawiki/blob/516bddd2fded/includes/libs/ObjectCache/WANObjectCache.php#L866-L890
- One caller takes a rebuild lock. During hold-off, others may by default reuse only a value stored after the last purge. That is judged by when it was stored, so it may still come from a lagged replica. Callers can opt in to older values. https://github.com/wikimedia/mediawiki/blob/516bddd2fded/includes/libs/ObjectCache/WANObjectCache.php#L1648-L1693

**What the authors wrote** (the part after the quote is our reading):
- 2015-04-23 (commit): "It also aims to make purging more reliable in" The first version. The authors present reliable purging across sites as a goal of the class, not as an afterthought to storing values. https://github.com/wikimedia/mediawiki/commit/3a1f8b111132
- 2017-10-24 (commit): "This stores values for very short times while the main" Refusing writes during hold-off made hot keys expensive. Our interpretation is that the short-lived second key trades a little freshness for less load. The next two fixes show that it also opened a new way to return old values. https://github.com/wikimedia/mediawiki/commit/6b2f13b055c8
- 2019-03-04 (commit): "fix getWithSetCallback() to disregard interim values" The stopgap value could itself be older than the newest purge. The authors describe the effect as small, about a second, and also mention test failures. The commit was mainly about reducing cache traffic. https://github.com/wikimedia/mediawiki/commit/b707afa7f485
- 2026-08-04 (commit): "WANObjectCache: First round of removal of lag protection logic" The commit points to Phabricator task T424357 for its reasons. There the authors say that lag is now usually about 0.2 seconds, that badly lagged replicas are avoided anyway, and that the code was too complex. They chose simplicity over covering a rare race. https://github.com/wikimedia/mediawiki/commit/185d8548fd56
- 2026-12-12 (commit): "it is another to return a value the caller told is stale." A bug fixed eleven years after the first version. Stampede protection could return values from before the purge. The authors separate a possibly lagged read from a value already known to be stale. https://github.com/wikimedia/mediawiki/commit/ba6364fd2aae

## getsentry/sentry
Error tracking and performance monitoring platform, run as a hosted service and self-hosted. This cache holds results of calls between its control and cell deployments. License: FSL-1.1-ALv2.

**Limits of this example:** Uses generation numbers stored in the database, so each cached read still costs one small version query. The number protects against slow fills, not against a source that reads from a lagging replica. It has no rebuild lock, so concurrent misses all call the source. User.update passes flush=False, so the purge arrives when the outbox is processed and reads can be stale until then. The licence is source-available, not OSI-approved.

**Code and documents:**
- The version is read first and becomes part of the cache key. A fill that started before the purge lands under an old version that later readers do not request. https://github.com/getsentry/sentry/blob/3f59f736a653/src/sentry/hybridcloud/rpc/caching/impl.py#L29-L70
- Invalidation increases the version under a row lock, so concurrent purges cannot lose an increment. https://github.com/getsentry/sentry/blob/3f59f736a653/src/sentry/hybridcloud/models/cacheversion.py#L17-L28
- The user change and its outbox rows are saved in one transaction, so a crash cannot separate them. https://github.com/getsentry/sentry/blob/3f59f736a653/src/sentry/users/models/user.py#L223-L235
- The outbox handler clears both cached forms of the user in the target cell. https://github.com/getsentry/sentry/blob/3f59f736a653/src/sentry/users/models/user.py#L686-L691

**What the authors wrote** (the part after the quote is our reading):
- 2023-09-29 (commit): "Introduce a caching mechanism that is reliable and supports read" The first version was built for a correctness goal, no stale reads after a write, and tried on one call (get_user) before wider use. https://github.com/getsentry/sentry/commit/cb3fe96dfd45
- 2024-11-19 (commit): "It also rarely changes are sentry-app" The authors chose the next call to cache by high volume and low change rate, which is the right test for this design. https://github.com/getsentry/sentry/commit/15cb8dee5b46
- 2025-07-28 (commit): "We're seeing a higher than expected key clear rate" Purge rate was treated as a health signal. The authors added sampled logging before guessing at a fix. https://github.com/getsentry/sentry/commit/27b9ef53a3f6
- 2025-07-30 (commit): "the source of those writes is invalid cache data being evicted because" List entries were stored in a shape that the reader rejected, so reads kept purging and refilling. Our interpretation is that results stayed correct, because each failed read fell back to the source, so only the extra writes gave it away. https://github.com/getsentry/sentry/commit/0bdd13204659

## mattermost/mattermost
Team messaging server used in self-hosted and cloud deployments, with clustered servers and read replicas. License: AGPL-3.0-only.

**Limits of this example:** Has no general guard against late fills. It fixes known cases by filling from the primary, which removes replica lag from the race but not a slow reader. In the session read, only team membership is always read from the primary. Channel lookups still fill the cache from a replica, and their cluster purge is sent best-effort, so that path can keep an old value until expiry. The source has other licence terms as well as the AGPL.

**Code and documents:**
- Team membership, which is cached inside the session, is always loaded from the primary. https://github.com/mattermost/mattermost/blob/0d64fc2f7d99/server/channels/store/sqlstore/session_store.go#L87-L124
- A session purge clears the local copy and is then broadcast to the other servers with reliable delivery. https://github.com/mattermost/mattermost/blob/0d64fc2f7d99/server/channels/app/platform/session.go#L105-L116
- Channel writes go to the database first and purge second. The read path below stores whatever it loads, without a freshness check. https://github.com/mattermost/mattermost/blob/0d64fc2f7d99/server/channels/store/localcachelayer/channel_layer.go#L240-L274
- The general purge helper uses best-effort delivery, so expiry is the backstop when a message is lost. https://github.com/mattermost/mattermost/blob/0d64fc2f7d99/server/channels/store/localcachelayer/layer.go#L697-L713

**What the authors wrote** (the part after the quote is our reading):
- 2020-10-30 (pull request, merged): "Surprise surprise, it gets the stale value. Sticks it into the cache." The clearest account of the race in these examples. The purge message travelled faster than replication, so the purge itself triggered the stale fill. The authors call their fix, reading from the primary, temporary. The same call is still in the code linked above. https://github.com/mattermost/mattermost/pull/16170
- 2026-03-21 (pull request, merged): "newly created channels were never added to `channelByIdCache`" The fix stores the new channel in the cache at write time, so an immediate read does not fall through to a lagging replica. It helps only servers that see that cache. https://github.com/mattermost/mattermost/pull/35728

## Lessons
- Deleting a key is not enough. MediaWiki, Sentry and Mattermost all had to deal with an old value being written back after the purge.
- Purges can arrive before replicas catch up. Mattermost traced a real bug in clustered servers to this, and MediaWiki documents the same race as the reason for its hold-off.
- Tombstones are cheap but depend on time limits. Generation keys (Sentry) handle slow fills without a time limit, but they add a version lookup to each read and still need a source that is up to date.
- Stampede protection can reintroduce staleness. MediaWiki fixed this in 2019 and again in 2026, so test both features together.
- Protection has a price in complexity. MediaWiki removed its extra lag checks in 2026 once lag was small, and accepted a rare stale value. Decide how costly one is for you before you copy either choice.
- Watch the purge rate. Sentry found a broken cache entry format through unexpected purge writes, not through user reports.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/cache-with-safe-invalidation/
