# Publish-Subscribe

Decouple event producers from consumers by routing messages through a broker that fans out each published message to all interested subscribers asynchronously.

Also called: Pub/Sub, Publisher-Subscriber, Pub-Sub Messaging, Fan-Out Messaging

## Problem
In distributed and cloud-based systems, components need to announce events to multiple consumers as they occur. Direct point-to-point messaging forces every sender to maintain awareness of all receivers, creating tight coupling that prevents independent scaling and deployment.

## How it works
Introduce an asynchronous messaging subsystem — a message broker or event bus — between publishers and subscribers. Publishers emit messages to named topics or channels using a standardized message format without any knowledge of which subscribers exist or how many are listening. Subscribers register interest in specific topics and receive copies of all matching messages delivered to individual output channels.

## Fits when
- Broadcasting events to a significant or dynamically changing number of consumers
- Integrating systems across different platforms, programming languages, or communication protocols
- Consumers do not require real-time synchronous responses from the producer
- Systems designed to support eventual consistency models for their data

## Leave it out when
- Application has only a few consumers needing significantly different data from the producer
- Near real-time synchronous interaction between producer and consumer is required
- Simple monolithic applications with in-process notification needs where Observer pattern suffices
- Message ordering must be strictly guaranteed across all consumers without partitioning

## Costs
- No guaranteed message ordering unless partitioned or FIFO topics are used
- Delivery guarantees vary by broker from at-most-once to exactly-once adding design complexity
- Eventual consistency between publish and consume with potential data staleness
- Debugging difficulty due to asynchronous event chains that are hard to trace end-to-end
