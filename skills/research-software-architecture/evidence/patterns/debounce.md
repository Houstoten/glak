# Debounce

Delay execution of a function until a specified quiet period elapses since the last invocation, collapsing bursts of rapid calls into a single effective call.

Also called: Debouncing, Input Debounce, Call Coalescing, Trailing-Edge Delay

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
