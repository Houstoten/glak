# LoRA (Low-Rank Adaptation)

Adapt a large model by training small extra matrices while its own weights stay fixed, so that training needs less memory and each variant is a small file.

Also called: LoRA, Low-Rank Adaptation, QLoRA, LoRA Adapter, Adapter Weights, Adapter Fine-Tuning

## Seen in these pages
- [Choose a ready-made model, adapt an open one, or train your own](../choose-a-model-or-train-your-own.md): Trains a small addition instead of the whole model. This is the cheaper first try at fine-tuning.

## In a real project: invoke-ai/InvokeAI
InvokeAI, an application that makes images with open models on the user's own computer.

- What it does: Users add styles as small LoRA files on top of one large image model. For each run the program adds the chosen files with a weight, and afterwards restores the original model.
- Limits: This shows the use of adapters and not their training. A server for language models would normally use the adapter support of its serving software.
- Two ways to apply an adapter. Changing the weights is faster. Keeping it beside them is used for compressed models or when memory is short. https://github.com/invoke-ai/InvokeAI/blob/8adf6f21b26d/invokeai/backend/patches/layer_patcher.py#L229-L240
- If a part of the adapter does not fit the model, the program writes a warning and skips that part. A wrong base model can therefore look like a weak adapter. https://github.com/invoke-ai/InvokeAI/blob/8adf6f21b26d/invokeai/backend/patches/layer_patcher.py#L217-L227
- 2026-10-12 (pull request, merged): "The Z-Image probe claimed them, so they installed as Z-Image LoRAs." Adapters for one base model were taken for adapters of another. Record the base model with each adapter, and refuse a file that does not fit. https://github.com/invoke-ai/InvokeAI/pull/9823
- 2026-05-29 (pull request, merged): "LoRA application has two paths" Adding an adapter directly to weights in a compressed number format crashed. Such layers now keep the adapter beside the weights. https://github.com/invoke-ai/InvokeAI/pull/9246

## Problem
Full fine-tuning changes every weight. It needs memory for gradients and optimizer state of the whole model, and each result is a full copy. Ten customers or styles then mean ten copies of a large model to store, load and serve.

## How it works
Freeze the base model. Next to chosen layers add two narrow matrices, A and B, whose product has the shape of the layer's weights. Only A and B are trained. Their inner size, the rank, sets how much can be learned and how big the file is. The result, called an adapter, works only with the base model it was trained on. For use, either merge it into a copy of the weights, so there is no extra work per request, or keep it apart and choose one per request, so many variants share one loaded base model. QLoRA does the same training on a base model stored with 4 bits per number, to save more memory.

## Fits when
- You have decided to fine-tune an open model, and memory or cost is limited
- Many variants of one model are needed, for example per customer, task or image style

## Leave it out when
- Instructions, a few examples or retrieval of documents are not yet tried and measured. They need no training
- The model lacks facts that change; use rag
- You use a closed model over an API. Use the provider's own fine-tuning, if it offers one
- The model must learn a new language or a large new field. Consider full or continued training

## Costs
- An adapter must be trained again for a new base model
- It can learn less than full training when the task is far from what the model knows
- Serving many adapters needs a server that supports it, with limits on rank and number

## Instead of it
- [Few-Shot Prompting](few-shot-prompting.md): Try examples in the prompt first. They need no training and work with any model.
- [Retrieval-Augmented Generation](rag.md): Take it when the model lacks facts, above all facts that change.

## Special form of
- [Fine-Tuning](fine-tuning.md): It is one way to do fine-tuning. Read that page for the decision, the data and the evaluation.

## Often used together in the pages
[Agent Evaluation](agent-evaluation.md), [Dataset Tiering](dataset-tiering.md), [Knowledge Distillation](distillation.md), [Fine-Tuning](fine-tuning.md), [Human-in-the-Loop (Approval Gate)](human-in-the-loop.md), [Model Cascade Routing](model-cascade-routing.md)
