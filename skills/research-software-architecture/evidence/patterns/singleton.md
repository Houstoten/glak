# Singleton

Ensure a class produces exactly one instance throughout the application lifetime and provide a globally accessible entry point with lazy initialization.

Also called: Singleton Pattern

## In a real project: langfuse/langfuse
Langfuse, a platform to record and evaluate calls to language models.

- What it does: One manager per process keeps the ClickHouse database clients and gives the same client to callers with the same settings, so that a query does not open its own connection.
- Limits: It is one per process, not one per system. Ten processes have ten managers, so the total number of connections must still be planned. A changed setting gives another client.
- The reason in the comment, a private constructor, and one access method. https://github.com/langfuse/langfuse/blob/4d9327a1013c/packages/shared/src/server/clickhouse/client.ts#L65-L89
- 2025-04-24 (pull request, merged): "perf: refactor clickhouseClient creation to singletons" The title gives speed as the goal. The change also closes all connections in one place at shutdown. The pull request shows no measurement. https://github.com/langfuse/langfuse/pull/6584

## Problem
Certain resources — database connection pools, configuration managers, thread pools, logging services — must exist as a single shared instance to avoid inconsistency, resource exhaustion, or conflicting state. Standard constructors always produce new objects, offering no built-in mechanism to enforce uniqueness.

## How it works
Hide the class constructor by making it private or protected so external code cannot invoke it directly. Provide a static creation method — typically getInstance() — that checks whether an instance already exists; if not, it creates one and caches it in a private static field, then returns the cached instance on every subsequent call. The static method acts as the sole factory for the class, ensuring at most one instance exists.

## Fits when
- Exactly one instance of a class is needed and must be accessible from a well-known access point
- A shared resource such as a database connection pool or configuration store must be coordinated system-wide
- Instance creation is expensive and lazy initialization provides meaningful startup-time savings
- Cross-cutting concerns like logging, caching, or metrics collection need a single coordination point

## Leave it out when
- A dependency injection container can manage singleton-scoped lifetimes without the patterns downsides
- The class has mutable state that makes testing difficult or creates concurrency hazards
- Multiple independent instances are needed in different contexts such as multi-tenant systems or test isolation
- The pattern is being used merely as a convenient global variable rather than to enforce a genuine uniqueness constraint

## Costs
- Violates the Single Responsibility Principle by combining business logic with instance lifecycle management
- Introduces hidden dependencies since classes calling getInstance() conceal their dependency from constructors
- Complicates unit testing because the static accessor cannot be easily mocked or substituted
- Creates tight coupling where consumers depend on a concrete class and its static method rather than an abstraction

## Instead of it
- [Dependency Injection](dependency-injection.md): Take it when tests or tenants need their own instance. Create one object at start-up and pass it to those who need it.

## Does not go with
- [Microservices](microservices.md): Structure an application as a collection of small, autonomous services organized around business capabilities, each independently deployable, scalable, and owned by a cross-functional team.
