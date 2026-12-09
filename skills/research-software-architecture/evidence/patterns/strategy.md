# Strategy

Define a family of interchangeable algorithms, encapsulate each behind a common interface, and allow runtime selection so the algorithm varies independently of the clients that use it.

Also called: Policy, Strategy Pattern

## Problem
When a class must perform an operation using different algorithms — such as sorting, routing, pricing, or validation — naive implementations embed all variants inside the class using conditional logic. As new variants are added the class becomes bloated, fragile, and hard to test. Each change risks breaking unrelated algorithms.

## How it works
Extract each algorithm into its own class (a concrete strategy) that implements a shared interface (the strategy interface). The original class (the context) holds a reference to a strategy object and delegates the algorithmic work through that interface. Clients create the desired strategy and inject it into the context via a constructor or setter. At runtime the strategy can be swapped without modifying the context, enabling flexible behavior composition through object composition rather than inheritance.

## Fits when
- Multiple algorithm variants are needed within an object with runtime switching
- A class defines many behaviors expressed as conditional statements
- An algorithm uses internal data that clients should not be exposed to
- Multiple similar classes differ only in the way they execute some behavior

## Leave it out when
- Only a few algorithms exist and they rarely change
- Algorithm selection is static and known at compile time
- The language supports first-class functions and lambdas that eliminate the need for class hierarchy
- The additional abstraction adds complexity that outweighs the flexibility gained

## Costs
- Increases object count since each algorithm becomes a separate class
- Clients must understand the differences between strategies to choose correctly
- Overkill when only two or three algorithms exist and rarely change
- Communication overhead when the interface passes data a strategy does not need
