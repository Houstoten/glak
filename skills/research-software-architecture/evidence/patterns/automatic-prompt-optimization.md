# Automatic Prompt Optimization

Search the space of candidate instructions and bootstrapped few-shot demos against a held-out metric, compiling the winning bundle into the program so prompts stop being hand-iterated.

Also called: Prompt Compilation, Prompt Program Compiler, Automatic Prompt Engineering, APO, Prompt Search, DSPy Optimization

## Problem
Production LLM applications converge on a familiar dead end: the prompt is a hand-tuned string literal that one engineer believes is locally optimal, no one can prove is globally optimal, and the team is afraid to touch because every edit risks an undocumented regression.

## How it works
Lift prompt construction from string-edit-and-pray into a programmatic optimization loop. Declare the program once as a graph of typed predictors, where each predictor exposes a slot for an instruction and a slot for few-shot demonstrations. Supply a training set of input examples — often very small, five to a few hundred — and a programmatic metric that scores end-to-end outputs, anything from exact match to an LLM-as-judge rubric. The optimizer then runs three loosely coupled stages.

## Fits when
- The pipeline has more than one LLM call and a numeric evaluation metric exists or can be built
- Hand iteration has plateaued and the next quality gain requires searching configurations no engineer can enumerate
- A model upgrade is on the calendar and the team wants apples-to-apples recompilation instead of a hand-tune
- The training set is small to moderate (5 to 500 examples) and labels are cheap to generate or already exist

## Leave it out when
- A single prompt that has not changed in months — optimizer overhead exceeds the benefit
- The metric is undefined or so noisy that the optimizer would chase artifacts — Goodhart-prone settings amplify metric weakness
- The team cannot afford the search budget — a serious MIPROv2 or PromptBreeder run is hundreds to thousands of model calls
- Strict latency budgets where the compiled prompt's tokens (especially many-shot demonstrations) blow the inference cost target

## Costs
- The optimizer is only as good as the metric — a weak or proxy metric scales Goodhart's law and produces a compiled program that optimizes the wrong thing very efficiently
- Search budget is real money — each trial multiplies inference cost by the mini-batch size, and a serious MIPROv2 or PromptBreeder run can burn thousands of model calls before producing a single compiled program
- LLM-as-judge metrics inject their own noise and bias into the search signal — without judge-version pinning and repeat-run averaging the optimizer chases jitter
- Compiled prompts are coupled to the exact model and decoding parameters used during compilation — a model upgrade silently breaks the artifact and requires a fresh recompile

## Instead of it
- [Few-Shot Prompting](few-shot-prompting.md): Try it first when a few good examples in the prompt may solve the problem.
- [Fine-Tuning](fine-tuning.md): Take it when better prompts no longer help and you have enough good examples.

## Needs
- [Agent Evaluation](agent-evaluation.md): Without a score that you trust, the search improves the wrong thing.
- [Prompt Versioning](prompt-versioning.md): You must be able to compare the new prompt with the old one and go back.
- [LLM as Judge](llm-as-judge.md): Employ a capable large language model to assess the quality of outputs produced by another LLM system, using structured rubrics and scoring criteria to approximate human judgment at scale.
