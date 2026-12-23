# Build a single-page app, render pages on a server, or build static pages

Decide where the HTML of each kind of page is made. It can be made in the browser, on a server for each request, or once in advance.

## In short

**Usual way:** Single-page apps are the most used pattern, and rendering on a server is second. Many developers use both, so this is not one choice for a whole product. React's own documentation recommends starting with a framework, which can also build a plain single-page app. A simple browser-only build is still normal for an application behind a login; you need server or static pages when search, link previews or a fast first visit matter.

**Choices:**
- Single-page app (the browser gets a nearly empty page, and JavaScript draws everything). Fits when: Users log in first and then work for a long time in one tab. Search engines and link previews do not matter for these pages.
- Render on a server for each request. Fits when: Pages are public, change often or differ per request, and must have content, a title and a preview image in the first response.
- Build static pages in advance. Fits when: Everybody sees the same page, and it changes when somebody publishes, such as documentation, a blog or marketing pages.
- HTML from a server or a build, with small interactive parts. Fits when: Most of the page is text, and only some parts react to the user.

**Traps:**
- **A public page has its real content in the first HTML response.** Without server-side-rendering or static-site-generation, a reader that does not run JavaScript sees an empty page. Link previews show the same title for every page.
- **A page made for one user is never sent to another.** Without a clear caching rule, a shared cache can store a page with one user's name and data and give it to the next visitor. The same happens if server code keeps a user's data in a global variable, because one process serves many users.
- **The server and the browser produce the same first result.** With server-side-rendering, a component that reads the clock, the window size or browser storage gives a different result in the browser. The page may jump, or its JavaScript may stop.
- **Every version of a page follows the same access rules.** If server-side-rendering uses a separate template for crawlers, a rule that is only in the API is missed, and deleted or private text becomes public.

**Try first:** Request each public page type with a plain HTTP client. Expect: The main text, title, description and correct status code are in the response, also for a missing page.

**Sources:**
- State of JavaScript 2025, usage: "Single Page Application (SPA) 9,467" https://2025.stateofjs.com/en-US/usage/
- Railway, a hosting platform for developers, 2026: Their dashboard works almost only in the browser, and builds with a server framework took more than 10 minutes. They moved over 200 routes to a client-first setup and kept server rendering for marketing pages, the changelog and careers. Builds now finish in under two minutes. https://blog.railway.com/p/moving-railways-frontend-off-nextjs
- makeplane/plane: Single-page apps behind the login. Server rendering only for the published pages, after moving all of them away from Next.js. https://github.com/makeplane/plane/blob/ec269c954bc6/apps/web/react-router.config.ts#L3-L13
- mdn/fred: HTML made in advance, with web components for the interactive parts. https://github.com/mdn/fred/blob/694f0b3c24a6/README.md#L29-L31
- discourse/discourse: A single-page app for people, and a separate plain HTML version for crawlers. https://github.com/discourse/discourse/blob/ed0266b1db6b/app/controllers/application_controller.rb#L129-L138

## Choices
- **Single-page app (the browser gets a nearly empty page, and JavaScript draws everything).** Fits when: Users log in first and then work for a long time in one tab. Search engines and link previews do not matter for these pages. Costs: The first visit waits for JavaScript and then for data. Without JavaScript there is nothing to read. In return, production only has to serve files and an API. You do not have to build this without a framework: common frameworks can produce a single-page app too, and React recommends to start with one.
- **Render on a server for each request.** Fits when: Pages are public, change often or differ per request, and must have content, a title and a preview image in the first response. Costs: Another server program to run, update, watch and scale. It can fail or be slow separately from the API. If the same components also run in the browser, both sides must produce the same result.
- **Build static pages in advance.** Fits when: Everybody sees the same page, and it changes when somebody publishes, such as documentation, a blog or marketing pages. Costs: A change is visible only after a new build. Build time grows with the number of pages. Personal parts must be loaded in the browser.
- **HTML from a server or a build, with small interactive parts.** Fits when: Most of the page is text, and only some parts react to the user. Costs: You must decide for each part whether it needs JavaScript. Parts that share a lot of state are harder to build this way.
- **Different answers in one product.** Fits when: Public pages and the application behind the login have different needs. This is common, and it avoids one compromise for all pages. Costs: Two builds or two kinds of deployment. Shared code must work in both places.

## What most teams do
Single-page apps are the most used pattern, and rendering on a server is second. Many developers use both, so this is not one choice for a whole product. React's own documentation recommends starting with a framework, which can also build a plain single-page app. A simple browser-only build is still normal for an application behind a login; you need server or static pages when search, link previews or a fast first visit matter.

**The examples below:** Plane, with single-page apps behind the login and server rendering for published pages, is close to the usual mix. MDN is almost all text, and Discourse's separate version for crawlers is an old special solution.
- State of JavaScript 2025, usage (survey): "Single Page Application (SPA) 9,467" In 2025, 9,467 of 10,623 people who answered this question had used single-page apps in the last year, and 6,308 server rendering. Several answers were possible. https://2025.stateofjs.com/en-US/usage/
- React documentation, creating a React app (official docs): "If you want to build a new app or website with React, we recommend starting with a framework." The official advice is a framework, and the page says that these frameworks also support single-page apps without a server. https://react.dev/learn/creating-a-react-app
- web.dev, rendering on the web (guide): "we encourage developers to consider server-side rendering or static rendering over a full rehydration approach" Google's guide prefers finished HTML and little JavaScript for websites. https://web.dev/articles/rendering-on-the-web

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Railway, a hosting platform for developers, 2026:** Their dashboard works almost only in the browser, and builds with a server framework took more than 10 minutes. They moved over 200 routes to a client-first setup and kept server rendering for marketing pages, the changelog and careers. Builds now finish in under two minutes. "we're not going to force server rendering on screens that don't benefit from it" **For you:** Decide per kind of page, and count build time as a cost of a framework whose server features you do not use. The author sells something here: Hosting for web applications. The article ends by recommending its own platform, and Railway sponsors the tools it moved to. https://blog.railway.com/p/moving-railways-frontend-off-nextjs
- **Mux, a video service for developers, 2023:** They moved their marketing and documentation sites to components that run only on the server. Large libraries, such as the one that colours code, no longer go to the browser. In return, developers must always know which code runs where, and some styling and shared-state methods stopped working. "Every facet of complexity adds another surface for bugs to sneak in and for code to become less maintainable." **For you:** This can suit pages that are mostly text. The author calls it probably worth it, but only for a team that accepts the extra things to learn. https://www.mux.com/blog/what-are-react-server-components
- **Northflank, a hosting platform for developers, 2025:** Their marketing and documentation pages were rendered on a server. When a search crawler or a monitoring tool opened many pages at once, the site crashed. They replaced the framework with their own small server rendering in React and Express, and report faster pages in their own tests. "the site would start crashing multiple times per week" **For you:** Rendering on a server is one more program that can fail under load, also for public pages. Test it with many different pages at once, and cache or build pages in advance before you write your own renderer. The author sells something here: A platform to run applications on, which the article recommends. https://northflank.com/blog/why-we-ditched-next-js-and-never-looked-back

## Patterns in it
- [Client-Side Rendering](patterns/client-side-rendering.md): Draws the page in the browser. The server sends files and data.
- [Server-Side Rendering (SSR)](patterns/server-side-rendering.md): Sends finished HTML for each request.
- [Static Site Generation (SSG)](patterns/static-site-generation.md): Makes the HTML once, before anybody asks for it.
- [React Server Components](patterns/react-server-components.md): One way to keep some components on the server and send no code for them. It needs a framework that supports it.
- [Caching](patterns/caching.md): Lets one rendered page serve many visitors. Personal pages must stay out of a shared cache.
- [Jamstack](patterns/jamstack.md): It is the choice "build static pages in advance" together with JavaScript in the browser for the interactive parts.

## Related pages
- [Make a web application load faster and keep it fast](cut-load-time-and-bundle-size.md)
- [Show reports and dashboards without slowing the live application](reports-without-slowing-the-live-app.md)

## How it fits together
Our summary, not evidence.
1. List the kinds of pages, not the whole product. For each one, write down who can open it, how often it changes, and whether a search engine or a link preview must read it.
2. Pages behind a login start as a single-page app, unless the first load is a measured problem.
3. Public pages that are the same for everybody start as static pages. Render per request only what must be fresh or depends on the request.
4. If only the title and preview image must be in the first response, render just those on the server. The rest can still load in the browser.
5. Make interactive parts load their own code. Reserve their space on the page, so that nothing jumps.
6. Before a move between these choices, measure the first load for real users, and count what must be rewritten.
7. Move one page type or one application at a time, and keep the addresses the same.

## What must stay true
- **A public page has its real content in the first HTML response.** Without server-side-rendering or static-site-generation, a reader that does not run JavaScript sees an empty page. Link previews show the same title for every page.
- **A page made for one user is never sent to another.** Without a clear caching rule, a shared cache can store a page with one user's name and data and give it to the next visitor. The same happens if server code keeps a user's data in a global variable, because one process serves many users.
- **The server and the browser produce the same first result.** With server-side-rendering, a component that reads the clock, the window size or browser storage gives a different result in the browser. The page may jump, or its JavaScript may stop.
- **Every version of a page follows the same access rules.** If server-side-rendering uses a separate template for crawlers, a rule that is only in the API is missed, and deleted or private text becomes public.

## Tests worth having
- **Read without JavaScript:** Request each public page type with a plain HTTP client. Expect: The main text, title, description and correct status code are in the response, also for a missing page.
- **Two users, one cache:** Open the same address as two different users and as a visitor, through the real cache. Expect: No response contains another user's data.
- **Different clock, language and screen:** Open server-rendered pages with a different time zone and language and on a narrow and a wide screen. Expect: The browser console has no error about a mismatch, and buttons work.
- **Rendering server is down:** Stop only the rendering server. Expect: The effect matches your plan. For example, public pages come from a cache and the logged-in application still works.

## makeplane/plane
Plane, a project management tool. It has a main application, an admin application, and "space", which shows work that a team has published. License: AGPL-3.0-only.

**Chose:** Single-page apps behind the login. Server rendering only for the published pages, after moving all of them away from Next.js.

**Limits of this example:** The server part of the published pages is small. For a published board, the server loader fetches only the title, description and image, and the browser fetches the rest. These pages also ask search engines not to index them, so this example is about link previews and not about search. The team's post https://plane.so/blog/why-did-we-migrate-plane-from-nextjs-to-react-router-vite says that the application did not use server rendering, and that local changes could take 20 to 30 seconds to appear. It gives no measurement of page load for users.

**Code and documents:**
- The main application is built as files, with server rendering switched off. https://github.com/makeplane/plane/blob/ec269c954bc6/apps/web/react-router.config.ts#L3-L13
- The published pages use the same router with server rendering switched on. https://github.com/makeplane/plane/blob/ec269c954bc6/apps/space/react-router.config.ts#L6-L15
- The server fetches only the metadata. If that fails, the page still opens with default values. https://github.com/makeplane/plane/blob/ec269c954bc6/apps/space/app/issues/%5Banchor%5D/layout.tsx#L31-L54
- Published pages tell search engines to stay away. https://github.com/makeplane/plane/blob/ec269c954bc6/apps/space/app/root.tsx#L53-L62

**What the authors wrote** (the part after the quote is our reading):
- 2025-03-11 (pull request, merged): "This PR disables the search index for the Space app." Public does not always mean searchable. The pull request gives no reason. https://github.com/makeplane/plane/pull/6735
- 2025-11-06 (pull request, merged): "It replaces server-side rendering with a modern client-side routing setup and static asset build flow." The admin application moved from Next.js to a client-side app. A plain file server now delivers it. https://github.com/makeplane/plane/pull/7922
- 2025-11-11 (pull request, merged): "allowing dynamic metadata generation for all published feature pages" Five days later, server rendering was switched on for the published pages only. The reason given is metadata. https://github.com/makeplane/plane/pull/8095

## mdn/fred
The frontend of MDN Web Docs, a large public documentation site. It replaced an older React single-page app. License: MPL-2.0.

**Chose:** HTML made in advance, with web components for the interactive parts.

**Limits of this example:** MDN is mostly text, so this says little about an application with many forms and shared state. The reasons are in the team's post https://developer.mozilla.org/en-US/blog/mdn-front-end-deep-dive/ and not in this repository. The post says that in a single-page app even static content "has to be shipped in your client-side JavaScript bundle". The old site could already render its pages on a server, so the gain is less JavaScript and not the first HTML. The post also says that React Server Components would have needed a new framework and a large rewrite. We found no published comparison of load times for real users before and after.

**Code and documents:**
- A build command makes the HTML files for the documents. https://github.com/mdn/fred/blob/694f0b3c24a6/README.md#L29-L31
- The browser looks for custom elements on the page and loads code only for those it finds. https://github.com/mdn/fred/blob/694f0b3c24a6/hooks/load-elements.js#L1-L18
- The cost of rendering the same component twice. A difference between server and browser can stop the page's JavaScript. https://github.com/mdn/fred/blob/694f0b3c24a6/README.md#L164-L170

**What the authors wrote** (the part after the quote is our reading):
- 2025-09-18 (pull request, merged): "renders nothing until whoami fetch happens" The user menu and some other parts are no longer rendered on the server, because they were empty there or useless without JavaScript, and only added bytes. The author's test page became 37K smaller, or 3K after compression. https://github.com/mdn/fred/pull/791
- 2026-11-13 (pull request, merged): "Rendering is CPU-bound, so the single thread left all but one core idle." This is the cost of building pages in advance. The author measured 52,721 documents in 116.3 seconds on one thread and 19.7 seconds with 18 workers, on a local machine. https://github.com/mdn/fred/pull/2083
- 2026-03-12 (pull request, merged): "always render in en-US" Text drawn in the browser was in English on translated pages, while text rendered in advance was not affected. Two places that render need tests in more than one language. https://github.com/mdn/fred/pull/1369

## discourse/discourse
Discourse, forum software. Topics are often public, and members use it like an application. License: GPL-2.0.

**Chose:** A single-page app for people, and a separate plain HTML version for crawlers.

**Limits of this example:** This is a second frontend that must be kept complete and safe. It depends on a list of browser and crawler names. Google's documentation https://developers.google.com/search/docs/crawling-indexing/javascript/dynamic-rendering calls this approach "a workaround and not a long-term solution" and recommends server or static rendering. Discourse has kept it since 2014, so it can work, but we would not start with it.

**Code and documents:**
- Each HTML request gets one of two layouts. https://github.com/discourse/discourse/blob/ed0266b1db6b/app/controllers/application_controller.rb#L129-L138
- The choice depends on the name that the client sends. Print pages and some old browsers also get the plain version. https://github.com/discourse/discourse/blob/ed0266b1db6b/lib/crawler_detection.rb#L81-L87
- The version for people carries its first data inside the HTML, so the app does not have to ask for it again. https://github.com/discourse/discourse/blob/ed0266b1db6b/app/views/layouts/application.html.erb#L113-L115

**What the authors wrote** (the part after the quote is our reading):
- 2014-02-14 (commit): "Detect Googlebot from user agent and use a different layout that doesn't load javascript" The second version began with one search engine. Later commits added many more names. https://github.com/discourse/discourse/commit/d298e2e065cb
- 2026-01-21 (pull request, merged): "might show topic titles but miss post bodies" A mistake in the crawler version is invisible to normal users, so it needs its own tests. https://github.com/discourse/discourse/pull/37206
- 2026-10-19 (pull request, merged): "We're not currently providing a crawler view for chat" New features do not get the second version automatically. Somebody has to build it. https://github.com/discourse/discourse/pull/44666
- 2026-11-13 (pull request, merged): "now returns a 404 when the thread's original message has been deleted, matching the thread API" Less than a month later this new page needed a security fix. The API already hid the thread, and the crawler page did not. https://github.com/discourse/discourse/pull/46114

## Lessons
- Decide per kind of page. Plane uses one router in both modes, with server rendering only where the first response must contain something.
- Name the reason for server rendering: search, link previews or first load. Plane needed only metadata, which is much less work than rendering everything.
- Do not keep a server framework for features that you do not use. Plane's team gives this as a reason for its move.
- Do not send a full application for pages that are mostly text. MDN moved away from that, and loads code only for the elements on the page.
- Avoid a separate version for crawlers in a new project. In Discourse it needed its own features, tests and security fixes.
- Do not render personal or empty parts on the server. MDN removed them and sent fewer bytes.
- To make a single-page app start faster, first put its first data into the HTML, as Discourse does. This is much smaller than a change of rendering. Escape the data, or text from a user can run as a script, and send only what this user may see.

## What this does not show
No example compares load time, search position or server cost before and after a move. We read the code and did not run it. We have no example of a project that keeps its application behind the login fully rendered on a server. The rule about shared caches, the warnings about global variables and escaping, and the tests above are our advice, not something these projects measured.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/choose-where-pages-are-rendered/
