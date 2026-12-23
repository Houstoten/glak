# Polyglot Persistence

Use more than one kind of data store in a system, each for the access it is good at, with one clear owner for every fact.

Also called: Multiple Data Stores, Best-Fit Storage, Mixed Database Architecture

## Seen in these pages
- [Keep all data in one relational database, or move some of it to a different kind of store](../choose-where-to-store-data.md): The choice to use different kinds of stores for different kinds of data.

## Problem
One relational database holds orders, uploaded videos, sessions, search text and millions of sensor readings. Backups take hours and large scans slow down the checkout. So the team adds a document store, a cache, a search engine and a time series database. Now one user action writes to three of them without a common transaction.

## How it works
Start with one database, and add another store only for an access pattern that you measured and that the first one serves badly. For each kind of data write down one owner, the store where it is changed. Every other place is a copy that can be built again from the owner. Then handle the missing common transaction on purpose. Copies follow through an outbox or change data capture, not through a second write in the request.

## Fits when
- Access patterns clearly differ, such as transactions, large files, full-text search and scans over months of events
- A measured limit of the current store remains after indexes, partitions and better queries
- A team is responsible for running the added store, or a managed service covers it

## Leave it out when
- The current database has a suitable feature, such as JSON columns, text search or partitions, and the load is moderate
- The data must change together with other data; keep it in the same database and transaction
- A small team would run several databases itself; the operating work is larger than the gain
- The reason is only that services should be independent; use database-per-service, which can use one product everywhere

## Costs
- Data in different stores is inconsistent for some time, and the application must handle that
- A restore to one moment is not possible across stores without extra design

## Instead of it
- [Search Index](search-index.md): Only text search is missing.

## Often used together in the pages
[Cache-Aside](cache-aside.md), [Change Data Capture (CDC)](change-data-capture.md), [Read Replica](read-replica.md), [Reconciliation](reconciliation.md), [Search Index](search-index.md), [Outbox Pattern](outbox.md)
