# Proxy

Provide a surrogate or placeholder for another object to control access, manage lifecycle, or add cross-cutting behavior without altering the real subject's interface or implementation.

Also called: Surrogate, Placeholder, Smart Reference

## Problem
Direct access to heavyweight, remote, sensitive, or shared objects forces clients to manage concerns beyond their responsibility.

## How it works
Introduce a proxy class that implements the same Subject interface as the real object. The proxy holds a reference to the real subject and delegates operations to it, interposing control logic — access checks, lazy instantiation, caching, logging, network transport — before or after forwarding the call. Clients interact exclusively with the Subject interface, remaining unaware of whether they hold the real object or its surrogate. Because the proxy preserves the original interface contract, it can be substituted transparently wherever the real subject is expected.

## Fits when
- Lazy initialization of resource-intensive objects that are expensive to create upfront
- Access control based on caller credentials or roles without modifying the service
- Local representation of objects residing on remote servers or different address spaces
- Caching results of expensive or slow operations to avoid redundant computation

## Leave it out when
- Simple objects with trivial creation cost where proxy overhead exceeds any benefit
- Only one access pattern exists and no lifecycle or access management is needed
- Performance-critical hot paths where even minimal indirection overhead is unacceptable
- A full behavior-stacking chain is required which is the Decorator pattern not Proxy

## Costs
- Introduces additional proxy classes increasing the overall class count and code surface
- Adds indirection latency on every call which may matter on hot paths
- Obscures debugging because call stacks traverse the intermediary layer
- Protection proxies can become authorization bottlenecks under high concurrent load

## Instead of it
- [Decorator](decorator.md): Take it when you want to add behaviour in layers and the caller builds the layers.
- [Observer](observer.md): Take explicit notifications when a hidden layer in front of the data would surprise your team.
- [Adapter](adapter.md): Convert the interface of an existing class into a different interface that clients expect, enabling collaboration between components with incompatible interfaces without modifying their source code.
