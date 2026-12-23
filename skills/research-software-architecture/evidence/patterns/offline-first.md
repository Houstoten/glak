# Offline-First Architecture

Treat the local device as the primary data source, guaranteeing application functionality during network unavailability and synchronizing changes with remote services when connectivity resumes.

Also called: Offline-First, Local-First Architecture, Disconnected Operation, Offline-First Design

## Seen in these pages
- [Structure a mobile app: modules, state, offline data and shared code](../structure-a-mobile-app.md): Shows local data first and syncs in the background.
- [Let several people edit the same document at the same time](../edit-one-document-together.md): Stores unsent edits on the device, so that they survive a closed tab and a long time without network.
- [Keep an application usable without a connection and send the changes later](../work-offline-and-sync-later.md): Lets the screen read from a store on the device. The network only updates that store.

## Problem
Applications that depend on constant network connectivity fail users in real-world conditions. Mobile networks drop in transit, tunnels, basements, and rural areas. Even on stable connections, network latency degrades perceived performance and responsiveness.

## How it works
Introduce a layered data architecture where a repository mediates between a local data source (the canonical client-side source of truth) and a network data source (the authoritative remote state). Reads always come from local storage, providing instant access without network round-trips. Writes persist locally first and queue for remote synchronization. A background sync engine reconciles local and remote state using a configurable conflict resolution strategy.

## Fits when
- Mobile applications where intermittent connectivity is routine such as transit, field service, or rural use
- Productivity tools requiring offline editing capabilities such as notes, tasks, and calendars
- Content consumption apps that pre-load material for offline reading such as news and reference
- Collaborative applications with moderate conflict frequency such as document editors and project management

## Leave it out when
- Real-time critical applications requiring sub-100ms data freshness such as stock trading or live monitoring
- Safety-critical systems where acting on stale data could cause harm
- Applications requiring strong ACID transactional guarantees across distributed state
- Large dataset applications where terabytes of data cannot feasibly sync to client devices

## Costs
- Significant implementation complexity across read, write, and synchronization layers
- Conflict resolution logic is non-trivial and must be tailored to each domain's correctness needs
- Client-side storage in browsers is non-persistent and subject to eviction policies
- Schema migration must be coordinated across potentially millions of independently-updating client installations

## Needs
- [Reconciliation](reconciliation.md): Changes made without a connection must be joined with the server's state.
- [Idempotent Operations](idempotent-operations.md): A change may be sent again when the connection returns.

## Often used together in the pages
[Idempotent Operations](idempotent-operations.md), [API Versioning](api-versioning.md), [Conflict-Free Replicated Data Type](crdt.md), [Soft Delete](soft-delete.md), [Optimistic UI Updates](optimistic-ui-updates.md), [Feature-First Organization](feature-first-organization.md)
