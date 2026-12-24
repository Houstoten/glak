# Split data across servers and move it safely

Divide data that no longer fits one server into parts, and move parts between servers as load changes. Reads and writes keep going to the right owner, and no accepted write is lost during a move.

## In short

**Usual way:** Most teams never split their data across servers. They use a larger server, better indexes, a replica and perhaps partitions inside one database. This is our judgement, but the guidance of cloud providers points the same way. If one server is really not enough, the usual choice is a database that splits and moves data by itself. You need your own method only when writes or data size pass the largest server and no such database fits.

**Simpler option:** Stay on one server, and use table partitioning for old data. If you must split, start with many logical parts on few servers and a small table that maps each part to a server. Move a part by hand in a short write pause.

**Too much when:** One primary with read replicas still has room. Only reads are slow, or only old data is large. Most queries need joins or transactions across all keys.

**Traps:**
- **At any moment, at most one owner accepts writes for a key.** Without fencing-token, a delayed command from an earlier move can open the old owner again, and two servers accept writes. Users see saved data disappear. The number alone cannot stop an old owner that has not heard about the move. That needs the confirmed stop in live-shard-migration, or a lease.
- **Every write accepted by the old owner exists at the new owner before the switch.** Without live-shard-migration in the right order (stop, drain, record position, catch up, switch), the last writes stay behind on the old server.
- **A crash in the middle of a move leaves it either cancelled or completed.** Without durable-execution, nobody knows if the switch happened. Users see errors for that part until a person repairs the map.
- **Adding a server moves only a small share of the keys.** Without virtual-partitions, for example with hash modulo server count, almost every key changes its place, and the whole system slows down.

**Try first:** Write numbered records to one part without pause while it moves 100 times, and include transactions longer than the switch timeout. Expect: Every acknowledged record exists once at the final owner.

**Sources:**
- Azure Architecture Center, Sharding pattern: "Your data volume and throughput fit within a single database instance, even with projected growth." https://learn.microsoft.com/en-us/azure/architecture/patterns/sharding
- Notion, a company with a tool for notes and documents, 2021: Notion split one PostgreSQL database into 480 logical parts on 32 databases, by workspace. They wrote changes to a log, copied old data, compared both sides, and switched in five minutes of planned downtime. They say that they began too late, and that one more week of work might have avoided the downtime. https://www.notion.com/blog/sharding-postgres-at-notion
- vitessio/vitess: The order is stop writes, finish writes in progress, record the position, then wait for the target. A failure in one of these steps cancels the switch. A lost lock only returns an error. https://github.com/vitessio/vitess/blob/9d22e33575ef/go/vt/vtctl/workflow/server.go#L3438-L3508
- apache/kafka: The comment describes the move as two saved records with a wait between them. First add the new replicas, then remove the old ones. https://github.com/apache/kafka/blob/53bce3141527/metadata/src/main/java/org/apache/kafka/controller/ReplicationControlManager.java#L2309-L2329
- apache/hbase: Several measures of imbalance are combined into one cost, and this check skips balancing while it is below the threshold. Checks just above it, such as an idle server, can start balancing anyway. https://github.com/apache/hbase/blob/92b89a6cdd2c/hbase-balancer/src/main/java/org/apache/hadoop/hbase/master/balancer/StochasticLoadBalancer.java#L458-L490

## Fits when
- Data or write traffic is more than one large server can handle, even after indexing, caching and archiving.
- Most requests carry a key, such as a customer id, that can decide where the data lives.
- Servers are added, removed or replaced while users are active.

## Too much when
- One primary with read replicas still has room. Only reads are slow, or only old data is large.
- Most queries need joins or transactions across all keys.
- A managed database already splits and moves the data for you.

## Simpler option
Stay on one server, and use table partitioning for old data. If you must split, start with many logical parts on few servers and a small table that maps each part to a server. Move a part by hand in a short write pause.

## What most teams do
Most teams never split their data across servers. They use a larger server, better indexes, a replica and perhaps partitions inside one database. This is our judgement, but the guidance of cloud providers points the same way. If one server is really not enough, the usual choice is a database that splits and moves data by itself. You need your own method only when writes or data size pass the largest server and no such database fits.

**The examples below:** None of the examples is an ordinary application. Vitess, Kafka and HBase are the systems that do this work for others, so read them to understand a move, not as something to build.
- Azure Architecture Center, Sharding pattern (official docs): "Your data volume and throughput fit within a single database instance, even with projected growth." The page names this as a case where sharding might not be suitable, and we think that it describes most ordinary applications. https://learn.microsoft.com/en-us/azure/architecture/patterns/sharding
- Azure Architecture Center, Sharding pattern, when to use (official docs): "Before you design a custom sharding layer, determine which sharding responsibilities your data platform already handles." The advice is to use what the database offers before writing your own sharding. https://learn.microsoft.com/en-us/azure/architecture/patterns/sharding

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Notion, a company with a tool for notes and documents, 2021:** Notion split one PostgreSQL database into 480 logical parts on 32 databases, by workspace. They wrote changes to a log, copied old data, compared both sides, and switched in five minutes of planned downtime. They say that they began too late, and that one more week of work might have avoided the downtime. "we waited until our existing database was heavily strained, which meant we had to be very frugal with migrations" **For you:** Start while the database still has room to do the copy, and use many logical parts with a number that divides well. A short planned stop is a fair choice for a small team. https://www.notion.com/blog/sharding-postgres-at-notion
- **David Heinemeier Hansson of 37signals, a small company, about its product Basecamp, 2009:** Basecamp put its database on a server with more memory instead of splitting it, and planned to do so again. They saw one real pain: changing the layout of a huge table took very long. "We just don’t need to pay the complexity tax yet, so we don’t." **For you:** Buy a larger server while you can, and spend the time on the product. It is an old text, but the order still holds; watch slow table changes as an early sign. https://signalvnoise.com/posts/1509-mr-moore-gets-to-punt-on-sharding
- **Figma, a company with a design tool, 2024:** Figma first moved groups of tables to their own databases, which was easier and gave them time. Only then did they split single tables over several servers. They had to build a query proxy, and some queries and transactions no longer work across parts. They plan to look again at ready products. "it took our team roughly nine months to shard our first table" **For you:** Moving whole groups of tables is the step before sharding. Compare nine months of a database team with the price of a managed database that splits data for you. https://www.figma.com/blog/how-figmas-databases-team-lived-to-tell-the-scale/

## Patterns in it
- [Sharding](patterns/sharding.md): Decides which part a key belongs to, and keeps one trusted map from part to server.
- [Virtual Partitions](patterns/virtual-partitions.md): Uses many more parts than servers, so a part moves whole and most keys stay where they are.
- [Live Shard Migration](patterns/live-shard-migration.md): Copies a part, follows new changes, stops old writes, waits for the copy to catch up and then switches the owner.
- [Fencing Token](patterns/fencing-token.md): Gives each ownership period a number, so late commands, writes and reports from an earlier period are refused by whoever knows the newer number.
- [Durable Execution](patterns/durable-execution.md): Saves each step of a move, so a new coordinator continues or cancels it after a crash.
- [Throttle](patterns/throttle.md): Limits how many parts move at once and how fast, so moves do not take capacity from users.
- [Hysteresis](patterns/hysteresis.md): Starts a rebalance only when the imbalance is clearly above a threshold, so parts do not move back and forth.
- [Change Data Capture (CDC)](patterns/change-data-capture.md) (optional): Feeds changes from the old owner to the new one when the storage engine has no replication of its own.
- [Heartbeat and Lease](patterns/heartbeat-lease.md) (optional): Makes an owner stop by itself when it loses contact, so a part can move away from a server that does not answer.
- [Leader Election](patterns/leader-election.md) (optional): Keeps one coordinator in charge of placement, when several could run.
- [Reconciliation](patterns/reconciliation.md) (optional): Compare the part at the old and the new owner before the old copy is deleted.
- [Distributed Lock](patterns/distributed-lock.md) (optional): Stops two moves or switches of the same data from running at once. The work must stop safely if the lock is lost.

## Related pages
- [Run a long workflow that survives crashes](long-running-workflow-that-survives-crashes.md)
- [Run a scheduled job once when several servers are up](scheduled-jobs-across-servers.md)
- [Elect one leader among several servers](elect-one-leader.md)
- [Measure what each item, request or customer costs](measure-what-each-item-or-customer-costs.md)

## How it fits together
Our summary, not evidence.
1. Choose a key that appears in most requests and spreads the load. Map keys to many parts, and parts to servers.
2. Measure the load for each server. Do nothing while the imbalance is below the threshold or servers are failing.
3. Pick a few moves that improve the balance. Save each plan before starting it.
4. Copy the part to the new server while the old one still serves it. Then stream new changes.
5. When the copy is nearly current, stop writes at the old owner, save the stop there and wait for writes in progress to finish.
6. If the old owner does not confirm the stop, cancel. Go on without it only after its lease has ended or the storage refuses its writes, and only if its last writes can be read from a replica or a shared log.
7. Record the old owner's last position now, not earlier. Wait until the new owner has reached it.
8. Save the decision to switch. Before this point any failure cancels the move. After it, every failure must be finished forward.
9. Raise the ownership number, allow writes at the new owner and update the map. Clients with an old map are refused and reload it.
10. Keep a way back, such as copying changes in reverse, until the result is checked. Then delete the old copy.

## What must stay true
- **At any moment, at most one owner accepts writes for a key.** Without fencing-token, a delayed command from an earlier move can open the old owner again, and two servers accept writes. Users see saved data disappear. The number alone cannot stop an old owner that has not heard about the move. That needs the confirmed stop in live-shard-migration, or a lease.
- **Every write accepted by the old owner exists at the new owner before the switch.** Without live-shard-migration in the right order (stop, drain, record position, catch up, switch), the last writes stay behind on the old server.
- **A crash in the middle of a move leaves it either cancelled or completed.** Without durable-execution, nobody knows if the switch happened. Users see errors for that part until a person repairs the map.
- **Adding a server moves only a small share of the keys.** Without virtual-partitions, for example with hash modulo server count, almost every key changes its place, and the whole system slows down.
- **All routers can find the current owner.** Without sharding with one trusted map, routers disagree, and users see "not found" for data that exists.
- **Moving data does not take the service down.** Without throttle, adding a server to an overloaded cluster starts many copies at once, and users see timeouts when help was expected.
- **With steady load, automatic movement stops.** Without hysteresis, small changes in measurements move the same parts back and forth. Users see regular short pauses.

## Tests worth having
- **Writes during the switch:** Write numbered records to one part without pause while it moves 100 times, and include transactions longer than the switch timeout. Expect: Every acknowledged record exists once at the final owner.
- **Coordinator crash at every step:** Kill the coordinator after each saved step in turn, then start another. Expect: Before the decision point the old owner serves again. After it, the move completes. There is never a part without an owner for good.
- **Caller gives up after the decision:** Cancel the client request right after the switch is recorded. Expect: The remaining steps still finish.
- **Old owner returns:** Pause the old owner before it confirms the stop, try to switch, then resume it and send it writes with the old map. Expect: The switch is cancelled or waits until the old owner's lease has ended. There are never two owners. If the part has moved, the old owner refuses the writes and its late reports are ignored.
- **Target fails during the copy:** Stop the new server when the copy is half done. Expect: The old owner still serves. The move is retried elsewhere or cancelled, and the number of healthy copies does not fall.
- **Add a server at peak load:** Add one empty server at 80 percent load. Expect: Moves stay below the limit, latency stays within its target, and movement stops when balanced.
- **Noise around the threshold:** Vary load by a few percent for an hour. Expect: No part moves twice.

## vitessio/vitess
Vitess, a CNCF system for running sharded MySQL. The code switches writes from old shards to new ones at the end of a reshard or table move. License: Apache-2.0.

**Limits of this example:** An operator starts the reshard and the switch. This code has no automatic balancer or threshold. Safety during the switch comes from locks with a time limit, disabled shards and saved journals, not from an ownership number on every request. The switch changes several records without one transaction, so a failed cancel can still need manual work. If the lock itself is lost in the middle, the code returns an error and does not cancel, so writes can stay stopped until somebody runs the command again or cancels.

**Code and documents:**
- The order is stop writes, finish writes in progress, record the position, then wait for the target. A failure in one of these steps cancels the switch. A lost lock only returns an error. https://github.com/vitessio/vitess/blob/9d22e33575ef/go/vt/vtctl/workflow/server.go#L3438-L3508
- A saved journal marks the decision. A later attempt that finds it cannot cancel and completes the remaining steps. https://github.com/vitessio/vitess/blob/9d22e33575ef/go/vt/vtctl/workflow/server.go#L3561-L3601
- Every target stream must reach the recorded source position before a time limit. Then target positions are kept for the reverse stream. https://github.com/vitessio/vitess/blob/9d22e33575ef/go/vt/vtctl/workflow/traffic_switcher.go#L1079-L1112
- Cancelling allows writes at the source again and restarts copying, even if the original caller has gone away. https://github.com/vitessio/vitess/blob/9d22e33575ef/go/vt/vtctl/workflow/traffic_switcher.go#L1197-L1239

**What the authors wrote** (the part after the quote is our reading):
- 2019-10-19 (commit): "migrater: reverse replication before journaling" The way back must exist before the decision is final. We read the change of order as making sure that new writes can always be copied back. https://github.com/vitessio/vitess/commit/b81270509173
- 2022-01-06 (pull request, merged): "no lost writes occur due to long running transactions" Refusing new writes was not enough when moving tables, because open transactions could still commit. The switch now takes table locks to wait for them. https://github.com/vitessio/vitess/pull/9481
- 2024-08-09 (pull request, merged): "Logically we should get the replication source positions AFTER all of the other work is done" The position could be recorded before the last writes had finished. Nobody had reported lost data, but the authors fixed the order from reasoning alone. https://github.com/vitessio/vitess/pull/16572
- 2024-12-05 (pull request, merged): "rollback steps will happen independent of any timeouts on the client side" The undo path used the caller's time limit, so an expired call could not repair itself. https://github.com/vitessio/vitess/pull/17340
- 2026-03-19 (pull request, merged): "the operation is already past its point of no return, but it was still using the caller's context" The same mistake existed after the decision point. The final steps now run with their own time limit and a longer lock. https://github.com/vitessio/vitess/pull/19672
- 2026-10-11 (pull request, merged): "canceling the switch deleted the original workflow" The way back had its own bug. When a switch back failed early, the clean-up removed the records needed to try again. Merged in October 2026. Test a failed return, not only a failed move. https://github.com/vitessio/vitess/pull/21530

## apache/kafka
Apache Kafka, a distributed event log. The code is the KRaft controller, which moves partition replicas between brokers. License: Apache-2.0.

**Limits of this example:** The number of partitions is chosen by the user, and a key can change partition if that number grows. The controller carries out a move but does not decide where data should go. An operator or another tool does. This code does not limit copy speed. A replica set makes the move simpler, because the new copy joins before the old one leaves.

**Code and documents:**
- The comment describes the move as two saved records with a wait between them. First add the new replicas, then remove the old ones. https://github.com/apache/kafka/blob/53bce3141527/metadata/src/main/java/org/apache/kafka/controller/ReplicationControlManager.java#L2309-L2329
- Every partition change checks if the move can finish. If so, the same saved record removes the old replicas and ends the move. https://github.com/apache/kafka/blob/53bce3141527/metadata/src/main/java/org/apache/kafka/controller/PartitionChangeBuilder.java#L421-L447
- Old replicas leave only when all new ones are in sync, with a stricter rule if the number of copies goes down. https://github.com/apache/kafka/blob/53bce3141527/metadata/src/main/java/org/apache/kafka/controller/PartitionReassignmentReplicas.java#L97-L138
- Removing a replica raises the leader epoch, even if the leader stays the same. https://github.com/apache/kafka/blob/53bce3141527/metadata/src/main/java/org/apache/kafka/controller/PartitionChangeBuilder.java#L374-L390
- A report from an earlier leader, or one based on an old partition version, is refused. https://github.com/apache/kafka/blob/53bce3141527/metadata/src/main/java/org/apache/kafka/controller/ReplicationControlManager.java#L1355-L1377

**What the authors wrote** (the part after the quote is our reading):
- 2021-07-15 (commit): "waiting for the ISR to include all the new partitions before completing" First version of moves in the new controller. It follows the earlier public design, which adds copies first and removes them last. https://github.com/apache/kafka/commit/e07de97a4ce7
- 2024-02-16 (commit): "When completing the partition reassignment, the new ISR should have all the target replicas." The rule became stricter and covered all target replicas, not only new ones. The issue (KAFKA-15665) says that a move could finish with fewer in-sync copies than the required minimum. https://github.com/apache/kafka/commit/756f44a3e582
- 2026-01-16 (commit): "it still blocks the reassignment from completing" The strict rule was too strict. One unhealthy broker that was not part of the change could block the move forever. The new rule waits for all added copies, and for every target copy only when the total number of copies goes down. https://github.com/apache/kafka/commit/3d267d453698

## apache/hbase
Apache HBase, a distributed database that splits tables into regions. The code balances regions between servers and moves each one. License: Apache-2.0.

**Limits of this example:** Region files are on a shared file system, so a move changes the owner and does not copy the data first. The region is closed before it opens elsewhere, so it is unavailable for a short time. The chosen server is only a preference, and a failed open may place the region on a different one. The balancer has one threshold, not separate start and stop levels, so it is a simple form of hysteresis. Some conditions, such as an idle server, start it below the threshold.

**Code and documents:**
- Several measures of imbalance are combined into one cost, and this check skips balancing while it is below the threshold. Checks just above it, such as an idle server, can start balancing anyway. https://github.com/apache/hbase/blob/92b89a6cdd2c/hbase-balancer/src/main/java/org/apache/hadoop/hbase/master/balancer/StochasticLoadBalancer.java#L458-L490
- Moves are spread over time, and the code waits while too many regions are in transition. When the time is up, the rest is left for the next run. https://github.com/apache/hbase/blob/92b89a6cdd2c/hbase-server/src/main/java/org/apache/hadoop/hbase/master/HMaster.java#L2254-L2305
- The region opens again only after the close is confirmed or the crash handling has marked it as abnormally closed. Until then the close is retried. https://github.com/apache/hbase/blob/92b89a6cdd2c/hbase-server/src/main/java/org/apache/hadoop/hbase/master/assignment/TransitRegionStateProcedure.java#L409-L446
- Reports from an unexpected server are refused. A valid report is saved in the procedure store before the public map changes. https://github.com/apache/hbase/blob/92b89a6cdd2c/hbase-server/src/main/java/org/apache/hadoop/hbase/master/assignment/RegionRemoteProcedureBase.java#L208-L245
- A server already declared dead cannot change region ownership with a late report. https://github.com/apache/hbase/blob/92b89a6cdd2c/hbase-server/src/main/java/org/apache/hadoop/hbase/master/assignment/AssignmentManager.java#L1290-L1313

**What the authors wrote** (the part after the quote is our reading):
- 2016-05-21 (commit): "Override needBalance in StochasticLoadBalancer" Before this, the decision to balance looked only at the number of regions, although other costs such as request load were configured. The issue (HBASE-15529) asks for the decision to use the combined cost, and this change added the minimum cost setting. https://github.com/apache/hbase/commit/0671cba65f8c
- 2017-02-07 (commit): "StochasticLoadBalancer may incorrectly skip balancing due to skewed multiplier sum" Measures that did not apply still counted in the average and made the cluster look balanced. A threshold is only as good as the number compared with it. https://github.com/apache/hbase/commit/9d8de85fa513
- 2018-08-20 (commit): "Introduce a region transition procedure to handle all the state transition for a region" Open, close and move became one saved state machine for each region. The issue (HBASE-20881) says that a move made of separate procedures was complicated, because crash handling could not interrupt it directly. https://github.com/apache/hbase/commit/bb3494134edb
- 2018-11-26 (commit): "Ignore the reportRegionStateTransition call from a dead server" A server could be declared dead and still report. The master now checks the state of the sender under a lock. The issue (HBASE-21508) reports a test in which one region was assigned to two servers. https://github.com/apache/hbase/commit/a0e3cb6c0cdd
- 2019-05-13 (commit): "Region may be opened on two RegionServers" In our view the most serious failure of a move. According to the issue (HBASE-22365), a move had succeeded when the old server crashed, and crash handling then assigned the same region again. The fix saves each open or close report in the procedure store first and updates the public map later. https://github.com/apache/hbase/commit/62ad94c2b5d2

## Lessons
- The order of the last steps decides if data is lost. Vitess corrected the order or the waiting several times over five years.
- Mark one point of no return and save it. Cancel before it, finish after it, and do neither on the caller's time limit.
- Test the way back as carefully as the move. In Vitess, a failed switch back deleted its own workflow until 2026.
- Add the new copy before removing the old one if you have replicas. Kafka needed two corrections to define when a move is complete.
- A rule that is too strict also causes outages. Ask that a move does not make safety worse, as Kafka does now, not that everything is perfect.
- Refuse messages from former owners. In the linked code, the Kafka controller checks an epoch and the HBase master checks the sender's state. The servers that hold the data need their own check too.
- Separate deciding from moving. Kafka and Vitess offer only the safe move. HBase adds a balancer with a threshold and limits.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/shard-and-rebalance/
