# Build a dataset for training or fine-tuning a model, and know when it is good enough

Collect, generate and check examples that teach a model one task. Keep the test rows honest, know where each row came from, and stop cleaning when more work no longer improves the trained model.

## In short

**Usual way:** Ordinary teams start with a small file of examples and a random split into training and test rows, because the common tools offer exactly that. A large model provider advises about 50 good examples before adding more. That few teams record the source of each row or split by group is our judgement. You need more when rows are related to each other, when rows are generated, or when the test score is much better than real use.

**Simpler option:** Collect 50 to 100 good examples by hand in one JSONL file (one JSON object per line). First set aside a separate test file that nobody trains on. Give each row an id and a source, and read every row. Train once, then compare with the untrained model and a good prompt. If nothing improves, look at the task and the examples before adding rows. It stops being enough when you cannot read all rows, or when rows are generated, copied or added by several people.

**Too much when:** You have not yet tried a clear prompt with a few examples. The model needs facts that change. See answer-questions-from-your-documents.

**Traps:**
- **A group is in one split only, also after rows are added.** deterministic-bucketing or a saved list. A new random split moves old test rows into training, and the score rises without a better model.
- **No training row is a copy or a rewritten form of a test row.** A comparison after each addition. A model that generates rows can repeat a public test question in other words.
- **Every row says where it came from and what made it.** Source fields. When a source must go or a prompt was faulty, nobody can find its rows.
- **A finished run is not taken as proof that all rows are present.** reconciliation. Failed calls are only printed, and hard rows may be missing.

**Try first:** Put three test rows into training, one exact, one with new spacing, one rewritten by a model. Expect: The first two are found. If the third is not, add a check by meaning or by people.

**Sources:**
- OpenAI documentation, supervised fine-tuning: "If 50 examples have no impact, rethink your task or prompt before adding training data." https://developers.openai.com/api/docs/guides/supervised-fine-tuning.md
- Argilla, a small company that made a tool for labelling data, 2023: They looked at a public dataset whose answers had been scored by a model, and sorted it by the highest score. Bad answers had top scores although the written reason was negative. They found about 2,000 problematic rows and used other scores from the same dataset, which changed the chosen answer in about half of the rows. They also learned later that the data contained questions from a public test, so their result on that test was probably not accurate. https://argilla.io/blog/notus7b/
- openfoodfacts/robotoff: Products are divided at random, 80 percent for training and 10 each for test and validation. https://github.com/openfoodfacts/robotoff/blob/c6daa9d5f2c2/scripts/category_dataset.py#L85-L105
- common-voice/common-voice: A build starts from the previous release, removes recordings deleted for privacy, filters faulty ones, and hides age and gender in very small groups. https://github.com/common-voice/common-voice/blob/a6851911d16d/bundler/DEVELOPER.md#L12-L18
- huggingface/open-r1: Each finished row is written at once with its source fields and the reason why the answer stopped. A restart skips ids that are already in the file. https://github.com/huggingface/open-r1/blob/5b6ff22b3fb7/scripts/generate_reasoning.py#L58-L101

## Fits when
- You fine-tune a model (continue training an existing one on your own examples), or train a small one.
- Rows come from several places, such as user corrections, public datasets and answers written by another model.
- The dataset will grow, and you must compare models over time.

## Too much when
- You have not yet tried a clear prompt with a few examples.
- The model needs facts that change. See answer-questions-from-your-documents.

## Simpler option
Collect 50 to 100 good examples by hand in one JSONL file (one JSON object per line). First set aside a separate test file that nobody trains on. Give each row an id and a source, and read every row. Train once, then compare with the untrained model and a good prompt. If nothing improves, look at the task and the examples before adding rows. It stops being enough when you cannot read all rows, or when rows are generated, copied or added by several people.

## What most teams do
Ordinary teams start with a small file of examples and a random split into training and test rows, because the common tools offer exactly that. A large model provider advises about 50 good examples before adding more. That few teams record the source of each row or split by group is our judgement. You need more when rows are related to each other, when rows are generated, or when the test score is much better than real use.

**The examples below:** The category script of Open Food Facts follows the usual way with a random split. Common Voice is special because volunteers make and check its rows, and Open R1 is special because it generates large sets for research.
- OpenAI documentation, supervised fine-tuning (official docs): "If 50 examples have no impact, rethink your task or prompt before adding training data." A widely used provider recommends a small, good first set, and measuring it before collecting more. https://developers.openai.com/api/docs/guides/supervised-fine-tuning.md
- Hugging Face Datasets documentation, process (official docs): "The splits are shuffled by default" The split function of a common dataset library divides rows at random unless you change it. https://huggingface.co/docs/datasets/en/process
- Leakage and the Reproducibility Crisis in ML-based Science (study): "we find 17 fields where errors have been found" A 2022 study of research papers found leaks between training and test data in many fields, affecting 329 papers. It covers research, not companies. https://arxiv.org/abs/2207.07048

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Argilla, a small company that made a tool for labelling data, 2023:** They looked at a public dataset whose answers had been scored by a model, and sorted it by the highest score. Bad answers had top scores although the written reason was negative. They found about 2,000 problematic rows and used other scores from the same dataset, which changed the chosen answer in about half of the rows. They also learned later that the data contained questions from a public test, so their result on that test was probably not accurate. "the critique rationale was highly negative, whereas the overall score was very high" **For you:** Read the rows with the best scores yourself before training, and check a public dataset for test questions even when many others already use it. The author sells something here: The company sold the labelling tool used here. https://argilla.io/blog/notus7b/
- **Hugging Face, a platform for models and datasets, 2024:** They generated millions of texts with a model. Simple prompts gave many near copies, so they changed readers and styles in the prompts and read a few hundred samples for each prompt. Many texts began with the same phrases, which they reduced but did not remove. They also removed rows that overlapped with public tests. "we spent a lot of time iterating on the prompts" **For you:** Most of the work was in the prompts and small samples, before the large run. A few hundred rows are enough to see a repeated fault. The author sells something here: The company runs the platform that hosts the dataset, and the tools used. https://huggingface.co/blog/cosmopedia
- **LMSYS, a research group known for comparing language models, 2023:** They trained a 13B model on rewritten test questions and it reached very high test scores. Checks for shared word sequences did not find these rows. They also found a rewritten test question in a widely used dataset that a model had generated. "both rephrased and translated samples successfully evade the n-gram overlap detection" **For you:** A simple overlap check is worth running, but a clean result does not prove a clean dataset. Keep a private test set from your own real cases. https://lmsys.org/blog/2023-11-14-llm-decontaminator/

Not found: We found no report by a small product company that says when it stopped cleaning, or what a lost paid generation run cost.

## Patterns in it
- [Input Validation](patterns/input-validation.md): Checks form, length and allowed labels, and counts what it removes.
- [Human-in-the-Loop (Approval Gate)](patterns/human-in-the-loop.md): People write the labelling rule, confirm the test rows and read a sample of every batch.
- [Reconciliation](patterns/reconciliation.md): Compares rows in, kept and removed, for each reason, source and split.
- [Deterministic Bucketing](patterns/deterministic-bucketing.md) (optional): Chooses the split from a hash of the group id, so a group stays there when rows are added. A saved list of ids also works.
- [Synthetic Data Generation](patterns/synthetic-data-generation.md) (optional): Lets a model write rows where real ones are rare. Each is marked as generated.
- [LLM as Judge](patterns/llm-as-judge.md) (optional): Scores more rows than people can read, after its scores were compared with people.
- [Checkpointing](patterns/checkpointing.md) (optional): For long paid runs, saves each answer when it arrives, so a restart pays only for missing ones.

## Related pages
- [Generate and deliver scheduled reports written by an LLM](write-scheduled-reports-with-an-llm.md)
- [Get data in a fixed form from a language model, and trust only what was checked](get-reliable-structured-output-from-a-model.md)
- [Handle bad records and source data that changes](handle-bad-records-and-changed-source-data.md)
- [Import a large file from a user in the background and report the bad rows](import-a-large-file-from-a-user.md)

## How it fits together
Our summary, not evidence.
1. Write one page with the input, the wanted output, the rule for unclear cases, and the test result that is good enough. Let two people label the same 50 rows, and correct the rule where they disagree.
2. Check the right to use each source first, meaning its licence, a model provider's terms about training on its answers, and the consent of your users. Remove personal data and secrets before rows go to other people or companies.
3. Choose the group, which is everything with a shared origin, such as a customer, document, conversation, product or speaker. Split by group, not by row. If the model predicts the future, split by time.
4. Fix the splits before you add or generate rows. Train on the training split, choose settings on the validation split, and keep the test split for release decisions. One named person owns the test split.
5. Store with each row a stable id, group, split, source and its version, licence, date, and who or what made the text and the label. For a model, add its version, the prompt version and the row it started from.
6. Take 50 to 200 rows through every step, including a short training run, and read them all. A full run would repeat each fault in every row. Measure cost and rejected rows here, and set a spending limit.
7. Before a long paid run, make a repeat harmless with one key made from row, prompt version and model version. Then save each answer at once, retry with a limit, and list failed rows.
8. Generate only from training rows. A copy, translation or rewritten form stays in the group of its original.
9. Check each batch with code for form, copies and cut-off answers. Look at rows after conversion for training too, because a length limit can remove the end.
10. Let people read a random sample from each source, the rows with the highest scores, and some rejected rows. A filter can remove a whole kind of case. Compare the judge model with these people before it filters the rest (see test-the-quality-of-model-answers).
11. After every addition, compare training rows with validation and test rows by group, equal text, shared word sequences and similar meaning. Remove the training row, not the test row.
12. Publish a version that never changes, with row counts, rules and known faults. Write its number into the training record, or two trainings on the "same" data cannot be compared. To go back, choose the older number.
13. Train on the old and new version with the same settings, more than once if you can. Compare on the same test rows, also for each kind of case.
14. Stop cleaning when the target is reached, or when two rounds change the result no more than two runs on the same data do. Then work on the task, the model or the test set.

## What must stay true
- **A group is in one split only, also after rows are added.** deterministic-bucketing or a saved list. A new random split moves old test rows into training, and the score rises without a better model.
- **No training row is a copy or a rewritten form of a test row.** A comparison after each addition. A model that generates rows can repeat a public test question in other words.
- **Every row says where it came from and what made it.** Source fields. When a source must go or a prompt was faulty, nobody can find its rows.
- **A finished run is not taken as proof that all rows are present.** reconciliation. Failed calls are only printed, and hard rows may be missing.
- **A person can be removed from the next version.** A link from rows to the person, kept apart from the published data. A trained model may still hold what it learned.

## Tests worth having
- **Planted leak:** Put three test rows into training, one exact, one with new spacing, one rewritten by a model. Expect: The first two are found. If the third is not, add a check by meaning or by people.
- **Growing dataset:** Add 10 percent new rows, some for old groups, and build the splits again. Expect: No old row changes its split. New rows of an old group join it.
- **Stopped paid run:** Stop the generation while it writes a row, then start it again. Expect: Finished rows are not paid for again. The half-written row is made again, and the next line is intact.
- **Failed calls:** Let 5 percent of the calls fail until the retries end. Expect: The run is marked as incomplete and lists the missing ids.
- **Remove and go back:** Build a version without one source, then load last month's version. Expect: The removed count is as expected. The old version has the same rows as before.

## openfoodfacts/robotoff
Service of a public food database. Small trained models suggest categories, logos and nutrition values. License: AGPL-3.0.

**Limits of this example:** The older category script is the usual simple way. It sets no fixed random seed in the lines shown, so a new run gives other splits, and similar products are not grouped. For the newer image datasets we read only the documents, which name no person or model behind each label.

**Code and documents:**
- Products are divided at random, 80 percent for training and 10 each for test and validation. https://github.com/openfoodfacts/robotoff/blob/c6daa9d5f2c2/scripts/category_dataset.py#L85-L105
- Training reads a stored copy with the images inside, not links to a live server. https://github.com/openfoodfacts/robotoff/blob/c6daa9d5f2c2/docs/references/datasets/object-detection.md#L27-L35

**What the authors wrote** (the part after the quote is our reading):
- 2021-09-16 (pull request, merged, comment): "This takes quite a bit of time to generate, and we don't really care for the per-language models" The normal run no longer builds a dataset for each language, because nobody needed them. https://github.com/openfoodfacts/robotoff/pull/435#issuecomment-920767695
- 2024-11-05 (pull request, merged): "A return statement was missing, and Parquet file was pushed in staging as well" This was public product data, not a training set. We conclude that only one system should be allowed to publish. https://github.com/openfoodfacts/robotoff/pull/1458

## common-voice/common-voice
Website where people record and check sentences. It publishes them as speech datasets. License: MPL-2.0.

**Limits of this example:** The split is made by a separate program, CorporaCreator. We read its code, and it puts all recordings of one speaker into one split. It calculates the splits again from the current data, so by our reading a speaker can change split between releases, and an old model may have trained on new test rows.

**Code and documents:**
- A build starts from the previous release, removes recordings deleted for privacy, filters faulty ones, and hides age and gender in very small groups. https://github.com/common-voice/common-voice/blob/a6851911d16d/bundler/DEVELOPER.md#L12-L18
- Rows with a special licence are selected separately from the rest. https://github.com/common-voice/common-voice/blob/a6851911d16d/bundler/queries/bundleLocale.sql#L69-L86

**What the authors wrote** (the part after the quote is our reading):
- 2026-12-08 (pull request, merged): "a failed split fails the language instead of shipping it with empty train, dev and test files" A failed split step now stops the release of that language. The change is days old. https://github.com/common-voice/common-voice/pull/5598
- 2026-12-08 (pull request, merged): "each vote is counted once and only up to the cut-off" People vote on whether a recording is valid. We conclude that a release can be built again only with a fixed end date for labels. https://github.com/common-voice/common-voice/pull/5597

## huggingface/open-r1
Open scripts that generate reasoning examples with a large model and train smaller ones on them. License: Apache-2.0.

**Limits of this example:** A call that fails ten times is printed and left out, and the program goes on. The script does not store the real model name, prompt or settings with the row. The overlap check covers five public tests and finds only shared sequences of eight words.

**Code and documents:**
- Each finished row is written at once with its source fields and the reason why the answer stopped. A restart skips ids that are already in the file. https://github.com/huggingface/open-r1/blob/5b6ff22b3fb7/scripts/generate_reasoning.py#L58-L101
- Rows that overlap with a test are removed when asked, and the result gets a new name by default. https://github.com/huggingface/open-r1/blob/5b6ff22b3fb7/scripts/decontaminate.py#L113-L146

**What the authors wrote** (the part after the quote is our reading):
- 2025-02-24 (pull request, merged): "Initial size: 1800, Final size: 1574" The example run removed 226 of 1,800 programming tasks that overlapped with one public test. Shared words do not prove a copy. https://github.com/huggingface/open-r1/pull/416
- 2025-02-11 (commit): "Fix uuid in the data generator" A restart had used a fixed column "uuid". It now uses the id column that the user names. https://github.com/huggingface/open-r1/commit/fa9b621cc9fc

## Lessons
- Store a complete copy of what you train on. Links to a live server change (Open Food Facts).
- A finished run can leave data empty or incomplete. Common Voice stops at a failed split, Open R1 only prints failed rows.
- Check for overlap after generating and mixing. A clean result says only that this method found nothing.

## What this does not show
We read the code and did not run it. No project shows when to stop cleaning. That rule, the sample sizes, the hash for splits, the owner of the test split, the full list of source fields and the check of a judge are our advice. This is not legal advice. Related pages are "build-pipeline-steps-that-can-run-again", "handle-bad-records-and-changed-source-data", "get-reliable-structured-output-from-a-model" for generated rows, and "delete-a-users-data-completely".

Links checked on 2026-12-24. No person has reviewed this page yet.

Online: https://glak.dev/architectures/build-a-dataset-for-training-a-model/
