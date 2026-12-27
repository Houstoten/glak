# Lazy Activation

Register a component from its description only, and start its code when the first event that it declared happens, so that unused components cost almost nothing.

Also called: Lazy Loading, Activation Events, On-Demand Activation, Demand-Started Component

## Seen in these pages
- [Animate a web page without slowing it down](../animate-a-web-page-without-slowing-it.md): Starts the animation only when its element comes near the view, so visitors who never scroll there pay nothing.
- [Make a web application load faster and keep it fast](../cut-load-time-and-bundle-size.md): Loads the code for a page, dialog or editor only when it is needed.
- [Let other people extend your product without breaking it](../extend-a-product-with-plugins.md): Starts a plugin only when an event that it declared happens, so that unused plugins cost little.
- [Run background work in a desktop app](../run-a-background-process-in-a-desktop-app.md): Starts or loads the heavy part on first use. An idle limit stops it again.
- [Run models on your own or rented GPUs](../run-models-on-your-own-gpus.md): Loads a model at the first request and frees it after a quiet time. The first user waits for the loading.
- [Show a 3D scene in a web page and keep it light](../show-a-3d-scene-in-a-web-page.md): Creates the scene only when it comes near the view.

## Problem
A product with many plugins, modules or local services pays for all of them at start-up, although one user needs only a few. Start-up gets slower with each addition, and idle components hold memory and connections.

## How it works
Each component declares in static data what it offers and which events need it. At start-up the host reads only this data, shows the commands and menus, and registers a small stand-in for each trigger. The first matching event starts the component. All events that arrive during the start wait for the same attempt, up to a deadline and a queue limit, and are then delivered. Calls go through only after the start has fully succeeded. A failed start is reported to the waiting callers and is not repeated on every event; the next try comes after a delay.

## Fits when
- Many components are installed, and each user or run needs few of them
- Start is expensive, and the need for it can be described as an event

## Leave it out when
- There are few components or they start in milliseconds; start them all and find errors early
- The component is needed in almost every run, or must observe everything from the beginning, as audit and security do
- The first request has a strict latency limit; start before traffic, or after start-up in the background

## Costs
- The first use is slower, and that delay is easy to miss in tests
- Configuration errors appear later, in front of a user, instead of at start-up
- Starting under load needs care with races, deadlines and queues

## Instead of it
- [Dependency Injection](dependency-injection.md): The part is always needed, and only its creation should be replaceable.
- [Scale to Zero](scale-to-zero.md): Stop the last copy of a service or worker after a quiet time, and start it again when the next request or job arrives, without losing that request.

## Often used together in the pages
[Metrics Collection](metrics-collection.md), [Code Splitting](code-splitting.md), [Image Optimization](image-optimization.md), [Finite State Machine](finite-state-machine.md), [Visual Regression Testing](visual-regression-testing.md), [Pause When Out of View](pause-when-out-of-view.md)
