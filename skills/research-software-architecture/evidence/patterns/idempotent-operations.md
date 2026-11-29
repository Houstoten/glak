# Idempotent Operations

Ensure an operation produces the same result regardless of how many times it executes, enabling safe retries and duplicate message handling in distributed systems.

Also called: Idempotency Key, Safe Retry, Deduplication Key, Idempotent Consumer, Idempotent Receiver, Idempotency Key Pattern

## Problem
In distributed systems, communication between services is inherently unreliable.

## How it works
Design operations so that executing them multiple times with the same input produces the same outcome as executing them once. Several complementary mechanisms achieve this. First, clients generate a unique idempotency key (typically a UUID v4) for each logical operation and include it with every request attempt. The server stores these keys alongside cached responses and checks incoming requests against previously processed keys; if a match is found, the server returns the stored response without re-executing the operation.

## Fits when
- Payment processing and financial transactions where duplicate charges are unacceptable
- Any API endpoint using POST or PATCH that creates or modifies resources
- Message consumers receiving from brokers with at-least-once delivery such as Kafka, RabbitMQ, or SQS
- Webhook receivers that must handle retries from external providers

## Leave it out when
- Read-only operations (GET, HEAD, OPTIONS) that are already inherently idempotent and safe
- Truly single-instance synchronous systems with no retry logic and no message brokers
- Operations where duplicate execution is acceptable or harmless such as logging or analytics ingestion with downstream deduplication
- When the overhead of deduplication storage exceeds the cost of occasional duplicates

## Costs
- Tracking processed request IDs, cached responses, and fingerprints requires persistent storage accessible by all service instances
- Every request must check for duplicates before processing, adding a lookup step that increases latency
- Some operations such as incrementing counters or appending to lists are inherently non-idempotent and require restructuring to use absolute values or conditional writes
- Clients must generate and manage idempotency keys correctly because reusing keys across different logical operations causes incorrect behavior
