# Get data in a fixed form from a language model, and trust only what was checked

Turn free text or an image into named fields that a program can store, and notice when the answer is refused, cut off or simply wrong.

## In short

**Usual way:** The usual way today is one schema class in the code, sent through the provider's structured output setting with its official library. The large providers recommend this over asking for JSON in the prompt; we found no survey that counts how many teams do it. Checks of the meaning are often added later, which is our judgement. You need them when valid answers with wrong values reach your data.

**Simpler option:** Describe the fields as one small class in your code, pass it to the provider's structured output setting through its official library, and let the library parse the answer. If parsing fails, show an error and let the user try again. This is enough while a person looks at the result before it is saved. Add the checks below when results are saved without a person, when wrong values pass the form check, or when you support several providers.

**Too much when:** A person reads the answer as text and nothing is stored from it. The input already has a fixed form. Use a normal parser for JSON, CSV or a web page with structured data.

**Traps:**
- **Nothing is stored before the whole answer has ended normally and passed all checks.** A list that was cut off after 40 of 60 entries can look like a complete, valid list.
- **The right form is never taken as proof that the content is right.** The receiver of a letter is saved as its sender, because both are valid names.
- **An id from the model is used only if it was offered to the model and the user may still see it.** The model names an id that belongs to a deleted or private record, and it is linked.
- **A missing value can be reported as missing.** A field without a "null" option makes the model invent an invoice number.

**Try first:** Set a very small limit for the answer and send a long document. Expect: The error names the limit. Nothing is saved, and the same call is not repeated with the same limit.

**Sources:**
- OpenAI documentation, structured outputs: "We recommend always using Structured Outputs instead of JSON mode when possible." https://developers.openai.com/api/docs/guides/structured-outputs
- A Microsoft team that builds prototypes with customers, 2026: A model turned shift logs into JSON for other programs. Every answer was valid JSON, but none had all required sections filled. They then copied known values such as times and ids with ordinary code and asked the model only for judgements. Later test runs met the schema completely. https://devblogs.microsoft.com/microsoft-frontier-company-engineering/separating-deterministic-extraction-from-ai-inference/
- mealie-recipes/mealie: The schema class goes with the request. An answer that was cut off or stopped by a content filter becomes an error before anything is parsed. https://github.com/mealie-recipes/mealie/blob/0a33f31f87c3/mealie/services/openai/openai.py#L500-L522
- paperless-ngx/paperless-ngx: The model may link a name to an existing entry only by an id from the list it was given. Other links are ignored. https://github.com/paperless-ngx/paperless-ngx/blob/c4b1c264c9e6/src/paperless_ai/base_model.py#L210-L245
- pydantic/pydantic-ai: A cut-off answer that cannot be parsed ends the run at once, with an error that names the limit. https://github.com/pydantic/pydantic-ai/blob/7ab1a8a4fa54/docs/output.md#L1141-L1146

## Fits when
- A program, not a person, reads the model's answer, for example to fill a form, set tags or start a next step.
- The answer is saved or triggers an action, so a wrong field causes work for somebody later.
- Different models or providers may give the answer, now or after an upgrade.

## Too much when
- A person reads the answer as text and nothing is stored from it.
- The input already has a fixed form. Use a normal parser for JSON, CSV or a web page with structured data.
- The model only picks one of a few words and a wrong pick is harmless. One field with a fixed list is enough.

## Simpler option
Describe the fields as one small class in your code, pass it to the provider's structured output setting through its official library, and let the library parse the answer. If parsing fails, show an error and let the user try again. This is enough while a person looks at the result before it is saved. Add the checks below when results are saved without a person, when wrong values pass the form check, or when you support several providers.

## What most teams do
The usual way today is one schema class in the code, sent through the provider's structured output setting with its official library. The large providers recommend this over asking for JSON in the prompt; we found no survey that counts how many teams do it. Checks of the meaning are often added later, which is our judgement. You need them when valid answers with wrong values reach your data.

**The examples below:** Mealie is close to the usual way. Paperless-ngx adds checks because its answers point to existing records, and Pydantic AI is a library that must serve many kinds of applications.
- OpenAI documentation, structured outputs (official docs): "We recommend always using Structured Outputs instead of JSON mode when possible." A widely used provider makes the schema setting its recommended way. The same page warns that values can still be wrong. https://developers.openai.com/api/docs/guides/structured-outputs
- Gemini API documentation, structured output (official docs): "always validate values in your application" Google also separates correct form from correct content and leaves the second to the application. https://aistudio.google.com/docs/structured-output
- Claude documentation, structured outputs (official docs): "a response might not match your schema" Anthropic says that in rare cases even the form can be wrong. The same page tells you to check the stop reason before parsing, because a refusal or the token limit can end an answer early. https://platform.claude.com/docs/en/build-with-claude/structured-outputs

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **A Microsoft team that builds prototypes with customers, 2026:** A model turned shift logs into JSON for other programs. Every answer was valid JSON, but none had all required sections filled. They then copied known values such as times and ids with ordinary code and asked the model only for judgements. Later test runs met the schema completely. "Asking an LLM to “generate” them is asking it to be a copy machine that sometimes makes mistakes." **For you:** Do not ask the model for a value that your code already has. The test used invented logs and measured whether fields were present, not whether they were true. The author sells something here: Microsoft sells models and cloud services, but the article does not depend on them. https://devblogs.microsoft.com/microsoft-frontier-company-engineering/separating-deterministic-extraction-from-ai-inference/
- **GoDaddy, a large seller of domains and hosting, about its customer support chat, 2024:** At first they wrote their own parser for the four or five ways in which the model broke the format. The provider's function setting helped, but 1% of answers from the smaller model and 0.25% from the larger one were still invalid. "However, it is crucial to validate the outputted responses." **For you:** Use the provider's setting instead of your own parser, and still handle an invalid answer. The numbers are from 2023 and 2024 models, so count your own. https://www.godaddy.com/resources/news/llm-from-the-trenches-10-lessons-learned-operationalizing-models-at-godaddy
- **Aider, an open-source coding assistant, 2024:** They compared plain text and JSON for returning program code, with several models. Most models made more syntax errors in JSON, and one scored lower even without syntax errors. Aider stayed with plain text. "LLMs produce lower quality code if they're asked to return it as part of a structured JSON response." **For you:** This disagrees with using a schema for everything. Keep a schema for short fields, and take long text or code as plain text. Models have changed since, so repeat the test. https://aider.chat/2024/08/14/code-in-json.html

## Patterns in it
- [Structured Output](patterns/structured-output.md): Sends a schema, which is a description of the allowed fields and types, and asks the provider to keep the answer in that form.
- [Data Transfer Object](patterns/data-transfer-object.md): Keeps the answer in a small class of its own. It is turned into a real record only after the checks.
- [Input Validation](patterns/input-validation.md): Checks the values in ordinary code, because an answer in the right form can still be wrong.
- [Self-Correction Loop](patterns/self-correction-loop.md) (optional): Sends the exact error back to the model and asks once more. Useful for a wrong value, useless for an answer that was cut off.
- [Retry](patterns/retry.md) (optional): Repeats a call after a network or server error, with a limit shared with the correction above.
- [Timeout](patterns/timeout.md): Ends a call that takes too long, so that a form or a job does not wait forever.
- [Adapter](patterns/adapter.md) (optional): Hides how each provider takes a schema and reports a refusal. Needed with more than one provider.
- [Prompt Versioning](patterns/prompt-versioning.md) (optional): Stores which prompt, schema and model made a result, so that old results can be found and made again.
- [Human-in-the-Loop (Approval Gate)](patterns/human-in-the-loop.md) (optional): Lets a person confirm results that failed a check or that are costly when wrong.

## Related pages
- [Connect an application to a language model and keep the model replaceable](connect-an-app-to-language-models.md)
- [Generate and deliver scheduled reports written by an LLM](write-scheduled-reports-with-an-llm.md)
- [Convert uploaded videos and deliver them](convert-and-deliver-video.md)
- [Keep an outside API from leaking into the code](wrap-a-third-party-api.md)

## How it fits together
Our summary, not evidence.
1. Write one small, flat schema. Give each field a clear name and a description. Keep every field required, but allow "null" for a value that the input may not contain, so that the model need not invent one. Do not ask for a value that your code already has, such as an id or a date; add it afterwards. Take program code and long texts as plain text, because some models make more mistakes when they must write them inside JSON.
2. Keep the schema and the class in one place, so that they cannot differ. Give the schema a version number.
3. Send the input with the schema through the provider's structured output setting. Use a time limit and enough room for the whole answer.
4. Look first at why the model stopped. Handle a refusal, a cut-off answer and a normal end as three different results, before parsing. Treat any other reason as a failure.
5. Parse the answer into the class. Check limits that providers do not enforce, such as the length of a text.
6. Check the meaning with ordinary code. Does an id exist, and may this user see it? Do counts and sums fit? Does a quoted sentence stand in the input?
7. If a check fails, send the error back at most once or twice. For a cut-off answer, raise the limit or split the input instead. After a refusal, do not repeat the same call.
8. If it still fails, save nothing. Keep the input, mark the item as failed and show it to a person.
9. Save the result with the versions of schema, prompt and model. A reader of stored results must know which versions it understands.
10. When you stream, treat each part as a preview. Save, send or count only after the final check.

## What must stay true
- **Nothing is stored before the whole answer has ended normally and passed all checks.** A list that was cut off after 40 of 60 entries can look like a complete, valid list.
- **The right form is never taken as proof that the content is right.** The receiver of a letter is saved as its sender, because both are valid names.
- **An id from the model is used only if it was offered to the model and the user may still see it.** The model names an id that belongs to a deleted or private record, and it is linked.
- **A missing value can be reported as missing.** A field without a "null" option makes the model invent an invoice number.
- **Old stored results are not read with the rules of a new schema.** After an upgrade, saved suggestions appear in the wrong field or cause an error.

## Tests worth having
- **Cut-off answer:** Set a very small limit for the answer and send a long document. Expect: The error names the limit. Nothing is saved, and the same call is not repeated with the same limit.
- **Refusal:** Use a fake provider that returns a refusal with a successful HTTP status. Expect: The program reports a refusal, not a parsing error, and does not repeat the call.
- **Valid form, wrong meaning:** Return valid JSON with an id that was never offered, a sum that does not fit, and one list entry too few. Expect: Each problem is found by code. No record is changed.
- **Value not in the input:** Send an invoice without a number. Expect: The field is empty. No number was invented.
- **Provider ignores the schema:** Return the JSON inside a Markdown code block, and in a second run return a normal sentence. Expect: The first is either read or refused by a clear rule. The second is an error, never an empty record. The number of calls stays under the limit.
- **Old results after an upgrade:** Store a result, change the schema and its version, then open the old item. Expect: The old result is read with its own rules or made again.
- **Stream breaks:** Close the connection after half of the answer. Expect: The preview disappears or is marked as incomplete. No message was sent and nothing was saved.

## mealie-recipes/mealie
Recipe manager that people host themselves, written in Python and Vue. It can read recipes and ingredients with a language model. License: AGPL-3.0.

**Limits of this example:** This is the usual way, one schema class per task, a call through the official library and an error if it fails. The model is not asked to correct its answer. In the three files linked here, we found no separate handling of a refusal message; an empty answer simply fails to parse. The confidence number compares words with the original text. It is a hint, not a proof.

**Code and documents:**
- The schema class goes with the request. An answer that was cut off or stopped by a content filter becomes an error before anything is parsed. https://github.com/mealie-recipes/mealie/blob/0a33f31f87c3/mealie/services/openai/openai.py#L500-L522
- Every ingredient line must have one result. A valid list with the wrong number of entries is refused. https://github.com/mealie-recipes/mealie/blob/0a33f31f87c3/mealie/services/parser_services/openai/parser.py#L176-L187
- Null characters and a code block around the JSON are removed. Then the class checks the answer, and a failure is raised, not hidden. https://github.com/mealie-recipes/mealie/blob/0a33f31f87c3/mealie/schema/openai/_base.py#L22-L42

**What the authors wrote** (the part after the quote is our reading):
- 2026-01-31 (pull request, merged): "Nowadays all major LLM providers support the structured output format, which is much better than our in-house solution." The project had described the JSON form in its prompts. It moved to the providers' setting, and the author says the prompts became much simpler. https://github.com/mealie-recipes/mealie/pull/6964
- 2026-09-11 (pull request, merged): "strict structured outputs) request without error, but don't actually enforce it" Some compatible providers accept the schema and then ignore it. The project now removes a code block around the answer and still checks the result itself. https://github.com/mealie-recipes/mealie/pull/8133
- 2026-10-15 (pull request, merged): "even though Groq answered with 200 OK" The library refused a good answer because of an unknown value in a field that the application never uses. Check strictly what you need, and ignore the rest. https://github.com/mealie-recipes/mealie/pull/8565

## paperless-ngx/paperless-ngx
Document archive that people host themselves, written in Python and Angular. A model can suggest title, tags, sender and dates. License: GPL-3.0.

**Limits of this example:** In the client and schema files we read, we found no separate check for a cut-off answer and no call to correct one. With servers that follow the OpenAI interface, it asks for a tool call with the schema instead of using the structured output setting. Too long lists and titles are shortened without a message. This is acceptable because the results are suggestions. An id that fails the check is dropped and the name is kept.

**Code and documents:**
- The model may link a name to an existing entry only by an id from the list it was given. Other links are ignored. https://github.com/paperless-ngx/paperless-ngx/blob/c4b1c264c9e6/src/paperless_ai/base_model.py#L210-L245
- The ids are looked up again with the rights of the user, because the data may have changed during the call. https://github.com/paperless-ngx/paperless-ngx/blob/c4b1c264c9e6/src/paperless_ai/matching.py#L24-L43
- Stored suggestions carry a version number. It is raised when the form or the meaning changes. https://github.com/paperless-ngx/paperless-ngx/blob/c4b1c264c9e6/src/documents/caching.py#L39-L50

**What the authors wrote** (the part after the quote is our reading):
- 2026-08-29 (pull request, merged): "complex nested schema seems to be really hard for some models" A schema with several levels had just been released. It was made flat again, and descriptions were added because tags appeared in wrong fields. The author says that the effect is hard to test. https://github.com/paperless-ngx/paperless-ngx/pull/13850
- 2026-07-25 (pull request, closed without a merge on GitHub): "the suggestion ends up being the recipient rather than the issuer" One user counted 254 of his own documents in a single run. In 84 of them the archive owner was the first suggested sender, so the form was valid and the meaning wrong. The project did not confirm the numbers. The pull request was closed without being merged, because a maintainer did not want to accept single changes to the prompt. https://github.com/paperless-ngx/paperless-ngx/pull/13294

## pydantic/pydantic-ai
Python library for building applications on language models. License: MIT.

**Limits of this example:** It chose differently. By default the error goes back to the model once, so a wrong answer can cost a second call. Whether the meaning is right depends on checks that the application adds. A cut-off answer that can still be parsed is treated as normal, so the reason for stopping still needs a look.

**Code and documents:**
- A cut-off answer that cannot be parsed ends the run at once, with an error that names the limit. https://github.com/pydantic/pydantic-ai/blob/7ab1a8a4fa54/docs/output.md#L1141-L1146
- A check written by the application can send the answer back. The number of such attempts is limited. https://github.com/pydantic/pydantic-ai/blob/7ab1a8a4fa54/docs/output.md#L861-L866
- For facts taken from a text, each fact carries an exact quote, and code looks for that quote in the text. https://github.com/pydantic/pydantic-ai/blob/7ab1a8a4fa54/docs/output.md#L959-L964

**What the authors wrote** (the part after the quote is our reading):
- 2026-11-04 (pull request, merged): "Neither error named the token limit." A cut-off answer had been sent again with the same limit until the attempts were used up. Now it fails after one request with the real cause. https://github.com/pydantic/pydantic-ai/pull/12406
- 2026-11-17 (pull request, merged): "after hitting the limit, don't keep sending the same request" The same correction for answers given as a tool call. Values that can be read but break a rule still get another attempt. https://github.com/pydantic/pydantic-ai/pull/13125

## Lessons
- Use the provider's schema setting, and check the result in your own code as well. Mealie met providers that accepted the setting and ignored it.
- Ask why the model stopped before you parse. Mealie and Pydantic AI both handle a cut-off answer as its own error.
- Check meaning with cheap code, such as counting entries (Mealie), accepting only offered ids (Paperless-ngx) or finding quotes in the text (Pydantic AI).
- Send an error back only if a second attempt can succeed. The same limit gives the same cut.
- Keep the schema flat and describe the fields. Paperless-ngx went back from a nested one.
- Give stored results a version, because the meaning of a field can change while its form stays the same.

## What this does not show
We read the code and did not run it. The advice to allow "null", to look at the stop reason and to expect wrong values in a valid form comes from the current documentation of Anthropic, OpenAI and Google, read on the check date. Providers support different parts of JSON Schema, so test your schema with each one. The limit of one or two corrections, storing the versions of prompt and model together, and showing failed items to a person are our advice; no example shows all of it. Related pages are "connect-an-app-to-language-models" for providers and streaming, "validate-input-at-the-edges" for checks in general, and "test-the-quality-of-model-answers" for measuring how often valid answers are wrong.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/get-reliable-structured-output-from-a-model/
