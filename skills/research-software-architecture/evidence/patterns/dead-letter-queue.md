# Dead Letter Queue

Isolate undeliverable or unprocessable messages into a secondary queue so the primary processing pipeline continues unblocked while failed messages await investigation and remediation.

Also called: Dead Letter Channel, DLQ, Dead Letter Topic, Poison Message Queue

## Problem
In distributed messaging systems, messages inevitably fail to be delivered or processed. Failures arise from malformed payloads, expired time-to-live windows, exceeded retry thresholds, unavailable downstream services, or schema mismatches between producers and consumers.

## How it works
Introduce a secondary queue (or topic) alongside the primary message queue. The messaging infrastructure or application logic monitors delivery and processing attempts, and when a configurable failure threshold is reached, automatically diverts the problematic message to the dead letter queue instead of continuing retries or discarding it. The mechanism proceeds through five stages. First, the consumer receives a message from the source queue and attempts normal processing. Second, if processing fails through exception, timeout, or rejection, the message receive count is incremented.

## Fits when
- Processing high volumes of asynchronous messages where individual failures are expected and should not block the pipeline
- Services calling external or third-party APIs where transient failures such as network timeouts and rate limits are common
- Systems where data loss is unacceptable and every failed message must be preserved for eventual reprocessing
- Event-driven microservice architectures using message brokers such as Kafka, RabbitMQ, SQS, or Azure Service Bus

## Leave it out when
- Systems requiring indefinite retry with no failure threshold where a consumer must wait for a dependent process to become available and retry until success
- FIFO queues where strict message ordering is semantically critical and cannot tolerate gaps in the processing sequence
- Simple low-volume applications where the overhead of DLQ infrastructure and monitoring outweighs the resilience benefits it provides
- Scenarios where no operational procedures exist to investigate and remediate DLQ messages because an unmonitored DLQ becomes a data graveyard

## Costs
- DLQ messages do not self-resolve and require active monitoring, investigation, and manual or scripted remediation procedures to be effective
- Introduces additional queues, monitoring dashboards, alerting rules, and reprocessing pipelines that must be maintained alongside the primary messaging infrastructure
- Messages may sit in the DLQ for extended periods, and by the time they are reprocessed the system state may have changed, making simple replay semantically incorrect
- In FIFO queue systems, diverting messages to a DLQ breaks strict ordering guarantees because subsequent messages continue processing while the failed message is set aside
