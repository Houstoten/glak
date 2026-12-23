# Transactional Email

Send an email that belongs to one user action once in normal operation, and keep track of it until the receiving side accepts or refuses it.

Also called: Triggered Email, Application Email, System Email Delivery

## Seen in these pages
- [Tell people about events without flooding them](../notify-people-without-flooding-them.md): Builds and sends the email, with a link to change the settings, and stops writing to addresses that bounce.

## Problem
A user asks for a password reset and nothing arrives. The log says "email sent", because the provider answered 200. In fact the address bounced a month ago and the provider now drops everything sent to it. Another user gets the same receipt three times, because a request timed out after the provider had accepted it and the job was repeated.

## How it works
Treat the email as a record with a state, not as a function call. In the transaction that changes the business data, save one row with the recipient, the finished text, a time after which the mail is useless, and a unique business key such as order-confirmation/123. A worker takes the row, checks your suppression list, and calls the provider with a timeout and with the business key as idempotency key. A retry uses the same key and exactly the same content. An accepted request only means that the provider will try.

## Fits when
- An action of one user triggers a mail to that user, such as a receipt, an invitation, a login link or an alert
- A lost or doubled mail costs support work or trust

## Leave it out when
- Newsletters and promotions; they need consent, one-click unsubscribe and their own sending stream
- The user is looking at the screen now; show the result there and use mail only as a copy
- The only copy of important information would be in the mail; keep it in the account too

## Costs
- A queue, a worker, a webhook endpoint and a suppression list must be run and watched
- Delivered means that the receiving server took the mail. It can still be in the spam folder
- The table holds personal data and sometimes secret links, so text must be deleted early

## Instead of it
- [Push Notifications](push-notifications.md): The message is short and useful only now.

## Needs
- [Task Queues](task-queues.md): Sending is slow and may fail, so it does not belong in the request.

## Often used together in the pages
[Retry](retry.md), [Pessimistic Locking](pessimistic-locking.md), [Strategy](strategy.md), [Idempotent Operations](idempotent-operations.md), [Outbox Pattern](outbox.md), [Publish After Commit](publish-after-commit.md)
