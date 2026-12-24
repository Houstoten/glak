# Keep a running system matching its declared state

Store what the system should look like, compare it with what really exists, and keep correcting the difference. The system then recovers from crashes, missed events and manual changes without a special repair path for each.

## In short

**Usual way:** Most teams use a tool that already works this way, such as Terraform or Kubernetes, and do not write their own loop. For their own data, such as accounts at an outside service, a scheduled job that compares and repairs is the usual simple form. The second part is our judgement. You need a real controller with a queue only when many objects change all the time and waiting for the next run is too slow.

**Simpler option:** Run one scheduled job that lists the desired items, lists the real items, and fixes a limited number of differences with idempotent calls. Add change events and a queue only when waiting for the next run is too slow.

**Too much when:** A tool that already works this way fits, such as Terraform or Pulumi for infrastructure or Kubernetes for containers. Use it and do not write your own loop. The change happens once and nothing drifts later. Use a script or a migration.

**Traps:**
- **The system reaches the desired state even if events are lost, repeated or out of order.** Without reconciliation-loop, a missed event is never repaired. Users see a server that stays down although the target says it should run.
- **Inside one controller process, one object is never corrected by two workers at the same time.** Without keyed-work-queue, two workers both see one missing replica and each creates one. Users see extra resources appear and vanish. Two copies of the controller cause the same result without leader-election or a lock for each object, because the queue is private to a process.
- **A change that arrives during a run causes another run.** Without keyed-work-queue marking the name as changed again, the update is dropped and users wait for the next full pass.
- **Repeating a run after a crash does not create a second copy.** Without idempotent-operations, a crash after creation but before recording it leaves orphaned resources that somebody pays for.

**Try first:** Disconnect the event stream, change ten objects, and reconnect without replay. Expect: All ten are corrected by the next full pass.

**Sources:**
- Terraform tutorial, manage resource drift: "By default, Terraform compares your state file to real infrastructure whenever you invoke terraform plan or terraform apply." https://developer.hashicorp.com/terraform/tutorials/state/resource-drift
- Amazon Web Services, a cloud provider, 2025: One program made plans for address records and several workers applied them. A slow worker checked that its plan was new, waited too long, and then wrote the old plan over a newer one. A clean-up step deleted that old plan while it was in use, and the address became empty. The automation could not repair this, so people had to. https://aws.amazon.com/message/101925/
- kubernetes/kubernetes: Repeated names are merged. A name added during processing waits, and it returns to the queue when the first run is done. https://github.com/kubernetes/kubernetes/blob/be76cbd32f69/staging/src/k8s.io/client-go/util/workqueue/queue.go#L243-L322
- argoproj/argo-cd: For a revision already applied, the controller corrects drift only if self-heal is on and the delay has passed. It then touches only resources that differ. https://github.com/argoproj/argo-cd/blob/55b9544d51f4/controller/appcontroller.go#L3103-L3142
- vitessio/vitess: The first look is only a suspicion. VTOrc locks the shard and reads the state again before changing anything. https://github.com/vitessio/vitess/blob/9d22e33575ef/go/vt/vtorc/logic/topology_recovery.go#L1099-L1126

## Fits when
- You manage things that can change or fail by themselves, such as servers, replicas, deployments or external accounts.
- Changes take many steps, and the process may crash between any two of them.
- Several people or programs change the target, and only the latest target matters.

## Too much when
- A tool that already works this way fits, such as Terraform or Pulumi for infrastructure or Kubernetes for containers. Use it and do not write your own loop.
- The change happens once and nothing drifts later. Use a script or a migration.
- Each step must happen in a fixed order with its own history, such as a payment. Use the long-running-workflow-that-survives-crashes composition.
- The real state cannot be read back, so there is nothing to compare.

## Simpler option
Run one scheduled job that lists the desired items, lists the real items, and fixes a limited number of differences with idempotent calls. Add change events and a queue only when waiting for the next run is too slow.

## What most teams do
Most teams use a tool that already works this way, such as Terraform or Kubernetes, and do not write their own loop. For their own data, such as accounts at an outside service, a scheduled job that compares and repairs is the usual simple form. The second part is our judgement. You need a real controller with a queue only when many objects change all the time and waiting for the next run is too slow.

**The examples below:** All three examples are infrastructure systems, so they are special. Argo CD is the one that an ordinary team is most likely to use as it is. None shows the simple scheduled job.
- Terraform tutorial, manage resource drift (official docs): "By default, Terraform compares your state file to real infrastructure whenever you invoke terraform plan or terraform apply." A widely used tool compares only when somebody runs it. A loop that runs all the time is not the only normal form. https://developer.hashicorp.com/terraform/tutorials/state/resource-drift
- Kubernetes documentation, operator pattern (official docs): "If there isn't an operator in the ecosystem that implements the behavior you want, you can code your own." The advice is to look for a ready controller first and to write one only if none exists. https://kubernetes.io/docs/concepts/extend-kubernetes/operator/

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Amazon Web Services, a cloud provider, 2025:** One program made plans for address records and several workers applied them. A slow worker checked that its plan was new, waited too long, and then wrote the old plan over a newer one. A clean-up step deleted that old plan while it was in use, and the address became empty. The automation could not repair this, so people had to. "was stale by this time due to the unusually high delays in Enactor processing" **For you:** Compare the version in the same step as the write, not at the start of the run. Never let the clean-up delete the state that is in use. https://aws.amazon.com/message/101925/
- **Fly.io, a hosting company, 2023:** Fly.io used a ready orchestrator that keeps trying until the wanted state is reached. After network trouble it moved many healthy apps to other servers, and it was too slow to start a machine during a web request. They built their own system, in which a request gets a machine at once or fails at once. "the intelligent decisions our platform made in response to stimuli were often a Mad Hatter’s tea party" **For you:** Repeated correction suits work that may wait. When a caller is waiting, answer yes or no, and do not move things because of one bad reading. A small team should not build its own orchestrator. https://fly.io/blog/carving-the-scheduler-out-of-our-orchestrator/
- **Elastic, a company with search and monitoring products, 2025:** One request changed several resources at different moments, so failures were hard to undo. Now the code loads the current state, works out the wanted state, checks it, lists the actions, and only then runs them. This also gave them a preview without changes. It runs once for each request and not as a repeating loop. "We didn’t have a clear “commit point” where the changes were executed." **For you:** Comparing two states and making a list of actions is useful without a permanent loop. Start with that if nothing changes behind your back. https://www.elastic.co/observability-labs/blog/from-tangled-to-streamlined-how-we-made-streams-robust-by-using-reconciliation

## Patterns in it
- [Reconciliation Loop](patterns/reconciliation-loop.md): Reads the full desired and real state each time, works out the difference and corrects it. Events only say when to look.
- [Keyed Work Queue](patterns/keyed-work-queue.md): Queues object names, not events. Merges repeats and never gives the same name to two workers of one process at once.
- [Idempotent Operations](patterns/idempotent-operations.md): Makes every correction safe to repeat after a crash or a timeout.
- [Retry](patterns/retry.md): Tries failed objects again with a growing delay for each object, and resets the delay only after a result that lasts.
- [Optimistic Concurrency Control](patterns/optimistic-concurrency-control.md): Refuses a write that is based on an old copy of the object.
- [Observer](patterns/observer.md) (optional): Watches for changes, so the loop reacts in moments and does not wait for the next full pass.
- [Leader Election](patterns/leader-election.md) (optional): Lets one copy of the controller act while others stand by. You need this, or a lock for each object, as soon as two copies can run, even briefly during an update.
- [Distributed Lock](patterns/distributed-lock.md) (optional): Keeps two copies of the controller from repairing the same object, if you do not use one leader. Read the state again after taking the lock.
- [GitOps](patterns/gitops.md) (optional): Keeps the desired state in version control, with review and history.

## Related pages
- [Run a long workflow that survives crashes](long-running-workflow-that-survives-crashes.md)
- [Run a scheduled job once when several servers are up](scheduled-jobs-across-servers.md)
- [Keep an application usable without a connection and send the changes later](work-offline-and-sync-later.md)
- [Know when an item that passes through several services is finished](know-when-an-item-is-finished-across-services.md)

## How it fits together
Our summary, not evidence.
1. Save the desired state separately from the observed status. Only users change the first, and only the controller changes the second.
2. On any change to the target or to something it owns, put the object's name in the queue. Also queue everything at a regular interval.
3. Take one name. Read the current desired state, and treat a missing object as a deletion.
4. If a deletion must also remove things elsewhere, first mark the object as "deleting" and keep it until the cleanup is done. If it disappears at once while the controller is down, nobody knows what to clean up. Before a clean-up removes an old state, check at that moment that it is not the one in use.
5. Check that your copy includes your own last writes. If not, wait and do not act.
6. List what really exists and belongs to this object. Match by unique id, not only by name.
7. Work out the difference. If it is empty, do nothing.
8. Apply a limited number of corrections. Give each new resource a name or an owner mark that a later run can find. Stop and report if the plan would remove everything.
9. Record the observed status with a conditional write.
10. On error, requeue with a growing delay. Clear the delay when the object has stayed correct, not after one success. If time alone will change the result, schedule the next look.
11. Give people a way to pause the controller for one object. Otherwise it undoes their emergency repair.

## What must stay true
- **The system reaches the desired state even if events are lost, repeated or out of order.** Without reconciliation-loop, a missed event is never repaired. Users see a server that stays down although the target says it should run.
- **Inside one controller process, one object is never corrected by two workers at the same time.** Without keyed-work-queue, two workers both see one missing replica and each creates one. Users see extra resources appear and vanish. Two copies of the controller cause the same result without leader-election or a lock for each object, because the queue is private to a process.
- **A change that arrives during a run causes another run.** Without keyed-work-queue marking the name as changed again, the update is dropped and users wait for the next full pass.
- **Repeating a run after a crash does not create a second copy.** Without idempotent-operations, a crash after creation but before recording it leaves orphaned resources that somebody pays for.
- **The controller never overwrites a newer version of an object with a decision based on an old one.** Without optimistic-concurrency-control, a late write replaces a newer one. Users see their change accepted and then undone.
- **The controller does not repeat work only because its local copy is behind.** Without the freshness check in reconciliation-loop, the controller sees its own new resources as missing and creates them again. A conditional write does not help, because creating another resource does not conflict with anything.
- **An object that cannot be fixed does not harm the others.** Without retry with a growing delay, one bad object is retried in a tight loop. Users see all other changes slow down.

## Tests worth having
- **Lost events:** Disconnect the event stream, change ten objects, and reconnect without replay. Expect: All ten are corrected by the next full pass.
- **Crash between create and record:** Kill the controller right after it creates a resource, then restart it. Expect: It finds and adopts the resource. The final count is correct.
- **Stale local copy:** Delay the controller's cache by 30 seconds while it scales from 0 to 10. Expect: It creates 10, not 20.
- **Delete and recreate with the same name:** Delete an object and at once create another with the same name while a run is in progress. Expect: The new object is handled from the beginning, with no leftover state from the old one.
- **Permanent failure:** Make one object impossible to create, for example over quota, beside 1,000 healthy ones. Expect: Attempts for it become rarer, its status shows the reason, and the others are not delayed.
- **Fight with another writer:** Let a second program undo each correction at once. Expect: The delay between corrections grows and an alert appears. The controller does not loop at full speed.
- **Empty desired state by mistake:** Make the source of desired state return an empty list. Expect: The controller refuses to delete everything and reports it.

## kubernetes/kubernetes
Kubernetes. The code is the ReplicaSet controller, which keeps the requested number of copies of a program running. License: Apache-2.0.

**Limits of this example:** It reads from a local cache that may be behind, so it needs extra bookkeeping of creations and deletions it still expects to see. That record is in memory and expires after a time limit. New pods get random names, so creation alone is not idempotent. Counting, ownership and the expectations provide the safety.

**Code and documents:**
- Repeated names are merged. A name added during processing waits, and it returns to the queue when the first run is done. https://github.com/kubernetes/kubernetes/blob/be76cbd32f69/staging/src/k8s.io/client-go/util/workqueue/queue.go#L243-L322
- Success clears the retry history of this object. Failure requeues only this object with a delay. https://github.com/kubernetes/kubernetes/blob/be76cbd32f69/pkg/controller/replicaset/replica_set.go#L656-L673
- The run first checks that the cache has caught up with the controller's own writes. This newer check is on by default and can be turned off. Then it reads the object, handles deletion and checks the older expectations. https://github.com/kubernetes/kubernetes/blob/be76cbd32f69/pkg/controller/replicaset/replica_set.go#L815-L849
- The action comes from the difference between real and wanted counts, and one run changes only a limited number. https://github.com/kubernetes/kubernetes/blob/be76cbd32f69/pkg/controller/replicaset/replica_set.go#L678-L701
- Before adopting an existing pod, the controller reads the owner directly from the API and compares the unique id. https://github.com/kubernetes/kubernetes/blob/be76cbd32f69/pkg/controller/replicaset/replica_set.go#L916-L931

**What the authors wrote** (the part after the quote is our reading):
- 2015-04-15 (pull request, merged): "Rcs that are still waiting on pod creates/deletes don't perform a full sync." The controller moved from polling every 10 seconds to watching. Expectations came in the same change. We read this as the price of faster reactions, because a run could now start before its own last writes were visible. https://github.com/kubernetes/kubernetes/pull/6866
- 2016-08-15 (pull request, merged): "If a pod is rejected during creation, the RC controller hot-loops." A lasting error, such as a full quota, caused endless immediate retries. The fix returns the error and requeues with a rate limit. https://github.com/kubernetes/kubernetes/pull/30626
- 2017-03-17 (commit): "the controller is using a cached value of its own spec from before DeletionTimestamp was set" A cache is good enough for most decisions, but not for taking ownership. The authors added one direct read only when an adoption is about to happen. https://github.com/kubernetes/kubernetes/commit/b4b8fdbca322
- 2018-10-03 (issue): "The `ReplicaSetController` doesn't check the rs's UID" Because queued names are merged, delete and recreate looked like one update. The controller waited for events of the deleted object. https://github.com/kubernetes/kubernetes/issues/69376
- 2026-02-24 (pull request, merged): "won't reconcile spuriously until the cache catches up" Eleven years after expectations, the authors added a check based on the version of the last write. We read this as closing gaps that counting could not. https://github.com/kubernetes/kubernetes/pull/137212

## argoproj/argo-cd
Argo CD, a CNCF deployment tool. The code compares applications in Kubernetes clusters with the version declared in Git. License: Apache-2.0.

**Limits of this example:** Correcting drift is off unless the user enables automated sync and self-heal. A sync that failed is not started again for the same revision by this path. A separate retry policy with a configurable limit applies instead. So the system can stay different from Git until a new commit or a person acts. The growing delay does not reset after a successful correction. The count starts again with a new revision and, as we read the code, with a sync that a person starts.

**Code and documents:**
- For a revision already applied, the controller corrects drift only if self-heal is on and the delay has passed. It then touches only resources that differ. https://github.com/argoproj/argo-cd/blob/55b9544d51f4/controller/appcontroller.go#L3103-L3142
- If every resource would be deleted, the controller stops and reports an error, unless the user allowed empty applications. https://github.com/argoproj/argo-cd/blob/55b9544d51f4/controller/appcontroller.go#L3145-L3157
- The waiting time grows with the number of corrections already made for this revision. This is the default, and an operator can choose a fixed delay. https://github.com/argoproj/argo-cd/blob/55b9544d51f4/controller/appcontroller.go#L3423-L3455
- The operation is written to a fresh copy with a conditional update. A conflict leads to a new read, and a running operation is not replaced. https://github.com/argoproj/argo-cd/blob/55b9544d51f4/util/argo/argo.go#L1057-L1086

**What the authors wrote** (the part after the quote is our reading):
- 2020-01-03 (issue): "Then, the applications continuously tried to autosync on every reconciliation loop." Six applications could not become equal to Git, because pruning was off. The reporter believed that the endless attempts used up the CPU limit and slowed other applications. https://github.com/argoproj/argo-cd/issues/2941
- 2024-09-30 (issue): "The exponential timeout increase would provide both: good user experience and good controller performance." The first answer to the 2020 report had been a fixed delay. That is either slow for normal drift or too fast for permanent drift, so the authors proposed a growing one. https://github.com/argoproj/argo-cd/issues/20172
- 2025-05-20 (pull request, merged): "it keeps syncing and then goes out of sync immediately after" Resetting the delay after each success defeated it when another program kept undoing the change. The authors added a cooldown before the reset. https://github.com/argoproj/argo-cd/pull/23057
- 2025-12-09 (pull request, merged): "if auto-sync is attempted to soon (before cooldown is established) the number of sync attempts reset to 0" The cooldown was itself blamed for the same problem seven months later and was removed. The count now carries over until a new revision is applied. We read this as choosing a simple rule over a clever one. https://github.com/argoproj/argo-cd/pull/25579
- 2026-06-24 (pull request, merged): "the controller could remove the annotation on completion and silently drop the new request" A plain "please refresh" mark loses a request that arrives during a run. Each request now carries its own timestamp. https://github.com/argoproj/argo-cd/pull/28414

## vitessio/vitess
Vitess, a CNCF system for running sharded MySQL. The code is VTOrc, which finds and repairs broken replication and failed primaries. License: Apache-2.0.

**Limits of this example:** The desired state is a set of rules and a durability policy, not one document. It looks for known problems and runs the repair for each, so an unknown problem is only ignored. Several VTOrc processes may watch the same shard. A shard lock, not a leader, keeps their repairs apart. There is no growing delay in the code linked here.

**Code and documents:**
- The first look is only a suspicion. VTOrc locks the shard and reads the state again before changing anything. https://github.com/vitessio/vitess/blob/9d22e33575ef/go/vt/vtorc/logic/topology_recovery.go#L1099-L1126
- If the problem is gone after the fresh read, the repair is dropped and counted as skipped. https://github.com/vitessio/vitess/blob/9d22e33575ef/go/vt/vtorc/logic/topology_recovery.go#L1200-L1221
- Repairs that depend on each other run in order. Independent repairs in the shard run at the same time. https://github.com/vitessio/vitess/blob/9d22e33575ef/go/vt/vtorc/logic/topology_recovery.go#L1413-L1434

**What the authors wrote** (the part after the quote is our reading):
- 2023-07-21 (pull request, merged): "VTOrc keeps running a PRS afterwards and is unable to fix the cluster." After a half-finished failover, the observed state looked like a brand new cluster, so the wrong repair ran again and again. The fix also stores the shard record, which shows whether a primary ever existed. https://github.com/vitessio/vitess/pull/13587
- 2025-04-25 (issue): "multiple vtorc instances perform different analyses and block the correct action from being performed" As the report describes it, a repair for a symptom seemed to hold the lock while the real cause, a dead primary, waited. The fix checks the primary before taking the lock. https://github.com/vitessio/vitess/issues/18207
- 2026-04-21 (pull request, merged): "Neither side could make progress" The earlier rule "primary first" created a deadlock, because the primary was blocked by stopped replicas. The authors now declare the order between specific repairs. https://github.com/vitessio/vitess/pull/19925
- 2026-10-12 (pull request, merged): "each attempt locked the shard and failed with `UNAVAILABLE`" An old reading of an unreachable server caused a repair every second. A state that cannot be read now means "skip", not "repair". https://github.com/vitessio/vitess/pull/21534

## Lessons
- Use events only as a hint to look. None of the three projects acts on the content of an event. Kubernetes looks in its cache, Argo CD reads the application again before it starts a sync, and VTOrc refreshes the shard under a lock.
- Your own writes are the most common source of stale reads. Kubernetes added expectations with its first watch-based version and improved them for years.
- Queue names, but compare unique ids. Merging names hides a delete followed by a create.
- Plan for a difference that never closes. Kubernetes, Argo CD and Vitess all had a loop that repeated a useless repair with little or no pause.
- Decide carefully when the delay resets, because one success is not proof. Argo CD reset it after each success, then after a cooldown, and now only for a new revision.
- Limit the damage of one bad reading. Cap the changes in each run and refuse to delete everything.
- Unknown is not the same as wrong. Do not repair what you cannot read.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/reconcile-desired-state/
