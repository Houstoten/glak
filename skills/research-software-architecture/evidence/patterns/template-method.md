# Template Method

Define the skeleton of an algorithm in a base class method, deferring specific steps to subclasses so they can customize behavior without altering the overall algorithm structure.

Also called: Template Method Pattern, Hollywood Principle Pattern

## Problem
When multiple classes implement nearly identical algorithms that differ only in a few steps, developers duplicate shared logic across every implementation. This duplication causes shotgun surgery when common steps change, increases the risk of inconsistent updates, and violates DRY.

## How it works
Extract the invariant algorithm structure into a single method — the template method — in an abstract base class. Decompose the algorithm into discrete steps: implement common steps directly in the base class, declare varying steps as abstract methods that subclasses must override, and optionally provide hook methods with empty or default bodies for optional customization. Mark the template method final or sealed so subclasses cannot alter the step sequence.

## Fits when
- Multiple classes share an identical algorithm structure but differ in specific steps
- A framework needs well-defined extension points where consumers plug in custom behavior
- Refactoring duplicated code across similar classes into a common base with varying steps
- The algorithm step ordering must be enforced and cannot be changed by subclasses

## Leave it out when
- Algorithm steps vary so much that the skeleton would be nearly empty
- Runtime algorithm switching is needed — use Strategy instead
- Composition over inheritance is the preferred idiom in the codebase or language
- The number of hook methods grows large creating a fragile base class problem

## Costs
- Inheritance-based coupling means changes to base class step signatures propagate to all subclasses
- Risk of violating the Liskov Substitution Principle when subclasses suppress steps via empty overrides
- Fixed algorithm structure limits runtime flexibility compared to composition-based alternatives like Strategy
- Increasing step count creates a fragile base class with many implicit contracts subclasses must understand
