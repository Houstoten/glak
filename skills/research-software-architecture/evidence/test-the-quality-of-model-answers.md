# Find out whether a prompt or model change makes the answers better

Measure the quality of a language model feature before a release and after it, although the same question can get a different answer each time.

## In short

**Usual way:** Ordinary teams start with a small list of cases and read the answers themselves; a judge model and automatic runs come later. This order is our judgement. A 2026 survey by a company that sells such tools says that 87% of the teams that answered run such tests and 70% use a judge model, but these teams build agents and are not typical. You need more when several people change prompts, or when you cannot tell a better answer from chance.

**Simpler option:** Keep 20 to 50 real inputs in a file, each with the expected result or a short note on what a good answer must contain. Run them by hand before each change of prompt or model, check what code can check, and read the rest yourself. Do this for the old and the new version. It stops being enough when reading takes too long, when several people change the prompt, or when results move although nothing has changed.

**Too much when:** It is a first trial for a few colleagues who read every answer. The feature is used rarely, a person always corrects the text, and a poor answer costs seconds.

**Traps:**
- **The old and the new version are measured on the same cases, with the same rules and the same number of runs.** The score rises, but only because an easier case was added.
- **One run is not treated as proof.** A lucky run is released, and the next run of the same code is lower.
- **A check that could not run is visible and never counts as passed.** The judge is out of service, failed cases disappear from the average, and the number looks good.
- **The judge model has been compared with people on this kind of answer.** The judge prefers long answers, and the team makes the product more wordy.

**Try first:** Run the same version twice with the full method. Expect: The report says that no clear difference was found.

**Sources:**
- OpenAI documentation, evaluation best practices: "Use human feedback to calibrate automated scoring." https://developers.openai.com/api/docs/guides/evaluation-best-practices
- Hamel Husain, consultant, about Rechat, a product for real estate agents, 2024: The assistant improved quickly through prompt changes and then stopped improving. They added simple checks for each feature, run in the normal build, then a tool for reading real conversations, and after that scoring by people and a model. Rechat has hundreds of the simple checks and adds new ones from failures. https://hamel.dev/blog/posts/evals/
- discourse/discourse: An exact value, a text pattern or an expected tool call is checked by code. The judge is used only when none of these is given. https://github.com/discourse/discourse/blob/6693a3b5545d/plugins/discourse-ai/evals/lib/workbench.rb#L477-L507
- google-gemini/gemini-cli: Only tests that always pass may block a change. New tests start in the nightly group and can move up later. https://github.com/google-gemini/gemini-cli/blob/2c4e541ce7e0/evals/README.md#L96-L108
- PostHog/posthog: Three runs per case give a quick look and five are used before a release. The chance that all runs pass falls with their number, so numbers with different counts cannot be compared. https://github.com/PostHog/posthog/blob/91bf421c3992/.agents/skills/writing-evals/references/evaluating-a-change.md#L25-L31

## Fits when
- A feature sends text to a language model, and its prompt, tools or model will change again.
- Users report wrong answers, and a correction for one case may damage others.
- You want to move to a cheaper or newer model and need to know what gets worse.

## Too much when
- It is a first trial for a few colleagues who read every answer.
- The feature is used rarely, a person always corrects the text, and a poor answer costs seconds.
- The result can be checked fully by ordinary code. Then normal tests with a stored or fake model answer are enough.

## Simpler option
Keep 20 to 50 real inputs in a file, each with the expected result or a short note on what a good answer must contain. Run them by hand before each change of prompt or model, check what code can check, and read the rest yourself. Do this for the old and the new version. It stops being enough when reading takes too long, when several people change the prompt, or when results move although nothing has changed.

## What most teams do
Ordinary teams start with a small list of cases and read the answers themselves; a judge model and automatic runs come later. This order is our judgement. A 2026 survey by a company that sells such tools says that 87% of the teams that answered run such tests and 70% use a judge model, but these teams build agents and are not typical. You need more when several people change prompts, or when you cannot tell a better answer from chance.

**The examples below:** Discourse, with a list of cases, simple checks and a judge, is closest to the usual way. Gemini CLI and PostHog run many repeated tests with statistics, because their agents are a main product.
- OpenAI documentation, evaluation best practices (official docs): "Use human feedback to calibrate automated scoring." A large provider recommends tests that fit the task, and checking automatic scores against people. https://developers.openai.com/api/docs/guides/evaluation-best-practices
- State of Agent Engineering (survey): "87% of teams now run evals" A survey from November and December 2026 with 1,106 answers. The company sells tools for this work, so the share is probably higher than in ordinary teams. https://www.langchain.com/state-of-agent-engineering
- Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena (study): "position, verbosity, and self-enhancement biases" A 2023 study found that strong judge models often agree with people, but can prefer a position, a longer answer or their own style. https://arxiv.org/abs/2306.05685

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Hamel Husain, consultant, about Rechat, a product for real estate agents, 2024:** The assistant improved quickly through prompt changes and then stopped improving. They added simple checks for each feature, run in the normal build, then a tool for reading real conversations, and after that scoring by people and a model. Rechat has hundreds of the simple checks and adds new ones from failures. "Addressing one failure mode led to the emergence of others, resembling a game of whack-a-mole." **For you:** Begin with checks in ordinary code, for each feature, and make it easy to read real conversations. The judge model comes later. The author sells something here: The author sells consulting and courses about this subject. https://hamel.dev/blog/posts/evals/
- **OpenAI, maker of ChatGPT, 2025:** Their tests and a trial with a small number of users looked good, but some expert testers felt that the model behaved slightly wrong. They released it, and it agreed with users too much. They took the release back. "Our offline evals weren't broad or deep enough to catch sycophantic behavior" **For you:** Good scores show only what you thought of measuring. If people who read answers feel that something is wrong, stop, find out what it is, and make it a new case before the release. https://openai.com/index/expanding-on-sycophancy/
- **LinkedIn, a network for work contacts, 2024:** They reached 80% of the wanted experience in the first month and needed four more months to try to pass 95%. People scored up to 500 conversations a day with written guidelines. Results took a day or more, and automatic scoring was still unfinished. "Evaluating the quality of our answers turned out to be more difficult than anticipated." **For you:** Write down what a good answer is before you score. You do not need 500 conversations a day, but you do need time after the first good demo. https://www.linkedin.com/blog/engineering/generative-ai/musings-on-building-a-generative-ai-product

## Patterns in it
- [Agent Evaluation](patterns/agent-evaluation.md): Runs the real feature on a fixed list of cases and gives each result a score. Such a run is often called an "eval".
- [Dataset Tiering](patterns/dataset-tiering.md) (optional): Splits the cases into a small set that must always pass and a larger one that is followed over time.
- [LLM as Judge](patterns/llm-as-judge.md) (optional): Lets another model score answers that code cannot check, with a written rule. Its scores need checking too.
- [Human-in-the-Loop (Approval Gate)](patterns/human-in-the-loop.md): People write or confirm the expected results, read the misses, and mark a sample to test the judge.
- [Prompt Versioning](patterns/prompt-versioning.md): Records which prompt, model, cases and scoring rule made a number. Otherwise two numbers cannot be compared.
- [Trajectory Logs](patterns/trajectory-logs.md) (optional): Keeps the steps and tool calls of a run, so that a person can see why it failed.
- [Production Regression Detection](patterns/production-regression-detection.md) (optional): Follows the quality of real answers after the release and warns when it falls.
- [Canary Deployment](patterns/canary-deployment.md) (optional): Gives the new version to a few users first, because the test cases never cover everything.

## Related pages
- [Choose a ready-made model, adapt an open one, or train your own](choose-a-model-or-train-your-own.md)
- [Connect an application to a language model and keep the model replaceable](connect-an-app-to-language-models.md)
- [Generate and deliver scheduled reports written by an LLM](write-scheduled-reports-with-an-llm.md)
- [Talk with a voice assistant in real time](talk-with-a-voice-assistant-in-real-time.md)

## How it fits together
Our summary, not evidence.
1. Collect cases from real use and from reported errors. Remove personal data and secrets, or ask for permission. Add rare and harmful cases by hand. Keep some cases aside that nobody looks at while changing the prompt, or the prompt will fit only the known cases.
2. Write the expected result for each case. Two people should agree on it; if they do not, the rule is unclear.
3. Choose the cheapest check that works. Use exact values, patterns or a look at the changed data first, and a judge model only for the rest.
4. Test the judge before you use it. Let people score a sample of good and bad answers, and compare. Ask for pass or fail with a clear rule. When it compares two answers, also swap their order.
5. Use test accounts and replace tools that send, pay or delete, because a run executes the real feature. Run the old version several times to see how far the score moves by itself. Then run the new version on the same cases with the same number of runs.
6. Compare case by case. Read every new miss and decide whether the answer, the case or the scoring rule is wrong.
7. Stop the change if a must-pass case gets worse. Follow the other cases as a trend.
8. Run a small, stable set when a prompt, tool or model changes, and the full set at night or before a release. Set a limit for the cost.
9. After the release, look at user corrections, complaints and a sample of answers. Turn each confirmed error into a new case.

## What must stay true
- **The old and the new version are measured on the same cases, with the same rules and the same number of runs.** The score rises, but only because an easier case was added.
- **One run is not treated as proof.** A lucky run is released, and the next run of the same code is lower.
- **A check that could not run is visible and never counts as passed.** The judge is out of service, failed cases disappear from the average, and the number looks good.
- **The judge model has been compared with people on this kind of answer.** The judge prefers long answers, and the team makes the product more wordy.
- **A new case fails with the old version, or it is known why it passes.** A test that always passes seems to confirm a prompt change that did nothing.
- **Errors from real use return to the list of cases.** The tests stay green while users see the same new error every day.

## Tests worth having
- **No change:** Run the same version twice with the full method. Expect: The report says that no clear difference was found.
- **Damaged prompt:** Remove an important sentence from the prompt on purpose. Expect: At least one case fails clearly. If not, the cases are too easy.
- **Judge under test:** Give the judge ten answers that people marked as wrong, among them a long and polite one. Expect: It refuses them. If it does not, change its rule before you use its scores.
- **Swapped order:** Let the judge compare the same two answers twice, with the order changed. Expect: The same answer wins. Otherwise count the result as a draw.
- **Judge not available:** Block the judge model during a run. Expect: The run is marked as incomplete or failed. The average does not go up.
- **Provider error:** Let the provider return error 503 for some calls. Expect: The report shows a technical error, not poor quality, and says how many cases are missing.
- **Error from a user:** Take a confirmed complaint from last week and look for it in the cases. Expect: There is a case for it, and it failed before the correction.

## discourse/discourse
Forum software written in Ruby. Its AI plugin summarises, translates, answers and finds spam. License: GPL-2.0.

**Limits of this example:** This is close to the usual way, a list of cases, simple checks and a judge for free text. In the three files linked here, the judge that compares versions sees the candidates in the order given, and we found no comparison of the judge with people. We did not search the rest of the project for one. A case without any expected result counts as passed.

**Code and documents:**
- An exact value, a text pattern or an expected tool call is checked by code. The judge is used only when none of these is given. https://github.com/discourse/discourse/blob/6693a3b5545d/plugins/discourse-ai/evals/lib/workbench.rb#L477-L507
- The test uses the same spam agent as the product, not a copy of its prompt. https://github.com/discourse/discourse/blob/6693a3b5545d/plugins/discourse-ai/evals/lib/runners/spam.rb#L13-L35
- For a comparison, the judge gets the written rule and all candidates in one prompt, in the order in which they were given. https://github.com/discourse/discourse/blob/6693a3b5545d/plugins/discourse-ai/evals/lib/judge.rb#L155-L179

**What the authors wrote** (the part after the quote is our reading):
- 2026-05-18 (commit): "Two production bugs in the post raw translator, both surfacing on German" Two errors from real use led to a new prompt. The linked change in the separate repository of test cases adds a case for each, and both failed with the model in use. https://github.com/discourse/discourse/commit/71443be51a99
- 2026-05-19 (commit): "schema accuracy originally flaky is now 5/5 PASSING on qwen and Gemini" User tests showed that an agent was unreliable. The commit message reports five passes out of five on two models, not a single success. https://github.com/discourse/discourse/commit/fbcbdc46d816
- 2025-11-18 (pull request, merged): "run the same evals across multiple personas or multiple LLMs and have a judge model declare a winner" The team wanted to compare prompts and models on the same cases. https://github.com/discourse/discourse/pull/36027

## google-gemini/gemini-cli
Coding agent from Google that works in a terminal, written in TypeScript. License: Apache-2.0.

**Limits of this example:** It chose differently. The rules are checked by code and by the pass rate of many nights, which needs many paid runs. A test that passes only half of the time in a change is accepted, so a small loss of quality can go through.

**Code and documents:**
- Only tests that always pass may block a change. New tests start in the nightly group and can move up later. https://github.com/google-gemini/gemini-cli/blob/2c4e541ce7e0/evals/README.md#L96-L108
- A test must fail before the prompt is changed. Otherwise it does not show that the change helped. https://github.com/google-gemini/gemini-cli/blob/2c4e541ce7e0/evals/README.md#L67-L75
- A change is checked with stable tests and up to four attempts. If a test also fails on the main branch, the change is not blamed. https://github.com/google-gemini/gemini-cli/blob/2c4e541ce7e0/evals/README.md#L249-L261
- The limits for a stable test are fixed in code, 60 percent every night and 80 percent over six nights. https://github.com/google-gemini/gemini-cli/blob/2c4e541ce7e0/scripts/get_trustworthy_evals.js#L18-L21

**What the authors wrote** (the part after the quote is our reading):
- 2026-03-02 (pull request, merged): "Avoid failures due to 503 errors." The tests no longer block a change, because errors of the model service had made them fail. https://github.com/google-gemini/gemini-cli/pull/20870
- 2026-03-03 (pull request, merged): "to minimize the impact of future failures" Hours later the block came back, only for changes of prompts and tools. The author had meanwhile found and corrected a real regression, a new error in existing behaviour, behind the failures. https://github.com/google-gemini/gemini-cli/pull/20898
- 2026-01-19 (pull request, merged): "it's expected that a subset of tests won't meet the bar for being PR-blocking" Tests that were not stable enough moved to the nightly run instead of being deleted. https://github.com/google-gemini/gemini-cli/pull/17030

## PostHog/posthog
Product analytics application written in Python and TypeScript, with an AI assistant. License: MIT, except for the folder "ee".

**Limits of this example:** This is more than most teams need. It has its own test program, statistics and versions for scoring rules. Even so, the comparison of two runs is done by hand from exported files.

**Code and documents:**
- Three runs per case give a quick look and five are used before a release. The chance that all runs pass falls with their number, so numbers with different counts cannot be compared. https://github.com/PostHog/posthog/blob/91bf421c3992/.agents/skills/writing-evals/references/evaluating-a-change.md#L25-L31
- Must-pass checks are kept apart from goals. Each miss is assigned to the scoring rule, to the instructions or to a fair choice by the agent. https://github.com/PostHog/posthog/blob/91bf421c3992/.agents/skills/writing-evals/references/evaluating-a-change.md#L44-L58
- If the judge breaks, the score is zero and is not left out of the average. The reason is stored with the score, because a zero alone looks like a poor answer. A scorer can still leave out a case on purpose. https://github.com/PostHog/posthog/blob/91bf421c3992/products/posthog_ai/eval_harness/scorers/judged.py#L119-L127

**What the authors wrote** (the part after the quote is our reading):
- 2026-10-08 (pull request, merged): "Suites swing between runs of the same commit" One average per run could not answer whether a change had helped. The report now shows the likely range and the cases that change between runs. https://github.com/PostHog/posthog/pull/114092
- 2026-03-09 (pull request, merged): "If we change the LLM judge prompt or model, we need to make sure this still classifies actionability correctly." This judge is part of the product and sorts incoming issues. It got its own cases with known answers. https://github.com/PostHog/posthog/pull/50359
- 2026-12-08 (pull request, merged): "A new scorer version for any scoring change." The new guide keeps old and new scoring rules apart, so that their results are not mixed. https://github.com/PostHog/posthog/pull/150036

## Lessons
- Begin with real errors. Discourse turned reports from use into cases.
- Let code check what code can check. A judge model comes last in Discourse, and Gemini CLI's own advice is to test actions, not exact wording.
- Run a case more than once. All three projects do this in at least part of their work.
- Block a change only with tests that are stable, and keep technical errors apart from poor answers (Gemini CLI).
- Treat the judge as code with errors of its own. It needs a version, known answers and a visible failure (PostHog).

## What this does not show
We read the code and did not run it. The size of the first list, the test with swapped order, the comparison of the judge with people and the loop back from real use are our advice, supported by the sources in the common-practice file. No example here shows a complete measurement after the release. Pages with related answers are "roll-out-features-gradually" for a release in steps, "get-reliable-structured-output-from-a-model" for checks on every single answer, and "limit-prompt-injection-and-data-leaks" for hostile input, which needs its own cases.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/test-the-quality-of-model-answers/
