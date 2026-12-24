# Fair Queuing

Share scarce capacity between clients by queuing each one separately and serving the queues in turn, so a busy client mostly delays itself.

Also called: Fair Scheduling, Flow Queuing, Deficit Round Robin, Noisy Neighbor Protection

## Seen in these pages
- [Run models on your own or rented GPUs](../run-models-on-your-own-gpus.md): Gives each customer a fair share of the GPU, so that one large order does not block the others.
- [Shed load under pressure](../shed-load-under-pressure.md): Shares a class's capacity between clients, so a noisy client mostly delays itself. Needed when one customer can fill the queue for all others.

## Problem
In one shared first-in, first-out queue, capacity goes to whoever sends the most. A client in a tight loop, or one tenant importing a million rows, puts thousands of items ahead of everyone else. Quiet clients then see long waits or rejections although they changed nothing. A larger queue makes their wait longer.

## How it works
Name the flow each item belongs to, such as a tenant, user or API key, using an identity the caller cannot invent. Keep a separate bounded queue for each flow and take work from the flows that have items in turn. Charge each item its cost, not a flat one, so that a flow with large items gets fewer of them. Deficit round robin does this cheaply: each turn adds a fixed credit, and a flow may dispatch while its credit covers the next item. A flow whose queue empties loses its unused credit. An idle flow's share goes to the others at once.

## Fits when
- Tenants or users share workers, a database or an API, and one can create a backlog for the rest

## Leave it out when
- Queues are almost always empty; the order does not matter, so a bounded-queue is enough
- One known client causes trouble, or a contract sets the limit; use rate-limiting
- Some work must always get through, such as health or control traffic; reserve capacity with bulkhead

## Costs
- Does not reduce total load; when every client is busy, all of them wait and shedding is still needed
- A caller that can create many identities gets many shares

## Instead of it
- [Rate Limiting](rate-limiting.md): Control the frequency of client requests to a service within a time window, protecting infrastructure from overload, abuse, and resource exhaustion while ensuring fair access across consumers.
- [Priority Queue](priority-queue.md): Start urgent queued work before less urgent work, while keeping a limit on how long the less urgent work can wait.

## Often used together in the pages
[Autoscaling](autoscaling.md), [Bounded Queue](bounded-queue.md), [Load Shedding](load-shedding.md), [Continuous Batching](continuous-batching.md), [GGUF Quantization](gguf-quantization.md), [Scale to Zero](scale-to-zero.md)
