# Pause When Out of View

Stop drawing, playing and asking the server while an element is scrolled away or its tab is hidden, and continue correctly when it can be seen again.

Also called: Offscreen Pause, Pause in Background Tab, Visibility-Aware Animation, Stop Rendering When Hidden

## Seen in these pages
- [Animate a web page without slowing it down](../animate-a-web-page-without-slowing-it.md): Stops the drawing loop when the animation is scrolled away or the tab is hidden, and restarts it without a jump and without undoing a pause by the visitor.
- [Show a 3D scene in a web page and keep it light](../show-a-3d-scene-in-a-web-page.md): Stops the loop when the scene is scrolled away or the tab is hidden.

## In a real project: LottieFiles/dotlottie-web
dotLottie, a library that draws vector animations on a canvas in web pages. The example is the case of an element that is scrolled away.

- What it does: One shared observer for all animations on the page. It freezes the drawing when the canvas is out of view and continues when it returns. This is on by default.
- Limits: The observer looks only at position. The report below measured that a canvas with visibility hidden is still drawn. The main class has no check of its own for a hidden tab. There it depends on the browser, which stops frame requests.
- The whole rule. In view means continue, and out of view means freeze. https://github.com/LottieFiles/dotlottie-web/blob/032d33d6f282/packages/web/src/offscreen-observer.ts#L13-L29
- Freezing is separate from a pause by the person. Coming back into view restarts only what was frozen. https://github.com/LottieFiles/dotlottie-web/blob/032d33d6f282/packages/web/src/dotlottie.ts#L1535-L1547
- 2026-11-02 (issue): "one hidden animation took about a quarter of the main thread's time on an otherwise idle page" A user's measurement on one phone. The protection existed, but the order of two calls during the start switched it off. Test the hidden start, not only scrolling. https://github.com/LottieFiles/dotlottie-web/issues/994
- 2026-12-01 (pull request, merged): "the previous guard treated a paused player as frozen" Two reasons for standing still were mixed. Keep the pause by the person and the pause by the page apart. https://github.com/LottieFiles/dotlottie-web/pull/1036

## In a real project: TanStack/query
TanStack Query, a library that loads data for web pages and can repeat a request at an interval. The example is the case of a hidden tab.

- What it does: Do not repeat requests while the tab is hidden, unless the developer turns on an option for it. The visibilitychange event says when the tab is back.
- Limits: It knows only the whole tab. A chart that is scrolled away in a visible tab still loads new data. The timer itself continues and only skips the request.
- Each time the interval ends, the request is sent only if the tab is visible or the option is on. https://github.com/TanStack/query/blob/40991b1632e4/packages/query-core/src/queryObserver.ts#L552-L559
- One event is used as the signal, and the listener is removed when nobody needs it. https://github.com/TanStack/query/blob/40991b1632e4/packages/query-core/src/focusManager.ts#L25-L34
- 2023-01-12 (pull request, merged): "`focus` event has many caveats" The focus event also came after a dialog, a file picker or a click in an embedded frame, although the person had never left. Visibility is the better signal. https://github.com/TanStack/query/pull/4805

## Problem
A canvas animation, a chart that asks for new data or a silent video continues although nobody can see it. It uses the processor, the battery and the network, and makes the visible part of the page slower. Browsers help only partly. Most stop requestAnimationFrame, the call that asks for the next frame, in a hidden tab.

## How it works
Watch two signals. An IntersectionObserver tells you if the element touches the visible area, and the visibilitychange event tells you if the tab is hidden. Run only when the element is in view, the tab is visible and movement is allowed. Calculate this from separate conditions each time, so that a pause by the person is never undone by scrolling. On stop, cancel the frame request and the timers. On start, continue from the present time without a large jump, and ask once for fresh data. Lazy activation decides when something starts for the first time.

## Fits when
- The page has its own drawing loop, a repeating timer, a silent looping video or regular requests for data
- Several such elements are on one long page, or people leave the page open for hours

## Leave it out when
- The animation library or data library does it already. Check its option, and then do not add a second control
- The work is a short CSS transition or runs once. There is nothing to save
- The person expects it to go on, such as music, a call, a recording, an upload or an alarm
- The code must stay correct in time, such as a game server or a countdown. Calculate from the clock, and pause only the drawing

## Costs
- Starting again is a new source of errors, such as jumps, old data or a picture that stays empty
- The observer does not see everything. An element that is covered or transparent still counts as in view
- Several reasons for a pause must be kept apart

## Often used together in the pages
[Metrics Collection](metrics-collection.md), [Visual Regression Testing](visual-regression-testing.md), [Code Splitting](code-splitting.md), [Image Optimization](image-optimization.md), [Reduced Motion and a Pause Button](reduced-motion.md), [Lazy Activation](lazy-activation.md)
