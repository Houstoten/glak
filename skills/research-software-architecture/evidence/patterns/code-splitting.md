# Code Splitting

Divide the JavaScript of a web application into files that load when a page or feature needs them, so that the first visit downloads and runs less code.

Also called: Lazy Loading Code, Dynamic Import, Route-Based Splitting, Bundle Splitting, Lazy Routes, React.lazy

## Seen in these pages
- [Animate a web page without slowing it down](../animate-a-web-page-without-slowing-it.md): Puts the animation and its library in a separate file that loads after the content. Needed as soon as there is more than a little script.
- [Make a web application load faster and keep it fast](../cut-load-time-and-bundle-size.md): Splits the code by route, and then large parts that open after a click. That page also covers failed files and size checks.
- [Show a 3D scene in a web page and keep it light](../show-a-3d-scene-in-a-web-page.md): Loads the 3D library and the model after the text of the page.

## In a real project: grafana/grafana
Grafana, a dashboard application with many pages, editors and plugins.

- What it does: Each route loads its page with a dynamic import, so opening the home page does not download the other pages. Large editors inside a page were split later.
- Limits: Grafana has hundreds of pages and features. A small application often needs only the split by route that its framework provides.
- The dashboard page is a separate file that is requested when somebody opens a dashboard. https://github.com/grafana/grafana/blob/afa73bbc3b76/public/app/routes/routes.tsx#L68-L75
- A trap. Two lazy components for the same page made React throw away the editor when the address changed. One shared component repaired it. https://github.com/grafana/grafana/blob/afa73bbc3b76/public/app/routes/routes.tsx#L38-L48
- 2026-08-19 (pull request, merged): "including ones that never open a dashboard" The panel editor was in the first load of every page. It is now loaded when it is opened, and the author measured the difference. https://github.com/grafana/grafana/pull/129771

## Problem
A build tool puts all code and libraries that the application imports into one file. Every visitor downloads the chart library, the text editor and the administration pages, also when they only read one page. On a slow phone, reading and running that code delays the first clicks. The file grows with each feature.

## How it works
Replace a normal import with a dynamic one, import("./editor"), at a place where waiting is natural. The build tool then makes a separate file, called a chunk, and the browser requests it when that line runs. Start with one chunk per route, which many frameworks do for you. Then split large parts that open after a click, such as an editor, a chart or an export. Show a loading state while the chunk arrives and an error state when it does not. If the user is likely to need the chunk soon, load it early, for example when the pointer is over the link.

## Fits when
- A report of the bundle shows large code that the first page does not use
- Parts of the application are used by few people, such as settings, administration or an editor

## Leave it out when
- One heavy library causes the problem; remove it or import only the needed part first
- The pages are mostly text; send HTML from the server with little JavaScript
- The part is visible at once on the first page. Splitting it only adds a request

## Costs
- Each split point can fail. A tab opened before a release may ask for a file that no longer exists
- Loading signs, late results and focus need care at each split point
- One normal import of the same module elsewhere can silently put it back into the first file

## Instead of it
- [Server-Side Rendering (SSR)](server-side-rendering.md): Take it when the first page is mostly content. The visitor then sees it before the JavaScript has run. Both can be used together.

## Special form of
- [Lazy Activation](lazy-activation.md): The same idea for browser code. The first use of a page or feature starts the download.

## Often used together in the pages
[Image Optimization](image-optimization.md), [Lazy Activation](lazy-activation.md), [Metrics Collection](metrics-collection.md), [Visual Regression Testing](visual-regression-testing.md), [Pause When Out of View](pause-when-out-of-view.md), [Reduced Motion and a Pause Button](reduced-motion.md)
