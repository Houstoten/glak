# Check input and data from outside systems

Turn every piece of outside data (requests, webhooks, files, partner responses) into known, typed values at the place where it enters. Wrong data gets a clear answer, and the code inside does not have to guess what it holds.

## In short

**Usual way:** The usual way is to declare the input fields with the validation of the web framework, return an error with status 400 or 422, and keep the most important rules in the database too. We are very sure of this. Many frameworks and libraries drop unknown fields silently unless you change a setting. You need more when you accept files, webhooks or data from partners.

**Simpler option:** Use the validation that your web framework already has. Declare one input type per endpoint, with required fields, types and maximum lengths, and return its errors as a 400 or 422 response. Keep unique and not-null constraints in the database. Add separate parsing for webhooks and files only when you receive them. Check what your library does with unknown fields: many drop them without a message, for example Pydantic by default. Refusing or reporting them needs a setting.

**Too much when:** The data comes from your own code in the same process and already has a type. Do not check it again at each function call. This does not hold for files, settings and rows that another of your own systems wrote: check those where you read them, and keep running with the last good version if they are wrong. A one-time script reads a file that you can inspect by hand. Stopping at the first error is enough.

**Traps:**
- **Code after the entry only receives values of the declared type and size.** Without data-transfer-object, a null or a list arrives where text was expected. The error appears deep in the code as a server error, or the wrong value is saved.
- **A field that the server does not understand is never silently lost in a request that reports success.** The client misspells a field, or mixes two kinds of update. It gets a success answer, and believes that a change was made that never happened.
- **Rules that depend on stored data are checked at the time of the write.** Without domain-model rules and constraints at the write, two requests that were both valid at the entry together create a duplicate or a negative stock.
- **One outside message cannot use unlimited memory or time.** A small archive unpacks to gigabytes, or a huge text reaches a database function, and the worker stops for all users.

**Try first:** Send null, a number, a list, an empty text and invalid bytes for each field, and an image instead of JSON. Expect: Each request gets a 4xx answer that names the problem. None gives a 500.

**Sources:**
- OWASP Input Validation Cheat Sheet: "Use your framework's validators or a schema validator to enforce field rules." https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html
- Cloudflare, a network and hosting company, 2025: A database change made an internal query return duplicate rows, so a generated settings file became too large. The program that read it had a limit of 200 entries. It noticed the problem but treated it as impossible and crashed, and customers' sites returned errors. https://blog.cloudflare.com/18-november-2025-outage/
- polarsource/polar: The size limit runs before the endpoint. A write without a declared length is refused. https://github.com/polarsource/polar/blob/3d956edc7e1d/server/polar/middlewares.py#L288-L315
- zulip/zulip: The guide keeps input errors at the edge. The inner function makes the complete change and should fail only for operational problems. https://github.com/zulip/zulip/blob/4351355c35c1/docs/tutorials/writing-views.md#L296-L310
- basecamp/fizzy: The total unpacked size is compared with the uploaded size, because the sizes written inside the archive cannot be trusted. https://github.com/basecamp/fizzy/blob/fe7292993ee7/app/models/zip_file/reader.rb#L18-L32

## Fits when
- Users, API clients, partner systems or files send data that your code stores or acts on.
- Wrong input now gives server errors, half-saved data or fields that are silently ignored.
- Several places check the same value in different ways.

## Too much when
- The data comes from your own code in the same process and already has a type. Do not check it again at each function call. This does not hold for files, settings and rows that another of your own systems wrote: check those where you read them, and keep running with the last good version if they are wrong.
- A one-time script reads a file that you can inspect by hand. Stopping at the first error is enough.
- A partner sends 200 fields and you need three. Check those three and do not describe the rest.

## Simpler option
Use the validation that your web framework already has. Declare one input type per endpoint, with required fields, types and maximum lengths, and return its errors as a 400 or 422 response. Keep unique and not-null constraints in the database. Add separate parsing for webhooks and files only when you receive them. Check what your library does with unknown fields: many drop them without a message, for example Pydantic by default. Refusing or reporting them needs a setting.

## What most teams do
The usual way is to declare the input fields with the validation of the web framework, return an error with status 400 or 422, and keep the most important rules in the database too. We are very sure of this. Many frameworks and libraries drop unknown fields silently unless you change a setting. You need more when you accept files, webhooks or data from partners.

**The examples below:** Polar follows the usual way with FastAPI and Pydantic. Zulip's report of ignored fields comes from clients of many different ages, and Fizzy's archive import is a special case with untrusted files.
- OWASP Input Validation Cheat Sheet (guide): "Use your framework's validators or a schema validator to enforce field rules." A security guide used by many teams recommends the validation that the framework already has. https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html
- Pydantic documentation, configuration (official docs): "Whether to ignore, allow, or forbid extra data during model initialization. Defaults to 'ignore'." The validation library used by FastAPI drops unknown fields unless you ask it to refuse them. https://docs.pydantic.dev/latest/api/config/

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Cloudflare, a network and hosting company, 2025:** A database change made an internal query return duplicate rows, so a generated settings file became too large. The program that read it had a limit of 200 entries. It noticed the problem but treated it as impossible and crashed, and customers' sites returned errors. "Hardening ingestion of Cloudflare-generated configuration files in the same way we would for user-generated input" **For you:** Treat files made by your own other systems as outside data when another program reads them. A size check is only half of the work. Decide what happens when it fails, for example keep the last good file. https://blog.cloudflare.com/18-november-2025-outage/
- **Google Cloud, a hosting platform, 2025:** A settings change with empty fields was saved and copied to all regions within seconds. The service that checks each API request read the empty fields, had no error handling for them, and crashed again and again in all regions. "This policy data contained unintended blank fields." **For you:** Check required fields when data is saved, not only when it is read, because one bad row then reaches every reader. Test new code with empty and missing values before you switch it on. https://status.cloud.google.com/incidents/ow5i3PPK96RduMcb1SsW

Not found: A small or medium company that reports what happened after it added checks for requests, webhooks or partner data. Both reports are about data from the company's own systems.

## Patterns in it
- [Data Transfer Object](patterns/data-transfer-object.md): The typed input object. It describes the allowed shape and limits, and is separate from the database model, so a client cannot set internal fields.
- [Domain Model](patterns/domain-model.md): Holds the business rules, which need current data or the current user and cannot be decided from the input alone.
- [Value Object](patterns/value-object.md) (optional): Gives a checked value its own type, such as an email address or a money amount, so later code cannot receive an unchecked one by mistake.
- [Anti-Corruption Layer](patterns/anti-corruption-layer.md) (optional): Translates a partner's format into your own types in one place, so a change by the partner touches one file.
- [Webhook Signature Verification](patterns/webhook-signature-verification.md) (optional): Proves who sent a webhook. This runs on the raw bytes before parsing and does not replace checking the content.
- [Problem Details](patterns/problem-details.md) (optional): Gives all errors one format, with a stable code and the field that is wrong.
- [Dead Letter Queue](patterns/dead-letter-queue.md) (optional): Keeps partner messages that could not be read, so they can be processed after a fix.
- [Global Error Handler](patterns/global-error-handler.md): Gives wrong input and business conflicts different answers in one format, so that expected errors do not look like crashes.
- [Input Validation](patterns/input-validation.md): The whole page: size limit, typed parsing at the entry, clear errors, and stored-data rules in the business code.

## Related pages
- [Handle bad records and source data that changes](handle-bad-records-and-changed-source-data.md)
- [Handle errors the same way in the whole application](handle-errors-consistently.md)
- [Get data in a fixed form from a language model, and trust only what was checked](get-reliable-structured-output-from-a-model.md)
- [Keep a growing HTTP API consistent](keep-an-api-consistent.md)

## How it fits together
Our summary, not evidence.
1. Limit the size first. Set a maximum body size before reading it into memory, and count real bytes, because a declared size can be missing or wrong. Also limit list lengths, nesting and unpacked archive size.
2. For a webhook, check the signature on the raw bytes. Then parse. A valid signature does not stop somebody from sending the same message again, so check its time and remember its identifier.
3. Parse into a typed object once, at the entry. Check required fields, types, lengths, ranges and allowed values. Decide what null, empty and missing mean, because an update often treats them differently.
4. Decide what happens to unknown fields. For your own API, refuse them or report them. For partner data, ignore them, because partners add fields without asking.
5. Return shape errors with the field name and a message that the caller can act on. Log the field and error type, not the value, which may be personal data.
6. Treat file names and web addresses as input too. Do not use a name from outside as a path, and do not let your server open an address that leads into your internal network.
7. Pass the typed object inward. The business code checks rules that need stored data, such as permission, stock or status, and returns different errors for them.
8. Check again where the facts can have changed. Do so inside the transaction, when a delayed job starts, and through database constraints for facts such as uniqueness.
9. For partner data, treat an event type you do not support differently from data you cannot read. Count both, and keep the raw message for a limited time if you may need to replay it.
10. Encode or escape the value where it is used, such as in HTML, SQL or a shell command. Input checks do not replace this.
11. Before you make a check stricter on a live API, log what it would refuse. Then tell clients or limit the new rule to a new API version.

## What must stay true
- **Code after the entry only receives values of the declared type and size.** Without data-transfer-object, a null or a list arrives where text was expected. The error appears deep in the code as a server error, or the wrong value is saved.
- **A field that the server does not understand is never silently lost in a request that reports success.** The client misspells a field, or mixes two kinds of update. It gets a success answer, and believes that a change was made that never happened.
- **Rules that depend on stored data are checked at the time of the write.** Without domain-model rules and constraints at the write, two requests that were both valid at the entry together create a duplicate or a negative stock.
- **One outside message cannot use unlimited memory or time.** A small archive unpacks to gigabytes, or a huge text reaches a database function, and the worker stops for all users.
- **Rejected values do not appear in logs or error reports.** A failed sign-up writes the person's email address into the log system, where it is kept and visible to more people.

## Tests worth having
- **Wrong types:** Send null, a number, a list, an empty text and invalid bytes for each field, and an image instead of JSON. Expect: Each request gets a 4xx answer that names the problem. None gives a 500.
- **Unknown field:** Send a valid update with one misspelled field. Expect: The answer is an error or lists the ignored field, as documented.
- **Size:** Send a body over the limit, one with a false or missing length, a very long list, and an archive that unpacks to a huge file. Expect: Each is refused while memory use stays low.
- **Two valid requests at once:** Send the same new unique value in 20 requests at the same time. Expect: One succeeds. The others get the normal "already exists" error.
- **Partner changes the format:** Replay a stored webhook with an extra field, a missing optional field, a null, and a new event type. Expect: The extra field is ignored. An unsupported event is recorded and answered without endless repeats. A missing required field gives a clear error.
- **Private value in an error:** Send a wrong value that contains a test email address, then search the logs and error reports. Expect: The address is not there.

## polarsource/polar
Polar, a payment platform for software sellers. Its server uses Python with the FastAPI framework and Pydantic, a library that checks data against types. License: Apache-2.0.

**Limits of this example:** The size check reads only the Content-Length header (the size that the sender declares). It does not count bytes itself and relies on the web server to stop at that size. Unknown fields are refused only on models that ask for it, not on the common base. The design record reserves status 422 for wrong payloads, but the member code below also uses it for a duplicate. The answer to the client still contains the rejected value.

**Code and documents:**
- The size limit runs before the endpoint. A write without a declared length is refused. https://github.com/polarsource/polar/blob/3d956edc7e1d/server/polar/middlewares.py#L288-L315
- One check on the base model refuses NUL characters (a zero byte) in all text input. https://github.com/polarsource/polar/blob/3d956edc7e1d/server/polar/kit/schemas.py#L66-L76
- An update type that refuses unknown fields and limits the number of seats. https://github.com/polarsource/polar/blob/3d956edc7e1d/server/polar/subscription/schemas.py#L564-L570
- The design record separates wrong input from a business conflict. The reasons are clear answers for clients and fewer false alarms. https://github.com/polarsource/polar/blob/3d956edc7e1d/adr/0002-status-coded-polar-errors.md#L20-L25
- The code looks for a duplicate to give a good message, and still handles the database refusing the insert. https://github.com/polarsource/polar/blob/3d956edc7e1d/server/polar/member/service.py#L740-L771
- For a payment webhook, unreadable content and a wrong signature get different answers. https://github.com/polarsource/polar/blob/3d956edc7e1d/server/polar/integrations/stripe/endpoints.py#L132-L139

**What the authors wrote** (the part after the quote is our reading):
- 2026-06-15 (commit): "the unrecognized fields were silently dropped, returning HTTP 200" A request that mixed two kinds of update looked successful although part of it was lost. The authors chose to refuse unknown fields there. https://github.com/polarsource/polar/commit/88c9182ce78d
- 2026-09-29 (pull request, merged): "found submitted email addresses in Logfire" Validation errors carried the rejected value into the log system. The message now has only the number and types of errors. https://github.com/polarsource/polar/pull/14966
- 2026-06-09 (commit): "500 errors when users paste large text into the search box" A text without a length limit reached a database function that could not handle it. A limit of 200 characters now gives a normal error. https://github.com/polarsource/polar/commit/97a1c563ab8e
- 2026-08-31 (commit): "turning a 422 into an unhandled 500" The code that reports bad input failed on bad input itself. Test the error path with raw bytes too. https://github.com/polarsource/polar/commit/e5b9ae675559

## zulip/zulip
Zulip, a team chat server written in Python with Django. It receives webhooks from many other services. License: Apache-2.0.

**Limits of this example:** Zulip chose differently on unknown fields. It accepts the request and lists the ignored names, but only in successful answers and not for webhooks. Only the first error is returned. In webhook code each value is checked when it is used, so a missing field can be found late, unless the code first builds a typed object.

**Code and documents:**
- The guide keeps input errors at the edge. The inner function makes the complete change and should fail only for operational problems. https://github.com/zulip/zulip/blob/4351355c35c1/docs/tutorials/writing-views.md#L296-L310
- One function parses each parameter into its declared type and creates the translated error message. https://github.com/zulip/zulip/blob/4351355c35c1/zerver/lib/typed_endpoint.py#L347-L361
- Parameters that no code read are listed in the successful answer. https://github.com/zulip/zulip/blob/4351355c35c1/zerver/lib/typed_endpoint.py#L550-L577
- The reason for not refusing. Clients talk to servers of many versions and may send old and new names together. https://github.com/zulip/zulip/blob/4351355c35c1/api_docs/rest-error-handling.md#L52-L60
- Webhook values are wrapped, so code cannot use them as text by accident before checking them. https://github.com/zulip/zulip/blob/4351355c35c1/zerver/lib/validator.py#L622-L657
- A known but unsupported event is answered with 200. A payload that does not seem to come from the named service is a different error. https://github.com/zulip/zulip/blob/4351355c35c1/zerver/lib/exceptions.py#L454-L489

**What the authors wrote** (the part after the quote is our reading):
- 2026-05-25 (commit): "is reported as a 500, which blames Zulip for data that the sender chose" The webhook code assumed an older format when the new one did not match. It now checks the required fields first and answers with a clear error. https://github.com/zulip/zulip/commit/aebe64db7117
- 2026-10-02 (commit): "checking for a missing key" Missing and null are different. Three webhook integrations mixed them up and refused data that they should accept, or gave the wrong error. https://github.com/zulip/zulip/commit/cab30af51ba0
- 2026-09-07 (commit): "Every invalid color sent to the single-property endpoint was therefore a 500" The same typed model was built in two places, and only one of them turned its errors into an answer. https://github.com/zulip/zulip/commit/675c8cf9927e

## basecamp/fizzy
Fizzy, a Ruby on Rails application for tracking work on cards. The example is its import of an account from an archive file. License: O'Saasy License (source available, no competing hosted service).

**Limits of this example:** The import checks raw data with its own code and does not build typed objects. Normal requests rely on model checks. The limits come from comments about Fizzy's own data, so do not copy the numbers.

**Code and documents:**
- The total unpacked size is compared with the uploaded size, because the sizes written inside the archive cannot be trusted. https://github.com/basecamp/fizzy/blob/fe7292993ee7/app/models/zip_file/reader.rb#L18-L32
- A first pass checks each record before anything is written. https://github.com/basecamp/fizzy/blob/fe7292993ee7/app/models/account/data_transfer/record_set.rb#L126-L145
- The write still handles a refusal by the database. https://github.com/basecamp/fizzy/blob/fe7292993ee7/app/models/account/data_transfer/record_set.rb#L54-L58

**What the authors wrote** (the part after the quote is our reading):
- 2026-09-11 (commit): "a few-megabyte archive holding one entry that expands to gigabytes exhausted memory" An upload limit alone was not enough. The code now checks the declared size and also counts the bytes that come out. https://github.com/basecamp/fizzy/commit/744fedbfe1dc
- 2026-08-30 (pull request, merged): "even though the constraint correctly protected the data" The first check did not know about one unique key, so the database stopped the import with an unhandled error. The authors added the check and also kept handling the database error. https://github.com/basecamp/fizzy/pull/3068
- 2026-12-23 (pull request, merged): "The API checked nothing, so a longer reaction went to the database and failed there as a 500." The web form and the database column had the limit, but the API code in between did not check it. API clients do not use the form, so they got a server error instead of a clear answer. https://github.com/basecamp/fizzy/pull/3405

## Lessons
- Parse once into a type at the entry, then trust the type. Check again only for facts that can change, such as permission, uniqueness and status.
- Choose a rule for unknown fields and make it visible. Polar refuses them in some updates because data was lost. Zulip reports them because its clients meet many server versions.
- Be strict with requests to your own API, and tolerant of extra data from partners. Require only what you use.
- Give wrong input and business conflicts different errors. Clients react differently, and expected conflicts should not alert the team.
- Set limits on size, length and unpacked size. In Polar and Fizzy, missing limits caused failures.
- A check in the browser helps the user but protects nothing.
- Test the error path itself. It can crash on strange bytes and it can leak private values.
- We read the code and did not run it. The projects report single bugs, not how much the checks cost or how many errors they prevented.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/validate-input-at-the-edges/
