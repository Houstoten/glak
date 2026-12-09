# Adapter

Convert the interface of an existing class into a different interface that clients expect, enabling collaboration between components with incompatible interfaces without modifying their source code.

Also called: Wrapper, Translator

## Problem
Systems frequently need to integrate components whose interfaces do not align. A third-party library, legacy subsystem, or external service provides the needed functionality but exposes methods, data formats, or calling conventions that differ from what the client code requires.

## How it works
Introduce an adapter class that implements the interface the client expects (the Target) while internally delegating to the incompatible component (the Adaptee). The adapter translates method signatures, data formats, and calling conventions so the client interacts only with the familiar Target interface. Two structural variants exist: Object Adapter uses composition — the adapter holds a reference to an adaptee instance and forwards translated calls; Class Adapter uses multiple inheritance — the adapter extends both target and adaptee simultaneously.

## Fits when
- Integrating a third-party library whose API does not match internal interfaces
- Wrapping legacy subsystems behind modern interfaces during incremental migration
- Enabling communication between services using different data formats such as XML and JSON or REST and gRPC
- Decoupling domain logic from infrastructure concerns like database drivers or message brokers

## Leave it out when
- Interfaces are already compatible or trivially alignable with a parameter rename
- Only one adaptee exists and the interface mismatch is minor enough to fix directly
- Performance-critical hot paths where the extra delegation hop is unacceptable
- Both sides are under your control and a shared interface can be designed upfront (use Bridge instead)

## Costs
- Introduces additional indirection and classes increasing cognitive complexity
- Class adapter variant tightly binds to a specific adaptee class and requires multiple inheritance
- Proliferation of adapter classes when many adaptees exist can become a maintenance burden
- Slight runtime overhead from delegation through the adapter layer
