# Jamstack

Decouple frontend delivery from backend logic by pre-rendering markup at build time and serving it from a CDN, with dynamic functionality provided through JavaScript and APIs.

Also called: JAMstack, JavaScript APIs Markup, JAM Architecture, Decoupled Web Architecture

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
