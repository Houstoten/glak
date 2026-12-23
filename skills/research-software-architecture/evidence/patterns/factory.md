# Factory Method

Define an interface for creating objects in a superclass, allowing subclasses to determine which concrete class to instantiate, decoupling client code from specific product implementations.

Also called: Factory Method Pattern, Virtual Constructor, Factory

## Problem
Direct object construction using the new operator tightly couples client code to specific concrete classes. When new product types must be supported, every instantiation site requires modification, violating the Open/Closed Principle and producing fragile, change-resistant codebases.

## How it works
Replace direct object construction with a call to a factory method declared in a creator base class. The base creator defines the factory method signature (often abstract), and concrete subclasses override it to return specific product types. All products implement a shared interface so the creator's business logic operates on abstractions, never concrete classes. The factory method need not create new instances every time — it may return cached objects, pooled resources, or pre-existing instances.

## Fits when
- Object types and their dependencies are not known until runtime
- Library or framework must delegate product creation to application-level code
- System must be extended with new product types without modifying existing code
- Construction logic is complex and should be encapsulated behind a clean interface

## Leave it out when
- Only one product type exists with no foreseeable variation
- Object creation is trivial with no construction logic or dependencies
- Introducing a class hierarchy adds complexity with no extensibility benefit
- System is small enough that direct instantiation remains clear and maintainable

## Costs
- Introduces additional class hierarchy with one ConcreteCreator subclass per product type
- May be overkill for simple object creation with no anticipated product variation
- Indirection through the factory method adds cognitive load when tracing object creation
- Static factory method variants lose the inheritance-based extensibility advantage

## Instead of it
- [Builder](builder.md): Take it when the difficulty is many options for one class, not the choice of class.
- [Dependency Injection](dependency-injection.md): Take it when the class is chosen once at start-up and not per call.

## Often used together in the pages
[Audit Log](audit-log.md), [Agent Evaluation](agent-evaluation.md), [Guardrails](guardrails.md), [LLM as Judge](llm-as-judge.md), [Model Gateway (LLM Gateway)](model-gateway.md), [Prompt Versioning](prompt-versioning.md)
