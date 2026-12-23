# Automatic Prompt Optimization

Search the space of candidate instructions and bootstrapped few-shot demos against a held-out metric, compiling the winning bundle into the program so prompts stop being hand-iterated.

Also called: Prompt Compilation, Prompt Program Compiler, Automatic Prompt Engineering, APO, Prompt Search, DSPy Optimization

## In a real project: mlflow/mlflow
MLflow, a platform to track, test and manage machine learning models and prompts.

- What it does: The function optimize_prompts takes a prompt, example data and scoring functions. An optimizer tries changed prompts, keeps the best one, and MLflow saves it as a new prompt version with the scores before and after.
- Limits: By default the GEPA optimizer receives only the training examples. So test the new prompt on other examples before you use it.
- The optimizer runs, and its best prompts are saved as new versions. https://github.com/mlflow/mlflow/blob/8062149146e8/mlflow/genai/optimize/optimize.py#L262-L277
- The data and the limit on scoring calls that go to the optimizer. https://github.com/mlflow/mlflow/blob/8062149146e8/mlflow/genai/optimize/optimizers/gepa_optimizer.py#L379-L389
- 2025-10-08 (pull request, merged): "optimize the prompt using your agent's overall inputs and outputs rather than optimizing it solely with raw LLM inputs and outputs." The score should measure the result of the whole application, not one model call. https://github.com/mlflow/mlflow/pull/18183
- 2026-01-21 (pull request, merged): "Track intermediate candidates and evaluation scores in gepa optimizer" The tried prompts and their scores are saved too, so people can see how the final prompt was found. https://github.com/mlflow/mlflow/pull/20198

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
