# Debounce

Delay execution of a function until a specified quiet period elapses since the last invocation, collapsing bursts of rapid calls into a single effective call.

Also called: Debouncing, Input Debounce, Call Coalescing, Trailing-Edge Delay

## In a real project: excalidraw/excalidraw
Excalidraw, a drawing board that runs in the browser.

- What it does: Changes to a drawing are saved in the browser 300 ms after the last change, not on every mouse move. When the page is closed, hidden or loses focus, the waiting save runs at once.
- Limits: If changes never pause, a plain debounce never saves. A crash of the browser can lose the last moments, which is acceptable for a drawing.
- The save is wrapped in a debounce, and flushSave runs the waiting call now. https://github.com/excalidraw/excalidraw/blob/c2afe49b0c37/excalidraw-app/data/LocalData.ts#L125-L158
- Leaving the page or the window triggers the waiting save. https://github.com/excalidraw/excalidraw/blob/c2afe49b0c37/excalidraw-app/App.tsx#L664-L671
- 2020-01-12 (pull request, merged): "Let's debounce so we don't pay that cost on every mouse move." The author measured about 3 ms for each save, twice per mouse move, before adding the delay. https://github.com/excalidraw/excalidraw/pull/328

## Problem
Systems that react to high-frequency events such as user keystrokes, scroll movements, window resizes, or rapid webhook deliveries waste resources by executing expensive operations on every trigger. A search input that fires an API request on each keystroke overwhelms the backend with intermediate queries the user never intended.

## How it works
Wrap the target function in a debounce guard that defers execution until a configurable wait period passes with no new invocations. On each call, cancel any pending timer and start a new one. When the timer expires without interruption, invoke the target with the most recent arguments. This trailing- edge strategy ensures only the final call in a burst executes. For immediate responsiveness, use a leading-edge variant that fires on the first call and suppresses subsequent calls within the wait window. Combine both edges when the use case demands instant feedback plus a final-value capture.

## Fits when
- Search inputs or autocomplete fields that trigger API calls on keystroke
- Form field validation that should fire only after the user finishes editing
- Window resize or orientation change handlers that trigger expensive layout recalculation
- Auto-save functionality that persists after the user pauses editing

## Leave it out when
- Real-time continuous monitoring where every event must be processed (use throttle instead)
- Scroll position tracking for animations that need a constant update cadence
- Latency-critical paths where any added delay is unacceptable
- Events where intermediate values are meaningful, not just the final value

## Costs
- Introduces intentional latency between user action and system response, which can feel sluggish if the wait period is too long
- Choosing the correct delay requires empirical tuning — too short defeats the purpose, too long degrades perceived responsiveness
- Timer-based execution complicates testing, requiring fake timers or clock mocking to verify behavior deterministically
- Without maxWait, sustained continuous input can defer execution indefinitely, causing unbounded delay

## Instead of it
- [Throttle](throttle.md): Take throttle when something must happen regularly during a long burst, such as showing a position while the user drags.
- [Hysteresis](hysteresis.md): A measured value swings around a limit.
- [Keyed Work Queue](keyed-work-queue.md): Queue the names of things that need attention, merge repeated names, and never give one name to two workers at the same time.
- [Optimistic UI Updates](optimistic-ui-updates.md): Reflect user actions in the UI before server confirmation, then reconcile with the actual response or roll back on failure, eliminating perceived latency and creating instant responsiveness.
- [Request Batching](request-batching.md): Collect individual data requests within a brief execution window and dispatch them as a single batched operation, reducing round trips and solving the N+1 query problem.
- [Turn Detection](turn-detection.md): Decide when a person who speaks has finished and wants an answer, so that an assistant neither cuts them off in a pause nor makes them wait after every sentence.
