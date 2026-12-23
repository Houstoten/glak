# Global Error Handler

Handle errors that nobody caught in one place, so that each is recorded once and the client gets a safe answer in one format.

Also called: Global Exception Handler, Exception Middleware, Error-Handling Middleware, Centralized Error Handling, Exception Filter, Controller Advice

## Seen in these pages
- [Handle errors the same way in the whole application](../handle-errors-consistently.md): The one place that turns an error into an answer and a log entry.
- [Check input and data from outside systems](../validate-input-at-the-edges.md): Gives wrong input and business conflicts different answers in one format, so that expected errors do not look like crashes.

## In a real project: polarsource/polar
Polar, a payment service for software sellers, with an API in Python and FastAPI.

- What it does: Business code raises its own error classes with a status. Handlers registered once for the application turn them into JSON with a name and a text. Wrong input has a separate handler.
- Limits: An error class without a status answers 500, so forgetting it raises a false alarm. The project sends the error text to the client, which is safe only because its own code writes that text.
- The one place that turns a business error into an answer. https://github.com/polarsource/polar/blob/798135433ef9/server/polar/exception_handlers.py#L34-L46
- Why expected errors need their own status. Before, they looked like crashes and alerted people. https://github.com/polarsource/polar/blob/798135433ef9/adr/0002-status-coded-polar-errors.md#L11-L23
- 2026-06-24 (pull request, merged): "the error correctly raised a 403, but the backoffice returned a 500 instead" The internal admin pages are a separate application mounted inside the first. The global handler did not cover it, so it got its own, which answers with HTML. https://github.com/polarsource/polar/pull/12646

## Problem
If each request handler catches errors itself, answers differ, some errors are swallowed and the code is full of the same try and catch. If nobody catches them, the client may see a stack trace with file names and SQL, or a page that says nothing, and the team hears about the problem from users.

## How it works
Register one function at the outer edge of the application. All common web frameworks have a place for it. Business code throws errors with a meaning, such as NotFound or OrderAlreadyPaid. The handler has a short table that turns known errors into an HTTP status and a stable error code. Everything else is unexpected: it records the full error with the request id, reports it, and answers with status 500 and a general text. Nothing internal goes to the client. Code inside catches an error only when it can do something useful, such as retry, use another value or add information.

## Fits when
- Any web application or API with more than a few endpoints
- Workers, command line tools and mobile apps, each with its own version at its outer edge

## Leave it out when
- The default handler of the framework already gives a good format and records errors; use it and add only your own error types
- The error needs a decision at the place where it happens, such as a retry or a fallback; catch it there
- A part of a web page fails and the rest can stay; use error-boundary

## Costs
- It cannot change an answer that has already started, such as a download
- It does not cover other processes, separate mounted apps, or work started in the background
- A wrong entry in the table can hide a real fault as a normal answer

## Instead of it
- [Result Type](result-type.md): Take it for expected failures that the direct caller handles. Keep the global handler for the rest.

## Often used together in the pages
[Dead Letter Queue](dead-letter-queue.md), [Problem Details](problem-details.md), [Middleware](middleware.md), [Correlation ID Propagation](correlation-id-propagation.md), [Graceful Degradation](graceful-degradation.md), [Retry](retry.md)
