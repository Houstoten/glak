# Event-Driven Architecture

Decouple system components by routing all inter-service communication through asynchronous events, enabling independent scaling, fault isolation, and real-time responsiveness.

Also called: EDA, Event-Based Architecture, Reactive Architecture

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
