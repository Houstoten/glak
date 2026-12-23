# Result Type

Return either a value or an expected error from a function, so that the caller sees in the type that it can fail and must decide what to do.

Also called: Result Pattern, Either Type, Ok and Err, Errors as Values, Result Object, Railway-Oriented Programming

## Seen in these pages
- [Handle errors the same way in the whole application](../handle-errors-consistently.md): Returns either the data or an expected error as a value, for teams that do not want to throw expected errors.

## In a real project: formbricks/formbricks
Formbricks, an open-source survey tool written in TypeScript.

- What it does: A small shared type with ok and err. In version 2 of the API, functions that use the database return it with a fixed set of error types, and the route turns the error into an answer.
- Limits: Not all of the project works this way. Unknown database errors are also returned as a failure, so the type does not separate bugs from expected errors as strictly as this pattern advises.
- The function type names both outcomes. A missing record is a normal return value. https://github.com/formbricks/formbricks/blob/ea9db7012062/apps/web/modules/api/v2/management/webhooks/%5BwebhookId%5D/lib/webhook.ts#L16-L45
- The caller must look at the result before it can use the data. https://github.com/formbricks/formbricks/blob/ea9db7012062/apps/web/modules/api/v2/management/webhooks/%5BwebhookId%5D/route.ts#L38-L42

## In a real project: bitwarden/android
Bitwarden's password manager and authenticator apps for Android, written in Kotlin.

- What it does: The lowest data code wraps libraries that throw and returns Kotlin's own Result. The next level returns named cases for each function, so that screens know which failures exist.
- Limits: Kotlin's Result does not name the possible errors in its type. The project uses it only at the lower level, to give the screens errors that are easier to handle.
- The reason for turning exceptions into results at this border. https://github.com/bitwarden/android/blob/a75141960e84/docs/ARCHITECTURE.md#L78
- The different rule for the level above. https://github.com/bitwarden/android/blob/a75141960e84/docs/ARCHITECTURE.md#L88

## Problem
In languages with exceptions, the type of a function often does not say how it can fail. A caller forgets that a card can be declined or a name can be taken, and the user gets a general error page. Returning null or false loses the reason.

## How it works
Return one type with two forms: success with a value, or failure with an error. Name the possible errors, for example as a set of codes, so that the compiler or type checker can show which cases are not handled. The caller checks the form before it uses the value, or passes the failure up. Rust, Swift, Kotlin and F# include such a type. In TypeScript, C# and others, teams use a small library or write about ten lines. Use it for failures that are part of normal business, which the caller will act on.

## Fits when
- The caller handles different failures in different ways, as with payments, imports or sign-up
- The language has this type built in, so that it is the normal style there
- Code on the border to a library or service should not let foreign exceptions through

## Leave it out when
- The caller can only stop and report the error; use exceptions and a global-error-handler
- There is one obvious reason for no value, such as "not found"; return null or an optional value
- The codebase and its framework use exceptions everywhere, and only a few functions would differ

## Costs
- Extra code at each step, most of all in languages without special syntax for it
- A result carries no stack trace unless you add one
- Libraries still throw, so a border that turns exceptions into results is needed

## Instead of it
- [Global Error Handler](global-error-handler.md): Handle errors that nobody caught in one place, so that each is recorded once and the client gets a safe answer in one format.

## Often used together in the pages
[Global Error Handler](global-error-handler.md), [Middleware](middleware.md), [Correlation ID Propagation](correlation-id-propagation.md), [Graceful Degradation](graceful-degradation.md), [Retry](retry.md), [Structured Logging](structured-logging.md)
