# Client-Side Rendering

Render UI entirely in the browser by executing JavaScript that builds and updates the DOM dynamically, enabling single-page applications with seamless navigation and rich interactivity.

Also called: CSR, Single Page Application, SPA, Browser-Side Rendering, Client Rendering

## Seen in these pages
- [Build a single-page app, render pages on a server, or build static pages](../choose-where-pages-are-rendered.md): Draws the page in the browser. The server sends files and data.

## Problem
Traditional server-rendered web applications require a full page reload for every user interaction, triggering a round-trip to the server for fresh HTML.

## How it works
Client-side rendering shifts the entire rendering pipeline from the server to the browser. The server delivers a minimal HTML shell containing a root element and script tags. JavaScript executes in the browser to fetch data from APIs, construct the DOM tree, and manage all subsequent UI updates without requesting new HTML documents. A virtual DOM or reactive data-binding layer efficiently diffs application state changes against the current DOM and patches only the elements that changed.

## Fits when
- Highly interactive applications such as dashboards, admin panels, chat applications, and social media feeds
- Applications behind authentication where search engine indexing is irrelevant, such as internal tools and enterprise portals
- Real-time collaborative interfaces requiring smooth state transitions and optimistic UI updates
- Applications targeting desktop-class browsers with reliable JavaScript support and sufficient processing power

## Leave it out when
- Content-heavy marketing sites, blogs, or documentation where search engine visibility drives traffic acquisition
- Applications primarily targeting low-powered mobile devices or users on slow, unreliable network connections
- Landing pages where first-contentful-paint speed directly impacts conversion rates and bounce metrics
- Applications requiring progressive enhancement or accessibility without JavaScript execution

## Costs
- Slower initial page load because the browser must download, parse, and execute the JavaScript bundle before any content appears
- Poor SEO out of the box because search crawlers encounter an empty HTML shell and may not index JavaScript-generated content
- Complete dependency on JavaScript means users with disabled or failed JS see a blank page with no graceful degradation
- Increased XSS attack surface because DOM manipulation with unsanitized input enables DOM-based cross-site scripting

## Instead of it
- [Server-Side Rendering (SSR)](server-side-rendering.md): Generate complete HTML on the server for each request, delivering fully rendered pages that are immediately visible, crawlable, and accessible before client-side JavaScript executes.
- [Static Site Generation (SSG)](static-site-generation.md): Pre-render pages to static HTML at build time so they can be served from a CDN without per-request server computation, maximizing load performance and scalability.
- [React Server Components](react-server-components.md): Render React components on the server and stream serialized output to the client without shipping component code, reducing bundles while composing freely with interactive client components.
- [Jamstack](jamstack.md): Decouple frontend delivery from backend logic by pre-rendering markup at build time and serving it from a CDN, with dynamic functionality provided through JavaScript and APIs.

## Often used together in the pages
[Server-Side Rendering (SSR)](server-side-rendering.md), [Jamstack](jamstack.md), [React Server Components](react-server-components.md), [Static Site Generation (SSG)](static-site-generation.md), [Caching](caching.md)
