# Synthetic Data Generation

Construct training, preference, and evaluation datasets by prompting language models to generate examples under explicit diversity, verification, and decontamination controls.

Also called: LLM-Generated Training Data, Self-Instruct Data, Evol-Instruct Pipeline, Persona-Driven Data Synthesis, Teacher-Authored Corpus, Synthetic Instruction Tuning Data

## Problem
Human-labeled instruction, preference, and evaluation data is the binding constraint on training capable language models.

## How it works
Treat synthetic data as a pipeline rather than a prompt. The canonical shape is six stages. First, pick a seed: a small pool of human-written instructions, a corpus of source documents to summarize or question, a library of personas to condition on, or a schema describing the target task.

## Fits when
- Building instruction-tuning, preference, or evaluation datasets where human labeling is the binding constraint on volume, cost, or iteration speed
- Targeting a specific capability gap such as math reasoning, code synthesis, agentic tool use, or persona-specific dialog that is underrepresented in public open instruction corpora
- Distilling a frontier teacher model into a smaller, cheaper student, where teacher-authored synthetic data is the primary transfer medium
- Producing fresh held-out evaluation scaffolding for capabilities where existing public benchmarks are suspected of contamination in the model under test

## Leave it out when
- The target capability is one the generator model itself cannot perform reliably — the dataset will inherit the generator's failure mode and reinforce it
- High-stakes domains such as medicine, legal advice, or safety classifiers where unverified synthetic labels carry liability and a human-in-the-loop verification pass is required by regulation or insurance
- The downstream evaluation is the same benchmark the teacher was trained on, since synthetic data risks creating circular validation where the student learns the teacher's answers to the same eval
- A small curated human dataset already exceeds the marginal value the generator would add, typical under roughly five thousand labeled examples on a narrow task

## Costs
- Without aggressive verification the corpus amplifies generator hallucinations and biases directly into the student, and these failures are silent because the student learns to produce confident wrong answers in the teacher's voice
- Naive generation reproduces public benchmark items in paraphrased form, with CodeAlpaca rephrasing 12.8 percent of HumanEval; downstream scores on the contaminated benchmark become uninterpretable
- Diversity collapses without explicit conditioning, because untuned sampling clusters around a small number of template responses that the generator's RLHF tuning rewarded
- LLM-as-judge verification has known biases (length, position, self-preference, format), and these biases propagate into the ranking of which synthetic examples survive

## Instead of it
- [Few-Shot Prompting](few-shot-prompting.md): Take it when a few good examples in the prompt are enough and nothing has to be trained.
- [Dataset Tiering](dataset-tiering.md): Stratify ML data into bronze, silver, and gold tiers with explicit promotion gates so each pipeline stage draws from data with appropriate quality guarantees and eval-gold cannot leak into training.

## Needs
- [Structured Output](structured-output.md): Code must be able to separate question, answer and mark.
- [LLM as Judge](llm-as-judge.md): Employ a capable large language model to assess the quality of outputs produced by another LLM system, using structured rubrics and scoring criteria to approximate human judgment at scale.

## Often used together in the pages
[Human-in-the-Loop (Approval Gate)](human-in-the-loop.md), [LLM as Judge](llm-as-judge.md), [Checkpointing](checkpointing.md), [Reconciliation](reconciliation.md), [Deterministic Bucketing](deterministic-bucketing.md), [Input Validation](input-validation.md)
