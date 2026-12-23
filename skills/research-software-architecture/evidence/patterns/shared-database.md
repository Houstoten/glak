# Shared Database

Let several applications or services use the same database, so that they see the same data at once and can change it in one transaction.

Also called: Integration Database, Database Integration, One Database for Several Services, Common Database, Shared Tables

## Seen in these pages
- [Share one database, or let each part own its data](../share-a-database-or-own-the-data.md): Describes what several programs gain and risk when they use the same tables.

## In a real project: openedx/openedx-platform
Open edX, a platform for online courses. It has one web service for learners (LMS) and one for course authors (CMS, also called Studio).

- What it does: Both services come from one repository and use the same MySQL database in the default settings. This is possible because they share code and data models.
- Limits: The history of learner answers has its own database, and course content is also kept in other stores. Other Open edX applications are deployed separately.
- One default database, with a comment that it is migrated for both services. https://github.com/openedx/openedx-platform/blob/95de31d23835/openedx/envs/common.py#L400-L414
- A cost of sharing one store for course content. Authors and learners need the data in different forms. ModuleStore is that content store, not the MySQL database above. https://github.com/openedx/openedx-platform/blob/95de31d23835/docs/decisions/0005-studio-lms-subdomain-boundaries.rst#L46-L52
- 2020-07-14 (pull request, merged): "explicitly writing down the many local decisions that have been" The rules about who owns which data had been followed in single places for years before they were written down. The record still has the status "proposed". https://github.com/openedx/openedx-platform/pull/24463

## Problem
A second program needs data that the first one already stores, such as an admin tool, a worker or a new service. Building an API, copying the data or sending events costs time and gives old copies. Some changes must also succeed or fail together.

## How it works
Connect both programs to the same database. Each reads and writes with normal queries, foreign keys and transactions. The tables are now a contract between the programs, although nothing in the code says so. Make this safe with rules: one codebase or team owns the schema and runs the migrations, each table has one program that writes it, and other programs read through views or with a login that can only read. Every schema change must work with all programs that are running. The usual good case is several processes of one product, released by one team.

## Fits when
- Web server, worker and admin tool are parts of one product and are released together
- A step on the way out of an old system, with a date and an owner for ending it
- A reporting tool needs read access, preferably to views on a replica

## Leave it out when
- There is one program; its own database needs no pattern. A second process of the same codebase can simply use the same models
- Different teams must release alone; use an API and database-per-service
- Another company or product needs the data; give it an API or an export, never a database login

## Costs
- A changed column can break a program that its author has never seen
- One heavy query or long lock slows down every program
- Rules in application code can be bypassed by any other program that writes

## Instead of it
- [Database per Service](database-per-service.md): Take it when different teams must change and release their services alone.
- [Change Data Capture (CDC)](change-data-capture.md): Take it when another system only needs a copy of the data and may be a little behind.
- [Service-Oriented Architecture](service-oriented-architecture.md): Build a system from a few larger services, each with a published interface, so that several applications can use the same business function.

## Often used together in the pages
[Bounded Context](bounded-context.md), [Database per Service](database-per-service.md), [Modular Monolith](modular-monolith.md), [Saga](saga.md), [Circuit Breaker](circuit-breaker.md), [Change Data Capture (CDC)](change-data-capture.md)
