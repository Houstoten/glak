# Content Delivery Network (CDN)

Serve files and public responses from servers near the users, so that pages load faster and most requests never reach your own servers.

Also called: CDN, Content Delivery Network, Edge Cache, Edge Caching, CloudFront or Cloudflare in Front of the Site

## Seen in these pages
- [Choose where to run an application: one server, managed platform, Kubernetes or functions](../choose-where-to-run-an-application.md): In the crates.io example, answers most read traffic, so that the managed platform sees only a small part.
- [Convert uploaded videos and deliver them](../convert-and-deliver-video.md): Delivers the many small files near the viewer, so that your own server does not send each one again.
- [Rate-limit a public API](../rate-limit-a-public-api.md): Can offer a simple built-in limit before a request reaches the application.

## In a real project: rust-lang/crates.io
crates.io, the public package registry for Rust.

- What it does: Two CDNs, Fastly and CloudFront, answer most downloads and index reads. When content changes, a background job removes the old copies from both.
- Limits: Published packages never change, which makes caching easy. Two suppliers allow a switch during an outage, but most sites do not need the double work.
- Why there are two CDNs, and why the server removes old copies in background jobs. https://github.com/rust-lang/crates.io/blob/40f9c00b5b47/docs/ARCHITECTURE.md#L47-L49
- The job purges Fastly by path or by tag at once, and collects the CloudFront paths in a queue. https://github.com/rust-lang/crates.io/blob/40f9c00b5b47/src/worker/jobs/invalidate_cdns.rs#L63-L109
- 2025-03-26 (commit): "worker: add a job to invalidate paths on our CDNs" The purge became a job of its own. The architecture page gives the reason, which is that it must not slow down the request that caused it. https://github.com/rust-lang/crates.io/commit/2a801878f07e

## Problem
Your server is in one place and your users are not. Every image, script and download crosses that distance and uses your bandwidth. A popular page or a new release can bring more traffic than the server can answer, although everybody asks for the same bytes.

## How it works
Send the domain, or a separate one for files, through a network of cache servers. The nearest one answers from its copy. If it has none, it asks your server (called the origin), keeps the answer and returns it. Response headers and the CDN's own rules decide what is kept and for how long. Files whose name contains a hash of their content can be kept for a year, because a changed file gets a new name. Pages that can change get a short time, or a long time and a purge, which is a call that removes the old copy. Private answers are never kept.

## Fits when
- Images, scripts, videos or downloads are a large part of the traffic
- Users are in several regions, or traffic has high peaks
- Public pages or API answers are the same for many people

## Leave it out when
- Users are near the server and traffic is small. First set correct Cache-Control headers, so that browsers keep the files
- Almost every answer is personal; a CDN then helps little with speed, and caching must stay off
- The slow part is a database query or a large script; fix that first

## Costs
- Old content stays visible until it expires or is purged
- A wrong cache rule can show one user's private page to others
- Another supplier is in the path of every request, with its own outages, bill and access to the traffic

## Instead of it
- [Reverse Proxy](reverse-proxy.md): Your own proxy with a cache is enough when users are near the server and traffic is moderate.

## Special form of
- [Caching](caching.md): It is a shared cache for HTTP answers that is placed near the users.

## Often used together in the pages
[Task Queues](task-queues.md), [Timeout](timeout.md), [Connection Pooling](connection-pooling.md), [Serverless](serverless.md), [Twelve-Factor Config](twelve-factor-config.md), [Horizontal Scaling](horizontal-scaling.md)
