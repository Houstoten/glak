# Elect one leader among several servers

Run several copies of a service, but let only one of them do a certain job at a time. When that copy dies or loses contact, another takes over without two copies ever changing the same data.

## In short

**Usual way:** Most teams never write a leader election. They run one copy of a scheduler, use the scheduled jobs of their platform, or let a job library take a lock in the database they already have. This is our judgement, supported by libraries that work this way. You need a real election with protection against an old leader only when two active copies could damage data.

**Simpler option:** Run one replica with automatic restart. If you already have a SQL database, hold a row or advisory lock on the same connection and in the same transaction as the writes it protects. Do not write your own consensus protocol. For scheduled jobs, look at your job library first. Many, such as Quartz, already use a lock in the database so that only one server starts a job.

**Too much when:** A restart gap of a minute is acceptable. Run one copy and let the platform restart it. The work can be split into independent items. Let every copy claim items from a queue.

**Traps:**
- **At most one candidate can take the lock for a given term.** Without optimistic-concurrency-control, two candidates read a free lock and both write their name. Both start, and users see jobs run twice.
- **Writes from a former leader are refused, even if it does not know that it lost.** Without fencing-token, a leader that was paused by garbage collection or a network fault wakes up and completes an old write. It overwrites the new leader's work, and users see changes disappear.
- **A leader that can still run its own timer stops before anyone else may start.** Without heartbeat-lease and a renewal deadline shorter than the lease, a leader cut off from the lock store never learns that it must stop, and users see two leaders at work for as long as the fault lasts. A frozen process cannot run its timer, which is why fencing is also required.
- **A dead leader is always replaced.** Without heartbeat-lease, the lock of a crashed server stays forever. The job silently stops until a person deletes the lock.

**Try first:** Freeze the leader process for twice the lease duration while a write is prepared, wait for a new leader, then resume the old one. Expect: The old leader's write is refused by the receiver or storage, and the old leader stops.

**Sources:**
- Quartz Scheduler documentation, clustering with a database: "the first node to acquire it (by placing a lock on it) is the node that will fire it" https://www.quartz-scheduler.org/documentation/quartz-2.3.0/configuration/ConfigJDBCJobStoreClustering.html
- GitHub, a very large platform for source code, 2018: A network break split two data centers. The automatic system chose new main databases on the other coast while the old ones held a few seconds of writes that had not been copied. Both sides then had data that the other lacked, and service was degraded for 24 hours and 11 minutes. https://github.blog/2018-10-30-oct21-post-incident-analysis/
- kubernetes/kubernetes: The authors say plainly that two clients may act as leader, and that only local clocks are used to judge expiry. https://github.com/kubernetes/kubernetes/blob/be76cbd32f69/staging/src/k8s.io/client-go/tools/leaderelection/leaderelection.go#L17-L28
- apache/flink: The receiver handles a message only if its token matches. A receiver that is not leader has no token and refuses everything fenced. https://github.com/apache/flink/blob/d60828a17234/flink-rpc/flink-rpc-akka/src/main/java/org/apache/flink/runtime/rpc/pekko/FencedPekkoRpcActor.java#L64-L109
- apache/hbase: Candidates race to create one short-lived node in ZooKeeper. The loser records that an active master exists and waits. https://github.com/apache/hbase/blob/92b89a6cdd2c/hbase-server/src/main/java/org/apache/hadoop/hbase/master/ActiveMasterManager.java#L232-L264

## Fits when
- A job must have one active worker, such as a scheduler, a cluster controller or a coordinator, and must survive a server crash.
- Two active copies would cause conflicting writes, duplicate commands or lost updates.
- You already run a consistent store that can do conditional writes, such as etcd, ZooKeeper, the Kubernetes API or a SQL database.

## Too much when
- A restart gap of a minute is acceptable. Run one copy and let the platform restart it.
- The work can be split into independent items. Let every copy claim items from a queue.
- Every write is already conditional or idempotent, so a second worker is only wasteful, not harmful.

## Simpler option
Run one replica with automatic restart. If you already have a SQL database, hold a row or advisory lock on the same connection and in the same transaction as the writes it protects. Do not write your own consensus protocol. For scheduled jobs, look at your job library first. Many, such as Quartz, already use a lock in the database so that only one server starts a job.

## What most teams do
Most teams never write a leader election. They run one copy of a scheduler, use the scheduled jobs of their platform, or let a job library take a lock in the database they already have. This is our judgement, supported by libraries that work this way. You need a real election with protection against an old leader only when two active copies could damage data.

**The examples below:** All three examples are distributed systems that must do this themselves. The Kubernetes library is the part that ordinary teams reuse, usually inside a controller. Flink and HBase show problems that an ordinary scheduled job does not have.
- Quartz Scheduler documentation, clustering with a database (official docs): "the first node to acquire it (by placing a lock on it) is the node that will fire it" A widely used Java scheduler prevents double starts with a database lock for each run, without one permanent leader. https://www.quartz-scheduler.org/documentation/quartz-2.3.0/configuration/ConfigJDBCJobStoreClustering.html
- Kubernetes documentation, Leases (official docs): "Kubernetes also uses Leases to ensure only one instance of a component is running at any given time." On Kubernetes the ready-made way is a Lease object. https://kubernetes.io/docs/concepts/architecture/leases/
- PostgreSQL documentation, explicit locking (official docs): "PostgreSQL provides a means for creating locks that have application-defined meanings." A common database already has a lock that an application can use for this. https://www.postgresql.org/docs/current/explicit-locking.html

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **GitHub, a very large platform for source code, 2018:** A network break split two data centers. The automatic system chose new main databases on the other coast while the old ones held a few seconds of writes that had not been copied. Both sides then had data that the other lacked, and service was degraded for 24 hours and 11 minutes. "Leader-election within a region is generally safe, but the sudden introduction of cross-country latency was a major contributing factor during this incident." **For you:** The election worked as configured and still caused the outage. Limit where a new leader may start, and practise the change with the whole application running. https://github.blog/2018-10-30-oct21-post-incident-analysis/
- **Marc Brooker, a senior engineer at Amazon Web Services, 2019:** He describes how Amazon teams use leaders. A bad leader can harm the whole system, and a paused leader may go on working after its lock has ended. Teams often make operations safe to repeat, or check versions, so that no leader is needed. "we carefully consider other options before implementing leader election" **For you:** First try to make a second worker harmless. If you need a leader, use an existing lock library and do not write your own. The author sells something here: Amazon sells the workflow service that the article names as another option. https://aws.amazon.com/builders-library/leader-election-in-distributed-systems/
- **Healthchecks.io, a service that watches scheduled jobs, described by its founder, 2022:** The service has one main PostgreSQL server and one copy. No program chooses the new main server. A person decides and runs one command. "I can trigger failover with a single command, but the decision is manual." **For you:** For a small team, a prepared command and a reachable person can replace automatic election. You accept a longer outage, and you avoid two leaders at once. https://blog.healthchecks.io/2022/02/healthchecks-io-hosting-setup-2022-edition/

Not found: No first-hand report was found from a small company whose scheduled job ran twice because of a failed election. The results were posts by unknown authors.

## Patterns in it
- [Leader Election](patterns/leader-election.md): Chooses one candidate through an atomic operation in a consistent store, and tells the others when to try again.
- [Heartbeat and Lease](patterns/heartbeat-lease.md): Gives leadership an end time, so a dead leader is replaced and a cut-off leader knows when to stop.
- [Fencing Token](patterns/fencing-token.md): Marks each term of leadership, so the receiver or the storage can refuse commands from an earlier leader.
- [Optimistic Concurrency Control](patterns/optimistic-concurrency-control.md): Makes taking and renewing the lock a conditional write, so only one of several racing candidates succeeds.
- [Idempotent Operations](patterns/idempotent-operations.md): Lets a new leader repeat a step that the old leader may or may not have finished.
- [Timeout](patterns/timeout.md): Limits every call to the lock store, so a silent store cannot keep the leader waiting past its renewal deadline.
- [Graceful Shutdown](patterns/graceful-shutdown.md) (optional): Stops the work first and then releases the lease, so a planned restart does not wait for expiry.
- [Health Check](patterns/health-check.md) (optional): Restarts a leader that holds the role but can no longer renew it or make progress.
- [Service Registry](patterns/service-registry.md) (optional): Publishes the address and term of the current leader to clients.
- [Quorum](patterns/quorum.md): Works inside the consistent store that the page asks for, such as etcd. Two sides of a network split cannot both get a majority, so they cannot both record a leader.

## Related pages
- [Run a scheduled job once when several servers are up](scheduled-jobs-across-servers.md)
- [Run background jobs with retries](background-jobs-with-retries.md)
- [Run a long workflow that survives crashes](long-running-workflow-that-survives-crashes.md)
- [Restart without dropping requests](restart-without-dropping-requests.md)

## How it fits together
Our summary, not evidence.
1. Each copy starts as a candidate with a unique identity. Include a start time or random part, so a restarted copy is a new candidate.
2. Try to take the lock with an atomic create, or with an update that is conditional on the version just read.
3. If another holder exists, wait. Judge expiry by how long the record has not changed on your own clock, not by the timestamp inside it.
4. Take the new term marker from the same atomic step that won the lock, so a late request from an old leader cannot get a newer one.
5. Register the marker at the storage or receiver, which blocks the previous leader. Do this before reading state.
6. Load the state, finish or repeat unfinished steps, and only then accept work and publish your address.
7. Renew in the background, well before expiry. Give every renewal call its own time limit.
8. Attach the term marker to every command and write. The receiver compares it and refuses an old one.
9. If renewal fails until the renewal deadline, stop writing at once. The deadline must be shorter than the lease, and it counts from before the last successful renewal was sent.
10. On planned shutdown, stop the work, wait for it to finish, then release the lease.

## What must stay true
- **At most one candidate can take the lock for a given term.** Without optimistic-concurrency-control, two candidates read a free lock and both write their name. Both start, and users see jobs run twice.
- **Writes from a former leader are refused, even if it does not know that it lost.** Without fencing-token, a leader that was paused by garbage collection or a network fault wakes up and completes an old write. It overwrites the new leader's work, and users see changes disappear.
- **A leader that can still run its own timer stops before anyone else may start.** Without heartbeat-lease and a renewal deadline shorter than the lease, a leader cut off from the lock store never learns that it must stop, and users see two leaders at work for as long as the fault lasts. A frozen process cannot run its timer, which is why fencing is also required.
- **A dead leader is always replaced.** Without heartbeat-lease, the lock of a crashed server stays forever. The job silently stops until a person deletes the lock.
- **There is one agreed answer to the question of who leads.** Without leader-election through one consistent store, each side of a network split picks its own leader. Users see two different histories, and a person has to reconcile them.
- **A step interrupted by failover ends in the same result as a step done once.** Without idempotent-operations, the new leader repeats a half-finished step and users see a second payment, message or resource.

## Tests worth having
- **Paused leader:** Freeze the leader process for twice the lease duration while a write is prepared, wait for a new leader, then resume the old one. Expect: The old leader's write is refused by the receiver or storage, and the old leader stops.
- **Leader cut off from the lock store only:** Block traffic from the leader to the lock store, but leave its path to the data open. Expect: It stops writing before the lease can expire for others. One new leader takes over.
- **Simultaneous candidates:** Start 20 candidates at once on an empty lock and repeat 1,000 times. Expect: Exactly one wins each time, and the others report the same winner.
- **Crash in the middle of a step:** Kill the leader after an external effect but before the effect is recorded. Expect: The next leader repeats or completes the step, and the effect exists once.
- **Wrong clocks:** Set one candidate's wall clock an hour ahead and another's an hour behind. Expect: No early takeover and no candidate that waits an extra hour.
- **Hanging renewal call:** Make the lock store accept connections but never answer. Expect: Each call times out, the leader steps down by the renewal deadline, and it does not hang while still claiming the role.
- **Uncertain write:** Drop the reply to a successful conditional write. Expect: The leader reads again before deciding, and does not delete data that the write may have made visible.

## kubernetes/kubernetes
Kubernetes. The code is the leader election library in client-go, used by the controller manager, the scheduler and many third-party controllers. License: Apache-2.0.

**Limits of this example:** The package states that it does not provide fencing. The API server does not check the leader's term on ordinary writes. The newer write gate blocks writes inside the client, only for clients wrapped with it, so it narrows the unsafe window but cannot replace a check at the receiver. Staying alive to recover the lease is opt-in. By default a failed renewal ends the run.

**Code and documents:**
- The authors say plainly that two clients may act as leader, and that only local clocks are used to judge expiry. https://github.com/kubernetes/kubernetes/blob/be76cbd32f69/staging/src/k8s.io/client-go/tools/leaderelection/leaderelection.go#L17-L28
- The configuration is rejected unless the leader gives up before others may take over. https://github.com/kubernetes/kubernetes/blob/be76cbd32f69/staging/src/k8s.io/client-go/tools/leaderelection/leaderelection.go#L82-L97
- A candidate restarts its own timer whenever the record changes. It tries the update only after that timer runs out or if the record names no holder. https://github.com/kubernetes/kubernetes/blob/be76cbd32f69/staging/src/k8s.io/client-go/tools/leaderelection/leaderelection.go#L792-L822
- With leadership lost, new writes fail at once and writes still waiting for a response are cancelled. Reads pass. The server may already have applied a cancelled write. https://github.com/kubernetes/kubernetes/blob/be76cbd32f69/staging/src/k8s.io/client-go/tools/leaderelection/writegate.go#L163-L195
- Before releasing, the elector checks a fresh copy of the record, so it cannot clear somebody else's lease. https://github.com/kubernetes/kubernetes/blob/be76cbd32f69/staging/src/k8s.io/client-go/tools/leaderelection/leaderelection.go#L640-L664

**What the authors wrote** (the part after the quote is our reading):
- 2015-11-05 (pull request, merged): "Callbacks are triggered OnStartedLeading and OnStoppedLeading." First version, refactored from an existing script into a library. The record of the leader moved from an etcd key to a Kubernetes object. https://github.com/kubernetes/kubernetes/pull/16830
- 2018-11-13 (pull request, merged): "Adding code to track if the lease election is wedged and report as unhealthy." A leader could get stuck and never step down. The authors added a health check so that the platform restarts it, as a mitigation for a connection problem elsewhere. https://github.com/kubernetes/kubernetes/pull/70971
- 2018-12-27 (commit): "Callers *must* ensure their lease guarded code has completed before the context is cancelled" Early release makes planned restarts faster, but the authors warn that releasing before the work ends lets another process start. They made it optional without saying why. We read the warning as the reason. https://github.com/kubernetes/kubernetes/commit/09890b6c48da
- 2026-03-24 (pull request, merged): "a conflict error can occur if context cancellation races with an inflight" A cancelled renewal can still succeed on the server. The release that followed then failed, because it used an old version of the record. The release now reads again and retries. We infer that before this fix the next leader had to wait for the lease to expire. https://github.com/kubernetes/kubernetes/pull/137988
- 2026-10-27 (commit): "a missed RenewDeadline closes the write gate and calls OnStoppedLeading instead of ending Run." We read this as making short outages of the API server cheaper. The process keeps running but cannot write until it renews the same lease. https://github.com/kubernetes/kubernetes/commit/38677f6673cd
- 2026-11-12 (commit): "pausing only spares it the rejected requests." The authors separate safety from comfort. The gate stops writes, while pausing workers only avoids noise. https://github.com/kubernetes/kubernetes/commit/88842327f816

## apache/flink
Apache Flink, a stream processing engine. The code elects the active JobManager and protects messages and stored state from an old one. License: Apache-2.0.

**Limits of this example:** The token is a random session id compared for equality, not a growing number, so a receiver must already know the current one. With the current Kubernetes setup, job checkpoint pointers live in a different object from the lock and are written without the leadership check. Only stores kept in the lock object, such as execution plans, still get it. So the storage side is fenced for some data and not for all.

**Code and documents:**
- The receiver handles a message only if its token matches. A receiver that is not leader has no token and refuses everything fenced. https://github.com/apache/flink/blob/d60828a17234/flink-rpc/flink-rpc-akka/src/main/java/org/apache/flink/runtime/rpc/pekko/FencedPekkoRpcActor.java#L64-L109
- A component publishes its address only if its session is still the current one, so a late confirmation is dropped. https://github.com/apache/flink/blob/d60828a17234/flink-runtime/src/main/java/org/apache/flink/runtime/leaderelection/DefaultLeaderElectionService.java#L327-L364
- When lock and data share one object, the holder is checked in the same conditional update as the data. It compares the holder's identity, not a term. A null identity skips the check. https://github.com/apache/flink/blob/d60828a17234/flink-kubernetes/src/main/java/org/apache/flink/kubernetes/highavailability/KubernetesStateHandleStore.java#L562-L577
- Checkpoint data uses a separate object for each job and skips the check, while execution plans use the lock object and keep it. https://github.com/apache/flink/blob/d60828a17234/flink-kubernetes/src/main/java/org/apache/flink/kubernetes/highavailability/KubernetesLeaderElectionHaServices.java#L146-L160

**What the authors wrote** (the part after the quote is our reading):
- 2017-09-03 (commit): "filter out old messages or messages which originate from a split brain situation" The authors assume that two leaders can exist for a while and make receivers refuse the old one. https://github.com/apache/flink/commit/1804aa33d099
- 2017-09-21 (commit): "a component which is not the leader will set its fencing token to null" A caller can now tell "you hold an old term" from "I am not the leader". We read this as making failover easier to diagnose. https://github.com/apache/flink/commit/42cc3a2a9c41
- 2021-05-04 (pull request, closed without a merge on GitHub): "might lead into situations where the data was actually written but the request still failed" A failed write is not proof that nothing was written. The authors stopped deleting state in the uncertain case, because a visible pointer could still refer to it. GitHub shows the PR as closed, because the change was added to the main branch as separate commits. https://github.com/apache/flink/pull/15832
- 2022-01-26 (commit): "This commit disables the leadership tests done by the KubernetesCheckpointIDCounter and the KubernetesStateHandleStore" Moving to one election per process separated the lock from the job data, so the atomic check was no longer possible there. We read this as giving up some fencing for fewer elections. https://github.com/apache/flink/commit/fef375e571ef
- 2024-02-01 (commit): "One LeaderElector can only be used until the leadership is lost." A client library upgrade changed what happens after losing the role. The authors now create a new elector each time and added a test for loss of leadership. https://github.com/apache/flink/commit/927972ff4ad6

## apache/hbase
Apache HBase, a distributed database. The code elects the active master and hands its private state to the next one. License: Apache-2.0.

**Limits of this example:** Expiry is left to the ZooKeeper session, not to a lease in the application. The new master fences the old one by renaming its log directory and taking over the lease of its open log files. This protects the master's own stored state and depends on a file system with such leases, like HDFS. Commands to region servers do carry a growing number, the master's active time. In the code we read, region servers only send it back, and an old master uses it to refuse reports meant for a newer one. We found no check that lets a region server refuse a command from an old master.

**Code and documents:**
- Candidates race to create one short-lived node in ZooKeeper. The loser records that an active master exists and waits. https://github.com/apache/hbase/blob/92b89a6cdd2c/hbase-server/src/main/java/org/apache/hadoop/hbase/master/ActiveMasterManager.java#L232-L264
- A change notice is only a hint. The code reads the current state again and sets a new watch in the same call. https://github.com/apache/hbase/blob/92b89a6cdd2c/hbase-server/src/main/java/org/apache/hadoop/hbase/master/ActiveMasterManager.java#L182-L216
- Before opening the state, the new master marks the old log directory dead and takes over its files. Then it replays them. https://github.com/apache/hbase/blob/92b89a6cdd2c/hbase-server/src/main/java/org/apache/hadoop/hbase/master/region/MasterRegion.java#L372-L408
- A master that cannot save its state stops itself, after limited retries for a busy store, so another master can continue. https://github.com/apache/hbase/blob/92b89a6cdd2c/hbase-server/src/main/java/org/apache/hadoop/hbase/master/region/MasterRegion.java#L160-L190
- Each new master takes a term number greater than the last saved one, even if its clock is behind. If the clocks are too far apart, it refuses to start. https://github.com/apache/hbase/blob/92b89a6cdd2c/hbase-server/src/main/java/org/apache/hadoop/hbase/master/MasterActiveTimeStore.java#L69-L94

**What the authors wrote** (the part after the quote is our reading):
- 2011-10-27 (commit): "Start of new-version master fails if old master's znode is hanging around" We read this as a lesson that other versions read the leader record during an upgrade. The change added a version prefix to the stored name and still accepts the old format. https://github.com/apache/hbase/commit/bf0f06c569d3
- 2013-05-15 (commit): "Backup master will never come up if primary master dies during initialization" The waiting master mistook an old "cluster is down" state for a shutdown order. It now reacts only to a shutdown that happens while it waits. https://github.com/apache/hbase/commit/f729fcd4ec40
- 2025-04-23 (commit): "Procedure gets stuck if the procedure state cannot be persisted" The master stayed active although it could not record progress. Before, only a log sync timeout stopped it. Now any lasting failure to save does, so that the next master can resume. https://github.com/apache/hbase/commit/f0e069e50928
- 2025-05-14 (commit): "Master crashed because of failing to update master region" The new abort rule was too eager. A client's expired call deadline could stop the master, so state updates no longer inherit that deadline. https://github.com/apache/hbase/commit/91ecd467410d
- 2026-11-30 (commit): "Master active time can go backwards after a failover to a master whose clock is behind" The term number came from the wall clock, so a newer master could get a smaller one. The authors now save the last number and always go above it. https://github.com/apache/hbase/commit/df3191bb3917

## Lessons
- Assume two leaders will overlap. Kubernetes says so in its documentation, and Flink built its message check for that case.
- Fence where the damage happens. A check inside the old leader helps, but a frozen process cannot check anything.
- Keep the lock and the protected data in one object if you can. Flink lost its atomic check for job data when it separated them.
- Treat a failed write as unknown, not as undone. Flink stopped deleting state after an uncertain write.
- A leader that cannot save its state should step down, but do not let one client's timeout trigger that. HBase needed both changes within a month.
- Do not take the term number from a clock alone. HBase had to save the last number, because a new master's clock can be behind.
- Test the second election, not only the first. Flink and HBase both fixed bugs that appeared only after leadership was lost or not completed.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/elect-one-leader/
