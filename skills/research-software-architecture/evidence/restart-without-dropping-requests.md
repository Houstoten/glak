# Restart without dropping requests

Replace or restart a server that is handling live traffic. New requests go to a ready instance, and accepted requests finish, up to a fixed time limit. This covers planned stops. A crash still cuts requests off.

## In short

**Usual way:** Most teams let the platform replace copies one after another and use the stop function of their web server. Kubernetes does a rolling update by default and gives a process 30 seconds to stop. We are sure of these defaults, but they do not make every deploy clean, because the application must still handle the stop signal. You need more when deploys cause 502 errors or connections stay open for a long time.

**Simpler option:** Run two instances behind a load balancer. On SIGTERM, fail the readiness check, wait a few seconds, then call your HTTP server's own graceful shutdown with a time limit. Keep the wait plus that limit below the platform's kill timeout.

**Too much when:** A maintenance window is acceptable, or only a batch job uses the service. All work comes from a queue that redelivers unfinished messages. Stop taking messages and exit.

**Traps:**
- **At every moment, at least one ready instance can take new requests.** Without rolling-deployment (or socket-handoff on one host), the old server stops before the new one is ready. Users see "connection refused".
- **The server keeps accepting until traffic has really stopped being sent to it.** Without health-check turning red first, followed by a wait, the load balancer keeps sending to a closed port. Users see 502 errors on every deploy.
- **In a planned stop, every accepted request gets its response or reaches the drain limit.** Without graceful-shutdown counting running requests, the process exits in the middle of a response. Users see a reset, and may not know whether a payment went through.
- **Shared resources outlive the requests that use them.** Without graceful-shutdown ordering, the database pool closes first, and the last requests fail with internal errors although the server was still up.

**Try first:** Replace every instance while sending steady traffic over new and keep-alive connections. Expect: No failed requests after normal client retries, and no rise in 502 or 503 responses at the proxy.

**Sources:**
- Kubernetes documentation, Deployments: ""RollingUpdate" is the default value." https://kubernetes.io/docs/concepts/workloads/controllers/deployment/
- GitLab, a company with a code hosting product, 2022: Each deploy gave some users 502 errors. Faster health checks helped only partly. The real cause was a shell script that started the server and did not pass on the stop signal, so the server was killed after 30 seconds. Clients also kept using their old connections to it. https://about.gitlab.com/blog/how-we-removed-all-502-errors-by-caring-about-pid-1-in-kubernetes/
- kubernetes/kubernetes: Readiness fails first. The server then sleeps for the configured delay while it still serves. https://github.com/kubernetes/kubernetes/blob/be76cbd32f69/staging/src/k8s.io/apiserver/pkg/server/genericapiserver.go#L584-L597
- envoyproxy/envoy: The new process asks the old one to stop listening and drain only after its own workers are running. A timer then ends the old process. https://github.com/envoyproxy/envoy/blob/016f3419e654/source/server/server.cc#L1086-L1104

## Fits when
- You deploy, scale down or move servers while users are active.
- Deploys cause short bursts of 502, 503 or connection reset errors.
- Clients hold connections open, through keep-alive, HTTP/2, WebSockets or long polls.

## Too much when
- A maintenance window is acceptable, or only a batch job uses the service.
- All work comes from a queue that redelivers unfinished messages. Stop taking messages and exit.
- Your platform already drains for you, and your requests are short. Check its settings first.

## Simpler option
Run two instances behind a load balancer. On SIGTERM, fail the readiness check, wait a few seconds, then call your HTTP server's own graceful shutdown with a time limit. Keep the wait plus that limit below the platform's kill timeout.

## What most teams do
Most teams let the platform replace copies one after another and use the stop function of their web server. Kubernetes does a rolling update by default and gives a process 30 seconds to stop. We are sure of these defaults, but they do not make every deploy clean, because the application must still handle the stop signal. You need more when deploys cause 502 errors or connections stay open for a long time.

**The examples below:** The order in Kubernetes, which is to report not ready, wait and then stop, is the usual order. Its many options serve a server with long connections. Envoy's handover between two processes on one host is special and rarely needed behind a load balancer.
- Kubernetes documentation, Deployments (official docs): ""RollingUpdate" is the default value." Replacing copies step by step is the default way to release on Kubernetes. https://kubernetes.io/docs/concepts/workloads/controllers/deployment/
- Kubernetes documentation, Pod lifecycle (official docs): "A Pod is granted a term to terminate gracefully, which defaults to 30 seconds." The platform gives a default time limit, and your own waits must fit into it. https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **GitLab, a company with a code hosting product, 2022:** Each deploy gave some users 502 errors. Faster health checks helped only partly. The real cause was a shell script that started the server and did not pass on the stop signal, so the server was killed after 30 seconds. Clients also kept using their old connections to it. "GitLab Workhorse was never getting the TERM signal which ended up in receiving KILL after 30 seconds" **For you:** Before you tune times, look in the log for the message that shutdown has begun. If it is missing, the signal does not reach your server. https://about.gitlab.com/blog/how-we-removed-all-502-errors-by-caring-about-pid-1-in-kubernetes/
- **Phil Pearl, a developer at Ravelin, a fraud detection company, 2019:** After Ravelin moved its API to Kubernetes, tests sometimes got 502 errors. The server stopped taking new connections at the signal, while the load balancer still sent them. His answer is to keep serving after the signal, for longer than the load balancer needs to change. "The pod may receive the SIGTERM quite some time before the change in endpoints is actioned at the ingress." **For you:** Do not close the door when the signal comes. Wait first, then finish; for a program that you cannot change, a sleep before the stop signal does the same. https://philpearl.github.io/post/k8s_ingress/
- **Wix, a website building company, 2021:** Wix saw two failed requests every five minutes, under 0.1% of all. An old handler in the Node.js code ended the process as soon as the stop signal came. It was hard to remove, so they added a wait of 60 seconds before the signal. "closed some sockets and eagerly invoked process.exit()" **For you:** Search your code and libraries for handlers that exit at once. A wait before the signal is a fair repair, but it works only if new requests already go elsewhere. https://www.wix.engineering/post/graceful-worker-termination-how-not-to-do-it

## Patterns in it
- [Graceful Shutdown](patterns/graceful-shutdown.md): Runs the stop sequence in order. Announce, keep serving, stop accepting, drain, clean up, exit.
- [Health Check](patterns/health-check.md): Reports "not ready" as soon as stopping begins, and "ready" only when a new instance can really serve.
- [Rolling Deployment](patterns/rolling-deployment.md): Keeps enough ready instances at every moment. On a single host, socket-handoff can take its place.
- [Timeout](patterns/timeout.md): Limits the whole drain, so one stuck request or peer cannot block the restart.
- [Retry](patterns/retry.md): Lets the client or proxy resend a request that was refused before any work was done.
- [Load Balancing](patterns/load-balancing.md) (optional): Sends new requests only to ready instances. It is needed as soon as more than one instance serves the traffic.
- [Socket Handoff](patterns/socket-handoff.md) (optional): Passes the open listening socket to the new process, so the port never closes during a restart on one host.
- [Idempotent Operations](patterns/idempotent-operations.md) (optional): Makes it safe to resend a request that was cut off after it may have run.
- [Service Registry](patterns/service-registry.md) (optional): Removes the instance from discovery when there is no load balancer that polls readiness.
- [Reverse Proxy](patterns/reverse-proxy.md): Must notice that an instance is stopping before that instance closes its connections.

## Related pages
- [Elect one leader among several servers](elect-one-leader.md)
- [Run background jobs with retries](background-jobs-with-retries.md)
- [Show changes in open browser tabs at once, without gaps after a lost connection](push-live-updates-to-browsers.md)
- [Know when an item that passes through several services is finished](know-when-an-item-is-finished-across-services.md)

## How it fits together
Our summary, not evidence.
1. Check that your process really receives the stop signal. In a container, a shell started as the first process may not pass it on, and then none of the steps below run.
2. Make sure that old and new versions can work at the same time with the same data and messages, because both run during the change.
3. Start the new instance. Mark it ready only after its listeners and dependencies work.
4. Tell the old instance to stop. It immediately reports "not ready" but keeps serving normally.
5. Wait long enough for every load balancer and proxy to notice, which is the check interval times the failure count plus a margin.
6. Stop taking new work, including messages from queues and scheduled jobs. Refuse late requests clearly, with Connection close and Retry-After.
7. Tell open connections to move, with GOAWAY for HTTP/2 and Connection close for HTTP/1. Spread this over time.
8. Wait for running requests to finish, up to a limit.
9. Only then stop what those requests need, such as background workers, database pools and log writers.
10. Exit. Keep the sum of all waits below the platform's kill timeout.

## What must stay true
- **At every moment, at least one ready instance can take new requests.** Without rolling-deployment (or socket-handoff on one host), the old server stops before the new one is ready. Users see "connection refused".
- **The server keeps accepting until traffic has really stopped being sent to it.** Without health-check turning red first, followed by a wait, the load balancer keeps sending to a closed port. Users see 502 errors on every deploy.
- **In a planned stop, every accepted request gets its response or reaches the drain limit.** Without graceful-shutdown counting running requests, the process exits in the middle of a response. Users see a reset, and may not know whether a payment went through.
- **Shared resources outlive the requests that use them.** Without graceful-shutdown ordering, the database pool closes first, and the last requests fail with internal errors although the server was still up.
- **The restart always finishes.** Without timeout, one stuck stream or silent peer keeps the old process alive. The deploy hangs, or the platform kills it and drops everything still running.
- **A request refused before any work was done still succeeds for the user.** Without retry, the few requests that race with the closing connection appear as errors, however good the drain is.

## Tests worth having
- **Deploy under load:** Replace every instance while sending steady traffic over new and keep-alive connections. Expect: No failed requests after normal client retries, and no rise in 502 or 503 responses at the proxy.
- **Request started just before stop:** Start a ten-second request, then send SIGTERM one second later. Expect: The request completes with a full response, and only then does the process exit.
- **Slow load balancer:** Keep sending new connections for the whole announced wait after SIGTERM. Expect: All are served normally, while the readiness check fails from the first second.
- **Idle connection:** Open an HTTP/2 connection, stay idle during the drain, and send a request just before the limit. Expect: The client was told to move before the limit, and the request is not cut off.
- **Stuck request:** Hold one request open forever, then stop the server. Expect: The process exits at the drain limit and logs how many requests it cut off.
- **Mass reconnect:** Restart an instance with thousands of open streams. Expect: Clients reconnect over a period of time, without a spike that overloads the other instances.
- **Old process dies early:** Kill the old process in the middle of a socket handoff. Expect: The new process continues alone and does not wait for a reply forever.

## kubernetes/kubernetes
Kubernetes, a container platform. The code is the shutdown sequence of its API server library, which every kubectl command and controller depends on. License: Apache-2.0.

**Limits of this example:** The library's default wait after readiness turns red is zero, so operators must set it. By default the listener closes once that wait and the clean-up hooks are done, so late clients get "connection refused". A reply with Retry-After during the whole drain is an option. Draining of long watch requests is also optional. The drain relies on each request's own timeout, not on a separate overall limit. Replacing instances one at a time is done by whatever deploys the API server, not by this code.

**Code and documents:**
- Readiness fails first. The server then sleeps for the configured delay while it still serves. https://github.com/kubernetes/kubernetes/blob/be76cbd32f69/staging/src/k8s.io/apiserver/pkg/server/genericapiserver.go#L584-L597
- New requests are refused only after both the delay and the clean-up hooks are done, because hooks call this same server. https://github.com/kubernetes/kubernetes/blob/be76cbd32f69/staging/src/k8s.io/apiserver/pkg/server/genericapiserver.go#L649-L663
- Each short request is counted. Once draining starts, counting fails and a request that still arrives gets a Retry-After reply. By default the listener is closing at the same moment, so most late clients are refused a connection instead. https://github.com/kubernetes/kubernetes/blob/be76cbd32f69/staging/src/k8s.io/apiserver/pkg/server/filters/waitgroup.go#L64-L87
- The audit log writer is shut down only after all counted requests have finished. https://github.com/kubernetes/kubernetes/blob/be76cbd32f69/staging/src/k8s.io/apiserver/pkg/server/genericapiserver.go#L758-L772

**What the authors wrote** (the part after the quote is our reading):
- 2017-11-10 (commit): "gracefully shutdown apiserver after all non-long running requests finish" An early version that waits for running requests. It did not yet deal with load balancers that still send traffic. https://github.com/kubernetes/kubernetes/commit/db4f0de28075
- 2019-02-22 (pull request, merged): "give the SDN a chance to update changed endpoints" Waiting for requests was not enough, because the network kept routing new ones. The authors added a delay during which the server serves as normal. https://github.com/kubernetes/kubernetes/pull/74416
- 2020-03-06 (pull request, merged): "This does not give the load balancer(s) enough time to detect and react to it." Readiness turned red only after the delay had passed, which defeated the delay. The order was corrected so that readiness fails first. https://github.com/kubernetes/kubernetes/pull/88911
- 2022-02-09 (pull request, merged): "can stop before pre-shutdown hooks complete" A clean-up hook needed the server to remove its own address, but the server had already stopped. The listener now waits for the hooks. https://github.com/kubernetes/kubernetes/pull/108033
- 2026-10-06 (pull request, merged): "That is the thundering herd the grace period was added to prevent." Watches and the code that slows their closing woke on the same signal, so many could close at once. A separate signal now fires after the limiter is in place. https://github.com/kubernetes/kubernetes/pull/142763

## envoyproxy/envoy
Envoy, a proxy used at the edge and between services. The code is hot restart, where a new process takes over from the old one on the same host. License: Apache-2.0.

**Limits of this example:** Hot restart works only between two processes on one host, and an outside tool must start the new one. A plain SIGTERM exits without draining, so operators must drain first. By default the old process drains for 10 minutes and is stopped after 15. What is still open then is cut off. Readiness of the new process is internal (its workers have started), not a load balancer check. The new process survives an old one that dies while a reply is pending, but some start-up requests to an old process that is already gone are retried and then abort the new one.

**Code and documents:**
- The new process asks the old one to stop listening and drain only after its own workers are running. A timer then ends the old process. https://github.com/envoyproxy/envoy/blob/016f3419e654/source/server/server.cc#L1086-L1104
- The old process looks up its open listening socket and passes it on, so the port stays open. https://github.com/envoyproxy/envoy/blob/016f3419e654/source/server/hot_restarting_parent.cc#L227-L249
- As the drain goes on, each response is more likely to close its connection. This spreads reconnects over time. https://github.com/envoyproxy/envoy/blob/016f3419e654/source/common/network/drain_close_util.cc#L43-L63
- A connection that sends no responses gets its own random timer, so it is also told to move before the deadline. A connection accepted very late in the drain is not covered. https://github.com/envoyproxy/envoy/blob/016f3419e654/source/common/http/conn_manager_impl.cc#L783-L804
- While waiting for a reply, the new process gives up on an old one that is dead or stuck, and continues without it. https://github.com/envoyproxy/envoy/blob/016f3419e654/source/server/hot_restarting_child.cc#L183-L226

**What the authors wrote** (the part after the quote is our reading):
- 2017-07-10 (commit): "Listeners now drain as part of the removal/update process" Draining began as part of whole-process restarts. Here it was extended to single listeners, so a configuration change could be graceful too. https://github.com/envoyproxy/envoy/commit/32ffab062f25
- 2020-12-09 (issue): "This results in a request being interrupted as the connection is non-gracefully closed" The decision to close was made only when a response was sent. A quiet connection was not told to move in time, and a late request on it could be cut off. The issue was still open when checked. https://github.com/envoyproxy/envoy/issues/14350
- 2024-12-09 (commit): "which never landed" A first attempt at notifying connections had been merged in 2021 as groundwork, but its second half was not. The authors removed the unused part. https://github.com/envoyproxy/envoy/commit/072831e76189
- 2026-10-06 (commit): "so their clients all reconnect at the same moment" A second design gives each connection a random time late in the drain. It covers idle connections and long streams, and avoids a burst of reconnects. https://github.com/envoyproxy/envoy/commit/17a6f9db5f8c
- 2026-11-01 (commit): "never let the parent and child main threads wait on each other" Both processes could block on each other's sockets forever, so the old one never got its stop message. The fix limits every wait and drops packets when a queue is full. https://github.com/envoyproxy/envoy/commit/96d3813256e2

## Lessons
- Turn readiness red first, then keep serving. Kubernetes had the delay but signalled readiness too late, and fixed the order eight months later.
- Finishing current requests is only half the job. Something upstream is still sending new ones.
- Idle and long-lived connections need their own signal. Envoy's rule based on responses missed them for years.
- Spread out disconnects. Both projects changed code to prevent many clients reconnecting at once.
- Stop shared services last, and check whether clean-up steps need the server itself.
- Put a limit on every wait between the old and new process. Assume the other side can be dead or stuck. Envoy had an unlimited wait here until late 2026.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/restart-without-dropping-requests/
