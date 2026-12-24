# Input Validation

Check data from outside once where it enters, against declared types and limits, and pass only a typed, known value to the rest of the code.

Also called: Request Validation, Schema Validation, Validate at the Boundary, Parse, Don't Validate, Form Validation

## Seen in these pages
- [Build a dataset for training or fine-tuning a model, and know when it is good enough](../build-a-dataset-for-training-a-model.md): Checks form, length and allowed labels, and counts what it removes.
- [Convert uploaded videos and deliver them](../convert-and-deliver-video.md): Probes the real content of the file and checks length, size, picture size and streams before long work starts.
- [Get data in a fixed form from a language model, and trust only what was checked](../get-reliable-structured-output-from-a-model.md): Checks the values in ordinary code, because an answer in the right form can still be wrong.
- [Handle bad records and source data that changes](../handle-bad-records-and-changed-source-data.md): Checks columns, types, required values and ranges before a row reaches the clean tables.
- [Import a large file from a user in the background and report the bad rows](../import-a-large-file-from-a-user.md): Checks size, columns and each row of a file before real data is changed.
- [Keep players in sync in a multiplayer game](../keep-players-in-sync.md): The server checks each action against the rules, the player's rights, sizes and rate.
- [Keep hidden instructions in outside text from causing harm or leaking data](../limit-prompt-injection-and-data-leaks.md): Checks every value in a tool call in ordinary code, because the model may have copied it from hostile text.
- [Replace a pile of conditions or business rules](../replace-a-pile-of-conditions.md): For rules stored as data, refuses unknown operators and wrong values when a rule is saved.
- [Check input and data from outside systems](../validate-input-at-the-edges.md): The whole page: size limit, typed parsing at the entry, clear errors, and stored-data rules in the business code.

## In a real project: medusajs/medusa
Open-source commerce platform with an HTTP API, written in TypeScript.

- What it does: Each route names a Zod schema in its list of middleware. The parsed result goes to the handler as a new value, and one function refuses unknown fields for all object schemas.
- Limits: Free metadata fields accept any content, and the cart schema sets no maximum length for texts or lists. Stock and prices are not checked here.
- A cart item needs a variant and a quantity above zero. https://github.com/medusajs/medusa/blob/db9f90550d73/packages/medusa/src/api/store/carts/validators.ts#L8-L12
- The shared function refuses unknown fields and turns schema errors into one kind of error for clients. https://github.com/medusajs/medusa/blob/db9f90550d73/packages/core/framework/src/zod/zod-helpers.ts#L285-L306
- 2025-09-16 (pull request, merged): "don't allow negative line item quantity" The type "number" was not enough. The change added the range to the schema and a test. https://github.com/medusajs/medusa/pull/13508
- 2024-06-05 (pull request, merged): "Apply strict schema for all body and query parameters" The rule against unknown fields moved into the shared function. The pull request gives no reason. Our interpretation is that a rule for each schema is easily forgotten. https://github.com/medusajs/medusa/pull/7624

## Problem
Requests, files, webhooks and queue messages can contain anything. A missing field causes an error deep in the code, a negative quantity makes a price wrong, and a text of 50 MB fills the memory. When each function checks a little, some checks are forgotten and others disagree.

## How it works
Declare a schema for each entry point: which fields exist, their types, which are required, lengths, ranges and allowed values. Limit the size of the raw body first, then parse it into a typed object, and run the rest of the code only with that object. On an error, answer 400 or 422 with the field and the reason, and do nothing else. State what is allowed instead of searching for bad strings. Decide what happens to unknown fields. Refusing them finds typing errors and stops a client from setting internal fields.

## Fits when
- Every API endpoint, form, file import, webhook and message from another system
- Settings read at start, so a wrong value stops the program at once

## Leave it out when
- A form with two fields in a framework that checks them already; use that and database constraints, without another library
- The value was already parsed in the same process; pass the typed object and do not check it again

## Costs
- A stricter rule can break existing clients
- Schemas must be kept in step with documentation and client types

## Often used together in the pages
[Idempotent Operations](idempotent-operations.md), [Human-in-the-Loop (Approval Gate)](human-in-the-loop.md), [Checkpointing](checkpointing.md), [Heartbeat and Lease](heartbeat-lease.md), [Retry](retry.md), [Dead Letter Queue](dead-letter-queue.md)
