# Make a web application load faster and keep it fast

Find out what makes a web application slow to open, send less code and data on the first visit, and stop the size from growing back. Also keep open tabs working when a new version is deployed.

## In short

**Usual way:** Most teams use the defaults of their framework, which split code by page, and then remove large libraries, shrink images and delay third-party scripts. The median page still sends much JavaScript, and about half of mobile sites miss Google's targets, so many sites stop at the defaults. An automatic size check is less common in our judgement. Add one when the size has grown back after a clean-up.

**Simpler option:** Look at the network list for a first visit and at a report of what is inside the JavaScript files. Remove or delay the one or two largest things that the first page does not need, turn on compression, and let browsers keep files whose names contain a hash of their content. Do this before you add tools or limits.

**Too much when:** The time is spent in a slow API or database. Measure first, because smaller files will not help. The application is small, or a few people use it all day in one tab and the load time does not bother them.

**Traps:**
- **Code that the first page does not need is not in the first load.** Without lazy-activation, or after one careless import, every visitor downloads an editor that few people open.
- **Growth is seen before it is merged.** Without architecture-fitness-function, many small changes each look harmless, and the application is slow again after a year.
- **A tab from before the deployment still works or explains what to do.** Without error-boundary and old files on the server, a click asks for a file that no longer exists. The page stays blank or shows a spinner forever.
- **A file with a long cache time never changes under the same name.** With caching but no hash in the name, some users keep the old file for months next to new code.

**Try first:** Open the main pages with an empty cache on a slow network and a slow processor. Save the list of files. Expect: The size and time are within your limits, and no editor, chart or administration code is in the list.

**Sources:**
- Web Almanac 2025, performance: "further improved in 2025 to 48% for mobile websites and 56% for desktop websites" https://almanac.httparchive.org/en/2025/performance
- GOV.UK, the website of the British government, 2022: They removed one 32 KB library that was loaded on every page. In a test with a slow phone and a 2G connection, one important page was completely drawn after 9.4 seconds instead of 11.3. Most real users already had a page in less than one second. https://insidegovuk.blog.gov.uk/2022/08/15/the-impact-of-removing-jquery-on-our-web-performance/
- grafana/grafana: One pull request may add at most 50 KiB to a group of start files. https://github.com/grafana/grafana/blob/93d15e5669da/.github/workflows/pr-bundle-size.yml#L17-L18
- excalidraw/excalidraw: Shared helper code has its own file. Otherwise the names of many files would change with each deployment, and open tabs could not load them. https://github.com/excalidraw/excalidraw/blob/c2afe49b0c37/excalidraw-app/vite.config.mts#L185-L196
- elastic/kibana: The automatic change stops when the size is too far over the limit. https://github.com/elastic/kibana/blob/fee9a9f544a8/packages/kbn-rspack-optimizer/src/limits.ts#L183-L200

## Fits when
- Real users wait too long for the first page, or the page reacts slowly after it appears.
- The JavaScript for the first page grows with every feature, and nobody notices.
- Users see a blank page or a loading error after a deployment.

## Too much when
- The time is spent in a slow API or database. Measure first, because smaller files will not help.
- The application is small, or a few people use it all day in one tab and the load time does not bother them.

## Simpler option
Look at the network list for a first visit and at a report of what is inside the JavaScript files. Remove or delay the one or two largest things that the first page does not need, turn on compression, and let browsers keep files whose names contain a hash of their content. Do this before you add tools or limits.

## What most teams do
Most teams use the defaults of their framework, which split code by page, and then remove large libraries, shrink images and delay third-party scripts. The median page still sends much JavaScript, and about half of mobile sites miss Google's targets, so many sites stop at the defaults. An automatic size check is less common in our judgement. Add one when the size has grown back after a clean-up.

**The examples below:** Delaying an editor or a large library, as Grafana and Excalidraw do, is the usual work. Kibana's limits for more than 200 plugins are a result of its size, and Discourse must also handle images from its users.
- Web Almanac 2025, performance (study): "further improved in 2025 to 48% for mobile websites and 56% for desktop websites" In 2025, a little under half of mobile sites had good results for real users. https://almanac.httparchive.org/en/2025/performance
- Web Almanac 2025, page weight (study): "632 KB of JavaScript" In 2025, the median mobile home page used 632 KB of JavaScript, which shows how normal large pages are. https://almanac.httparchive.org/en/2025/page-weight
- Next.js documentation, lazy loading (official docs): "By default, Server Components are automatically code split" A widely used framework splits part of the code without extra work. Large browser parts must still be delayed by hand. https://nextjs.org/docs/app/guides/lazy-loading

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **GOV.UK, the website of the British government, 2022:** They removed one 32 KB library that was loaded on every page. In a test with a slow phone and a 2G connection, one important page was completely drawn after 9.4 seconds instead of 11.3. Most real users already had a page in less than one second. "But when it's on every page, from a web performance perspective, it equates to a lot of data." **For you:** One library on every page is a good first target. The gain is for people with slow phones, so test with a slow device and not only on your own computer. https://insidegovuk.blog.gov.uk/2022/08/15/the-impact-of-removing-jquery-on-our-web-performance/
- **Khan Academy, a free learning website, 2015:** They worked for several months to send each source file separately. One page then needed 5% less code before compression, but more after it: 662,754 bytes instead of 646,806, because small files compress worse. They kept bundles. "Our conclusion is it is premature to give up on bundling JavaScript files at this time" **For you:** Measure the compressed size on one page before you change how files are split. The numbers are old, but many very small files still compress worse. https://blog.khanacademy.org/forgo-js-packaging-not-so-fast/
- **Chris Zacharias, a former web developer at YouTube, 2012:** He reduced the video page from about 1.2 MB to 98 KB, and the average load time of real users went up. The reason was new visitors from regions with slow connections, who could not use the old page at all. "The average aggregate page latency under Feather had actually INCREASED." **For you:** An average over all users can hide a success. Compare the same country and kind of device before and after the change. https://blog.chriszacharias.com/page-weight-matters

## Patterns in it
- [Lazy Activation](patterns/lazy-activation.md): Loads the code for a page, dialog or editor only when it is needed.
- [Caching](patterns/caching.md): Lets the browser keep files with a content hash in their name for a year. The HTML that names them is always checked again.
- [Architecture Fitness Function](patterns/architecture-fitness-function.md): An automatic check in the build that compares the size of the first load with a limit or with the main branch.
- [Error Boundary](patterns/error-boundary.md): Catches a file that cannot be loaded and offers a retry or a reload, so the page does not stay blank.
- [Service Worker Caching](patterns/service-worker-caching.md) (optional): Keeps files for offline use. It must not download everything in advance, and it needs its own plan for new versions.
- [CI/CD Pipeline](patterns/ci-cd-pipeline.md): Runs the check that stops a change when the first load becomes too large.
- [Code Splitting](patterns/code-splitting.md): Splits the code by route, and then large parts that open after a click. That page also covers failed files and size checks.
- [Image Optimization](patterns/image-optimization.md): Gives images a fitting size and reserved space, and loads only the lower ones later.

## Related pages
- [Animate a web page without slowing it down](animate-a-web-page-without-slowing-it.md)
- [Show a 3D scene in a web page and keep it light](show-a-3d-scene-in-a-web-page.md)

## How it fits together
Our summary, not evidence.
1. Measure real users first: when the main content appears, how fast the page reacts to a click, and how much the layout jumps. Look at slow devices and not only at the average.
2. Add a laboratory test with a fixed device and network. It compares two versions, and the numbers from real users tell you whether it matters.
3. List what the first load downloads. For each large library ask whether this page needs it, whether only one value is used, and whether a smaller one exists.
4. Split the code by route. Then split large parts that open after a click, such as editors, charts and dialogs. Show at once that something is loading, and ignore the result if the user has moved on.
5. Do not load a split part immediately at the start. That hides the size from the report and adds requests.
6. Give images a width and height and a size that fits the screen. Load images lower on the page later, but not the main image or small icons at the top. Send only the font files and characters that are used.
7. Load a third-party script or embedded page after the main content or after a click. Give each one an owner and a reason, and measure the page with and without it.
8. Break long work in the browser into smaller parts or move it to a worker (a background thread). A small download can still block clicks.
9. Set long caching for files with a hash in the name and "check again" for the HTML. HTML with personal data must not be stored in a shared cache. Upload new files before the new HTML, and keep the old files for longer than tabs stay open.
10. If a file cannot be loaded, retry, then offer a reload. Some older browsers remember the failure, so there only a reload helps. Reload automatically only once, and save the user's work first.
11. Check the size in every pull request. Explain in writing why a limit was raised, and look at the total from time to time.

## What must stay true
- **Code that the first page does not need is not in the first load.** Without lazy-activation, or after one careless import, every visitor downloads an editor that few people open.
- **Growth is seen before it is merged.** Without architecture-fitness-function, many small changes each look harmless, and the application is slow again after a year.
- **A tab from before the deployment still works or explains what to do.** Without error-boundary and old files on the server, a click asks for a file that no longer exists. The page stays blank or shows a spinner forever.
- **A file with a long cache time never changes under the same name.** With caching but no hash in the name, some users keep the old file for months next to new code.
- **An improvement is confirmed with real users.** Without measurements from real users, the laboratory score improves, while people on slow phones or with many third-party scripts notice nothing.

## Tests worth having
- **First visit:** Open the main pages with an empty cache on a slow network and a slow processor. Save the list of files. Expect: The size and time are within your limits, and no editor, chart or administration code is in the list.
- **Deployment with an open tab:** Open the application, deploy a version with changed files, then open a page that this tab has not loaded yet. Expect: The page opens, or one reload repairs it. There is no endless reload and no typed text is lost.
- **Failed part:** Block one split file once, and then permanently. Expect: The first case recovers without the user. The second shows a message with a button.
- **User is faster than the network:** Delay the file for a dialog, open the dialog, close it and open something else. Expect: The late dialog does not appear over the new page.
- **Size check works:** In a test pull request, import a large library in the start file. Expect: The check fails or comments, and names the size.
- **Third party is down:** Block all third-party addresses. Expect: The main content appears at the normal time and can be used.

## grafana/grafana
Grafana, a dashboard application. It moved many editors and dialogs out of the first load in 2026. License: AGPL-3.0-only.

**Limits of this example:** The sizes are measured, but we found no result for real users after these changes. The first load was still several megabytes before compression in the pull requests we read. The check compares each pull request with its starting point, so many increases below the limit can add up. The reporting of real users is optional and must be configured.

**Code and documents:**
- One pull request may add at most 50 KiB to a group of start files. https://github.com/grafana/grafana/blob/93d15e5669da/.github/workflows/pr-bundle-size.yml#L17-L18
- A missing file causes one automatic reload. A mark in the address prevents a loop. https://github.com/grafana/grafana/blob/93d15e5669da/public/app/core/navigation/GrafanaRouteError.tsx#L21-L26
- The browser can report performance from real sessions, if an administrator switches it on. https://github.com/grafana/grafana/blob/93d15e5669da/public/app/core/services/echo/backends/grafana-javascript-agent/GrafanaJavascriptAgentBackend.ts#L43-L49

**What the authors wrote** (the part after the quote is our reading):
- 2026-08-14 (commit): "That single value import pulled the exporter's whole 54-module runtime graph into the app entrypoint's initial chunks" Six numbers were needed from a library, and every visitor got all of it. Removing it saved 24 KiB after compression. The author first checked why the build tool could not remove the unused code. https://github.com/grafana/grafana/commit/22f980475dae
- 2026-08-19 (pull request, merged): "including ones that never open a dashboard" The panel editor is now loaded when it is opened. The author measured 195 KiB less after compression in the first load. https://github.com/grafana/grafana/pull/129771
- 2026-09-24 (pull request, merged): "A late editor can reopen or interfere with a newer drawer." Splitting has a cost. The project had to add loading signs and ignore results that arrive after the user has moved on. https://github.com/grafana/grafana/pull/133382
- 2025-03-03 (pull request, merged): "So we can identify which elements cause performance issues" A slow number alone was not enough. The reports from browsers now also say which element was responsible. https://github.com/grafana/grafana/pull/101520

## excalidraw/excalidraw
Excalidraw, a drawing application that also works offline. License: MIT.

**Limits of this example:** This is one large editor and not an application with many routes. The speed tests run on a fast desktop connection, so they say little about slow phones. The numbers below are file sizes, and we found no result for real users.

**Code and documents:**
- Shared helper code has its own file. Otherwise the names of many files would change with each deployment, and open tabs could not load them. https://github.com/excalidraw/excalidraw/blob/c2afe49b0c37/excalidraw-app/vite.config.mts#L185-L196
- The offline cache does not download rarely used parts in advance. They are saved on first use. https://github.com/excalidraw/excalidraw/blob/c2afe49b0c37/excalidraw-app/vite.config.mts#L264-L289
- The test measures long work in the browser and not only the download. https://github.com/excalidraw/excalidraw/blob/c2afe49b0c37/scripts/stats/perf.mjs#L326-L346
- Laboratory times depend on the machine, so two versions are measured in turns. https://github.com/excalidraw/excalidraw/blob/c2afe49b0c37/scripts/stats/perf.mjs#L10-L16

**What the authors wrote** (the part after the quote is our reading):
- 2026-10-21 (pull request, merged): "Both are out of the main bundle and the PWA precache." A diagram library and a storage library are now loaded on first use. The author measured the files at startup before and after, and the total became 28.8 percent smaller after compression. https://github.com/excalidraw/excalidraw/pull/12274
- 2026-12-05 (pull request, merged): "a chunk removed by a newer deploy, or an older browser that still caches the failure" A failed file of the diagram library is retried twice. The message to reload appears only if both retries fail. https://github.com/excalidraw/excalidraw/pull/12868

## elastic/kibana
Kibana, a data analysis application with more than 200 plugins. License: Elastic-2.0 OR AGPL-3.0-only OR SSPL-1.0.

**Limits of this example:** There is a size limit for each plugin, but limits are easy to raise. A robot now raises a limit by itself if the size is up to 15 percent over it. The limits help to see growth, but they do not stop it. The measurement below comes from one developer's machine.

**Code and documents:**
- The automatic change stops when the size is too far over the limit. https://github.com/elastic/kibana/blob/fee9a9f544a8/packages/kbn-rspack-optimizer/src/limits.ts#L183-L200
- Production files may be kept for a year. In development the browser must ask again. https://github.com/elastic/kibana/blob/fee9a9f544a8/src/core/packages/apps/server-internal/src/bundle_routes/dynamic_asset_response.ts#L77-L89
- Here a hash in the path makes the long cache time safe, and most file names have none. https://github.com/elastic/kibana/blob/fee9a9f544a8/packages/kbn-rspack-optimizer/README.md#L50

**What the authors wrote** (the part after the quote is our reading):
- 2026-05-19 (pull request, merged): "Hides true page load impact from page load bundle size" A plugin loaded split files as soon as it started. The measured number was good, but every visitor still downloaded the code, in more requests. https://github.com/elastic/kibana/pull/269785
- 2026-06-26 (pull request, merged): "Limits were breached under the radar through small, competing changes." Small changes together went over the limit without anybody noticing. The answer was to raise the limit. https://github.com/elastic/kibana/pull/275188
- 2026-11-25 (pull request, merged): "this reduced the network from the full Core + 233-plugin entry graph to 26 selected plugin entries" A new build tool had broken the selection of plugins, so the login page loaded the start file of every plugin. The change repairs this. In five local runs in development mode, the form appeared after 1,109 instead of 1,822 milliseconds (median). https://github.com/elastic/kibana/pull/307540

## discourse/discourse
Discourse, forum software with many images from users. License: GPL-2.0.

**Limits of this example:** The size check only comments and never blocks a change. The clean-up task deletes every file that is not in the current version. The code has no waiting time, so the person who runs it must wait until old tabs are gone.

**Code and documents:**
- Uploaded files may be kept for a year without asking again. https://github.com/discourse/discourse/blob/ed0266b1db6b/lib/tasks/s3.rake#L24-L28
- Old files are removed in a separate task. It stops if a file of the current version is missing. https://github.com/discourse/discourse/blob/ed0266b1db6b/lib/tasks/s3.rake#L136-L161
- Code that moves into the first load has its own, much stricter limit. https://github.com/discourse/discourse/blob/ed0266b1db6b/script/bundle_analysis/budget.json#L1-L5

**What the authors wrote** (the part after the quote is our reading):
- 2025-01-21 (pull request, merged): "Lazy-loading is most beneficial on large one-off images which are often rendered outside the viewport." Delayed loading was removed from small profile pictures, because it made them appear later and flicker in Safari. It stays useful for large images further down. https://github.com/discourse/discourse/pull/30897
- 2026-04-16 (commit): "the browser-determined threshold adapts to connection speed" Discourse can be embedded in other sites. The embedded page now loads when the reader comes near it. The browser's own setting replaced the project's code. https://github.com/discourse/discourse/commit/45b48524dc20
- 2026-11-10 (pull request, merged): "so those regressions were only noticed after they shipped" This is the reason for the check. It names the import that caused a change. https://github.com/discourse/discourse/pull/45494

## Lessons
- Look for one careless import first. In Grafana, six numbers brought in a whole library.
- Splitting code moves the wait, it does not remove it. Add a loading sign, handle late results and handle failed files, as Grafana and Excalidraw had to.
- Measure everything that is downloaded at the start, not only the main file. Kibana's number looked good while the code was still loaded.
- A limit needs a person who says no. Kibana's limits were passed by small changes, and part of the raising is now automatic.
- Plan for old tabs. Keep old files for a while, avoid needless changes of file names, and reload at most once.
- Do not delay every image. Small images at the top became slower and flickered in Discourse.
- No example shows a gain for real users, so check yours. All numbers here are file sizes or tests by developers.

## What this does not show
The advice on real-user measurements, fonts, image sizes, third-party scripts, moving work to a background thread, keeping old files on the server, and saving the user's work before a reload is our own. So are the failure tests. We read the code and did not run it, and no example shows what a slow page costs a business.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/cut-load-time-and-bundle-size/
