# GGUF Quantization

Package an LLM as a single quantized binary file consumable by llama.cpp-class runtimes so it fits on CPU, Apple Silicon, and consumer GPUs without losing meaningful quality.

Also called: GGUF, GGML Quantization, k-quants, llama.cpp Quantization, Local LLM Quantization

## Seen in these pages
- [Run models on your own or rented GPUs](../run-models-on-your-own-gpus.md): One way to store the numbers of a model with less precision, so that it fits into less memory. Test the quality again afterwards.

## In a real project: acon96/home-llm
Home LLM, a Home Assistant integration that controls a house with a local language model. The project also trains its own small models.

- What it does: A script converts each trained model to a GGUF file and makes eight smaller versions, from about 8 to 3 bits per weight. The integration then downloads the version the user has chosen.
- Limits: The script does not measure how much quality each version loses. Test the small versions on your own task before you choose.
- The versions that are made from one model. https://github.com/acon96/home-llm/blob/83531a95fc4b/scripts/convert_and_quantize.sh#L41-L51
- If the wanted version does not exist, the error lists the versions that do. https://github.com/acon96/home-llm/blob/83531a95fc4b/custom_components/llama_conversation/utils.py#L261-L270
- 2025-12-13 (commit): "add imatrix quants and k8s training job" An importance matrix records which weights matter most on sample text, to lose less quality. The commit gives no measured result. https://github.com/acon96/home-llm/commit/edc09c40e7bc

## Problem
Large language models in their training precision (FP16 or BF16) demand tens to hundreds of gigabytes of memory and datacenter-class GPU interconnects, locking inference into the cloud. A 13B model in FP16 already overflows a 16 GB laptop, and 70B-class models need more than 140 GB for the weights alone.

## How it works
Store the model as a single binary file with a versioned header, a key-value metadata block describing architecture and tokenizer vocabulary, and a stream of named tensors whose dtype is one of the GGUF quantization codes. Compress each tensor with the k-quant scheme: split weights into superblocks of 256, divide each superblock into sub-blocks of 16 or 32 with their own quantization scale, then store a meta-scale per superblock that itself quantizes those sub-block scales, which is how a 4-bit format preserves enough dynamic range to stay close to FP16 perplexity.

## Fits when
- Inference must ship to user laptops, desktops, edge devices, or air-gapped environments where cloud APIs are not an option
- Target hardware is CPU, Apple Silicon, or a consumer GPU with insufficient VRAM for the model in its native FP16 precision
- A single portable artifact bundling weights, tokenizer, and architecture is required so the deployment unit is one file
- Building developer-facing tools, local copilots, offline chat clients, or coding agents that must work without network access

## Leave it out when
- Serving high-throughput multi-tenant traffic on dedicated NVIDIA GPUs where AWQ or GPTQ with Marlin or TensorRT-LLM kernels deliver higher tokens per second
- The application needs dynamic LoRA hot-swapping across many adapters on a shared base model where vLLM-style serving is a better fit
- Output quality is non-negotiable and the model is small enough to run in FP16 without memory pressure
- Real-time latency budgets where the disk I/O of memory-mapping a large model dominates response time

## Costs
- On a high-end NVIDIA GPU, GPTQ-Marlin and AWQ-Marlin kernels outperform GGUF in tokens per second by a meaningful margin, so GGUF is rarely the right choice for pure-GPU multi-tenant serving
- Aggressive low-bit modes such as Q2_K, IQ1_S, and IQ2_XS noticeably degrade output quality with measurable perplexity jumps and visible reasoning failures on harder tasks
- Quantization is one-shot and post-training with no recovery training pass, so the only quality knobs are choosing a larger quant type, supplying an importance matrix, or overriding individual tensor types
- Windows imposes a four-gigabyte limit on executable size which breaks llamafile bundling for larger models and forces a separate model file

## Instead of it
- [Knowledge Distillation](distillation.md): Take it when even a compressed model is too large or slow, and you can train a smaller one.
- [Model Gateway (LLM Gateway)](model-gateway.md): Take it when you do not have to run the model yourself and can call a hosted one.
- [Context Caching](context-caching.md): Cache pre-computed attention KV tensors from repeated prompt prefixes so subsequent LLM requests skip redundant computation, reducing API cost and time-to-first-token latency.

## Often used together in the pages
[Continuous Batching](continuous-batching.md), [Autoscaling](autoscaling.md), [Bounded Queue](bounded-queue.md), [Fair Queuing](fair-queuing.md), [Load Shedding](load-shedding.md), [Scale to Zero](scale-to-zero.md)
