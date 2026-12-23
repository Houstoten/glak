# Consumer Group

Let the instances of one application share the partitions of a log such as Kafka, with one reader for each partition, so that work is divided while the order within a partition stays.

Also called: Kafka Consumer Group, Partitioned Consumers, group.id, Consumer Rebalancing

## Seen in these pages
- [Take in a stream of events and count each one once, even after crashes and resends](../ingest-events-without-double-counting.md): Workers divide the partitions of the event topic. In the PostHog example, a worker does not save a position for a partition that it has given up.

## In a real project: PostHog/posthog
A product analytics platform. Its events go through Kafka to several services.

- What it does: A shared consumer class gets the topic and the group id from the service that uses it. When partitions move, the consumer first finishes running work and saves its position, and then gives them up.
- Limits: This is a consumer class of their own for heavy load, with work that continues in the background. A simple loop that reads, works and commits needs much less code.
- The group id, the strategy that moves only some partitions, and automatic saving of read positions turned off. https://github.com/PostHog/posthog/blob/91bf421c3992/nodejs/src/common/kafka/consumer/consumer-v2.ts#L186-L208
- Why running work is finished before the partitions are given up. https://github.com/PostHog/posthog/blob/91bf421c3992/nodejs/src/common/kafka/consumer/consumer-v2.ts#L690-L701
- 2026-08-18 (pull request, merged): "The next owner of the partition resumed from the older commit and re-ran work whose side effects had already happened." Each move of partitions could send the same Slack message twice. The change makes repeats rarer but does not exclude them. https://github.com/PostHog/posthog/pull/80897

## Problem
One process cannot read a busy topic fast enough. If you start a second one without coordination, both read every message. Dividing the partitions by hand works until an instance crashes and nobody reads its part. Other applications also need all messages of the same topic, each at its own speed.

## How it works
Give all instances of one application the same group id. The broker divides the partitions of the topic between the living members, and each partition has exactly one reader in the group. When a member joins, leaves or stops answering, the partitions are divided again, which is called a rebalance. The group saves its position (the offset) for each partition, so a new owner continues from there. Another application uses another group id and receives all messages too. Messages are not removed after reading. Save the offset after the work is done.

## Fits when
- You already use Kafka or a similar log, and one instance is too slow or not safe enough
- Order matters for each customer, order or device, but not for the whole topic
- Several applications need the same stream of events

## Leave it out when
- You only need background jobs; a normal queue with competing-consumers is simpler and retries single messages
- One instance is fast enough and a short pause at restart is harmless; run one consumer, still with a group id to save its position
- Each instance needs every message, such as for a local cache; give each one its own group or no group

## Costs
- There are never more active readers than partitions. Extra instances wait
- A rebalance can pause reading, and unfinished messages are handled again by the new owner
- One popular key fills one partition, and more instances do not help

## Needs
- [Message Broker](message-broker.md): The broker keeps the messages, divides the partitions and stores the positions of the group.

## Special form of
- [Competing Consumers](competing-consumers.md): The members share the work too, but each takes whole partitions of a log instead of single messages from a queue.

## Often used together in the pages
[Backpressure](backpressure.md), [Checkpointing](checkpointing.md), [Optimistic Concurrency Control](optimistic-concurrency-control.md), [Orphan Cleanup](orphan-cleanup.md), [Reconciliation](reconciliation.md), [Sharding](sharding.md)
