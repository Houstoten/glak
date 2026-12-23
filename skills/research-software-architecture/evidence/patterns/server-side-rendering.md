# Server-Side Rendering (SSR)

Generate complete HTML on the server for each request, delivering fully rendered pages that are immediately visible, crawlable, and accessible before client-side JavaScript executes.

Also called: SSR, Universal Rendering, Isomorphic Rendering, Server Rendering

## Seen in these pages
- [Build a single-page app, render pages on a server, or build static pages](../choose-where-pages-are-rendered.md): Sends finished HTML for each request.

## Problem
Modern web applications face a fundamental tension between interactivity and initial load performance. Client-side rendering shifts all rendering work to the browser, which creates several cascading problems.

## How it works
SSR inverts the rendering location by executing application logic, fetching data, and producing complete HTML on the server before transmitting it to the client. Traditional SSR generates HTML through server-side template engines with each navigation triggering a full page reload. Universal or isomorphic SSR runs a single JavaScript codebase on both server and client, rendering initial HTML on the server using the same component tree the client will use, then hydrating it on the client by attaching event listeners without re-rendering the DOM.

## Fits when
- Content-driven websites where SEO is critical such as e-commerce product pages, news articles, blogs, and marketing landing pages
- Pages requiring data freshness on every request such as live inventory, real-time pricing, or personalized dashboards with SEO needs
- Applications targeting diverse device capabilities including low-powered mobile devices and emerging markets with constrained networks
- Social media-dependent content requiring rich link previews where Open Graph tags must be present in initial HTML

## Leave it out when
- Highly interactive single-page applications where the majority of interaction is client-side such as real-time collaborative editors, chat applications, or drag-and-drop interfaces
- Internal tools, admin dashboards, and back-office applications behind authentication where SEO is irrelevant and users expect SPA transitions
- Applications with tight infrastructure budgets where server compute per request is prohibitive and CSR or SSG eliminates per-request rendering cost
- Static content that rarely changes where Static Site Generation provides the same SEO and performance benefits without per-request server cost

## Costs
- Higher server infrastructure cost because every page view requires server compute, scaling linearly with traffic unlike client-side rendering which offloads to the browser
- Slower Time to First Byte in traditional SSR because the server must complete all data fetching and rendering before sending the first byte
- Hydration uncanny valley where the page appears complete but is not yet interactive, and users may click buttons that do not respond until hydration completes
- Codebase complexity from universal JavaScript requiring careful separation of server-only and client-only code paths with browser APIs unavailable on the server

## Instead of it
- [Serverless](serverless.md): Delegate infrastructure management to cloud providers, running business logic in ephemeral event-triggered functions and managed services to eliminate server provisioning.
- [Static Site Generation (SSG)](static-site-generation.md): Pre-render pages to static HTML at build time so they can be served from a CDN without per-request server computation, maximizing load performance and scalability.
- [Client-Side Rendering](client-side-rendering.md): Render UI entirely in the browser by executing JavaScript that builds and updates the DOM dynamically, enabling single-page applications with seamless navigation and rich interactivity.
- [Jamstack](jamstack.md): Decouple frontend delivery from backend logic by pre-rendering markup at build time and serving it from a CDN, with dynamic functionality provided through JavaScript and APIs.
- [Code Splitting](code-splitting.md): Divide the JavaScript of a web application into files that load when a page or feature needs them, so that the first visit downloads and runs less code.

## Often used together in the pages
[Client-Side Rendering](client-side-rendering.md), [Jamstack](jamstack.md), [React Server Components](react-server-components.md), [Static Site Generation (SSG)](static-site-generation.md), [Caching](caching.md)
