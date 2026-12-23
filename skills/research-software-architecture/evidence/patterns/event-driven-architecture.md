# Event-Driven Architecture

Decouple system components by routing all inter-service communication through asynchronous events, enabling independent scaling, fault isolation, and real-time responsiveness.

Also called: EDA, Event-Based Architecture, Reactive Architecture

## Seen in these pages
- [Let parts of one application call each other directly, or through events](../direct-calls-or-events.md): That page decides when to announce an event and when to call directly.

## In a real project: home-assistant/core
Home Assistant, software for home automation with integrations from many authors.

- What it does: Parts of the system announce events such as a changed state on one central bus. The recorder listens to all events and stores them, and the senders do not know about it.
- Limits: The bus lives in the memory of one process and does not store or repeat an event. An error in a listener is only logged, so this is not enough for payments or for several servers.
- Each listener may have a filter. An error in one listener does not stop the others. https://github.com/home-assistant/core/blob/d55651478b19/homeassistant/core.py#L1730-L1751
- The recorder subscribes to every event. https://github.com/home-assistant/core/blob/d55651478b19/homeassistant/components/recorder/core.py#L326-L329
- 2021-02-14 (pull request, merged): "By pre-filtering them we can avoid the overhead of scheduling jobs in the event loop that will do nothing." The author saw that listeners ignored more than half of the events. A bus with very general events makes everybody pay, so filter before the work is started. https://github.com/home-assistant/core/pull/46371

## Problem
Distributed systems relying on synchronous request-response communication suffer from temporal coupling (callers block until callees respond), identity coupling (callers must know callee addresses), and failure coupling (callers fail when callees are unavailable).

## How it works
Replace direct service-to-service calls with an event-based communication model. Event producers emit immutable records of state changes to event channels such as message brokers, event streams, or event buses. Event consumers subscribe to relevant channels and react to events asynchronously. The producer has no knowledge of which consumers exist or how they process events.

## Fits when
- Multiple subsystems must process the same state change events in fan-out scenarios
- Real-time processing with minimum time lag is a business requirement
- Complex event processing such as pattern matching or aggregation over time windows is needed
- High volume and high velocity data ingestion such as IoT telemetry must be handled

## Leave it out when
- Simple CRUD applications with straightforward request-response flows where synchronous calls suffice
- Small-scale systems where the management complexity of EDA outweighs its benefits
- Use cases requiring immediate strong consistency such as real-time balance checks before financial withdrawals
- Small development teams lacking distributed systems expertise given the steep learning curve

## Costs
- More complex programming model than synchronous request-response requiring understanding of asynchronous patterns and eventual consistency
- Data across services may be temporarily inconsistent during event propagation windows
- Ensuring correct event order across partitions or consumers is non-trivial and misordering can cause data corruption
- Tracing an event from source through multiple consumers across asynchronous channels is significantly harder than tracing synchronous call stacks

## Instead of it
- [Service Layer](service-layer.md): Take a direct call when the sender needs an answer or must know that the work succeeded.
- [Durable Execution](durable-execution.md): Execute long-running multi-step processes as journaled workflows that resume from the last checkpoint after any crash, redeploy, or outage without redoing completed work.
- [REST](rest.md): Define a uniform, stateless, resource-oriented interface over HTTP so that distributed components communicate via self-descriptive messages without coupling to each other's internals.
- [Layered Architecture](layered-architecture.md): Organize application components into horizontal layers with strict downward dependencies, isolating presentation, business logic, and data access concerns.
- [Service Mesh](service-mesh.md): Deploy coordinated sidecar proxies alongside microservices to handle discovery, load balancing, mTLS, observability, and resiliency as a shared infrastructure layer.
- [ETL (Extract-Transform-Load)](etl.md): Move data from heterogeneous sources into a unified destination by extracting raw data, transforming it in an intermediate layer, and loading curated results into an analytical store.

## Needs
- [Publish-Subscribe](publish-subscribe.md): Receivers subscribe to kinds of events, and the sender does not know them.

## Often used together in the pages
[Dependency Injection](dependency-injection.md), [Domain Event](domain-event.md), [Mediator](mediator.md), [Observer](observer.md), [Service Layer](service-layer.md), [Idempotent Operations](idempotent-operations.md)
