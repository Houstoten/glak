# Load Shedding

Reject excess work early and cheaply when a server nears its capacity, so the work it accepts still finishes in time to be useful.

Also called: Overload Protection, Admission Control, Prioritized Load Shedding

## Seen in these pages
- [Run models on your own or rented GPUs](../run-models-on-your-own-gpus.md): Refuses new requests early and clearly when the limit is reached, so that the caller can retry later or elsewhere.
- [Shed load under pressure](../shed-load-under-pressure.md): Refuses work at the door when a measured limit (concurrency, bytes or queue age) is reached. Refuses new, optional work before work that is critical or already partly done.

## Problem
A server given more work than it can do does not simply answer the first part and ignore the rest. All requests slow down together. Once latency passes the clients' timeout, the server spends its capacity on answers nobody is waiting for, clients retry, and the offered load grows.

## How it works
Put an admission check in front of the expensive work. Compare a local signal of saturation, such as requests in flight, time spent in the queue or CPU use, with a limit found by load testing. Below the limit, accept. Above it, answer at once with a specific overload error that costs far less than the work. Shed the least important requests first by giving each class its own ceiling, and set the class once, near the edge. Keep queues short, limit how long a request may wait in them, and drop requests whose deadline has passed.

## Fits when
- Request-serving systems whose callers cannot be slowed down directly
- Services with traffic of mixed importance, such as checkout next to crawlers and batch exports
- Shared services where a retry storm or the loss of a zone can push load past capacity

## Leave it out when
- The producer can wait and nothing may be lost; use backpressure or a durable queue
- The aim is to enforce a contract or stop one abusive client; use rate-limiting
- A dependency is failing rather than this server being full; use circuit-breaker in the caller
- As a substitute for capacity; regular shedding means the service is too small or the limit is wrong

## Costs
- Some valid requests fail by design, and a badly chosen limit rejects work the server could have done
- Low-priority work can starve during long overload
- Limits need new load tests when code, hardware or traffic mix changes
- Shedding can keep CPU below the autoscaling target and so prevent the scaling that would end the overload

## Instead of it
- [Rate Limiting](rate-limiting.md): Each caller gets a known share.
- [Backpressure](backpressure.md): Let a slower consumer limit how fast its producer sends, so work in progress stays within a fixed bound instead of piling up in buffers.
- [Voice Stealing](voice-stealing.md): Play at most a fixed number of sounds at once.
- [Autoscaling](autoscaling.md): Let a program compare the measured load with a target for each copy of a service, and add or remove copies between a fixed minimum and maximum.

## Often used together in the pages
[Autoscaling](autoscaling.md), [Bounded Queue](bounded-queue.md), [Fair Queuing](fair-queuing.md), [Continuous Batching](continuous-batching.md), [GGUF Quantization](gguf-quantization.md), [Scale to Zero](scale-to-zero.md)
