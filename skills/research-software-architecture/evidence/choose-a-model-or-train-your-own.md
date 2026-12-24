# Choose a ready-made model, adapt an open one, or train your own

Decide how a feature gets its answers, from plain rules to a model you trained yourself, and keep the way back open.

## In short

**Usual way:** Most teams start with a ready-made model and improve the instructions and examples first. Many companies now also run open models in production, usually next to a paid API and not in place of it. Fine-tuning is a later step for a narrow task, and training a model from the start is rare outside teams with a special need, such as use on the device.

**Choices:**
- No model at all. Fits when: Rules, search, a lookup table or a form give the right result on your test cases, or a wrong answer costs more than no answer.
- A ready-made model through an API. Fits when: You are starting, traffic is low or uneven, the task needs broad knowledge, and the provider's data terms are acceptable for your data.
- An open model as it is. Fits when: A published model already passes your test, and you need privacy, use without a network, a fixed version, or steady high volume.
- Fine-tune an existing model. Fits when: Good instructions and examples have reached their limit on your test, the task is narrow and stable, and you have checked examples of the right answer.

**Traps:**
- **The choice is made on your own cases, with the same cases for every option.** Without agent-evaluation, a public ranking decides. It may measure another language, another task or cases that the model has already seen.
- **The cases for the final check are never used for training or tuning.** Without dataset-tiering, the model is tested on what it has learned by heart, and the good score disappears with real users.
- **An uncertain answer may stay empty.** A classifier without a limit gives every item its most common label. Nobody sees an error, only many confident wrong labels.
- **The feature can change its model without changing the rest of the product.** Without an adapter and stored versions, a retired model forces a rushed change, and old and new results are mixed in one table.

**Try first:** Run the rules, the most common answer and each model on the same unseen cases. Expect: The chosen option is better by more than the difference between two repeated runs, and by enough to pay for its cost.

**Sources:**
- OpenAI, Model optimization: "The prompt engineering process may be all you need in order to get great results for your use case." https://developers.openai.com/api/docs/guides/model-optimization
- Dan Bjornn, about a sales message assistant at Lease End, a company that helps people buy their leased car (the quote and text are the conference site's summary of his talk, not his own words), 2026: The team fine-tuned a small model to recognise what a customer wanted. It earned money, but each fix took about a week of examples, training and tests. Changing to a newer model was too expensive, so the team stayed on the old one. It then rebuilt the feature with a ready-made model and written instructions. A message cost slightly more, and a fix took under an hour. https://ai.engineer/talks/4loPnxvWWhg-your-fine-tuned-model-is-tech-debt
- discourse/discourse: Ready-made models behind a setting. For spam, a site can add a cheap model for the clear cases and keep a large language model for the rest. https://github.com/discourse/discourse/blob/628c7bc14720/plugins/discourse-ai/lib/ai_moderation/spam_scanner.rb#L21-L25
- paperless-ngx/paperless-ngx: Written rules, or a small classifier that each installation trains on its own documents. A large language model is an extra that is off by default. https://github.com/paperless-ngx/paperless-ngx/blob/a33bc003d956/docs/advanced_usage.md#L28-L41
- immich-app/immich: Open models as they are. The project publishes a table of measurements, and the user picks a model by language and memory. https://github.com/immich-app/immich/blob/85f70ad871b6/docs/docs/features/searching.md#L46-L48

## Choices
- **No model at all.** Fits when: Rules, search, a lookup table or a form give the right result on your test cases, or a wrong answer costs more than no answer. Costs: Rules need care when the input changes. They do badly with free text, many languages and unclear pictures.
- **A ready-made model through an API.** Fits when: You are starting, traffic is low or uneven, the task needs broad knowledge, and the provider's data terms are acceptable for your data. Costs: You pay for each call, your data leaves your systems, and the provider decides when a model is retired. Limits and response time are partly outside your control.
- **An open model as it is.** Fits when: A published model already passes your test, and you need privacy, use without a network, a fixed version, or steady high volume. Costs: You run and update it, or pay somebody who does. Read the licence of the exact model files. "Open" does not always mean that commercial use is allowed.
- **Fine-tune an existing model.** Fits when: Good instructions and examples have reached their limit on your test, the task is narrow and stable, and you have checked examples of the right answer. Costs: Every later fix needs new examples, a training run and a full test. Check that somebody still offers fine-tuning for the model you want, because OpenAI closed its self-serve service on 15 December 2026. You must repeat the work when the base model is retired or replaced.
- **Train a small model of your own.** Fits when: The task is narrow, such as sorting, detecting or translating one language pair, and it must be fast, cheap per item, or run on the user's device. Costs: Most of the work is data, tests and upkeep. A small classifier can train in minutes on a normal processor, but a translation or language model needs a team and a training pipeline.

## What most teams do
Most teams start with a ready-made model and improve the instructions and examples first. Many companies now also run open models in production, usually next to a paid API and not in place of it. Fine-tuning is a later step for a narrow task, and training a model from the start is rare outside teams with a special need, such as use on the device.

**The examples below:** Discourse, with ready-made models that can be exchanged, is closest to the usual way. Immich shows open models used unchanged. Paperless-ngx trains only a very small classifier. Magika trains its own small model with a very large set of files, which few teams can copy, and now puts fixed rules in front of it.
- OpenAI, Model optimization (official docs): "The prompt engineering process may be all you need in order to get great results for your use case." The provider's guide says that better instructions may be enough. It no longer offers fine-tuning as a next step, because self-serve fine-tuning closed on 15 December 2026. The provider sells API calls. https://developers.openai.com/api/docs/guides/model-optimization
- OpenAI, Deprecations (official docs): "Fine-tuned versions of the models listed above follow the same shutdown schedule as their underlying base models." A fine-tuned model ends with its base model. On 24 December 2026 the page promised at least 6 months of notice for generally available models, and said that self-serve fine-tuning had closed on 15 December 2026. https://developers.openai.com/api/docs/deprecations
- Anthropic, Model deprecations (official docs): "Anthropic gives at least 60 days' notice before retirement" Another provider with a shorter notice for publicly released models. Notice periods differ, so check yours. Read on 24 December 2026. https://platform.claude.com/docs/en/about-claude/model-deprecations
- Futurum, Enterprises Embrace Open Weights, but Infrastructure Sellers Profit Most (survey): "42% of 200 enterprises run open-weight models in production" A survey from September 2026, mostly of North American companies. A second survey of 100 companies found that open models made up only 5% of paid AI use. Models that run on own machines create no such bill, so the two numbers do not measure the same thing. https://futurumgroup.com/insights/enterprises-embrace-open-weights-but-infrastructure-sellers-profit-most/
- Andreessen Horowitz, Leaders, gainers and unexpected winners in the Enterprise AI arms race (survey): "enterprises have trended away from fine tuning models and instead moved towards prompt engineering" A 2025 survey of company buyers. The author is an investor in AI companies, so treat the direction as useful and the details with care. https://a16z.com/leaders-gainers-and-unexpected-winners-in-the-enterprise-ai-arms-race/

No good source found: We found no survey that says how many teams use rules, an API, an open model, fine-tuning and their own model for the same kind of task.

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Dan Bjornn, about a sales message assistant at Lease End, a company that helps people buy their leased car (the quote and text are the conference site's summary of his talk, not his own words), 2026:** The team fine-tuned a small model to recognise what a customer wanted. It earned money, but each fix took about a week of examples, training and tests. Changing to a newer model was too expensive, so the team stayed on the old one. It then rebuilt the feature with a ready-made model and written instructions. A message cost slightly more, and a fix took under an hour. "The rebuild beat the fine-tuned model on accuracy and total cost." **For you:** Count the time for each later fix, not only the price per call. Try a strong ready-made model again before you train another round. https://ai.engineer/talks/4loPnxvWWhg-your-fine-tuned-model-is-tech-debt
- **Grab, a delivery and transport company in Southeast Asia, 2025:** Grab reads identity papers and other documents in several Asian languages. Paid models made mistakes and were sometimes slow. A light form of fine-tuning worked for Latin letters but not for Thai and Vietnamese. Training the whole open model raised accuracy by 70 percentage points for Thai and 40 for Vietnamese, compared with a baseline that the article does not explain. The team then built a model of about half the size with nearly the same accuracy. "open-sourced Vision LLMs were more efficient but not accurate enough for production" **For you:** Go up one step at a time and test each language or group separately. An average would have hidden the weak languages. https://engineering.grab.com/custom-vision-llm-at-grab
- **Intercom, about Fin, its assistant for customer support, 2025:** Fin must know the customer's language before it answers. An extra call to a language model would have made it slower. A free ready-made detector was fast but weak on short messages with spelling mistakes. The team trained a small open model on public text and about 100,000 of its own messages, using only data from customers who allow it. In a live comparison the new model gave a usable answer for 6 percentage points more conversations. "FastText gave us a good starting point, but to go further, we needed better data and a model tailored to the kinds of messages Fin actually sees." **For you:** A small, narrow task in the middle of a product is a good place for your own model. A large model can help to label the examples. This team checked the labels with a second model. We advise that people also check a sample. The author sells something here: A support assistant that uses this model. https://fin.ai/research/building-a-better-language-detection-model-for-fin

## Patterns in it
- [Agent Evaluation](patterns/agent-evaluation.md): Runs the same test cases against every option, including plain rules, before one is chosen.
- [Dataset Tiering](patterns/dataset-tiering.md): Keeps the cases for training, for choosing and for the final check apart.
- [Model Cascade Routing](patterns/model-cascade-routing.md): Lets a cheap model or rule settle the clear cases and sends only the unclear ones to an expensive model.
- [Adapter](patterns/adapter.md): Gives the feature one small interface, such as "classify this text", so that the option behind it can change.
- [Fine-Tuning](patterns/fine-tuning.md): Adapts an existing model with your own checked examples, once simpler steps have reached their limit.
- [LoRA (Low-Rank Adaptation)](patterns/lora.md): Trains a small addition instead of the whole model. This is the cheaper first try at fine-tuning.
- [Knowledge Distillation](patterns/distillation.md): Uses a large model to teach a small one that is fast enough for the real place of use.
- [Human-in-the-Loop (Approval Gate)](patterns/human-in-the-loop.md): Checks the test labels and takes the cases that no option answers with enough confidence.
- [Production Regression Detection](patterns/production-regression-detection.md): Shows when answers get worse after a change of model, prompt or input.
- [Architecture Decision Records](patterns/architecture-decision-records.md): Records the test results, prices with their date, licences, and what would make you decide again.
- [Model Registry](patterns/model-registry.md): Keeps the origin, licence and test result of each model, so that the choice can be checked and repeated.

## Related pages
- [Find out whether a prompt or model change makes the answers better](test-the-quality-of-model-answers.md)
- [Connect an application to a language model and keep the model replaceable](connect-an-app-to-language-models.md)
- [Talk with a voice assistant in real time](talk-with-a-voice-assistant-in-real-time.md)
- [Translate and dub video or audio](translate-and-dub-video-or-audio.md)

## How it fits together
Our summary, not evidence.
1. Write down what goes in, what must come out, what a wrong answer costs, how fast it must be, how many items you expect, and which data may leave your systems.
2. Collect real cases before you look at models. Use 20 to 50 for a first look and 100 to 200 before you decide, including rare, difficult and "none of these" cases. These numbers are our rule of thumb; small differences between options need more. Let a person check the right answers, and keep a part that you never use for tuning.
3. Measure the simplest option first, such as rules or always giving the most common answer. Every model must beat it.
4. Try a strong ready-made model with clear instructions and a few examples. This shows how hard the task is. Then try cheaper and open models on the same cases.
5. Remove options that fail a fixed condition, such as privacy, licence, language, response time or memory. Do this before you compare scores.
6. Read the licence of the code, the model files and the training data separately. For an API, read whether your inputs are stored or used for training, where they are processed, and whether its answers may be used to train another model.
7. Compare the cost per accepted result, not the price per token or per hour. Run a real sample and add all calls, retries, idle machine time, storage, checking by people, and work on training and upkeep. Divide by the number of results you could use. Repeat with ten times less and ten times more traffic.
8. If the best result is not good enough, look at the errors first. Missing facts call for search or better input. Unstable style, format or labels may call for fine-tuning. Unclear labels need a clearer task, not a model.
9. Fine-tune or train only with a written goal, such as the same quality at a tenth of the cost. Compare the result with the unchanged base model, also on cases outside the training topic.
10. Consider a mix. A cheap model or rule can settle clear cases, and a stronger one gets the rest.
11. Store the model name and version with every result. Keep your test cases, training data and instructions outside the provider's tools.
12. Name a second option that passes the test, and note the retirement date of the model you use. Run the test again before that date, and whenever model, price or input changes.

## What must stay true
- **The choice is made on your own cases, with the same cases for every option.** Without agent-evaluation, a public ranking decides. It may measure another language, another task or cases that the model has already seen.
- **The cases for the final check are never used for training or tuning.** Without dataset-tiering, the model is tested on what it has learned by heart, and the good score disappears with real users.
- **An uncertain answer may stay empty.** A classifier without a limit gives every item its most common label. Nobody sees an error, only many confident wrong labels.
- **The feature can change its model without changing the rest of the product.** Without an adapter and stored versions, a retired model forces a rushed change, and old and new results are mixed in one table.
- **You have the right to use the model files and the data in the way you use them.** The code may be free while the model files are not. The problem then appears after the feature is already sold.

## Tests worth having
- **Simple option against model:** Run the rules, the most common answer and each model on the same unseen cases. Expect: The chosen option is better by more than the difference between two repeated runs, and by enough to pay for its cost.
- **Something new:** Send cases that belong to none of the known groups, and cases in another language. Expect: The feature says that it does not know, or asks a person. It does not choose the most common label.
- **Model is gone:** Block the current model in a test environment and switch to the second option. Expect: The switch needs only configuration, the test passes the agreed limit, and new results carry the new model name.
- **Better on the topic, worse elsewhere:** Compare a fine-tuned model with its base model on the training topic and on general cases. Expect: You can see gains and losses separately. A loss above the agreed limit stops the release.
- **Bill for a real day:** Send one day of real, permitted input through the option, with normal retries and quiet hours. Expect: The measured cost per accepted result is close to the estimate that led to the choice.

## discourse/discourse
Discourse, a forum server. Its AI plugin is in the same repository. The examples are the detection of spam and of the mood of posts. License: GPL-2.0.

**Chose:** Ready-made models behind a setting. For spam, a site can add a cheap model for the clear cases and keep a large language model for the rest.

**Limits of this example:** The spam figures come from 155 posts of one forum and measure agreement with the large model, not with a person. If both are wrong, the figure does not show it. The mood of a post keeps one stored name when the language model behind it changes, so old and new results cannot be told apart by that name.

**Code and documents:**
- Two limits, 5% and 90%, separate the clear cases from the ones that need the expensive model. https://github.com/discourse/discourse/blob/628c7bc14720/plugins/discourse-ai/lib/ai_moderation/spam_scanner.rb#L21-L25
- The site owner chooses between three kinds of model for the same task. https://github.com/discourse/discourse/blob/628c7bc14720/plugins/discourse-ai/config/settings.yml#L39-L45
- The default is a small open model made for this one task. The other two kinds have their own fixed names for stored results. https://github.com/discourse/discourse/blob/628c7bc14720/plugins/discourse-ai/lib/sentiment/constants.rb#L6-L11
- One function decides under which model name a result is stored. https://github.com/discourse/discourse/blob/628c7bc14720/plugins/discourse-ai/lib/sentiment/post_classification.rb#L70-L84

**What the authors wrote** (the part after the quote is our reading):
- 2026-10-30 (pull request, merged): "On 155 recent meta scans, the hybrid settled 74% of posts without the LLM and agreed with the LLM on all of them; decision-only at 50% agreed on 96.8% with no false flags." The team compared the cheap model alone, and the mix, with the model it already used, on recent posts of its own forum. https://github.com/discourse/discourse/pull/45413
- 2026-05-18 (pull request, merged): "which blocked sites that could not run those models" A small open model is cheap to use but still has to run somewhere. Sites without such a server got a second option through a language model. https://github.com/discourse/discourse/pull/40136

## paperless-ngx/paperless-ngx
Paperless-ngx, a document archive that people run on their own server. It files scanned documents under sender, type and tags. License: GPL-3.0.

**Chose:** Written rules, or a small classifier that each installation trains on its own documents. A large language model is an extra that is off by default.

**Limits of this example:** The documentation explains where the classifier fails, but we found no published test of its accuracy against the language model. The confidence limit is a setting, and its best value depends on the documents of each user.

**Code and documents:**
- Plain word rules and the trained option stand side by side. The user chooses for each tag. https://github.com/paperless-ngx/paperless-ngx/blob/a33bc003d956/docs/advanced_usage.md#L28-L41
- The limits of a small model. It needs enough examples, also of documents that belong to no group. https://github.com/paperless-ngx/paperless-ngx/blob/a33bc003d956/docs/advanced_usage.md#L86-L98
- An answer below the limit is left empty. https://github.com/paperless-ngx/paperless-ngx/blob/a33bc003d956/src/documents/classifier.py#L45-L66
- Training is skipped when no document or label has changed. https://github.com/paperless-ngx/paperless-ngx/blob/a33bc003d956/src/documents/classifier.py#L352-L369
- The warning about privacy and cost stands before the steps to turn the language model on. https://github.com/paperless-ngx/paperless-ngx/blob/a33bc003d956/docs/advanced_usage.md#L102-L113

**What the authors wrote** (the part after the quote is our reading):
- 2025-07-03 (pull request, merged): "these kinds of features should forever and always remain **opt-in**" The author added language models next to the small classifier and did not want them to replace it. https://github.com/paperless-ngx/paperless-ngx/pull/10319
- 2026-02-25 (pull request, merged): "it gets always assigned to correspondent ABC instead of just staying unassigned" In that archive 806 of 1346 documents came from one sender, and new documents were filed there by mistake. The change balances the training data and adds a confidence limit. https://github.com/paperless-ngx/paperless-ngx/pull/12164

## immich-app/immich
Immich, a photo and video library that people run on their own server. It searches pictures by description and groups faces. License: AGPL-3.0.

**Chose:** Open models as they are. The project publishes a table of measurements, and the user picks a model by language and memory.

**Limits of this example:** The figures come from public test sets, not from the photos of the user. The permission for the face models was given to this project and does not cover other people's commercial use, so the project cannot be copied without checking this.

**Code and documents:**
- The need of the user comes before the ranking. https://github.com/immich-app/immich/blob/85f70ad871b6/docs/docs/features/searching.md#L46-L48
- Memory, time and quality are listed for each language, and a mark shows the models that no other model beats without a drawback. https://github.com/immich-app/immich/blob/85f70ad871b6/docs/docs/features/searching.md#L82-L96
- The cost of switching. All pictures must be processed again, because results of two models do not fit together. https://github.com/immich-app/immich/blob/85f70ad871b6/docs/docs/features/searching.md#L61-L71
- The licence of the model files differs from the licence of the code. https://github.com/immich-app/immich/blob/85f70ad871b6/machine-learning/README.md#L38-L42

**What the authors wrote** (the part after the quote is our reading):
- 2023-10-29 (pull request, merged): "particularly due to the hosting server being intermittently unavailable" The project now prepares and hosts its own copies of the model files instead of depending on another project's server. https://github.com/immich-app/immich/pull/4700

## google/magika
Magika, a tool from Google that recognises the type of a file from its content. It runs on a normal processor and in the browser. License: Apache-2.0.

**Chose:** Its own small model, a few megabytes in size. For file types with a clear signature, version 2.0 now asks fixed rules first.

**Limits of this example:** This is the exception, not the usual start. It has about 100 million example files and serves one narrow task at Google's scale. The model files and measurements are public, but we found no published training data, so you cannot simply repeat the training. Version 2.0 was a test release on 24 December 2026.

**Code and documents:**
- The result on the project's own test set, the time per file on one processor, and a separate confidence limit for each file type. https://github.com/google/magika/blob/d7f66fcfe869/README.md#L50-L55
- The newest model versions are listed with a date, the average accuracy and what changed in the training. https://github.com/google/magika/blob/d7f66fcfe869/assets/models/CHANGELOG.md#L7-L17
- The tool may give a general answer. It keeps the raw answer of the model apart from its own. https://github.com/google/magika/blob/d7f66fcfe869/website-ng/src/content/docs/core-concepts/how-magika-works.md#L13-L16
- The order is the user's rules, then built-in checks, then the model. A rule can also reject an answer of the model. https://github.com/google/magika/blob/d7f66fcfe869/rust/rules/README.md#L52-L59

**What the authors wrote** (the part after the quote is our reading):
- 2025-03-17 (pull request, merged): "There was a regression in detecting CSVs" The average accuracy stayed at about 99%, but one file type had become worse. A user found it, and the answer was a newly trained model. https://github.com/google/magika/pull/988
- 2026-09-23 (pull request, merged): "Identify files with format rules before inference." More than two years after the first release, the project added rules before the model, at first as an option that was off. On its small test folder the run took 162 instead of 174 milliseconds with rules first. With rules alone it took 15, but the model is then not loaded and some files get no answer. https://github.com/google/magika/pull/1487

## Lessons
- Collect and check your own test cases first. They outlive every model and make all later choices cheaper.
- Start with rules or a ready-made model. Move to fine-tuning or training only when the test shows a gap that better instructions, examples or input cannot close.
- A narrow task with stable labels is the best reason for a small model of your own. A classifier on a normal processor is a small project, but a language model is not.
- Mixing often beats choosing one. Let the cheap option answer only where it is sure.
- A fine-tuned model has a double end date, its own and that of its base model. Keep the examples, so that you can repeat the work.
- An average can hide one group that got worse. Look at the result for each language, type or customer group before a release.
- Changing the model can make all stored results old. Count the cost of processing them again as part of the price of switching.

## What this does not show
['In the parts we read, none of these four projects fine-tunes a language model. The team reports on this page do.', 'None of these projects publishes a full cost comparison between an API, a rented model and its own model for the same work.', 'We read the code and the discussions. We did not run the models or repeat the measurements.', 'Contracts and data protection law are not covered. The licence notes are a list of what to check, not legal advice.']

Links checked on 2026-12-24. No person has reviewed this page yet.

Online: https://glak.dev/architectures/choose-a-model-or-train-your-own/
