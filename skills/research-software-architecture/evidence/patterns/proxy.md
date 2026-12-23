# Proxy

Provide a surrogate or placeholder for another object to control access, manage lifecycle, or add cross-cutting behavior without altering the real subject's interface or implementation.

Also called: Surrogate, Placeholder, Smart Reference

## In a real project: vuejs/core
Vue, a JavaScript framework for user interfaces.

- What it does: Vue puts a JavaScript Proxy in front of a data object. Reads and writes go through it, so Vue knows which parts of the page to update, and application code uses the object as usual.
- Limits: The proxy and the real object are not equal. Vue keeps one proxy per object and adds special search methods for arrays, but a comparison with === in your own code can still fail.
- The same object always gets the same proxy. https://github.com/vuejs/core/blob/82ff51893530/packages/reactivity/src/reactive.ts#L291-L305
- A search in an array is repeated with the real object if the proxy is not found. https://github.com/vuejs/core/blob/82ff51893530/packages/reactivity/src/arrayInstrumentations.ts#L389-L406
- 2020-01-23 (commit): "Array methods relying on identity should work with raw values" Searching an array for the original object needed a fix. Every operation that compares objects must be thought through when a proxy is added. https://github.com/vuejs/core/commit/aefb7d282ed7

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
