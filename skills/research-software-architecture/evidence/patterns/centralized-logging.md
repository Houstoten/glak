# Centralized Logging

Send the logs of every process to one searchable store, so that people can follow a problem without logging in to servers.

Also called: Log Aggregation, Log Shipping, ELK Stack, Log Collector, Logs in One Place

## Seen in these pages
- [Decide what to log, measure and raise an alarm for](../decide-what-to-log-measure-and-alert-on.md): Sends the logs of all processes to one place that can be searched, with a storage time and limited access.
- [Trace a request across services](../trace-a-request-across-services.md): Is the simple first step. Put a request id in every line and search all services by it.

## In a real project: alphagov/forms-deploy
The infrastructure code of GOV.UK Forms, a service for making online government forms.

- What it does: Containers write to the AWS log service, which keeps the lines for 30 days. A subscription also sends them through a shared stream to Splunk, the search system of the security team.
- Limits: There are two stores with two purposes. A small team needs only the first.
- The storage time of 30 days and the forwarding of all lines, set in the shared module for every service. https://github.com/alphagov/forms-deploy/blob/f1fd3ad78e63/infra/modules/ecs-service/logging.tf#L1-L32
- The platform collects the container's output. The application does not know the log store. https://github.com/alphagov/forms-deploy/blob/f1fd3ad78e63/infra/modules/ecs-service/ecs.tf#L102-L109
- 2025-03-28 (commit): "so that we don't have to worry about them taking up space in Splunk" Warnings from one library filled the store. They could not be stopped in the application easily, so they were dropped on the way. https://github.com/alphagov/forms-deploy/commit/d4fe2c9654bd
- 2025-11-06 (commit): "they have setup pipelines that filter logs based on the name of log groups" The central team sorts logs by name, so all services had to follow one naming rule. Agree on names early. https://github.com/alphagov/forms-deploy/commit/865e4f814da6

## Problem
Each server and container writes its own log. To understand one error, somebody opens many machines and compares times by hand. When a container is replaced, its log is gone, often together with the reason why it stopped.

## How it works
The application writes each event as one line to standard output and does not care where it goes. The platform, or a small collector program on each machine, reads these lines, adds the service, environment and copy name, and sends them on. A central store keeps them for a set time and makes them searchable. Write lines as JSON with the same field names in all services, so that one search finds all lines of a request, a user or an error. Common stores are the log service of the cloud provider, Elasticsearch or OpenSearch, Grafana Loki, Splunk and Datadog.

## Fits when
- The application runs on more than one machine, or in containers that are replaced
- Several services take part in one user action
- Rules require that logs are kept and protected

## Leave it out when
- One application runs on a platform with a built-in log view. Use that view and set the storage time first
- You only need numbers over time, such as the error rate; use metrics-collection
- You need a complete legal record of who did what; use audit-log, because ordinary logs may be dropped

## Costs
- The bill grows with traffic, and one noisy message can double it
- The store becomes a sensitive place, because it holds data from every system
- Lines arrive late or are lost when the collector or network has a problem

## Often used together in the pages
[Correlation ID Propagation](correlation-id-propagation.md), [Distributed Tracing](distributed-tracing.md), [Metrics Collection](metrics-collection.md), [OpenTelemetry Instrumentation](opentelemetry.md), [Structured Logging](structured-logging.md), [Trace Sampling](trace-sampling.md)
