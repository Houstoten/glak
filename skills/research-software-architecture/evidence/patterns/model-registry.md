# Model Registry

Give every trained or downloaded model a fixed version with its files, origin and test results, and let a named pointer say which version is in use.

Also called: ML Model Registry, Model Catalog, Model Versioning, Model Store

## Seen in these pages
- [Choose a ready-made model, adapt an open one, or train your own](../choose-a-model-or-train-your-own.md): Keeps the origin, licence and test result of each model, so that the choice can be checked and repeated.
- [Run models on your own or rented GPUs](../run-models-on-your-own-gpus.md): Makes the same version name always mean the same files, so that new and old machines answer alike.

## In a real project: mlflow/mlflow
MLflow, a widely used program for tracking and managing machine learning models. It contains a registry that other teams use.

- What it does: Each registered model gets rising version numbers. A free name, called an alias, points to one version and can be moved to another.
- Limits: In the code that we read, an alias can be set on any version that exists, tested or not. A rule such as "only tested versions" must come from your own release job. There is also a reserved alias for the highest version, which is a moving target for servers.
- The idea of a named pointer. The program asks for "champion", and the owner decides which number that is. https://github.com/mlflow/mlflow/blob/0950462bec55/docs/docs/classic-ml/model-registry/index.mdx#L74-L82
- Moving the pointer changes one small record. The model files are not copied or changed. https://github.com/mlflow/mlflow/blob/0950462bec55/mlflow/store/model_registry/sqlalchemy_store.py#L1525-L1535
- 2023-11-09 (issue): "extensive feedback on the inflexibility of model registry stages" The first design had four fixed stages, such as Staging and Production. Teams needed other steps. Since version 2.9 the project advises against the stages and recommends free names and labels, but the old functions still exist. https://github.com/mlflow/mlflow/issues/10336

## In a real project: immich-app/immich
Immich, a photo library that people run on their own server. It uses ready models for search and faces.

- What it does: No separate registry. The project keeps its own copies of the model files on Hugging Face, a public store for models, and the program asks for a named revision.
- Limits: The revision is a name, v2, and not a full commit id or a hash, so the project could change the files behind it. For one team with one program this is much simpler than a registry.
- Files are fetched by organisation, model name and revision, not as "the newest". https://github.com/immich-app/immich/blob/85f70ad871b6/machine-learning/immich_ml/models/base.py#L68-L74
- Each revision has its own folder, so old and new files do not mix. https://github.com/immich-app/immich/blob/85f70ad871b6/machine-learning/immich_ml/models/base.py#L167-L170
- 2023-10-29 (pull request, merged): "particularly due to the hosting server being intermittently unavailable" Depending on another project's server for model files caused failures, so the project now keeps its own copies. https://github.com/immich-app/immich/pull/4700
- 2026-09-23 (pull request, merged): "Fetching the new models is currently opt-in with `MACHINE_LEARNING_MODEL_REVISION=v2`" The new files were first offered beside the old ones and became the default in December 2026. A named revision made both possible. https://github.com/immich-app/immich/pull/31750

## Problem
A model is a large file that does not show how it was made. Files called model_final_2.bin lie in a shared folder. Servers load "latest", so two machines that start on different days answer differently under one name. When answers get worse, nobody can say which data, settings or code made the model in use, or bring back the one from last month.

## How it works
Store each model once under a hash of its content, and give it the next number under a clear name. With the number, record where it came from: code version, data version, settings, base model, licence. Such an entry never changes. Add the result of the acceptance test. A small pointer with a name such as "production" says which number is in use. It moves only to a version that has passed, and each move is recorded. A release turns the pointer into a number once, and all servers load that number and check the hash. Going back means moving the pointer to the old number.

## Fits when
- You train, fine-tune, convert or compress models, and more than one version will exist
- Several people, services or machines load the same model
- You must explain later which model gave an answer

## Leave it out when
- You call a model through an API. Store the exact model name of the provider with each result, and use model-gateway or prompt-versioning
- You use one published model that rarely changes. Its name, a full commit id and a checksum in your settings are enough
- The model is a small file that is built and released with the program. Version control or the program's release already is the registry
- Your training or cloud platform includes a registry. Use it, and only add your rules for origin and tests

## Costs
- It is one more service with access rights and backups. If servers read it at start, its failure stops new copies
- It proves nothing by itself. A wrong data version or an empty test report is stored just as well

## Instead of it
- [Prompt Versioning](prompt-versioning.md): If you call a model through an API, you have no files. Store the exact model name and the version of your instructions instead.

## Often used together in the pages
[Agent Evaluation](agent-evaluation.md), [Dataset Tiering](dataset-tiering.md), [Knowledge Distillation](distillation.md), [Fine-Tuning](fine-tuning.md), [Human-in-the-Loop (Approval Gate)](human-in-the-loop.md), [LoRA (Low-Rank Adaptation)](lora.md)
