# Shed load under pressure

When more work arrives than the server can finish, refuse some of it early and cheaply so the rest still completes on time. Protect critical traffic, and keep one client from taking everything.

## In short

**Usual way:** Most teams rely on the limits of their web server, a fixed number of workers and a queue, plus automatic scaling and a rate limit for each client. Such limits are built into common servers, but their defaults are often too high for a slow application. Priority classes and fair queues are rare in an ordinary application; this is our judgement. You need more when overload still causes timeouts or restarts after you have set these limits.

**Simpler option:** Put one concurrency limit and one short bounded queue in front of the handler. When the queue is full, return 429 or 503 with Retry-After. Add priorities and fairness only when you can name the traffic that must survive. Your web server or framework probably has such a limit already. Check its default first, because it is often much higher than what your database can carry. Measure the limit under load and test it again after larger changes, because a fixed number goes out of date.

**Too much when:** Autoscaling or a small fixed worker pool with a short queue already keeps latency stable. Work arrives through a durable queue and can wait. Let the backlog grow and watch its age.

**Traps:**
- **Accepted work never exceeds what memory and workers can hold.** Without load-shedding and bounded-queue, waiting requests grow until the process runs out of memory. Users see a crash and lost requests instead of a few rejections.
- **The server does not spend capacity on answers nobody is waiting for.** Without timeout measured from arrival, a full queue serves only expired requests. The server is 100 percent busy while every user sees a timeout.
- **Critical traffic still gets through at full load.** Without bulkhead, a flood of ordinary requests blocks health checks, leader election and the operator's own commands. A slow system then becomes a failed one that nobody can repair.
- **Work already partly done is preferred over new work.** Without load-shedding that ranks work by priority, the server accepts new writes and then refuses their later steps. Users retry, and the wasted effort deepens the overload.

**Try first:** Send three times the measured capacity for ten minutes. Expect: Completed requests stay near capacity, accepted latency stays bounded, memory is flat, and the rest are rejected quickly.

**Sources:**
- Google SRE book, addressing cascading failures: "Usually, if the queue is full, the server will reject new requests." https://sre.google/sre-book/addressing-cascading-failures/
- Stripe, a payment company, 2017: Stripe refuses less important calls, such as lists, when they use more than their share, so that creating a payment still works. A last guard drops test traffic first when the workers are full. It rarely acts, but they say that it prevented outages in some months. https://stripe.com/blog/rate-limiters
- kubernetes/kubernetes: In a priority level that queues, a new request is refused only when concurrency is used up and its own queue is full. Levels without queues refuse as soon as concurrency runs out. https://github.com/kubernetes/kubernetes/blob/be76cbd32f69/staging/src/k8s.io/apiserver/pkg/util/flowcontrol/fairqueuing/queueset/queueset.go#L614-L629
- elastic/elasticsearch: Bytes are added first and then checked. If the total is over the limit, they are taken back and the request is rejected. https://github.com/elastic/elasticsearch/blob/86100f26ec5a/server/src/main/java/org/elasticsearch/index/IndexingPressure.java#L385-L414
- apache/cassandra: Three overload signals (bytes in flight, request rate, queue age). In throw mode the reserved bytes are released before the rejection is sent. https://github.com/apache/cassandra/blob/c2432d3e5ce6/src/java/org/apache/cassandra/transport/CQLMessageHandler.java#L225-L255

## Fits when
- Demand can exceed capacity faster than you can add servers.
- Overload currently shows up as rising latency, memory exhaustion or restarts rather than clean rejections.
- Some requests matter more than others, such as health, control or replication traffic.

## Too much when
- Autoscaling or a small fixed worker pool with a short queue already keeps latency stable.
- Work arrives through a durable queue and can wait. Let the backlog grow and watch its age.
- Only one client causes trouble. Give it a quota with the rate-limit-a-public-api composition.

## Simpler option
Put one concurrency limit and one short bounded queue in front of the handler. When the queue is full, return 429 or 503 with Retry-After. Add priorities and fairness only when you can name the traffic that must survive. Your web server or framework probably has such a limit already. Check its default first, because it is often much higher than what your database can carry. Measure the limit under load and test it again after larger changes, because a fixed number goes out of date.

## What most teams do
Most teams rely on the limits of their web server, a fixed number of workers and a queue, plus automatic scaling and a rate limit for each client. Such limits are built into common servers, but their defaults are often too high for a slow application. Priority classes and fair queues are rare in an ordinary application; this is our judgement. You need more when overload still causes timeouts or restarts after you have set these limits.

**The examples below:** All three examples are infrastructure that many clients share. Kubernetes needs classes and fairness, Elasticsearch counts bytes, and Cassandra uses several limits. An ordinary service should copy the simple limit and not the whole design.
- Google SRE book, addressing cascading failures (guide): "Usually, if the queue is full, the server will reject new requests." A widely used handbook describes a worker pool with a limited queue as the normal server design. https://sre.google/sre-book/addressing-cascading-failures/
- Apache Tomcat 10.1 documentation, HTTP connector (official docs): "If not specified, this attribute is set to 200." A common web server limits request threads to 200 by default, so a basic limit exists without extra code. https://tomcat.apache.org/tomcat-10.1-doc/config/http.html
- AWS Well-Architected Framework, fail fast and limit queues (official docs): "do not allow a buildup of long queue backlogs" A large cloud provider recommends a fast refusal and short queues. https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/rel_mitigate_interaction_failure_fail_fast.html

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Stripe, a payment company, 2017:** Stripe refuses less important calls, such as lists, when they use more than their share, so that creating a payment still works. A last guard drops test traffic first when the workers are full. It rarely acts, but they say that it prevented outages in some months. "We always reserve a fraction of our infrastructure for critical requests." **For you:** Two classes are enough to begin: what earns money, and everything else. Name them before an incident. https://stripe.com/blog/rate-limiters
- **An engineer at Amazon, a large shop and cloud company, 2019:** Amazon tried to choose one best maximum number of connections for its services. Too low, it refused work that the server could do; too high, servers became slow. When it was right, the work changed and it was wrong again. They then shed load by other means as well, and test with overload. "we found that the maximum connections concept was too imprecise to provide the complete answer to the puzzle" **For you:** One fixed limit is still better than none, but it grows old. Test it with real overload, and again when the work or a dependency changes. https://aws.amazon.com/builders-library/using-load-shedding-to-avoid-overload/
- **Fred Hebert, a developer who wrote a book on running Erlang systems, about projects he saw, 2014:** He describes teams that put a queue in front of a slow part. The application felt fast, until the queue was full and data was lost; then they added more workers and queues, and it failed again. The real limit, such as a database, had not changed. "You're making failures more rare, but you're making their magnitude worse." **For you:** Find the part that runs out first and set the limit there. Then choose openly: slow the callers down or refuse work. https://ferd.ca/queues-don-t-fix-overload.html

## Patterns in it
- [Load Shedding](patterns/load-shedding.md): Refuses work at the door when a measured limit (concurrency, bytes or queue age) is reached. Refuses new, optional work before work that is critical or already partly done.
- [Bounded Queue](patterns/bounded-queue.md): Absorbs short bursts, with a hard limit on length or bytes and on waiting time.
- [Timeout](patterns/timeout.md): Gives each request a deadline measured from arrival, and drops work whose caller has already stopped waiting.
- [Bulkhead](patterns/bulkhead.md) (optional): Gives each traffic class its own share of capacity, so one class cannot use it all. Needed when different kinds of work share the same workers.
- [Fair Queuing](patterns/fair-queuing.md) (optional): Shares a class's capacity between clients, so a noisy client mostly delays itself. Needed when one customer can fill the queue for all others.
- [Retry](patterns/retry.md): On the client side, waits for Retry-After with backoff and jitter instead of returning at once.
- [Backpressure](patterns/backpressure.md) (optional): Slows senders on long-lived connections by not reading, instead of rejecting.
- [Rate Limiting](patterns/rate-limiting.md) (optional): Adds fixed quotas per caller, which apply even when the server is not overloaded.
- [Autoscaling](patterns/autoscaling.md): Adds servers while refused requests protect the ones that already run. Refused requests must count as load.
- [Horizontal Scaling](patterns/horizontal-scaling.md): Adds capacity. Rejecting work covers the time until new copies are ready.

## Related pages
- [Absorb a flood of messages without losing any or blocking normal work](absorb-a-flood-of-messages.md)
- [Run models on your own or rented GPUs](run-models-on-your-own-gpus.md)
- [Show reports and dashboards without slowing the live application](reports-without-slowing-the-live-app.md)
- [Survive a failing dependency](survive-a-failing-dependency.md)

## How it fits together
Our summary, not evidence.
1. Record the arrival time. Use it, not the start time, for every later deadline check.
2. Classify the request by priority and by client, using cheap information only.
3. Estimate its cost, such as slots or bytes, if requests differ a lot in size.
4. If capacity is free in its class, reserve it and run.
5. If not, place it in a bounded queue chosen by client. If that queue is full, reject now.
6. Take queued work fairly across clients. Remove a request when its wait limit passes, even if nothing new arrives, and check again before starting work.
7. Always release the reservation exactly once, on success, error, cancellation and panic.
8. Reject before any side effect, so that a retry is safe. Use 429 or 503 and a Retry-After that grows while overload lasts. Count rejections by class and reason.
9. Send an alert on rejections and use them for scaling. A server that rejects cheaply can look idle, so scaling by processor use alone may not add servers.

## What must stay true
- **Accepted work never exceeds what memory and workers can hold.** Without load-shedding and bounded-queue, waiting requests grow until the process runs out of memory. Users see a crash and lost requests instead of a few rejections.
- **The server does not spend capacity on answers nobody is waiting for.** Without timeout measured from arrival, a full queue serves only expired requests. The server is 100 percent busy while every user sees a timeout.
- **Critical traffic still gets through at full load.** Without bulkhead, a flood of ordinary requests blocks health checks, leader election and the operator's own commands. A slow system then becomes a failed one that nobody can repair.
- **Work already partly done is preferred over new work.** Without load-shedding that ranks work by priority, the server accepts new writes and then refuses their later steps. Users retry, and the wasted effort deepens the overload.
- **One client cannot starve the others in its class.** Without fair-queuing, a client in a tight loop fills the queue and all other clients see rejections or timeouts.
- **Every reservation is returned exactly once.** Without load-shedding counters tied to a guaranteed release, a leak shrinks capacity until all requests are rejected on an idle server. A double release lets too much in.
- **Rejected clients do not come back all at once.** Without retry that honours Retry-After with jitter, rejected calls return within milliseconds, and rejecting them becomes the main work of the server.

## Tests worth having
- **Sustained overload:** Send three times the measured capacity for ten minutes. Expect: Completed requests stay near capacity, accepted latency stays bounded, memory is flat, and the rest are rejected quickly.
- **Noisy client:** Run one client in a tight loop beside ten normal clients of the same class. Expect: The normal clients keep almost their usual success rate and latency.
- **Critical path under flood:** Fill the ordinary class, then call the health and admin endpoints. Expect: They answer within their normal time.
- **Expired in queue, no new arrivals:** Block all workers, queue some requests, then send nothing else until their wait limit passes. Expect: Each request is rejected at its limit, without needing a new arrival to trigger the check.
- **Handler panic or cancellation:** Make handlers panic and clients disconnect at random for thousands of requests, then stop the traffic. Expect: All in-use counters return to exactly zero.
- **One very large request:** Send a request that is itself larger than the remaining limit. Expect: It is counted before the check and rejected, and counters return to their earlier value.

## kubernetes/kubernetes
Kubernetes. The code is API Priority and Fairness, which protects the API server of every cluster from its clients. License: Apache-2.0.

**Limits of this example:** Authentication runs before this filter, so it does not protect that work. Priority levels can lend capacity to each other, so the walls are flexible. Exempt traffic is not limited, and long-running requests other than watches skip the filter. Costs are estimates in "seats", not measured CPU or memory. Flows are hashed to queues, so two clients can still collide.

**Code and documents:**
- In a priority level that queues, a new request is refused only when concurrency is used up and its own queue is full. Levels without queues refuse as soon as concurrency runs out. https://github.com/kubernetes/kubernetes/blob/be76cbd32f69/staging/src/k8s.io/apiserver/pkg/util/flowcontrol/fairqueuing/queueset/queueset.go#L614-L629
- Capacity is released in a deferred call, so a panic also frees it. A request whose wait is cancelled is removed and counted as a time-out. https://github.com/kubernetes/kubernetes/blob/be76cbd32f69/staging/src/k8s.io/apiserver/pkg/util/flowcontrol/fairqueuing/queueset/queueset.go#L381-L441
- A request may wait for a quarter of its own deadline, measured from arrival, and never more than one minute. https://github.com/kubernetes/kubernetes/blob/be76cbd32f69/staging/src/k8s.io/apiserver/pkg/server/filters/priority-and-fairness.go#L396-L426
- Retry-After doubles while many requests are dropped and falls slowly afterwards, like TCP congestion control. https://github.com/kubernetes/kubernetes/blob/be76cbd32f69/staging/src/k8s.io/apiserver/pkg/util/flowcontrol/dropped_requests_tracker.go#L141-L181

**What the authors wrote** (the part after the quote is our reading):
- 2020-02-11 (commit): "Added API Priority and Fairness filter and config consumer" First version of the filter in the API server. Our interpretation is that it adds classes and queues that the older max-in-flight limit did not have. https://github.com/kubernetes/kubernetes/commit/73614ddd4e42
- 2020-12-19 (commit): "clean up executing request on panic" Marked as a bug fix. In the old code the release came after the handler returned, so a panic skipped it and the slot stayed taken. The fix moves the release into a deferred call. https://github.com/kubernetes/kubernetes/commit/13cedca0eb53
- 2023-04-24 (pull request, merged): "Return dynamic RetryAfter header from APF" Retry-After is now computed from recent drops. We read this as a way to push clients back harder while overload lasts. https://github.com/kubernetes/kubernetes/pull/117547
- 2023-08-07 (issue): "the request was waiting in the queue for `60s` before it was removed from the queue and rejected" Expired requests were removed only when a new request arrived in the same queue, so the intended 15-second limit did not hold. The fix (PR 120222) gives each waiting request its own deadline. https://github.com/kubernetes/kubernetes/issues/119799

## elastic/elasticsearch
Elasticsearch, a distributed search engine. The code is indexing pressure, which limits the bytes of write requests held in memory on each node. License: Elastic-2.0 OR AGPL-3.0-only OR SSPL-1.0.

**Limits of this example:** It limits bytes held, not concurrency or waiting time, and this class has no fairness between clients and no deadlines. Some internal operations are forced past the limit. Replica work gets a higher limit rather than a separate queue. This class rejects with an exception and does not suggest a waiting time.

**Code and documents:**
- Bytes are added first and then checked. If the total is over the limit, they are taken back and the request is rejected. https://github.com/elastic/elasticsearch/blob/86100f26ec5a/server/src/main/java/org/elasticsearch/index/IndexingPressure.java#L385-L414
- Replica writes get 1.5 times the primary limit by default, so new work is refused before replication of accepted work. https://github.com/elastic/elasticsearch/blob/86100f26ec5a/server/src/main/java/org/elasticsearch/index/IndexingPressure.java#L49-L59
- The replica check looks only at replica bytes, so primary traffic cannot trigger it. https://github.com/elastic/elasticsearch/blob/86100f26ec5a/server/src/main/java/org/elasticsearch/index/IndexingPressure.java#L665-L692
- A release can run only once. A second call is logged as an error and changes nothing. https://github.com/elastic/elasticsearch/blob/86100f26ec5a/server/src/main/java/org/elasticsearch/index/IndexingPressure.java#L149-L159

**What the authors wrote** (the part after the quote is our reading):
- 2020-07-08 (issue): "Currently indexing back pressure is limited to the size of the write queue." Queue length did not show how much work was outstanding. The authors chose bytes, and gave replication more room because a failed replication can fail a replica. https://github.com/elastic/elasticsearch/issues/59263
- 2020-07-27 (commit): "the first replica operation which should be rejected will be allowed to proceed" The replica check compared the total from before the new bytes were added. Comparing the new total closed the gap. https://github.com/elastic/elasticsearch/commit/096fc5f9daed
- 2021-01-19 (commit): "We have seen a case where the memory of IndexingPressure was re-adjusted twice." The same bytes were released twice, which would make the counter too low. The authors made release run once and logged a stack trace, because they did not yet know the cause. https://github.com/elastic/elasticsearch/commit/f5dfa7b43287
- 2026-10-26 (pull request, merged): "A capacity rejection must reach the client to be retried" Documents can grow after they are admitted. The authors now count that growth too, and return the rejection to the client instead of storing it as a failed document. https://github.com/elastic/elasticsearch/pull/163380

## apache/cassandra
Apache Cassandra, a distributed database. The code handles client requests on each node. License: Apache-2.0.

**Limits of this example:** The request queue has no length limit of its own; limits on bytes in flight and time bound it indirectly. The request rate limit and the queue-age check are off by default. Without the queue-age check, a request is dropped late, when a worker picks it up after 12 seconds by default. Clients choose per connection between an error and backpressure. There is no fairness beyond a per-endpoint byte limit.

**Code and documents:**
- Three overload signals (bytes in flight, request rate, queue age). In throw mode the reserved bytes are released before the rejection is sent. https://github.com/apache/cassandra/blob/c2432d3e5ce6/src/java/org/apache/cassandra/transport/CQLMessageHandler.java#L225-L255
- Before doing any work, the server drops a request that already waited longer than the client timeout. https://github.com/apache/cassandra/blob/c2432d3e5ce6/src/java/org/apache/cassandra/transport/Dispatcher.java#L368-L381
- Later work uses the earlier of two deadlines, and the client deadline always counts from the time the request was queued. https://github.com/apache/cassandra/blob/c2432d3e5ce6/src/java/org/apache/cassandra/transport/Dispatcher.java#L251-L284
- Expensive password checks run in a separate small pool, so a connection storm cannot starve queries. https://github.com/apache/cassandra/blob/c2432d3e5ce6/src/java/org/apache/cassandra/transport/Dispatcher.java#L122-L134

**What the authors wrote** (the part after the quote is our reading):
- 2021-08-19 (commit): "Request-Based Native Transport Rate-Limiting" The authors added a limit on requests per second. We read this as a sign that byte limits alone missed overload from many small requests. https://github.com/apache/cassandra/commit/d220d2499440
- 2022-08-15 (commit): "Rate-limit new client connection auth setup to avoid overwhelming bcrypt" Password hashing on the shared pool could starve connected clients, so it got its own small pool. https://github.com/apache/cassandra/commit/09b282d1fdd7
- 2024-05-31 (commit): "Add native transport deadline, an ultimate deadline for all tasks related to a specific request" One deadline now covers queueing, local work and messages to other nodes. We read this as stopping work that outlived its client. https://github.com/apache/cassandra/commit/dc17c29724d8

## Lessons
- Measure the resource that runs out. Elasticsearch found queue length misleading and moved to bytes. Kubernetes counts seats.
- Start the clock at arrival. Cassandra added a deadline from the time of queueing, and Kubernetes had to make each waiting request expire by itself.
- Reserve first, then check, then undo. Comparing the old total lets one request too many through, as an Elasticsearch bug showed. The cost is that a large request can briefly cause a smaller one to be refused.
- Make release happen exactly once, including on panic. Kubernetes and Elasticsearch both fixed bugs here.
- Refuse new work before unfinished work. Elasticsearch gives replication more room than new writes.
- Isolate expensive setup work, such as password checks, from normal requests.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/shed-load-under-pressure/
