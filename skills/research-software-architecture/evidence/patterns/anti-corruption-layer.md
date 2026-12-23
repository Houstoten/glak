# Anti-Corruption Layer

Implement a translation boundary between two subsystems with incompatible domain models, shielding the host system's ubiquitous language from foreign semantics, protocols, and data structures.

Also called: ACL, Translation Layer, Context Boundary Translator

## Seen in these pages
- [Handle bad records and source data that changes](../handle-bad-records-and-changed-source-data.md): Usually the first cleaning step, often called staging. Translates source names, types and codes into yours in one place. A change at the source is then one change in your code.
- [Replace a legacy module without a big-bang switch](../replace-a-legacy-module-gradually.md): Translate between the old and new models when their shapes differ, so old concepts do not spread into the new module.
- [Check input and data from outside systems](../validate-input-at-the-edges.md): Translates a partner's format into your own types in one place, so a change by the partner touches one file.
- [Keep an outside API from leaking into the code](../wrap-a-third-party-api.md): Translates the provider's words, types and errors into yours, in both directions. Most teams start with one client module that returns the provider's objects, and add this when a second provider, tests or an upgrade need it.

## Problem
When systems integrate — during legacy-to-modern migrations, third-party API consumption, or cross-bounded-context communication — the foreign system's data models, naming conventions, and protocols bleed into the host codebase.

## How it works
Place a dedicated translation layer between the two subsystems. This Anti-Corruption Layer encapsulates all transformation logic needed to convert between the two domain models. Communication from the host system to the ACL uses the host's own data model and vocabulary. The ACL then translates outbound calls to conform to the foreign system's interface, and inbound responses traverse the same path in reverse.

## Fits when
- A legacy-to-modern migration is underway and integration must be maintained during the multi-sprint transition period
- Two subsystems have fundamentally different domain models, vocabularies, or data schemas but must communicate
- The upstream system is unmodifiable — third-party API, vendor system, or frozen legacy codebase
- The downstream bounded context contains a core subdomain whose model integrity is critical to the business

## Leave it out when
- No significant semantic differences exist between the two systems — the overhead is not justified
- Both systems can be modified to share a compatible model — simpler to align than translate
- Performance requirements are so stringent that even minimal translation latency is unacceptable and cannot be mitigated by caching
- The integration is short-lived and the translation overhead exceeds the corruption risk

## Costs
- Adds latency — every cross-boundary call pays a translation cost proportional to mapping complexity
- Increases operational overhead — the ACL is an additional component requiring monitoring, alerting, CI/CD integration, and release management
- Introduces a potential single point of failure — if the ACL fails, communication between the systems breaks entirely
- Can become a scaling bottleneck — high-throughput scenarios may saturate the translation layer unless horizontally scaled

## Special form of
- [Adapter](adapter.md): Convert the interface of an existing class into a different interface that clients expect, enabling collaboration between components with incompatible interfaces without modifying their source code.

## Often used together in the pages
[Reconciliation](reconciliation.md), [Dead Letter Queue](dead-letter-queue.md), [Idempotent Operations](idempotent-operations.md), [Input Validation](input-validation.md), [Data Contract](data-contract.md), [ETL (Extract-Transform-Load)](etl.md)
