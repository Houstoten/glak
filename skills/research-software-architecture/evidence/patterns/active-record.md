# Active Record

Wrap a database table row in a domain object that combines data access and business logic, mapping each class to a table and each instance to a row.

Also called: Active Record Pattern, ActiveRecord, Active Row

## Problem
Enterprise applications must persist domain objects to relational databases, yet the code that reads and writes rows has to live somewhere. Scattering raw SQL across procedural transaction scripts leads to duplication, inconsistency, and maintenance burden as the application grows.

## How it works
Place data access logic directly inside the domain object. Each class maps to a database table, each instance maps to a row, and each property maps to a column. The class exposes static finder methods for common queries (find by ID, find all, find by criteria), instance methods for persistence (save, update, delete), and domain-specific business logic methods. Construction helpers build instances from SQL result sets. The isomorphic mapping between object fields and table columns is the defining structural characteristic.

## Fits when
- Simple to moderate domain logic with predominantly CRUD operations
- Greenfield applications where database schema and domain model can be designed together
- MVPs, prototypes, and proof-of-concept projects where speed outweighs architectural purity
- Forms-over-data applications such as admin panels, content management, and line-of-business CRUD

## Leave it out when
- Complex domain logic requiring rich object hierarchies, inheritance, or polymorphism
- Legacy or externally-imposed database schemas where table structure differs from the desired object model
- Systems requiring sophisticated query optimization for reporting, analytics, or aggregation-heavy workloads
- Applications where testability is a first-class architectural requirement demanding isolated unit tests

## Costs
- Violates Single Responsibility Principle by merging persistence, validation, relationship loading, and business logic in one class
- Unit testing domain logic without a database is nearly impossible because persistence behavior is inherited, not composed
- Navigating object relationships triggers implicit database queries, creating N+1 query problems under nested iteration
- Without explicit transaction management, concurrent read-modify-write cycles silently overwrite each other (lost updates)
