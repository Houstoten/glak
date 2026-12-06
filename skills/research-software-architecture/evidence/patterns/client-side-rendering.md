# Client-Side Rendering

Render UI entirely in the browser by executing JavaScript that builds and updates the DOM dynamically, enabling single-page applications with seamless navigation and rich interactivity.

Also called: CSR, Single Page Application, SPA, Browser-Side Rendering, Client Rendering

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
