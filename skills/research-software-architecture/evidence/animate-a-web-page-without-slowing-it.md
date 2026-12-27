# Animate a web page without slowing it down

Add decorative or interactive movement to a web page, such as an animated background, a drawing made of text characters, a hover effect or a scroll effect. The page must stay fast, readable and usable for everybody, also on a phone and for people who asked their device for less movement.

## In short

**Usual way:** The common advice is to use CSS for simple effects, to change only transform and opacity, and to add a library or a canvas only for what CSS cannot do. Browser guides also recommend video in place of large animated GIF files. About half of the pages in a large 2025 survey use the reduced motion setting somewhere, which does not prove that all their movement follows it. Stopping an effect that is out of view is easy, but nothing does it for you when you write your own loop.

**Simpler option:** Start with CSS transitions or keyframes that change only transform and opacity, and put the movement inside the media query prefers-reduced-motion: no-preference. The browser can run these without your script on each frame, and there is nothing to download. For a scroll reveal, let an IntersectionObserver add a class once. For a fixed scene that nobody touches, use a short muted video with a still first picture. Write a canvas loop only when the drawing is calculated or reacts to the visitor.

**Too much when:** A colour change or a short fade is enough. Write one CSS transition and stop there. The movement helps nobody and nobody asked for it. A still picture costs almost nothing.

**Traps:**
- **The page is readable and usable before the animation loads, and if it never loads.** A large 3D library blocks the first view, or its failed download leaves an empty hole.
- **Nothing is drawn while nobody can see it.** observer. A background three screens above the reader keeps using the battery. The browser pauses frame requests in a hidden tab, but not for an element that is scrolled away in a visible tab.
- **A person who asked for less movement gets the still version, also when the setting changes later.** observer. The effect was checked once at start or not at all, and a visitor becomes dizzy.
- **A pause by the visitor stays until the visitor ends it.** The element scrolls out and in again, and the automatic resume starts the movement.

**Try first:** Scroll the animation out of view, wait, and count the frames drawn. Expect: The count stops. After scrolling back, the right picture appears at once.

**Sources:**
- web.dev, how to create high-performance CSS animations: "Avoid any property that triggers layout or paint unless it's absolutely necessary." https://web.dev/articles/animations-guide
- Granola, a desktop app for meeting notes that is built with web technology, 2025: The app used 60% of the processor and 25% of the graphics chip on a laptop. The cause was three small bars that showed the sound level and changed their height. Fewer updates from script made little difference, because the browser did layout and paint on every frame. The team moved pairs of shapes with transform instead. The process that draws the page went from 15% to 6% of the processor. https://www.granola.ai/blog/dont-animate-height
- tsparticles/tsparticles: A frame that comes too early is skipped. The step uses real time, and after a gap of more than a second nothing jumps. https://github.com/tsparticles/tsparticles/blob/814efd3b661d/engine/src/Core/Container.ts#L786-L811
- motiondivision/motion: The library gives an animation to the browser only if the property and options allow it. Otherwise its own loop does the work. https://github.com/motiondivision/motion/blob/95c12c662daf/packages/motion-dom/src/animation/waapi/supports/waapi.ts#L48-L89
- xtermjs/xterm.js: Out of view it only remembers that a new drawing is needed, and draws once when it is visible again. https://github.com/xtermjs/xterm.js/blob/196f7bca6f8c/src/browser/services/RenderService.ts#L148-L190

## Fits when
- A page needs a moving background, a generated drawing, or effects on hover or scroll.
- An existing animation makes the page slow, the fan loud or the phone warm.
- Picture tests fail at random because something on the page moves.

## Too much when
- A colour change or a short fade is enough. Write one CSS transition and stop there.
- The movement helps nobody and nobody asked for it. A still picture costs almost nothing.
- You build a game or a full 3D scene. That needs its own design, with drawing as the main work of the page. There is a separate page about 3D scenes.

## Simpler option
Start with CSS transitions or keyframes that change only transform and opacity, and put the movement inside the media query prefers-reduced-motion: no-preference. The browser can run these without your script on each frame, and there is nothing to download. For a scroll reveal, let an IntersectionObserver add a class once. For a fixed scene that nobody touches, use a short muted video with a still first picture. Write a canvas loop only when the drawing is calculated or reacts to the visitor.

## What most teams do
The common advice is to use CSS for simple effects, to change only transform and opacity, and to add a library or a canvas only for what CSS cannot do. Browser guides also recommend video in place of large animated GIF files. About half of the pages in a large 2025 survey use the reduced motion setting somewhere, which does not prove that all their movement follows it. Stopping an effect that is out of view is easy, but nothing does it for you when you write your own loop.

**The examples below:** Motion is a typical choice for interface movement and tsParticles for a decorative background. xterm.js draws only when text changes, which is less usual for decoration. The three.js test setup is more than one page needs, but its idea of a fixed seed and clock is useful for any size.
- web.dev, how to create high-performance CSS animations (guide): "Avoid any property that triggers layout or paint unless it's absolutely necessary." The guide of the Chrome team recommends transform and opacity, and checking every other property first. https://web.dev/articles/animations-guide
- MDN, requestAnimationFrame (official docs): "requestAnimationFrame() calls are paused in most browsers when running in background tabs" The browser helps in a hidden tab. An element that is scrolled away in a visible tab is still your task. https://developer.mozilla.org/en-US/docs/Web/API/Window/requestAnimationFrame
- W3C, understanding success criterion 2.2.2, pause, stop, hide (standard): "there is a mechanism for the user to pause, stop, or hide it unless the movement, blinking, or scrolling is part of an activity" Movement that starts by itself, lasts more than five seconds and stands beside other content needs a way to stop it. https://www.w3.org/WAI/WCAG22/Understanding/pause-stop-hide.html
- W3C, understanding success criterion 2.3.3, animation from interactions (standard): "Motion animation triggered by interaction can be disabled, unless the animation is essential" Scroll and hover effects must be possible to turn off. This is the strictest level, AAA, but the reduced motion setting is a simple way to do it. https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions.html
- web.dev, OffscreenCanvas (guide): "Because canvas logic and rendering happens on the same thread as user interaction" A heavy canvas can delay clicks. A worker can take over the drawing. https://web.dev/articles/offscreen-canvas
- MDN, the canvas element (official docs): "Canvas content is not exposed to accessibility tools as semantic HTML is." Never put needed text or controls only in a canvas. https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/canvas
- HTTP Archive, Web Almanac 2025, accessibility (survey): "The most widely used feature is prefers-reduced-motion, appearing on about half of both desktop (49.99%) and mobile (50.55%) pages." Use of the setting is common. The survey sees that the code is present, not that it works. https://almanac.httparchive.org/en/2025/accessibility
- Playwright, visual comparisons (official docs): "For consistent screenshots, run tests in the same environment where the baseline screenshots were generated." Picture tests need a fixed browser and system. A moving canvas needs a fixed frame as well. https://playwright.dev/docs/test-snapshots

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Granola, a desktop app for meeting notes that is built with web technology, 2025:** The app used 60% of the processor and 25% of the graphics chip on a laptop. The cause was three small bars that showed the sound level and changed their height. Fewer updates from script made little difference, because the browser did layout and paint on every frame. The team moved pairs of shapes with transform instead. The process that draws the page went from 15% to 6% of the processor. "It turned out this was due to a tiny CSS animation!" **For you:** Small on the screen does not mean cheap, and CSS alone does not make an animation fast. Look for layout and paint in a trace before you change the script. https://www.granola.ai/blog/dont-animate-height
- **GitHub, about its public home page, 2021:** The team replaced measuring on scroll with IntersectionObserver. It thought that it animated only transform and opacity, but transitions for all properties also caught other changes. After naming the properties, it reports a drastic decrease in processor use and style work. Videos load and play only when they come into view. "unexpected properties were bleeding into our transitions and polluting them as elements changed state" **For you:** Name the properties in every transition. Start effects and videos from a visibility observer, not from scroll events. https://github.blog/engineering/user-experience/making-githubs-new-homepage-fast-and-performant/
- **GitHub, about the 3D globe on its home page, 2020:** The globe uses WebGL through three.js. A light SVG picture is shown first and fades into the canvas when the first frame is ready. The page measures its frame rate and has four quality levels, with fewer pixels, fewer checks under the mouse and fewer circles. Smoothing of edges was left off for speed. "if we fail to maintain 55.5 FPS over the last 50 frames we start to degrade the quality of the scene" **For you:** Show a still picture of the same shape first. Lower the quality from measured frame rate, because devices differ too much to guess. https://github.blog/engineering/engineering-principles/how-we-built-the-github-globe/
- **GitHub, about a three-second ASCII animation in its command-line tool, 2026:** Three seconds of animation needed more than 6,000 lines of code, mostly for differences between terminals and for accessibility. The animation is off by default, does not block the start, and is skipped in screen reader mode. "Screen readers treat fast-changing characters as noise." **For you:** ASCII art is a picture, not text. Hide it from screen readers and never let work wait for it. The case is a terminal, so the colour and flicker problems do not apply to a web page. The author sells something here: The post also advertises the tool. https://github.blog/engineering/from-pixels-to-characters-the-engineering-behind-github-copilot-clis-animated-ascii-banner/

Not found: We found no company report that measured the battery use of a decorative animation on phones, and none about an ASCII animation on a web page.

## Patterns in it
- [Observer](patterns/observer.md): Listens to three signals, which are the element in view, the tab hidden and the reduced motion setting. Each can change while the page is open.
- [Finite State Machine](patterns/finite-state-machine.md): Keeps one state, such as still, running or paused, so that a pause by the visitor is not undone when the element scrolls back into view.
- [Event Loop](patterns/event-loop.md): Explains the limit. Script, layout and input share one main thread, so a long frame delays a click.
- [Code Splitting](patterns/code-splitting.md) (optional): Puts the animation and its library in a separate file that loads after the content. Needed as soon as there is more than a little script.
- [Lazy Activation](patterns/lazy-activation.md) (optional): Starts the animation only when its element comes near the view, so visitors who never scroll there pay nothing.
- [Throttle](patterns/throttle.md) (optional): Draws less often than the screen refreshes. A slow background often looks fine at 20 to 30 frames a second, which is our judgement.
- [Memoization](patterns/memoization.md) (optional): Draws repeated shapes or letters once, and copies the finished picture on each frame.
- [Image Optimization](patterns/image-optimization.md) (optional): Delivers the still version as a small picture. It is the first thing shown and the thing shown when nothing may move.
- [End-to-End Testing](patterns/end-to-end-testing.md) (optional): Opens the page in a real browser with a fixed seed and clock, and compares pictures. Also checks that links under the effect can be clicked.
- [Metrics Collection](patterns/metrics-collection.md) (optional): Compares interaction delay and layout shift of real visitors with and without the animation.
- [Fixed Time Step](patterns/fixed-time-step.md): Only for drawings that calculate each state from the one before, such as particles. They then look the same at 60 and 120 pictures in a second.
- [Seeded Randomness](patterns/seeded-randomness.md): Makes a generated drawing equal for the same seed and time, so that picture tests are stable and a strange picture can be repeated.
- [Visual Regression Testing](patterns/visual-regression-testing.md): Compares one chosen frame, drawn with a fixed seed and time, and also the still version.
- [Pause When Out of View](patterns/pause-when-out-of-view.md): Stops the drawing loop when the animation is scrolled away or the tab is hidden, and restarts it without a jump and without undoing a pause by the visitor.
- [Reduced Motion and a Pause Button](patterns/reduced-motion.md): Shows the still version to people who asked for less movement, and gives everybody a visible button for movement that starts by itself.

## Related pages
- [Show a 3D scene in a web page and keep it light](show-a-3d-scene-in-a-web-page.md)
- [Choose how to organise the code of a game](structure-a-game.md)
- [Keep players in sync in a multiplayer game](keep-players-in-sync.md)
- [Make a web application load faster and keep it fast](cut-load-time-and-bundle-size.md)

## How it fits together
Our summary, not evidence.
1. Say what the movement is for. Decide what the still version looks like and build that first, in the HTML, with its final size reserved.
2. Choose the lightest technique that can do it. CSS for hover, fade and slide. SVG for a few sharp shapes that change size or colour. Canvas 2D for hundreds or thousands of small things or letters. WebGL for very many points, 3D or effects on each pixel. A video or animation file for a scene that never reacts.
3. Prefer transform and opacity. The browser can often move these on a separate compositor thread, while the main thread is busy. Changing width, height, top or left makes the browser calculate the layout again. A CSS animation of height is still slow, although it has no script. List the properties in a transition instead of writing all.
4. Know what stays on the main thread. A requestAnimationFrame loop and normal canvas calls run there, also when WebGL draws on the graphics chip. OffscreenCanvas in a worker can move heavy drawing away, if your browsers support it.
5. For scroll effects use CSS scroll-driven animations where supported, or an IntersectionObserver. Do not measure elements inside a scroll handler. Leave the normal scrolling alone.
6. For ASCII art, first try one pre element whose whole text changes a few times a second. With many cells, colours or frames, draw prepared letters on a canvas. One HTML element for every character makes style and layout expensive. Use a fixed-width font with a fixed line height, and wait for the font before you measure it.
7. Write one loop for the page. Use the time given by requestAnimationFrame, not a count of frames, or the effect runs twice as fast on a 120 Hz screen. Limit a large time step after a pause. Create no new objects in each frame if you can avoid it.
8. Set a budget. One frame lasts 16.7 ms at 60 Hz and 8.3 ms at 120 Hz, and the page needs part of it. We suggest at most a few milliseconds of your own work on a middle-class phone, which is our judgement. Limit the pixel ratio of the canvas, because twice the ratio means four times the pixels.
9. Run only when all are true, which are in view, tab visible, movement allowed and not paused by the visitor. Otherwise cancel the frame request and the timers. When the state returns, draw one frame at once and continue.
10. For reduced motion show the still version, or a simple fade in place of movement. Read the setting before the first frame and listen for changes. A library may ignore the setting unless you turn it on, so test it.
11. If the movement starts by itself, lasts more than five seconds and stands beside other content, add a visible pause button. The accessibility guidelines ask for it, and the device setting alone does not help a person who never found that setting. Avoid flashing.
12. Keep it out of the way. Put decoration behind the content, give it pointer-events: none and aria-hidden, and put nothing focusable inside it. Keep a calm area or a solid colour behind text and check the contrast against the brightest frame. If the drawing carries meaning, give a text alternative.
13. Load it after the main content, for example with a dynamic import when the element is near the view. If the file fails, the still version stays. Swap the two in the same box, so that nothing jumps.
14. On weak devices step down. Measure the real frame time over a short period, then reduce the number of items, the pixel ratio or the frame rate, and finally show the still version. Do not guess from the browser name.
15. Pass a random function with a seed to all code that varies, and pass the time in as well. Then the same seed and time always give the same picture. In production choose a new seed for each visit and write it to the log, so that a strange picture can be repeated.
16. In picture tests fix the seed, time, size, pixel ratio and fonts, and draw one chosen frame. Tools can stop CSS animations by themselves, but they cannot stop your own canvas loop. Test the still version too. Allow a small difference and use the same browser and system each time.
17. Measure the page with and without the effect. Record a performance trace with a slowed processor and look for long tasks, layout and paint on every frame. Compare layout shift and interaction delay, then leave the page open for some minutes and look at processor use on a phone.
18. Add a library when you need what it does, such as interruptible springs, layout transitions, long timelines, or 3D. Check its compressed size in your own bundle, its licence and its last releases. GSAP is free to use, also commercially, but its own licence of May 2025 forbids some visual animation builders that compete with its owner. It is not an open-source licence.

## What must stay true
- **The page is readable and usable before the animation loads, and if it never loads.** A large 3D library blocks the first view, or its failed download leaves an empty hole.
- **Nothing is drawn while nobody can see it.** observer. A background three screens above the reader keeps using the battery. The browser pauses frame requests in a hidden tab, but not for an element that is scrolled away in a visible tab.
- **A person who asked for less movement gets the still version, also when the setting changes later.** observer. The effect was checked once at start or not at all, and a visitor becomes dizzy.
- **A pause by the visitor stays until the visitor ends it.** The element scrolls out and in again, and the automatic resume starts the movement.
- **The animation always leaves time for clicks and typing.** A 40 ms frame looks only a little rough, but every click waits for it.
- **The same seed and time give the same picture.** Tests fail at random, somebody raises the allowed difference, and real faults pass.

## Tests worth having
- **Scrolled away:** Scroll the animation out of view, wait, and count the frames drawn. Expect: The count stops. After scrolling back, the right picture appears at once.
- **Hidden tab:** Switch to another tab for a minute and return. Expect: No drawing happened, and objects do not jump because of one huge time step.
- **Opened inside a closed panel:** Start the animation in a panel that is still opening or has no size yet. Expect: It starts when the panel is open and does not stay paused forever.
- **Reduced motion:** Turn on reduced motion before loading, and again while the page is open. Expect: The still version is shown in both cases, and no loop runs.
- **Pause, then scroll:** Press the pause button, scroll away and back. Expect: It is still paused. The button works with the keyboard and says its state.
- **Click through:** Click links, select text and move through the page with the Tab key where the effect covers the page. Expect: Everything works as without the effect, and focus never enters the decoration.
- **Screen reader:** Read the page with a screen reader while the ASCII art changes. Expect: The characters are not read out, and no change is announced.
- **Slow phone:** Slow the processor in the browser tools or use an old phone, then tap a menu during the animation. Expect: The menu opens quickly. The animation loses quality first.
- **File does not load:** Block the animation file, and separately make WebGL unavailable or lose its context. Expect: The still version stays in the same place and size, and the rest of the page works.
- **Fast screen:** Run the effect at 60 and at 120 frames a second. Expect: Things move the same distance in one second.
- **Leave and return many times:** Open and close the view with the animation thirty times. Expect: Only one loop runs, and memory returns to about the same level.
- **Same picture twice:** Draw the same frame twice with one seed, then once with another seed. Expect: The first two are equal and the third is different.

## tsparticles/tsparticles
TypeScript library for decorative particles, confetti and similar backgrounds, drawn on a canvas. License: MIT.

**Limits of this example:** The engine is made of plugins, and two important protections are not in its core. Pausing out of view is in the interactivity plugin. Reduced motion is in the motion plugin, and we did not see that plugin in the slim and full bundles that we read, so with those you must add it or check the setting yourself. The default limit is 120 frames a second, which is high for a background. The random function can be replaced, but the setting is global and you bring your own seeded function. Coming back into view calls play, so a pause by the visitor can be undone.

**Code and documents:**
- A frame that comes too early is skipped. The step uses real time, and after a gap of more than a second nothing jumps. https://github.com/tsparticles/tsparticles/blob/814efd3b661d/engine/src/Core/Container.ts#L786-L811
- The loop plays when the element is in view and pauses when it is not. https://github.com/tsparticles/tsparticles/blob/814efd3b661d/plugins/interactivity/src/InteractionManager.ts#L380-L398
- A hidden page is a separate state from a pause, so returning to the tab does not start a paused effect. https://github.com/tsparticles/tsparticles/blob/814efd3b661d/engine/src/Core/Utils/EventListeners.ts#L59-L80
- The optional plugin reads the reduced motion setting and follows later changes. https://github.com/tsparticles/tsparticles/blob/814efd3b661d/plugins/motion/src/MotionPluginInstance.ts#L31-L55
- All variation goes through one random function that a test can replace. https://github.com/tsparticles/tsparticles/blob/814efd3b661d/engine/src/Utils/MathUtils.ts#L38-L46

**What the authors wrote** (the part after the quote is our reading):
- 2020-09-28 (issue): "It is extremley distracting and disorientating." A visitor could not read the project's own documentation because of its moving background. Options for reduced motion followed on the same day. https://github.com/tsparticles/tsparticles/issues/888
- 2020-10-09 (pull request, merged): "Added option that will pause the animation while the interactable element is out of the view port." Pausing out of view was added later, after a request. A drawing loop does not do this by itself. https://github.com/tsparticles/tsparticles/pull/942
- 2021-03-07 (commit): "by default motion is reduced when css motion reduction is enabled" The authors changed the default, so that a site owner did not have to know the option. In today's code this protection is a separate plugin. https://github.com/tsparticles/tsparticles/commit/fe4d59d2f39b
- 2025-01-31 (issue): "Turning on reduced motion on MacOS 15.1 does not disable the confetti effect" The option existed and was turned on, but it did not work. Reduced motion needs its own test. https://github.com/tsparticles/tsparticles/issues/5460

## motiondivision/motion
Animation library for JavaScript and React, formerly called Framer Motion. License: MIT.

**Limits of this example:** It is made for interface movement, not for generated drawings. Its React components animate fully by default even if the visitor asked for less movement, until you set reducedMotion to "user". When that is on, position changes jump to the end and other values such as opacity still animate. Only some values run in the browser's own animation system. The others run in script on each frame. The size limits in its package file differ widely between features, so measure what you import.

**Code and documents:**
- The library gives an animation to the browser only if the property and options allow it. Otherwise its own loop does the work. https://github.com/motiondivision/motion/blob/95c12c662daf/packages/motion-dom/src/animation/waapi/supports/waapi.ts#L48-L89
- One shared loop separates reading from writing, limits a large time step, and stops when no work is left. https://github.com/motiondivision/motion/blob/95c12c662daf/packages/motion-dom/src/frameloop/batcher.ts#L46-L78
- The default for components ignores the visitor's setting. https://github.com/motiondivision/motion/blob/95c12c662daf/packages/framer-motion/src/context/MotionConfigContext.tsx#L69-L74
- With reduced motion, only values that move things are made instant. https://github.com/motiondivision/motion/blob/95c12c662daf/packages/motion-dom/src/animation/interfaces/visual-element-target.ts#L155-L166
- The project limits the size of each part. In December 2026 the limit was 3.2 kB for the version built on browser animation and 28.9 kB for the full animate function. https://github.com/motiondivision/motion/blob/95c12c662daf/packages/framer-motion/package.json#L144-L185

**What the authors wrote** (the part after the quote is our reading):
- 2019-12-10 (pull request, merged): "I attempted an auto-magic solution but there were too many caveats" The first version only told developers about the setting. What should replace a movement depends on the design. https://github.com/motiondivision/motion/pull/407
- 2024-08-20 (issue): "It should be up to the developer which animations to turn off if reduced motion is detected." A user expected the opposite of the behaviour of the animate function. Defaults differ even inside one library, so check the part you use. https://github.com/motiondivision/motion/issues/2771
- 2026-01-07 (commit): "When rapidly interrupting WAAPI animations under CPU load, the element would jump to incorrect positions." Smooth movement off the main thread is easy until it is interrupted. This is a real reason to use a tested library. https://github.com/motiondivision/motion/commit/b6841817bfa4
- 2026-06-22 (commit): "This is a main-thread offload (color is paint-bound, not free compositor rendering)" The authors separate two costs. Taking script away does not make painting free. https://github.com/motiondivision/motion/commit/d8404e5502fd

## xtermjs/xterm.js
Terminal for web pages, used in editors such as VS Code. It draws a large grid of text characters. License: MIT.

**Limits of this example:** This project chose differently. It has no loop that runs all the time. It draws only rows that changed, and the normal version uses HTML rows, with WebGL as an addition. That fits text that must be selected and read, and is often better for quiet ASCII art too. It is a full terminal and too large for a decoration. We found no use of the reduced motion setting in its code by search.

**Code and documents:**
- Out of view it only remembers that a new drawing is needed, and draws once when it is visible again. https://github.com/xtermjs/xterm.js/blob/196f7bca6f8c/src/browser/services/RenderService.ts#L148-L190
- The blink timer exists only if blinking is on, some blinking text is present and the terminal is visible. https://github.com/xtermjs/xterm.js/blob/196f7bca6f8c/src/browser/renderer/shared/TextBlinkStateManager.ts#L66-L89
- After some time without input the blinking ends in a good final state, with the cursor visible. https://github.com/xtermjs/xterm.js/blob/196f7bca6f8c/addons/addon-webgl/src/CursorBlinkStateManager.ts#L170-L204
- The drawn rows are hidden from screen readers, because they change too often to be useful there. https://github.com/xtermjs/xterm.js/blob/196f7bca6f8c/src/browser/renderer/dom/DomRenderer.ts#L80-L89
- A separate, slower text version serves screen readers, because here the characters have meaning. https://github.com/xtermjs/xterm.js/blob/196f7bca6f8c/src/browser/AccessibilityManager.ts#L64-L87

**What the authors wrote** (the part after the quote is our reading):
- 2017-08-12 (issue): "would benefit a lot (performance and battery drain) if they could suspend the rendering while the terminal element is visually hidden" The need came from products with many terminals in tabs. The answer was an automatic check of visibility, not a function that each product must call. https://github.com/xtermjs/xterm.js/issues/880
- 2020-07-09 (issue): "Terminal.Open during expand animation can cause indefinitely paused renderer" Pausing brings its own fault. If the last visibility signal is missed, the picture stays empty. https://github.com/xtermjs/xterm.js/issues/2998
- 2023-08-01 (issue): "To solve the power problem, maybe we should just detect when the terminal is focused and idle" Even a blinking cursor cost enough power to matter, because it wakes the page again and again. https://github.com/xtermjs/xterm.js/issues/4628
- 2023-09-09 (issue): "We should remove the canvas renderer in the next major version to reduce maintenance overhead." Three ways to draw were too many to maintain. Choose one technique and one simple fallback. https://github.com/xtermjs/xterm.js/issues/4779

## mrdoob/three.js
The widely used library for 3D graphics in the browser. Here we look at how it tests moving pictures. License: MIT.

**Limits of this example:** This example is about picture tests only. The project replaces the browser's random function, clock and frame request, because it must test hundreds of examples without changing them. In your own page it is cleaner to pass the seed and time into the drawing. Its clock always says zero, so the tests check one frame and not the movement. Some examples are still on a list of exceptions.

**Code and documents:**
- A random function with a fixed seed and a frozen clock replace those of the browser. https://github.com/mrdoob/three.js/blob/0fe7e6bb9102/test/e2e/deterministic-injection.js#L6-L25
- Only one frame is drawn, and only after the page is ready. https://github.com/mrdoob/three.js/blob/0fe7e6bb9102/test/e2e/deterministic-injection.js#L35-L51
- The allowed difference is small and written in one place. https://github.com/mrdoob/three.js/blob/0fe7e6bb9102/test/e2e/puppeteer.js#L84-L93
- A completely black picture is tried again in a new browser. Any other difference is a failure. https://github.com/mrdoob/three.js/blob/0fe7e6bb9102/test/e2e/puppeteer.js#L578-L600

**What the authors wrote** (the part after the quote is our reading):
- 2023-02-06 (pull request, closed without a merge on GitHub): "Fix differences in text rendering in Puppeteer between different platforms" Letters look different on each system. This matters even more for ASCII art, so keep the font and system fixed. https://github.com/mrdoob/three.js/pull/25450
- 2026-09-06 (pull request, merged): "Initialize deterministic randomness and clocks in workers." A seed on the main page does not reach a worker. If you move the drawing there, send the seed and time too. https://github.com/mrdoob/three.js/pull/34474

## Lessons
- A loop does not know that nobody is looking. Stop it out of view as well as in a hidden tab (tsParticles, xterm.js).
- Plan for the return. Remember that a new drawing is needed, and test an element that starts inside a closed panel (xterm.js).
- Do not trust that a library respects reduced motion. In Motion's React components it is off by default, and in tsParticles it is a separate plugin.
- Draw when something changed, not on every frame, if the picture is mostly still (xterm.js).
- Give the browser the work when it can do it, and remember that painting still costs time (Motion).
- End small endless effects after some idle time, in a good final state (xterm.js).
- Send randomness and time through one place, so that a test can fix both (tsParticles, three.js).

Links checked on 2026-12-24. No person has reviewed this page yet.

Online: https://glak.dev/architectures/animate-a-web-page-without-slowing-it/
