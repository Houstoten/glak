# Service Worker Caching

Intercept network requests via a browser-side programmable proxy to serve cached responses, enabling offline operation, faster load times, and per-resource caching strategies for web applications.

Also called: SW Caching, PWA Caching, Service Worker Cache Strategies, Programmable Cache Proxy

## Seen in these pages
- [Make a web application load faster and keep it fast](../cut-load-time-and-bundle-size.md): Keeps files for offline use. It must not download everything in advance, and it needs its own plan for new versions.
- [Keep an application usable without a connection and send the changes later](../work-offline-and-sync-later.md): Keeps the files of a web application in the browser, so that the page itself opens offline.

## Problem
Web applications depend on network connectivity for every user interaction. When connections are slow, intermittent, or absent, users see loading spinners, broken interfaces, and error pages instead of usable content.

## How it works
Register a service worker script that runs in a separate browser thread and acts as a programmable network proxy between the application and the network. The service worker intercepts all fetch requests within its registered scope and can respond with cached content, network content, or programmatically constructed responses. During the install lifecycle event, precache critical assets (the app shell consisting of HTML, CSS, JavaScript, and fonts) so they are available immediately on subsequent visits. During fetch events, apply per-resource caching strategies selected by URL pattern.

## Fits when
- Progressive Web Apps requiring offline functionality and installability
- Content-heavy sites where most assets are static or change infrequently
- Mobile-first applications targeting unreliable or metered network connections
- Applications using an app shell architecture that separates static UI chrome from dynamic data

## Leave it out when
- Server-rendered applications where every response is unique and requires real-time data
- Financial trading platforms or live dashboards where stale data causes monetary or safety harm
- Simple static sites adequately served by CDN and standard HTTP cache headers alone
- Applications with predominantly mutation traffic and minimal read caching benefit

## Costs
- Cached content may become stale, causing users to see outdated information until the cache refreshes on the next visit
- Cache storage consumes device disk space and is subject to browser-imposed eviction policies under storage pressure
- Service worker update lifecycle is complex because new versions wait for all controlled tabs to close before activating
- Debugging cached responses requires specialized DevTools workflows and is harder than inspecting standard network requests

## Instead of it
- [Cache-Aside](cache-aside.md): Reduce data store load and read latency by having the application check a cache before querying the persistent store, populating the cache on misses and invalidating it on writes.

## Special form of
- [Caching](caching.md): Store copies of frequently accessed data in fast-access memory to reduce latency, decrease backend load, and improve throughput for read-heavy workloads.

## Often used together in the pages
[CI/CD Pipeline](ci-cd-pipeline.md), [Architecture Fitness Function](architecture-fitness-function.md), [Code Splitting](code-splitting.md), [Error Boundary](error-boundary.md), [Image Optimization](image-optimization.md), [Caching](caching.md)
