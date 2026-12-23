# Socket Handoff

Give the open listening socket of a running server to its replacement on the same host, so that the port accepts connections during the whole restart.

Also called: Hot Restart, Listening Socket Passing, Seamless Reload

## Seen in these pages
- [Restart without dropping requests](../restart-without-dropping-requests.md): Passes the open listening socket to the new process, so the port never closes during a restart on one host.

## Problem
A server that stops and starts again on one host leaves a gap in which clients see "connection refused". Without a load balancer in front there is nowhere else to send them. Letting old and new process bind the port separately with SO_REUSEPORT closes the gap but, on Linux, gives each its own queue of new connections.

## How it works
Keep one kernel socket, with its one queue, open from the old process to the new one. The simplest way is to let a service manager own it. With a systemd socket unit, the manager creates the socket and passes it to each new process, so the server can stop first and start afterwards while clients wait in the queue. For no wait at all, let both run for a short time. The old process starts the new one and passes the socket by inheritance or over a Unix socket. The new one loads its configuration, starts accepting and at once reports ready. Only after that does the old one stop accepting and drain.

## Fits when
- A proxy, load balancer or DNS server that has nothing in front of it
- A single server where short connection errors at each deployment matter

## Leave it out when
- Several instances behind a load balancer; use rolling-deployment
- A platform replaces whole containers; a handoff needs both on one host with a shared Unix socket
- A short pause is fine; use a socket unit of the service manager, without code for overlapping processes
- Only the configuration changes; reload it inside the process

## Costs
- Works only on one host, and the details differ between operating systems
- Old and new version run together and share local files and data
- Socket options and the address come from the old socket and do not change with new settings

## Instead of it
- [Rolling Deployment](rolling-deployment.md): Replace running instances a few at a time, waiting for each new one to be ready, so that enough instances always serve traffic.

## Needs
- [Graceful Shutdown](graceful-shutdown.md): Intercept termination signals, stop accepting new connections, drain in-flight requests within a bounded deadline, release resources, and exit cleanly for zero-downtime deployments.

## Often used together in the pages
[Load Balancing](load-balancing.md), [Retry](retry.md), [Reverse Proxy](reverse-proxy.md), [Timeout](timeout.md), [Rolling Deployment](rolling-deployment.md), [Graceful Shutdown](graceful-shutdown.md)
