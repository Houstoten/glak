# Handle errors the same way in the whole application

Decide which errors your code catches, where it turns them into an answer, what the user sees and what is written to the log, so that no failure is hidden, none is reported five times, and users never see internal details.

## In short

**Usual way:** Most teams throw errors and let one handler of the web framework turn them into an answer, often with a few error types of their own. Express, Django and Spring have such a handler, so we are fairly sure about this. The standard JSON form for errors, RFC 9457, is supported by some frameworks, but we found no numbers on its use. Returning result values instead of throwing is normal in Go and Rust, and in our judgement a minority choice in JavaScript, Python and Java.

**Simpler option:** Use the error handling of your web framework. Throw its "not found" or "bad request" error, or one small error type of your own, and register one handler that turns expected errors into an answer and everything else into a plain status 500 with one log entry. Do not catch errors anywhere else unless you can do something about them. This is enough for most applications. Add stable error codes when a client program must react to one special case.

**Too much when:** It is a small script or an internal tool. Let the error stop the program with its normal message. Your framework's normal error handling already gives the right status, a safe message and one log entry. Use it, and add your own error type when callers need more.

**Traps:**
- **No failure disappears. It is answered, retried or recorded.** Without global-error-handler and a rule against empty catch blocks, an order is not saved and the user sees "saved", or a failed job counts as done and is never repeated.
- **A user never sees internal text such as a query, a path or a stack trace.** Without a global-error-handler that treats unknown errors as private, a database message with a table name and another person's email address reaches the browser.
- **One unexpected failure gives one log entry with its original cause.** Without logging in one place (global-error-handler), every layer logs the same error. The number of alerts says nothing, and the real cause is hard to find.
- **The same kind of problem gives the same status and form everywhere.** Without a shared form such as problem-details, every client needs special code for every endpoint, and a failure with status 200 looks like success in the monitoring.

**Try first:** Let a request handler throw an error that holds a secret text. Expect: The answer has status 500, a general message and an id. The secret text is not in it. The log has exactly one entry with that id and the original cause.

**Sources:**
- Express documentation, Error handling: "Express comes with a default error handler so you don’t need to write your own to get started." https://expressjs.com/en/guide/error-handling.html
- incident.io, a product for handling incidents, with one Go application, 2022: Errors reached their tracking tool without the place where they began. When they added this at every level, one error carried many repeated traces, and some reports became too large and were dropped. They wrote a small package of their own and a lint rule that forbids the others. https://incident.io/blog/golang-errors
- zulip/zulip: One base type for expected errors. Its text is translated, so a program should use the code and the data fields. https://github.com/zulip/zulip/blob/4351355c35c1/zerver/lib/exceptions.py#L75-L92
- grafana/grafana: The reason for a common type. It holds the public text, the log level and the status together. https://github.com/grafana/grafana/blob/afa73bbc3b76/contribute/backend/errors.md#L7-L12
- formbricks/formbricks: The result type. The caller has to look at "ok" before it can read the data. https://github.com/formbricks/formbricks/blob/ea9db7012062/packages/types/error-handlers.ts#L1

## Fits when
- Different parts answer the same problem in different ways, for example a page, a text, or status 200 with "success false".
- Errors disappear in empty catch blocks, or one failure fills the log with several copies.
- Users see "something went wrong" when they could have fixed the problem, or they see database text that they should not see.

## Too much when
- It is a small script or an internal tool. Let the error stop the program with its normal message.
- Your framework's normal error handling already gives the right status, a safe message and one log entry. Use it, and add your own error type when callers need more.

## Simpler option
Use the error handling of your web framework. Throw its "not found" or "bad request" error, or one small error type of your own, and register one handler that turns expected errors into an answer and everything else into a plain status 500 with one log entry. Do not catch errors anywhere else unless you can do something about them. This is enough for most applications. Add stable error codes when a client program must react to one special case.

## What most teams do
Most teams throw errors and let one handler of the web framework turn them into an answer, often with a few error types of their own. Express, Django and Spring have such a handler, so we are fairly sure about this. The standard JSON form for errors, RFC 9457, is supported by some frameworks, but we found no numbers on its use. Returning result values instead of throwing is normal in Go and Rust, and in our judgement a minority choice in JavaScript, Python and Java.

**The examples below:** Zulip follows the usual way with one error type and one handler. Grafana does the same in Go, where errors are returned. Formbricks is special, because parts of it return result values in TypeScript while other parts throw.
- Express documentation, Error handling (official docs): "Express comes with a default error handler so you don’t need to write your own to get started." Errors in a request reach one common handler without extra work. https://expressjs.com/en/guide/error-handling.html
- Django documentation, Error reporting (official docs): "whenever your code raises an unhandled exception" Django reports unhandled errors in one place and builds the plain status 500 answer itself. https://docs.djangoproject.com/en/5.2/howto/error-reporting/
- Spring Framework documentation, Error Responses (official docs): "representation for an RFC 9457 problem detail" A widely used framework has the standard error form built in. https://docs.spring.io/spring-framework/reference/web/webmvc/mvc-ann-rest-exceptions.html

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **incident.io, a product for handling incidents, with one Go application, 2022:** Errors reached their tracking tool without the place where they began. When they added this at every level, one error carried many repeated traces, and some reports became too large and were dropped. They wrote a small package of their own and a lint rule that forbids the others. "We've had a nightmare getting errors to work for us." **For you:** Choose one way to create and wrap errors, and let a lint rule enforce it. Check one real error in your tracking tool before you copy the pattern everywhere. https://incident.io/blog/golang-errors
- **Scott Wlaschin, who made this style of returning errors as values popular, 2019:** He saw people use his method for every kind of error, also where an exception is better. He now advises to return an error as a value only when the business expects it, and to let everything else be an exception that is handled at the top. "No matter how many exceptions you convert into Results, some will always leak out." **For you:** Return values for a few expected cases, such as a rejected order. You still need one handler for unexpected errors at the top. https://fsharpforfunandprofit.com/posts/against-railway-oriented-programming/
- **Swan, a banking service for other companies, about its front-end code, 2023:** In TypeScript a function does not show which errors it can throw, so developers had to read all the code below it. The team made a small open-source library that returns expected errors as values, and the compiler shows which cases are left. "Exceptions shine in the latter, but we overuse them for the former" **For you:** This is useful in TypeScript for errors that the caller must handle, such as a wrong input. The article gives no numbers on the effect. https://www.swan.io/blog-posts/an-error-isnt-always-an-exception

## Patterns in it
- [Global Error Handler](patterns/global-error-handler.md): The one place that turns an error into an answer and a log entry.
- [Middleware](patterns/middleware.md) (optional): The usual way in a web framework to put this handler around all requests.
- [Result Type](patterns/result-type.md) (optional): Returns either the data or an expected error as a value, for teams that do not want to throw expected errors.
- [Structured Logging](patterns/structured-logging.md) (optional): Needed when you search logs by request or user. A small application can use plain text. Writes one entry for each unexpected failure, with the original error, the request id and the place, but without passwords or personal data.
- [Problem Details](patterns/problem-details.md) (optional): Gives a standard JSON form for errors of an HTTP API (RFC 9457), so that clients need only one way to read them.
- [Correlation ID Propagation](patterns/correlation-id-propagation.md) (optional): Gives the user a short id to quote, which support can find in the log.
- [Retry](patterns/retry.md) (optional): Repeats only temporary failures of work that is safe to repeat, in one place.
- [Dead Letter Queue](patterns/dead-letter-queue.md) (optional): Keeps a job that failed after its last attempt in a visible place, so that somebody can repair and repeat it.
- [Graceful Degradation](patterns/graceful-degradation.md) (optional): Returns the parts that work, with a mark for the part that failed.
- [Error Boundary](patterns/error-boundary.md) (optional): The same idea for a user interface. A broken part shows a message, and the rest of the page keeps working.

## Related pages
- [Check input and data from outside systems](validate-input-at-the-edges.md)
- [Trace a request across services](trace-a-request-across-services.md)
- [Change a public API without breaking the programs that use it](change-a-public-api-without-breaking-clients.md)
- [Decide what to log, measure and raise an alarm for](decide-what-to-log-measure-and-alert-on.md)

## How it fits together
Our summary, not evidence.
1. Sort the errors into three groups. Expected: the user or caller can act on it, such as wrong input, no permission, not found or already changed. Temporary: a timeout or a busy service. Unexpected: a bug or a broken setup.
2. Choose one style for expected errors and keep to it. Throwing an error is normal in most languages. Returning a result value, which holds either the data or the error, is normal in Go and Rust and possible elsewhere. It makes the caller deal with the error, but only if something checks that results are not ignored.
3. Define few error types, by what the caller should do and not by where the error happened. Give each a stable code, a status, a message for the user and an internal cause. Do not let program logic depend on the message text, because it is translated and reworded.
4. Catch an error only where you can do one of four things: recover, add information, translate it at a border, or decide the answer. Otherwise let it pass. Catch the narrowest type, around the fewest lines.
5. When you wrap an error, keep the original as its cause, so that the first line that failed is still known.
6. Put one handler at each entry to the program, not only for web requests. Background jobs, scheduled tasks, message consumers and command-line tools need one too. After logging, a job handler must throw the error again or report the failure to the queue. If it returns normally, the queue counts the job as done and never retries it.
7. In the handler, turn expected errors into their status and message. For every other error, return a general message with an id, and log the error once with its cause and stack trace, but without passwords or personal data. Decide by a list of errors that are safe to show, so that an unknown error is treated as private.
8. Switch off the framework's debug pages in production, because they show code, settings and queries to everybody. Check this in the release, not only in the code.
9. If a part of the answer was already sent, the status can no longer change. Break off the connection, so that the client does not take half a file for a whole one.
10. An unexpected error outside any request or job can leave the program in an unknown state. Log it, let the process stop with an error, and let the platform start it again.
11. Log in one place. If you pass an error on, do not also log it. Expected errors get a low level or a counter, and unexpected errors alert somebody.
12. Undo what was half done. Leave the database transaction with an error, so that it is rolled back, and release files and locks in the language's clean-up block. Something sent to another system cannot be rolled back and needs its own plan.
13. Retry only temporary failures, a limited number of times, and only when a second run is harmless. A timeout means "unknown", not "failed". See survive-a-failing-dependency and background-jobs-with-retries.
14. Let the signals for cancelling a task or stopping the program pass through. In many languages a very broad catch also catches these. Keep a timeout apart from a user who went away, although both often arrive as the same signal. A time limit that you set is a temporary failure that you record, and a closed browser is not a failure.
15. Agree what happens when only a part fails, such as one box on a page or three rows of an import. Return what works together with a visible list of what does not.
16. To repair an old application, first add the central handler and count what arrives there. Then remove local catch blocks one folder at a time, starting with empty ones. Expect more reported errors at first, because they were hidden before. If clients read the old error format, change it like any other public format; see change-a-public-api-without-breaking-clients.

## What must stay true
- **No failure disappears. It is answered, retried or recorded.** Without global-error-handler and a rule against empty catch blocks, an order is not saved and the user sees "saved", or a failed job counts as done and is never repeated.
- **A user never sees internal text such as a query, a path or a stack trace.** Without a global-error-handler that treats unknown errors as private, a database message with a table name and another person's email address reaches the browser.
- **One unexpected failure gives one log entry with its original cause.** Without logging in one place (global-error-handler), every layer logs the same error. The number of alerts says nothing, and the real cause is hard to find.
- **The same kind of problem gives the same status and form everywhere.** Without a shared form such as problem-details, every client needs special code for every endpoint, and a failure with status 200 looks like success in the monitoring.
- **An error in the middle of a change does not leave half of it saved.** Without passing the error out of the transaction, the catch block turns it into a normal return, and the database saves the first half.

## Tests worth having
- **Unknown error:** Let a request handler throw an error that holds a secret text. Expect: The answer has status 500, a general message and an id. The secret text is not in it. The log has exactly one entry with that id and the original cause.
- **Expected error:** Ask for an object that does not exist, and send a wrong field, to five different endpoints. Expect: Status, form and code are the same everywhere, and nobody is alerted.
- **Failure in a transaction:** Throw after the first of two database writes. Expect: Neither write is saved, and the caller gets an error.
- **Failing background job:** Throw in a job, a scheduled task and a message consumer. Expect: Each is retried up to its limit, then marked as failed and kept where somebody sees it. None is marked as done.
- **Error in the error handler:** Make logging fail, and throw an error whose text cannot be shown. Expect: The user still gets a plain status 500, and the process keeps serving.
- **Time limit:** Let a called service answer later than your time limit. Expect: The caller gets a temporary error, usually status 503 or 504. It is recorded as a failure and not as a cancelled request.
- **User goes away:** Close the connection during a slow request, and cancel a task. Expect: The work stops or finishes as you decided. It is not counted as a server failure.

## zulip/zulip
Zulip, a team chat server written in Python with Django. It handles errors in the usual way for a web application. License: Apache-2.0.

**Limits of this example:** The format is Zulip's own and not RFC 9457. The handler has special cases for some errors with status 502 and for incoming webhooks, which are logged elsewhere. An error type that the code did not expect still becomes status 500, as the third history entry shows. We read the code and did not run it.

**Code and documents:**
- One base type for expected errors. Its text is translated, so a program should use the code and the data fields. https://github.com/zulip/zulip/blob/4351355c35c1/zerver/lib/exceptions.py#L75-L92
- One place turns expected errors into their own answer. Any other error in a JSON request gets a general text with status 500. https://github.com/zulip/zulip/blob/4351355c35c1/zerver/middleware.py#L414-L432
- The unexpected error is logged with its stack trace, and only once. https://github.com/zulip/zulip/blob/4351355c35c1/zerver/middleware.py#L442-L455

**What the authors wrote** (the part after the quote is our reading):
- 2021-06-30 (commit): "It can be raised from anywhere in the codebase, rather than" They changed most code from returning an error answer to throwing an error. Code can then move into a function without a new way to pass errors. https://github.com/zulip/zulip/commit/dcbb2a78ca6b
- 2022-08-31 (commit): "However, it does it without the traceback which results in" The framework's own log entry did not say where the error came from. They now write the entry themselves and rely on Django's mark that prevents a second one. https://github.com/zulip/zulip/commit/d21a1fe47f15
- 2026-09-11 (commit): "single-property endpoint was therefore a 500 rather than an error the" A wrong colour from the user raised a type that nothing caught at this place. A central handler helps only if the code throws the expected type. https://github.com/zulip/zulip/commit/675c8cf9927e

## grafana/grafana
Grafana, a dashboard platform. The example is its Go backend, where functions return errors instead of throwing them. License: AGPL-3.0-only.

**Limits of this example:** Handlers must still pass the error to a helper. For an error of another type, the handler gives its own status and text, so two styles live side by side. The guide still names an older folder for the package. We read the code and did not run it.

**Code and documents:**
- The reason for a common type. It holds the public text, the log level and the status together. https://github.com/grafana/grafana/blob/afa73bbc3b76/contribute/backend/errors.md#L7-L12
- A wrong name and a wrong password differ in the log, but the user gets the same answer. https://github.com/grafana/grafana/blob/afa73bbc3b76/contribute/backend/errors.md#L55-L61
- The part for the user is a separate type. https://github.com/grafana/grafana/blob/afa73bbc3b76/pkg/apimachinery/errutil/errors.go#L450-L457
- A request that the user cancelled is handled as its own case. Older errors fall back to a text from the handler. https://github.com/grafana/grafana/blob/afa73bbc3b76/pkg/api/response/response.go#L284-L295

**What the authors wrote** (the part after the quote is our reading):
- 2022-04-08 (pull request, merged): "an error type that will propagate throughout Grafana's internals to allow moving error into the services themselves" The author wanted services, and not each API handler, to describe their errors. https://github.com/grafana/grafana/pull/47504
- 2023-03-07 (pull request, merged): "Makes error handling easier and more streamlined" The move went one area at a time. This change also repairs a first attempt that used the new type wrongly. https://github.com/grafana/grafana/pull/64299
- 2023-07-14 (pull request, merged): "underlying datasource queries errors are now shown" Hiding every unknown error had a cost. Users saw only "Internal Server Error" for a problem in their own query until it got a public message. https://github.com/grafana/grafana/pull/71658

## formbricks/formbricks
Formbricks, a survey application in TypeScript. In version 2 of its API, functions return a result value with either the data or the error. License: AGPL-3.0-only for the core. Some folders have other licenses..

**Limits of this example:** This is the different choice, and it is used in only a part of the application. Other parts throw errors, and the route we link below also throws a returned error again. Several functions catch every error and keep only its message, so the original error does not reach the log from there. We found no written reason for choosing result values.

**Code and documents:**
- The result type. The caller has to look at "ok" before it can read the data. https://github.com/formbricks/formbricks/blob/ea9db7012062/packages/types/error-handlers.ts#L1
- A caught database error becomes a result with only the message text. https://github.com/formbricks/formbricks/blob/ea9db7012062/apps/web/modules/api/v2/management/webhooks/lib/webhook.ts#L96-L103
- Each route passes a failed result to one common function. A few lines later another failed result is thrown. https://github.com/formbricks/formbricks/blob/ea9db7012062/apps/web/modules/api/v2/management/webhooks/route.ts#L29-L52
- The common function replaces the text of an internal error before the user sees it. https://github.com/formbricks/formbricks/blob/ea9db7012062/apps/web/modules/api/v2/lib/utils.ts#L34-L43

**What the authors wrote** (the part after the quote is our reading):
- 2026-12-09 (pull request, merged): "so logs and Sentry lost the root cause" In 25 places a new error was thrown without the caught one. A lint rule now asks for the cause. Two places keep a written exception, because the original error can hold a password or private filters. https://github.com/formbricks/formbricks/pull/10439
- 2026-12-23 (pull request, merged): "Caught errors could expose OAuth codes, answers or file contents in logs." The message of an error can hold private data. The web application's logs now keep only its name and the places in the code, while Sentry still gets the original. This was merged on the day we checked, so we know nothing about its effect. https://github.com/formbricks/formbricks/pull/10925

## Lessons
- The central handler is the easy part. Each project later had to repair places that used the wrong type, lost the cause or hid a useful message.
- A result value does not remove the need for a common end. Formbricks still needs one function that chooses the status and hides internal text.
- Hiding all details is safe but not helpful. Give a public message to errors that the user can fix, as Grafana did for failed queries.
- Look at error texts as data that may be private, also in the log. A cause that you attach is written to the log too.

## What this does not show
['None of the projects gives a number for problems found faster or fewer alerts.', "The advice about jobs, transactions, retries, timeouts, debug pages, stopping the process and partial failure is ours. The linked code shows only web requests, and only Grafana's shows a cancelled one."]

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/handle-errors-consistently/
