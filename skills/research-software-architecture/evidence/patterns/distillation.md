# Knowledge Distillation

Train a small student model to mimic a larger teacher model's output distribution, transferring task-specific quality into a faster, cheaper model.

Also called: Model Distillation, Knowledge Distillation, Teacher-Student Training, Soft-Target Distillation, Response Distillation, Logit Distillation

## Seen in these pages
- [Choose a ready-made model, adapt an open one, or train your own](../choose-a-model-or-train-your-own.md): Uses a large model to teach a small one that is fast enough for the real place of use.

## In a real project: zed-industries/zed
Zed, a code editor. Its edit prediction feature suggests the next change while you type.

- What it does: A command line tool asks a large teacher model for the best edit in each example. A judge can find weak answers and a repair step can fix them. The distill command then saves the teacher's edit as the expected answer for training.
- Limits: It learns from the teacher's answers, not from its probabilities. The files we read prepare the data; the training program is not among them.
- A repaired answer is preferred to the first one. The result becomes the expected patch. https://github.com/zed-industries/zed/blob/1cf0a131d1ad/crates/edit_prediction_cli/src/distill.rs#L5-L30
- Which teacher answers need repair, for example when they undo the user's own edits. https://github.com/zed-industries/zed/blob/1cf0a131d1ad/crates/edit_prediction_cli/src/repair.rs#L210-L224
- 2026-01-26 (pull request, merged): "Add `ep repair` command to address judge feedback" The teacher also makes mistakes. Zed added a repair step, so that such mistakes are not copied to the student. https://github.com/zed-industries/zed/pull/47646
- 2026-02-17 (pull request, merged): "This way, we'll have changes in teacher prompt automatically applied to repair without having to explicitly sync them." Two copies of the same rules can drift apart, so both steps now share them. https://github.com/zed-industries/zed/pull/49335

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
