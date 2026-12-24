# Graceful Degradation

Decide in advance which reduced answer to give when an optional dependency fails or capacity runs short, so the main function keeps working.

Also called: Fallback Response, Soft Dependency, Degraded Mode

## Seen in these pages
- [Put nothing, a proxy, an API gateway or a backend per frontend between clients and services](../choose-an-api-gateway-or-a-backend-per-frontend.md): Returns the parts of a screen that work when one service is down, together with a mark for the missing part.
- [Connect an application to a language model and keep the model replaceable](../connect-an-app-to-language-models.md): Says what the user sees when no model answers.
- [Handle errors the same way in the whole application](../handle-errors-consistently.md): Returns the parts that work, with a mark for the part that failed.
- [Survive a failing dependency](../survive-a-failing-dependency.md): Defines the answer given without the dependency, such as a default, stale data or a fast error.
- [Talk with a voice assistant in real time](../talk-with-a-voice-assistant-in-real-time.md): Decides what the person hears when a stage fails, such as a short spoken apology, a second provider or a transfer to a person.
- [Translate and dub video or audio](../translate-and-dub-video-or-audio.md): Offers subtitles or a simple voice when separating the background or copying a voice fails.

## Problem
A page or an API response is built from many calls, but only a few are essential. If any failure fails the whole response, a broken recommendation service takes down checkout. Timeouts and circuit breakers do not solve this. They turn a slow error into a fast error, and somebody must still decide what the user gets.

## How it works
With the product owner, sort every dependency of an operation into essential or optional. If an essential one fails, return a clear, fast error. For each optional one, write down the reduced answer. Prefer answers that need no further remote call: leave the part out, use a built-in default, or show the last good copy up to a stated maximum age. A cheaper way of computing the result, such as a smaller search, also helps when your own capacity is short. Mark the result as degraded, in the data and in metrics, so that callers do not mistake it for the truth. Return to normal automatically.

## Fits when
- A response combines several sources and still has value without some of them

## Leave it out when
- The result must be correct, as with payments, balances, stock reservations and permissions; fail clearly
- The only fallback is another live system with less capacity; make the main path more reliable or fail over regularly

## Costs
- Users may act on stale or missing information if it is not marked
- A fallback with its own remote calls can spread the outage

## Instead of it
- [Failover](failover.md): The part is essential and a second copy exists.
- [Fail Open or Fail Closed](fail-open-or-closed.md): A check or limit cannot answer, and you must decide to allow or refuse.

## Often used together in the pages
[Timeout](timeout.md), [Agent Evaluation](agent-evaluation.md), [Retry](retry.md), [Idempotent Operations](idempotent-operations.md), [Correlation ID Propagation](correlation-id-propagation.md), [Structured Output](structured-output.md)
