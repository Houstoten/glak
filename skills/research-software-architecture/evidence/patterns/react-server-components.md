# React Server Components

Render React components on the server and stream serialized output to the client without shipping component code, reducing bundles while composing freely with interactive client components.

Also called: RSC, Server Components, React RSC

## Seen in these pages
- [Build a single-page app, render pages on a server, or build static pages](../choose-where-pages-are-rendered.md): One way to keep some components on the server and send no code for them. It needs a framework that supports it.

## Problem
Client-side React applications ship entire component trees, state management libraries, and data-fetching logic to every browser regardless of whether a given component actually requires interactivity.

## How it works
React Server Components partition the component tree into two execution environments: server components that render exclusively on the server and client components that hydrate in the browser. By default, components are server components. They execute during build time or at request time, produce a serialized React Server Component Payload, and stream results to the client. Server components support native async/await for direct data access to databases, filesystems, and microservices without constructing API endpoints.

## Fits when
- Content-heavy applications with substantial non-interactive UI such as dashboards, documentation sites, blogs, and e-commerce catalogs
- Applications with heavy server-side dependencies including markdown processing, data transformation, and CMS integration that should not inflate client bundles
- Data-intensive pages where multiple sequential API calls create client-server waterfalls degrading user experience
- Full-stack React applications using frameworks that support RSC such as Next.js App Router

## Leave it out when
- Offline-first or progressive web applications that must function without server connectivity
- Purely static sites with no dynamic data needs where static site generators are simpler and cheaper
- Applications with predominantly interactive components where most UI needs state and event handlers
- Projects using React frameworks without RSC support such as Vite vanilla setups or Create React App

## Costs
- Mental model complexity requiring developers to reason about which environment each component executes in and which APIs are available
- Server components cannot use React hooks such as useState, useEffect, or useContext, restricting the available API surface
- Props crossing the server-client boundary must be JSON-serializable, preventing functions, class instances, or complex objects from being passed
- Deep framework dependency requiring bundler integration that currently limits practical adoption to Next.js and a few emerging frameworks

## Instead of it
- [Micro Frontends](micro-frontends.md): Decompose a monolithic frontend into independently developed, tested, and deployed units owned by autonomous teams, composed into a unified user experience at runtime or build time.
- [Client-Side Rendering](client-side-rendering.md): Render UI entirely in the browser by executing JavaScript that builds and updates the DOM dynamically, enabling single-page applications with seamless navigation and rich interactivity.

## Special form of
- [Server-Side Rendering (SSR)](server-side-rendering.md): Generate complete HTML on the server for each request, delivering fully rendered pages that are immediately visible, crawlable, and accessible before client-side JavaScript executes.

## Often used together in the pages
[Server-Side Rendering (SSR)](server-side-rendering.md), [Client-Side Rendering](client-side-rendering.md), [Jamstack](jamstack.md), [Static Site Generation (SSG)](static-site-generation.md), [Caching](caching.md)
