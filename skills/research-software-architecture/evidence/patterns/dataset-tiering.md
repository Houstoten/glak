# Dataset Tiering

Stratify ML data into bronze, silver, and gold tiers with explicit promotion gates so each pipeline stage draws from data with appropriate quality guarantees and eval-gold cannot leak into training.

Also called: ML Data Tiering, Medallion for ML, Bronze Silver Gold Datasets, Data Quality Stratification, Tiered Training Corpora, Gold Eval Quarantine

## Seen in these pages
- [Choose a ready-made model, adapt an open one, or train your own](../choose-a-model-or-train-your-own.md): Keeps the cases for training, for choosing and for the final check apart.
- [Find out whether a prompt or model change makes the answers better](../test-the-quality-of-model-answers.md): Splits the cases into a small set that must always pass and a larger one that is followed over time.

## In a real project: common-voice/common-voice
Common Voice, Mozilla's project that collects recorded speech and publishes it as open datasets.

- What it does: New recordings start as undecided. A clip becomes valid or invalid when one side has at least two votes of volunteers and more votes than the other side. Each release has separate files for validated, invalidated and other clips, and for train, dev and test.
- Limits: The levels are not called bronze, silver and gold. We did not find a guard here that stops a training program from reading the lower levels. The separate files only make the quality visible.
- The rule that moves a clip to the valid or invalid level, or leaves it undecided. https://github.com/common-voice/common-voice/blob/a6851911d16d/server/src/lib/model/db.ts#L829-L835
- The files for each level in a release. https://github.com/common-voice/common-voice/blob/a6851911d16d/bundler/src/infrastructure/corporaCreator.ts#L10-L20
- 2026-12-09 (pull request, merged): "Give every clip and sentence the state its remaining votes give" When accounts were deleted, their votes disappeared but the level of the clip stayed. If a level depends on evidence, calculate it again when the evidence changes. https://github.com/common-voice/common-voice/pull/5599

## Problem
Modern ML pipelines mix data of radically different quality grades in a single corpus: scraped web text, captured agent trajectories, synthetic samples from a teacher model, weakly labeled outputs from heuristics, and small human-curated benchmarks.

## How it works
Define three named, append-only data tiers with explicit promotion criteria, typed read APIs, and a contamination guard enforced at every ingestion seam. The bronze tier stores raw inputs untouched — scraped pages, captured agent trajectories, untriaged user feedback, raw sensor frames — annotated only with provenance metadata such as source, capture timestamp, and content hash so the tier can be replayed deterministically into downstream tiers.

## Fits when
- Production agent or LLM systems that retrain or fine-tune from served traffic, where bronze trajectory captures must be tiered before they touch any training corpus
- Teams running automated regression gates on canary deploys, where the eval set must be gold or the gate will fire on label noise instead of real quality drops
- Compliance-bound domains such as medical, legal, or financial agents where eval ground truth must be reconstructable to a named adjudicator and a documented promotion event
- Multi-stage training pipelines mixing pre-training, supervised fine-tuning, distillation, and preference learning, where each stage has a different tier appetite that must be enforced

## Leave it out when
- Single-shot research experiments with a fixed public benchmark where contamination risk is bounded by the original publisher and no retraining loop exists
- Tiny datasets under roughly one thousand examples where the entire corpus is effectively gold by construction and tiering adds ceremony without payoff
- Streaming inference services with no retraining loop, where no downstream consumer ever distinguishes data quality tiers
- Teams without any budget for human verification, which collapses the pattern to bronze plus silver and removes the evaluation guarantee that motivates the whole design

## Costs
- Promotion overhead is real — moving silver to gold requires multi-annotator workflows and adjudication that take days to weeks per batch, and rushing the gate defeats the purpose
- Storage triplication costs two to three times a single-corpus baseline, and the bronze tier grows fastest because it admits everything; retention policies become a recurring governance discussion
- Cold-start friction blocks early iteration — small teams must produce a meaningful gold set before any eval gate can fire, which can stall the first weeks of a new project
- The contamination filter becomes a critical-path dependency where false positives block legitimate training data and false negatives silently leak eval, requiring its own monitoring

## Instead of it
- [Synthetic Data Generation](synthetic-data-generation.md): Take it when the problem is too little data, not mixed quality. Keep the made data on its own level.

## Often used together in the pages
[Agent Evaluation](agent-evaluation.md), [Human-in-the-Loop (Approval Gate)](human-in-the-loop.md), [Production Regression Detection](production-regression-detection.md), [Knowledge Distillation](distillation.md), [Fine-Tuning](fine-tuning.md), [LoRA (Low-Rank Adaptation)](lora.md)
