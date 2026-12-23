# Static Site Generation (SSG)

Pre-render pages to static HTML at build time so they can be served from a CDN without per-request server computation, maximizing load performance and scalability.

Also called: SSG, Static Rendering, Pre-rendering, Static Export, Build-Time Rendering

## Seen in these pages
- [Build a single-page app, render pages on a server, or build static pages](../choose-where-pages-are-rendered.md): Makes the HTML once, before anybody asks for it.

## Problem
Web applications that render pages dynamically on every request pay a compounding cost as traffic grows. Each page view triggers server-side computation, database queries, template evaluation, and response serialization, consuming CPU and memory proportional to concurrent visitors.

## How it works
Static Site Generation inverts the rendering timeline by compiling pages to plain HTML files during a build step that runs in a CI/CD pipeline before deployment. Data fetching, template rendering, markdown transformation, and asset optimization execute once at build time. The output is a directory of self-contained HTML, CSS, and JavaScript files deployable to any static host or CDN edge network without a server runtime. Because the files are pre-computed, CDN nodes worldwide can serve them in single-digit milliseconds with no origin compute.

## Fits when
- Marketing pages, landing pages, and corporate websites where content changes are editorial and infrequent
- Blog posts, documentation sites, knowledge bases, and help centers with primarily read-only content
- E-commerce product catalogs and listing pages where inventory updates can tolerate ISR-level latency
- Portfolio sites, project showcases, and resume pages with static or rarely updated content

## Leave it out when
- Real-time dashboards with live-updating data such as stock tickers, chat interfaces, or monitoring panels
- Highly personalized pages where every user sees different content based on authentication state or preferences
- Applications with millions of dynamic URL parameter combinations that cannot be enumerated at build time
- Content that changes every few seconds and must reflect updates without any propagation delay

## Costs
- Build time scales linearly with page count, making full rebuilds impractical for sites exceeding tens of thousands of pages without incremental generation
- Content staleness between builds means changes require a new deployment or ISR interval to propagate, preventing real-time content updates
- No per-user personalization in pre-rendered output since every visitor receives identical HTML, requiring client-side fetching for user-specific content
- Dynamic features like search, authentication, comments, and form submission require supplementary API endpoints or serverless functions alongside static files

## Instead of it
- [Server-Side Rendering (SSR)](server-side-rendering.md): Generate complete HTML on the server for each request, delivering fully rendered pages that are immediately visible, crawlable, and accessible before client-side JavaScript executes.
- [Client-Side Rendering](client-side-rendering.md): Render UI entirely in the browser by executing JavaScript that builds and updates the DOM dynamically, enabling single-page applications with seamless navigation and rich interactivity.

## Often used together in the pages
[Server-Side Rendering (SSR)](server-side-rendering.md), [Client-Side Rendering](client-side-rendering.md), [Jamstack](jamstack.md), [React Server Components](react-server-components.md), [Caching](caching.md)
