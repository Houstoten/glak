# Dataset Tiering

Stratify ML data into bronze, silver, and gold tiers with explicit promotion gates so each pipeline stage draws from data with appropriate quality guarantees and eval-gold cannot leak into training.

Also called: ML Data Tiering, Medallion for ML, Bronze Silver Gold Datasets, Data Quality Stratification, Tiered Training Corpora, Gold Eval Quarantine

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
