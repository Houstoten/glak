# Continuous Batching

When a model makes its output step by step, choose the group of requests again before every step, so that finished ones leave and waiting ones join at once.

Also called: Iteration-Level Scheduling, In-Flight Batching, Rolling Batch

## Seen in these pages
- [Run models on your own or rented GPUs](../run-models-on-your-own-gpus.md): Lets the GPU work on several requests together. Serving programs for language models add and remove requests while others are still running.

## In a real project: vllm-project/vllm
vLLM, a widely used program that serves language models on GPUs.

- What it does: Before every run of the model, a scheduler decides again how many tokens each request may process. Running requests come first, then waiting ones fill the space that is left.
- Limits: It admits more requests than the memory can hold in the worst case. When memory is short, a running request is stopped and calculated again later, which costs time. The scheduler has grown to more than 4,000 lines, so do not copy it for a small project.
- The whole idea in one comment. There are no separate phases for reading the input and writing the answer. https://github.com/vllm-project/vllm/blob/9442ac369402/vllm/v1/core/sched/scheduler.py#L801-L811
- Answers that have begun go on before new ones start, up to a token limit for each run. https://github.com/vllm-project/vllm/blob/9442ac369402/vllm/v1/core/sched/scheduler.py#L872-L874
- What happens when memory runs out. The request with the lowest priority, or else the last one, gives its memory back. https://github.com/vllm-project/vllm/blob/9442ac369402/vllm/v1/core/sched/scheduler.py#L1006-L1015
- 2024-03-01 (issue): "it will first prioritize decoding requests, and then pick prompting request" Long inputs used to stop everybody's answers. The plan was to cut them into parts and run these together with the answers. https://github.com/vllm-project/vllm/issues/3130

## In a real project: ggml-org/llama.cpp
llama.cpp, a program that runs language models on ordinary computers, with a small server included.

- What it does: A fixed number of places, called slots. New inputs may join a run that already contains answers of other slots. This is on by default.
- Limits: The number of slots is set at the start. More users than slots must wait.
- The whole choice in one line. Without the setting, new inputs wait until no answer is being written. https://github.com/ggml-org/llama.cpp/blob/830f776cda55/tools/server/server-context.cpp#L4336-L4342
- The options for the number of slots and for turning the behaviour off. https://github.com/ggml-org/llama.cpp/blob/830f776cda55/tools/server/README.md#L183-L184
- 2024-03-22 (pull request, merged): "server : enable continuous batching by default" It began as an option in 2023 and became the default after some months of use. https://github.com/ggml-org/llama.cpp/pull/6231
- 2024-07-13 (issue): "Unless there's really no good reason _not_ to have it enabled." A user found that it could no longer be turned off. An option for this exists again, which helps when you compare results or look for a fault. https://github.com/ggml-org/llama.cpp/issues/8464

## Problem
A language model writes one token (a piece of a word) in each run, and a run for many texts often takes little longer than a run for one. Texts should therefore share runs. With a fixed group, the group ends only when its longest text ends.

## How it works
Keep one list of running requests and one of waiting requests. Before each run of the model, remove those that are finished or cancelled, then take waiting ones in order while a place and memory are free. Run the model once for all, give each request its new token, and repeat. Memory is the real limit: each running text keeps working data, called the KV cache, that grows with every token. Either reserve the longest possible size, or admit more and pause a request when memory runs out, then calculate it again later. Split long inputs over several runs, so that they do not stop the others.

## Fits when
- Several users share a model that makes its output in many steps, such as a language model
- Lengths of input and output differ a lot

## Leave it out when
- You use a serving program such as vLLM or the llama.cpp server. It does this already; send single requests in parallel and set the limits
- The model answers in one run, as for labels, embeddings or most image checks. A group that closes after a few milliseconds is simpler
- Only one request runs at a time, for example in a desktop program. There is nothing to combine
- You call a model through an API. The provider does this out of your sight

## Costs
- The time between two tokens now depends on what other users send
- The model code must handle texts of different length and age in one run, and memory needs careful accounting
- One error or crash in a run hits all requests that share it

## Instead of it
- [Request Batching](request-batching.md): That pattern sends a closed group in one call, and all end together. It fits lookups and models that answer in one run.

## Needs
- [Bounded Queue](bounded-queue.md): Requests that do not fit must wait somewhere, and this list needs a limit.

## Often used together in the pages
[GGUF Quantization](gguf-quantization.md), [Autoscaling](autoscaling.md), [Bounded Queue](bounded-queue.md), [Fair Queuing](fair-queuing.md), [Load Shedding](load-shedding.md), [Scale to Zero](scale-to-zero.md)
