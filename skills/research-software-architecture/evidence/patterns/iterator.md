# Iterator

Provide a way to access elements of an aggregate object sequentially without exposing its underlying representation, decoupling traversal logic from collection structure.

Also called: Cursor, Traversal

## Seen in these pages
- [Let clients page through a large, changing list](../paginate-large-lists.md): Hide the "fetch next page until done" loop inside the client library.

## Problem
Collections are among the most common data structures in programming, yet they vary enormously in internal representation — arrays, linked lists, trees, graphs, hash tables.

## How it works
Extract the traversal behavior into a separate Iterator object that encapsulates all traversal details including current position, remaining element count, and advancement logic. The collection provides a factory method that returns an appropriate concrete iterator, and clients interact exclusively through the Iterator interface. Multiple iterators can traverse the same collection simultaneously and independently, each maintaining their own traversal state.

## Fits when
- Complex data structures whose internal representation should be hidden from clients such as trees or graphs
- Multiple traversal algorithms are needed over the same collection including depth-first breadth-first filtered or sorted
- A uniform interface is required for traversing different collection types polymorphically
- Multiple simultaneous independent traversals over the same collection are needed

## Leave it out when
- Simple flat collections where the language built-in iteration protocol is sufficient
- Performance-critical inner loops in real-time or embedded systems where method call overhead matters
- Small static data structures where direct index access is simpler and more readable
- Only a single traversal order is ever needed and the collection is unlikely to change

## Costs
- Overkill for simple collections with a single traversal order when the language provides adequate built-in support
- Iterator method calls introduce overhead compared to direct index access in performance-critical inner loops
- Each collection type typically requires a matching concrete iterator class increasing total class count
- Standard iterators only support sequential access and random access requires different abstractions

## Instead of it
- [Cursor-Based Pagination](cursor-based-pagination.md): The data is read page by page through an API.

## Often used together in the pages
[Composite Index](composite-index.md), [Read Replica](read-replica.md), [Snowflake ID](snowflake-id.md), [Cursor-Based Pagination](cursor-based-pagination.md), [Offset-Based Pagination](offset-based-pagination.md), [Rate Limiting](rate-limiting.md)
