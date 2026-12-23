# Service-Oriented Architecture

Build a system from a few larger services, each with a published interface, so that several applications can use the same business function.

Also called: SOA, Service-Based Architecture, Coarse-Grained Services, Macroservices, Enterprise Service Bus, ESB

## In a real project: openstack/nova
Nova, the part of OpenStack that runs virtual machines. OpenStack is software for building your own cloud.

- What it does: Storage volumes belong to another service, Cinder. Nova uses it through its API with a version number, and finds the address in a service catalog. Nova once had its own volume code and removed it in 2012.
- Limits: OpenStack is a very large project with many operators. The services share a login service and a release schedule, so a product with one team would pay much for these borders.
- Nova asks Cinder for a volume and translates the answer into its own names. It does not read Cinder's tables. https://github.com/openstack/nova/blob/f965b100c43f/nova/volume/cinder.py#L357-L368
- The address comes from a catalog of services, and an old version of the API is named as no longer supported. https://github.com/openstack/nova/blob/f965b100c43f/nova/conf/cinder.py#L29-L48
- 2012-10-28 (commit): "It updates relevent config options to default to cinder." The function moved to one owner. The same message says that database tables were left for a later step. https://github.com/openstack/nova/commit/7e2b93acc59d

## Problem
Several applications in one organisation need the same functions, such as login, customer records or billing. Each builds its own copy, and the copies give different answers. Or they read each other's databases, so that nobody can change a table.

## How it works
Give each shared business function one service that owns it. Other applications use it only through its interface, called the service contract: the operations, the data format, the errors and the version. Services are found by a configured address or a service catalog. They are usually large, often a whole application. Older SOA often sent all calls through a central product, the enterprise service bus, which changed formats and held business rules. Today teams mostly use plain HTTP APIs or a message broker and keep the rules in the services.

## Fits when
- Several separate applications need the same business function or data
- An organisation connects purchased, old and new systems
- A few teams each own a large area and want clear contracts between them

## Leave it out when
- There is one application; keep one program with clear modules, see modular-monolith
- Two systems exchange one file or one message a day; a direct API call or a file is enough
- Small teams must release many times a day without waiting for others; compare microservices

## Costs
- A shared service that is slow or down affects many applications
- A change of contract must be agreed with all users
- A central bus can become a bottleneck that holds rules nobody owns

## Instead of it
- [Monolith](monolith.md): Take it when there is one application and one team. Calls and transactions stay local.
- [Microservices](microservices.md): Take it when small teams must release small parts alone. Here services are larger and shared by applications.
- [Shared Database](shared-database.md): Take it when the programs are parts of one product and are released together.
