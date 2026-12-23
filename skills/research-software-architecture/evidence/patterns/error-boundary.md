# Error Boundary

Catch rendering errors in a component subtree and display fallback UI instead of crashing the entire application, enabling graceful degradation of independent UI sections.

Also called: Error Boundary Component, Fault Boundary, Error Containment, Error Fallback

## Seen in these pages
- [Make a web application load faster and keep it fast](../cut-load-time-and-bundle-size.md): Catches a file that cannot be loaded and offers a retry or a reload, so the page does not stay blank.
- [Handle errors the same way in the whole application](../handle-errors-consistently.md): The same idea for a user interface. A broken part shows a message, and the rest of the page keeps working.

## Problem
A single uncaught JavaScript error thrown during rendering, in a lifecycle method, or in a constructor of any component corrupts the internal state of the entire component tree and causes React to unmount everything, leaving users with a blank screen.

## How it works
Introduce a dedicated component that implements the getDerivedStateFromError and componentDidCatch lifecycle methods, creating a declarative catch boundary in the component tree. When a child component throws during rendering, React propagates the error upward until it encounters a boundary component. The boundary transitions to an error state via getDerivedStateFromError, which triggers a re-render displaying a fallback UI instead of the failed subtree.

## Fits when
- Production React applications that must not display blank screens when a component error occurs
- Applications with independent UI sections such as sidebars, feeds, dashboards, and detail panels that should degrade independently
- Components consuming unreliable external data from APIs, user-generated content, or third-party widget embeds
- Micro-frontend architectures where each micro-application must be isolated from rendering failures in other micro-apps

## Leave it out when
- Simple prototypes or MVPs where a full page reload on error is acceptable and the added component is unnecessary
- Server-rendered pages without client-side React hydration since boundaries only function on the client
- Error scenarios limited to event handlers where standard try-catch is sufficient and more direct
- Non-React applications using frameworks with their own error handling primitives such as Vue errorCaptured or Angular ErrorHandler

## Costs
- Requires class component implementation since functional components cannot define getDerivedStateFromError or componentDidCatch
- Cannot catch errors in event handlers which require separate try-catch or useErrorBoundary hook from libraries
- Cannot catch errors in asynchronous code such as setTimeout or requestAnimationFrame callbacks
- Cannot catch server-side rendering errors which need separate error handling at the framework level

## Needs
- [Component-Based Architecture](component-based-architecture.md): Structure user interfaces as compositions of self-contained, reusable components that encapsulate markup, behavior, and styling behind well-defined prop and event interfaces.

## Special form of
- [Component-Based Architecture](component-based-architecture.md): Structure user interfaces as compositions of self-contained, reusable components that encapsulate markup, behavior, and styling behind well-defined prop and event interfaces.

## Often used together in the pages
[CI/CD Pipeline](ci-cd-pipeline.md), [Architecture Fitness Function](architecture-fitness-function.md), [Code Splitting](code-splitting.md), [Image Optimization](image-optimization.md), [Service Worker Caching](service-worker-caching.md), [Caching](caching.md)
