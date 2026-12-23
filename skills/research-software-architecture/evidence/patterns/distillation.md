# Knowledge Distillation

Train a small student model to mimic a larger teacher model's output distribution, transferring task-specific quality into a faster, cheaper model.

Also called: Model Distillation, Knowledge Distillation, Teacher-Student Training, Soft-Target Distillation, Response Distillation, Logit Distillation

## Problem
Large foundation models deliver state-of-the-art quality but impose prohibitive serving costs: GPU memory footprint, per-token latency, and dollar cost per request scale linearly with parameter count.

## How it works
Use the teacher as a labeling oracle that produces enriched training targets rather than just correct answers, and train the student to match those targets. In response-based distillation the teacher's raw logits are softened with a temperature parameter T greater than one, flattening the output distribution to surface relative class similarities and the model's confidence structure. The student is trained on a combined loss: KL divergence against the teacher's soft targets at the same temperature, plus standard cross-entropy against hard labels weighted lower.

## Fits when
- A larger teacher model already exists and produces acceptable quality on the target task or domain
- Inference economics demand five to forty times cost reduction such as high-volume serving, edge deployment, or on-device inference
- The student must run inside a latency, memory, or power envelope the teacher cannot satisfy
- The capability being distilled such as chain-of-thought reasoning or instruction-following is emergent at scale and cannot be trained into a small model from scratch within budget

## Leave it out when
- No suitable teacher model exists at acceptable quality for the target task
- The teacher is so much larger than the student that the capacity gap prevents the student from absorbing the signal
- Inference cost is already negligible due to low serving volume or batch-only workloads
- The teacher's biases, refusals, or safety profile are unacceptable for the deployment context and would be amplified by distillation

## Costs
- The capacity gap problem causes student quality to plateau or degrade when the teacher is much larger than the student, since the student lacks the representational capacity to absorb the full signal
- Teacher biases, hallucinations, refusals, and safety failures transfer directly into the student and may be amplified during the supervised matching process
- Forward KL divergence is mode-averaging on generative tasks and produces a student that hedges across all teacher modes; switching to reverse KL requires more complex training infrastructure
- Generating teacher labels at scale is expensive in both compute and time, with the DeepSeek-R1 distillation set requiring roughly 800 thousand teacher completions and OpenAI distillation recommending hundreds to thousands of stored completions

## Instead of it
- [GGUF Quantization](gguf-quantization.md): Take it when the model is good but needs too much memory. It needs no training data.
- [Model Cascade Routing](model-cascade-routing.md): Take it when a small model already handles the easy requests and a large one can take the rest.
- [Context Caching](context-caching.md): Cache pre-computed attention KV tensors from repeated prompt prefixes so subsequent LLM requests skip redundant computation, reducing API cost and time-to-first-token latency.
- [Few-Shot Prompting](few-shot-prompting.md): Steer a language model toward desired output behavior by embedding a small number of input-output demonstration pairs directly in the prompt, enabling in-context learning without parameter updates.
- [Retrieval-Augmented Generation](rag.md): Augment large language model generation with relevant information retrieved from external knowledge sources at inference time, producing factually grounded responses without retraining the model.
- [Prompt Chaining](prompt-chaining.md): Decompose a complex task into a fixed sequence of focused LLM calls where each step processes the previous output, trading latency for accuracy, controllability, and auditability.

## Special form of
- [Fine-Tuning](fine-tuning.md): It is fine-tuning in which a larger model writes the expected answers.

## Often used together in the pages
[Agent Evaluation](agent-evaluation.md), [Dataset Tiering](dataset-tiering.md), [Fine-Tuning](fine-tuning.md), [Human-in-the-Loop (Approval Gate)](human-in-the-loop.md), [LoRA (Low-Rank Adaptation)](lora.md), [Model Cascade Routing](model-cascade-routing.md)
