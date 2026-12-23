# Builder

Separate the construction of a complex object from its representation so that the same step-by-step process can produce different configurations and product types.

Also called: Builder Pattern, Fluent Builder, Step Builder

## In a real project: square/okhttp
OkHttp, an HTTP client library for Android and the JVM.

- What it does: A client is configured through a builder. An existing client can also give a new builder that starts with its settings, for example to use a shorter timeout for one call.
- Limits: A new client made this way is not separate. It shares the connection pool and the threads, so shutting those down also affects the first client.
- The documented way to change one setting and keep the rest. https://github.com/square/okhttp/blob/205db64a3f85/okhttp/src/commonJvmAndroid/kotlin/okhttp3/OkHttpClient.kt#L82-L103
- The new builder copies the reference to the pool, not the pool. https://github.com/square/okhttp/blob/205db64a3f85/okhttp/src/commonJvmAndroid/kotlin/okhttp3/OkHttpClient.kt#L625-L629
- 2016-01-01 (commit): "This is a popular API and keeping it working is handy." Right after the change to a builder, the authors brought back the plain constructor for the default case. A builder should not be forced on callers who set nothing. https://github.com/square/okhttp/commit/21d63034188d

## Problem
Complex objects with numerous optional parameters, nested components, or multiple valid configurations resist clean construction. Telescoping constructors — one overload per parameter combination — become unreadable and error-prone as the parameter count grows. Subclassing every configuration leads to combinatorial class explosion.

## How it works
Extract construction logic into a dedicated Builder object that accumulates configuration through named method calls. The Builder interface declares discrete construction steps that concrete builders implement differently to produce distinct product representations. An optional Director encapsulates common construction sequences, calling builder steps in a defined order. The client retrieves the finished product from the builder only after all necessary steps complete, preventing access to incomplete state.

## Fits when
- Object has many optional parameters, especially more than four or five of the same type
- Same construction process must produce different product representations
- Construction requires specific step ordering or validation between steps
- Building Composite trees or deeply nested hierarchical structures

## Leave it out when
- Object has few required parameters and no optional configuration
- Only one product representation exists with no anticipated variation
- Construction is trivial with no ordering, validation, or assembly logic
- Performance-critical tight loops where builder allocation overhead is measurable

## Costs
- Introduces additional classes — one builder per product variant increases codebase size
- Overkill for simple objects with few required parameters and no optional configuration
- Builder interface must anticipate all construction steps across all product variants
- Mutable builder state requires thread-safety consideration in concurrent contexts

## Instead of it
- [Factory Method](factory.md): Take it when the caller only says which kind of object is needed and sets no options.
- [Abstract Factory](abstract-factory.md): Provide an interface for creating families of related objects without specifying their concrete classes, ensuring that products created together are compatible.
