# Jamstack

Decouple frontend delivery from backend logic by pre-rendering markup at build time and serving it from a CDN, with dynamic functionality provided through JavaScript and APIs.

Also called: JAMstack, JavaScript APIs Markup, JAM Architecture, Decoupled Web Architecture

## Seen in these pages
- [Build a single-page app, render pages on a server, or build static pages](../choose-where-pages-are-rendered.md): It is the choice "build static pages in advance" together with JavaScript in the browser for the interactive parts.

## In a real project: freeCodeCamp/freeCodeCamp
freeCodeCamp, a site with free programming courses.

- What it does: Lesson pages are built in advance with Gatsby into a folder of static files. JavaScript in the browser then calls a separate API for the login and the progress of the user.
- Limits: The build is heavy: the script gives Node about 7 GB of memory. The first HTML knows nothing about the visitor, so personal parts appear later.
- The browser gets personal data from the API, with the cookie of the user. https://github.com/freeCodeCamp/freeCodeCamp/blob/68cb731a04b8/client/src/utils/ajax.ts#L41-L52
- The build command and its memory limit. https://github.com/freeCodeCamp/freeCodeCamp/blob/68cb731a04b8/client/package.json#L22
- 2025-08-25 (pull request, merged): "a white flash still occurs because the page must finish loading and Redux has initialized" Users of the dark theme first saw a white page. The fix sets the theme in a small script that is already in the static HTML. Look for such first-moment effects of every personal setting. https://github.com/freeCodeCamp/freeCodeCamp/pull/61922

## Problem
Traditional web architectures tightly couple content management, server-side rendering, and data storage into monolithic systems where every page request triggers database queries, template rendering, and response assembly on a centralized server.

## How it works
Jamstack separates the web experience layer from data and business logic through three architectural pillars. First, markup is pre-rendered into static HTML during a build step using static site generators or framework build tools, then deployed atomically to a global CDN or edge network. Second, JavaScript running in the browser handles dynamic interactions, client-side state, and progressive enhancement after hydration.

## Fits when
- Content-heavy sites such as blogs, documentation portals, marketing pages, and landing pages
- Projects where page load performance and SEO are critical business requirements
- Applications requiring global content distribution across geographic regions
- Teams with strong frontend development skills comfortable with decoupled architectures

## Leave it out when
- Real-time collaborative applications requiring immediate server-side state synchronization
- Applications with extremely dynamic content changing on every request such as live dashboards
- Complex transaction-heavy systems requiring server-side state management and session persistence
- Organizations where non-technical content editors need full CMS control without developer support

## Costs
- Build times scale linearly with page count, becoming prohibitive for sites with tens of thousands of pages without incremental regeneration
- Content editors face steeper learning curves without traditional CMS WYSIWYG interfaces
- Real-time or highly dynamic content requires supplementary serverless functions or WebSocket connections
- Heavy dependence on third-party API availability creates distributed failure modes across multiple vendors

## Instead of it
- [Server-Side Rendering (SSR)](server-side-rendering.md): Take it when the first HTML must contain fresh or personal data.
- [Client-Side Rendering](client-side-rendering.md): Take it when all pages are behind a login and nothing is gained by building them in advance.
- [Model-View-Controller](model-view-controller.md): Separate an application into Model, View, and Controller components so that data, presentation, and input handling can evolve and be tested independently.

## Needs
- [Static Site Generation (SSG)](static-site-generation.md): The pages must be made before anybody asks for them.

## Often used together in the pages
[Server-Side Rendering (SSR)](server-side-rendering.md), [Client-Side Rendering](client-side-rendering.md), [React Server Components](react-server-components.md), [Static Site Generation (SSG)](static-site-generation.md), [Caching](caching.md)
