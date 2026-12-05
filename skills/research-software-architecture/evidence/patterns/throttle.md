# Throttle

Limit execution of a function or request handler to at most once per fixed time window, ensuring predictable cadence and preventing resource exhaustion from high-frequency event streams.

Also called: Throttling, Rate Throttle, Execution Throttle, Function Throttle

## Problem
High-frequency events such as scroll, resize, mouse-move, or rapid API polling trigger callback functions far more often than the system can meaningfully process. A scroll event may fire hundreds of times per second, and a resize handler may recalculate layout on every pixel change.

## How it works
Introduce a throttle wrapper that gates execution so the underlying function runs at most once per specified interval. On the first invocation (leading edge), execute immediately and start a cooldown timer equal to the configured window duration. During the cooldown, all subsequent invocations are suppressed. When the timer expires the gate reopens for the next invocation. Optionally capture the most recent arguments during the cooldown and execute one final time when the window closes (trailing edge), ensuring the last state is always processed.

## Fits when
- Scroll event handlers that track position, trigger infinite loading, or apply parallax effects
- Window resize handlers that recalculate layout, reflow grids, or adjust responsive breakpoints
- Mouse-move or touch-move handlers for drag operations, tooltips, or interactive visualizations
- API polling loops where data changes frequently but sub-second freshness is acceptable

## Leave it out when
- User input fields where you want to act only after typing stops (use debounce instead)
- Form validation that should fire once after the user finishes editing a field
- Search-ahead queries triggered by keyboard input where intermediate keystrokes are noise
- Single discrete events like button clicks that should always execute exactly once

## Costs
- Suppressed invocations during the cooldown window may miss intermediate state changes that matter for correctness
- Choosing an appropriate interval requires empirical tuning; too long feels sluggish, too short provides minimal benefit
- Trailing-edge execution adds a delay equal to the window duration before the final result is processed
- Adds closure-based state management and timer lifecycle concerns that increase debugging complexity
