# Problem Details

Return every HTTP API error in one standard JSON shape with a stable type, so that clients can react to the kind of error without reading its text.

Also called: RFC 9457, RFC 7807, application/problem+json, Machine-Readable HTTP Errors

## Seen in these pages
- [Change a public API without breaking the programs that use it](../change-a-public-api-without-breaking-clients.md): Answers a call to a removed form with a clear error that names the replacement.
- [Handle errors the same way in the whole application](../handle-errors-consistently.md): Gives a standard JSON form for errors of an HTTP API (RFC 9457), so that clients need only one way to read them.
- [Keep a growing HTTP API consistent](../keep-an-api-consistent.md): One form for all errors.
- [Check input and data from outside systems](../validate-input-at-the-edges.md): Gives all errors one format, with a stable code and the field that is wrong.

## Problem
A payment is refused because the balance is too low, and the API answers 403 with {"error": "Forbidden"}. The same API answers 403 for a missing permission, so the client cannot tell which screen to show. It starts to search the message for the word "credit". Later somebody improves the wording or translates it, and the check silently stops working.

## How it works
Use the format of RFC 9457. Send the normal HTTP status code, the media type application/problem+json, and an object with up to five standard members. type is a URI that names the kind of problem; it is the only member that clients compare. title is a short text for that kind. status repeats the HTTP status code. detail explains this one occurrence to a person. instance is a URI that identifies this occurrence. Data that code needs, such as a balance or the list of invalid fields, goes in extra members next to these five, never only in detail.

## Fits when
- An HTTP API has clients that must react differently to errors with the same status code
- Several services or teams answer the same clients, and each has its own error shape
- Forms need to show each validation error next to its field

## Leave it out when
- The protocol already defines its own errors, as gRPC status codes and the errors list in GraphQL do
- The API already has a documented error format that carries the same information; the RFC does not ask you to replace it
- The status code alone is enough, such as a 404 for one missing record; do not invent a type for it
- The answer is a page for people; send HTML

## Costs
- The catalogue of types must be documented and kept stable
- Clients still need a path for answers without this format, because proxies and load balancers send their own

## Instead of it
- [GraphQL](graphql.md): Clients choose their fields, and errors come beside partial data.

## Often used together in the pages
[Architecture Fitness Function](architecture-fitness-function.md), [Structured Logging](structured-logging.md), [API Versioning](api-versioning.md), [OpenAPI Contract](openapi-contract.md), [Global Error Handler](global-error-handler.md), [Dead Letter Queue](dead-letter-queue.md)
