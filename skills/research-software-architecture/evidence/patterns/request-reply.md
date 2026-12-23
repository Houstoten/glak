# Request-Reply

Get an answer through a message broker by sending a request with a reply address and an id, and matching the reply to the request by that id.

Also called: Request-Response over Messaging, RPC over a Message Queue, Correlation Identifier, Reply Queue, Return Address

## In a real project: openstack/nova
The part of OpenStack that creates and manages virtual machines. Its services talk through a message queue.

- What it does: To place a virtual machine, one service sends a request to the scheduler and waits for the chosen hosts. The library function "call" waits for a reply, and "cast" sends without one. Updates that need no answer use cast.
- Limits: The messaging library hides the reply address and the matching by id, so this code shows only the call and its time limits.
- A request that needs the answer, with two time limits, and below it a message to all schedulers that expects no reply. https://github.com/openstack/nova/blob/f965b100c43f/nova/scheduler/rpcapi.py#L157-L165
- 2018-11-20 (commit): "This can clobber the scheduler and placement while the initial scheduler worker is still trying to process the beefy request" A timeout does not mean that the work stopped. Repeated requests added load while the first one was still running. The change removed the repeats and uses a signal that the worker is alive, with a long final limit. https://github.com/openstack/nova/commit/5af632e9cab6
- 2022-06-18 (commit): "As rpc cast are asynchronous, so doesn't return anything." Code returned the result of a message without a reply. Keep the two kinds of message clearly apart. https://github.com/openstack/nova/commit/7824471b790a

## Problem
Messages go one way. Sometimes the sender needs a result, for example which server should run a job. The receiver may run in several copies, sit behind a firewall or be addressed only through the broker, so a direct HTTP call is not possible or not wanted. Replies can come late, in another order, twice or never.

## How it works
The requester creates a unique id and sends the request to the queue of the service, with the address where it waits for replies. Any free worker takes the request, does the work and sends one reply to that address with the same id, also when the work failed. The requester keeps a table of open requests. It gives a reply to the waiting caller by its id and ignores ids that it does not know. Every request has a deadline. When it passes, the requester stops waiting, but it does not know whether the work was done. So a request that is sent again must be safe to repeat.

## Fits when
- The system already uses a broker, and a few calls need an answer within seconds
- Workers cannot accept incoming connections, such as agents in a private network

## Leave it out when
- The service can be reached directly; use a plain HTTP or grpc call
- The sender does not need the result; send a message or event and continue
- The work takes minutes; use task-queues with a job state, or durable-execution

## Costs
- The requester still depends on the replier in time, so the two are not independent
- Timeouts, late replies and unknown results must be handled
- Harder to follow and to debug than one HTTP request

## Instead of it
- [gRPC](grpc.md): Take it when the caller can reach the service directly. It needs no broker and has deadlines built in.
- [Publish-Subscribe](publish-subscribe.md): Take it when the sender only reports that something happened and needs no answer.
- [REST](rest.md): Define a uniform, stateless, resource-oriented interface over HTTP so that distributed components communicate via self-descriptive messages without coupling to each other's internals.
