# Scale to Zero

Stop the last copy of a service or worker after a quiet time, and start it again when the next request or job arrives, without losing that request.

Also called: Scale-to-Zero, Wake on Request, Idle Shutdown, Scale from Zero

## Seen in these pages
- [Choose where to run an application: one server, managed platform, Kubernetes or functions](../choose-where-to-run-an-application.md): Explains what the choice of functions gives and costs, which is no idle cost and a slower first request.
- [Run models on your own or rented GPUs](../run-models-on-your-own-gpus.md): Stops the last model server after a quiet time, if the measured cold start fits the users.

## In a real project: knative/serving
Knative Serving, a system on Kubernetes that runs web services and stops them when nobody uses them.

- What it does: A shared gateway, called the activator, holds requests while a service has no copy. Stopping at zero is on by default.
- Limits: The default protects the switch, not the user's patience. The first request still waits for the full start. The gateway and the scaler run all the time, which is too much for one small service.
- The last copy stops only after the service was quiet long enough and the gateway has been in the path for a set time. https://github.com/knative/serving/blob/603bfcc03e54/pkg/reconciler/autoscaling/kpa/scaler.go#L181-L194
- The scaler does not assume that requests already go to the gateway. It sends a test request to find out. https://github.com/knative/serving/blob/603bfcc03e54/pkg/reconciler/autoscaling/kpa/scaler.go#L242-L247
- A separate setting keeps the last copy longer when its start is expensive. https://github.com/knative/serving/blob/603bfcc03e54/config/core/configmaps/autoscaler.yaml#L156-L164
- 2022-11-23 (pull request, merged): "This probe was inadvertently passed to the user container which was preventing scale to 0." With one setting, test requests from the system itself reached the service, and it never stopped. Check that a quiet service really goes to zero. https://github.com/knative/serving/pull/13501

## In a real project: kserve/kserve
KServe, a system for serving models on Kubernetes, which can use Knative below it.

- What it does: The opposite default. One copy of each model stays on, and the owner must ask for zero.
- Limits: An idle model costs money all day until somebody changes the setting. We found no explanation of the choice in the pull request beyond what it does.
- Zero is a choice for each service, not the starting point. https://github.com/kserve/kserve/blob/cff110d05552/pkg/apis/serving/v1beta1/component.go#L83-L85
- A missing value and a zero are kept apart, so that nobody gets zero by accident. https://github.com/kserve/kserve/blob/cff110d05552/pkg/apis/serving/v1beta1/component.go#L392-L395
- 2020-02-01 (pull request, merged): "Users can still force it to scale from zero by setting the minReplicas to 0." The default was changed to one copy, and zero stayed possible for those who want it. https://github.com/kserve/kserve/pull/655
- 2020-12-11 (issue): "scale to zero would be triggered and the inferenceservice pod will be deleted before ready" A new GPU machine needed longer than the limit of two minutes, so the service was stopped while it was still starting. The limit must be longer than the slowest start. https://github.com/kserve/kserve/issues/1247

## Problem
Many services are used for a few minutes a day: test systems, internal tools, a service for each customer, night jobs, rarely used models. One waiting copy of each costs almost as much as a busy one, and a machine with a graphics card costs a lot.

## How it works
Keep a small part that is always on and sees demand while the service is off. For a web service this is a gateway that holds the request. For a worker it is the queue and a program that looks at its length. When demand appears, it orders one start, lets a limited number of requests wait for the same start until a time limit, and passes them on when the service reports ready. When no work is running or waiting for a set time, it first turns new requests to the waiting place and only then stops the last copy.

## Fits when
- Use is rare or has long quiet times, and an idle copy costs real money
- The measured cold start fits the callers: a job that may wait, a test system, an internal tool
- State is kept outside the process, in a database, a queue or files on other storage

## Leave it out when
- People wait and the cold start is longer than their patience. Keep one copy, or stop only in known quiet hours
- Requests arrive more often than the quiet time, so the service never stops. You get the extra parts without the saving
- The service holds long connections, runs timers or listens to other systems by itself. Nothing would wake it
- Several small services fit on one cheap machine. Then an idle copy costs almost nothing

## Costs
- The first request is slow, and it can fail if no machine is free at that moment
- Memory, local caches and open connections are gone after each stop
- Faults in the start appear in front of a user, long after the release that caused them

## Instead of it
- [Lazy Activation](lazy-activation.md): If only one part of a program is rarely used, start that part late and keep the program on.
- [Serverless](serverless.md): A function platform does the starting, waiting and stopping for you, if your work fits its limits.

## Needs
- [Health Check](health-check.md): Waiting requests may go to the new copy only when it is ready.

## Special form of
- [Autoscaling](autoscaling.md): It is autoscaling with a minimum of zero. The new part is a signal and a waiting place outside the stopped service.

## Often used together in the pages
[Task Queues](task-queues.md), [Connection Pooling](connection-pooling.md), [Serverless](serverless.md), [Twelve-Factor Config](twelve-factor-config.md), [Content Delivery Network (CDN)](cdn.md), [Horizontal Scaling](horizontal-scaling.md)
