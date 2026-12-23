# SLO-Based Alerting

Agree how reliable a service must be for its users, and wake somebody only when failures use up the allowed amount too quickly.

Also called: Service Level Objective, SLO and SLI, Error Budget, Burn Rate Alert, Alert on Symptoms

## Seen in these pages
- [Decide what to log, measure and raise an alarm for](../decide-what-to-log-measure-and-alert-on.md): Agrees with the product owner how many failures are acceptable, and pages only when they are used up too fast.

## In a real project: kubernetes-monitoring/kubernetes-mixin
A shared set of alerts and dashboards for watching Kubernetes with Prometheus.

- What it does: The Kubernetes API has a target of 99 percent over 30 days. Four rules compare how fast the error budget is used, each in a long and a short time window. Fast use is critical and slow use is a warning.
- Limits: The target is a default for all clusters. A team should set its own, and the comment warns against changing the windows without understanding them.
- The target and the four pairs of windows with their limits. https://github.com/kubernetes-monitoring/kubernetes-mixin/blob/1fa0a469b5a4/config.libsonnet#L18-L32
- One rule is made for each pair. Both windows must be over the limit. https://github.com/kubernetes-monitoring/kubernetes-mixin/blob/1fa0a469b5a4/alerts/kube_apiserver.libsonnet#L48-L79
- 2020-06-25 (commit): "that only warns or pages if availability overall cannot be guaranteed anymore" Two older alerts with fixed limits for errors and response time were removed. The one for response time had fired without need for many people. https://github.com/kubernetes-monitoring/kubernetes-mixin/commit/b61639357a8d

## Problem
Alerts fire for a busy processor, one failed request or a short pause. Most need no action, so people stop reading them, and then miss the real one. Nobody has agreed how good the service must be, so every error seems equally urgent.

## How it works
Choose a measure of what users feel, called a service level indicator (SLI), such as the share of requests answered without error in under half a second. Set a target for it, the service level objective (SLO), for example 99.9 percent over 30 days. The rest, 0.1 percent, is the error budget, the amount of failure you accept. The burn rate says how fast the budget is used. At a rate of 1 it lasts exactly the whole period. Call a person when the burn is fast, and open a ticket when it is slow but steady. Each alert looks at a long and a short time window.

## Fits when
- A service has steady traffic and somebody is on call for it
- The team gets many alerts that need no action
- Product and engineering argue about reliability against new features

## Leave it out when
- A small service or little traffic. First use an outside check of the address and one alert when the error rate stays high for some minutes
- One single failure already matters, such as a missed payment run; alert on that event
- You have no numbers yet; begin with metrics-collection

## Costs
- It needs good metrics, and an agreement between product and engineering
- With little traffic one failed request looks like a disaster
- The rules are harder to explain than a simple limit

## Needs
- [Metrics Collection](metrics-collection.md): The rules need the share of good requests over hours and days.

## Often used together in the pages
[Correlation ID Propagation](correlation-id-propagation.md), [Distributed Tracing](distributed-tracing.md), [Audit Log](audit-log.md), [Centralized Logging](centralized-logging.md), [Health Check](health-check.md), [Metrics Collection](metrics-collection.md)
