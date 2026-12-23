# Push Notifications

Reach a user's device while the app is closed by sending a short message through the push service of the browser or phone maker, and treat it as a hint that can be lost.

Also called: Web Push, Mobile Push, APNs and FCM Delivery

## Seen in these pages
- [Tell people about events without flooding them](../notify-people-without-flooding-them.md): Reaches phones and browsers, and forgets devices that no longer exist.

## Problem
A chat works while it is open, but nobody learns about a message after closing it. The team adds push, and other failures appear. Someone signs out on a shared tablet and the next person sees their messages. After a weekend offline a phone shows a warning that ended two days ago.

## How it works
The device asks its own push service for an address: a subscription with a URL and keys on the web, a token on iOS and Android. The app sends this address to your server, which stores one row for each device with the user and the time it was last confirmed. When something happens, the server saves the notification in its own database first. Then a worker sends a short message to each device of the user, with a lifetime after which it must not be shown and a topic so that a newer message replaces an older one that is still waiting.

## Fits when
- The event matters to the user before the next visit, such as a direct message, a delivery at the door or a sign-in request
- The user has asked for this kind of notice

## Leave it out when
- The app is open and must show live changes; use websocket or server-sent-events
- The message must arrive or must be provable, such as an invoice or a legal notice; use mail and keep it in the account
- Background data sync on the web; Safari takes the permission away if a push shows nothing, and Chrome requires a visible one
- Advertising to people who only agreed to messages about their orders

## Costs
- Delivery, order and exact time are not guaranteed, so another way to the information must exist
- Each platform has its own keys, limits and error codes
- An address lets anyone who holds the needed keys send to the device, so it must be protected like a secret

## Instead of it
- [WebSocket](websocket.md): The person is looking at the page now.
- [Transactional Email](transactional-email.md): The message must be kept, or the person has no application.

## Often used together in the pages
[Retry](retry.md), [Pessimistic Locking](pessimistic-locking.md), [Strategy](strategy.md), [Idempotent Operations](idempotent-operations.md), [Outbox Pattern](outbox.md), [Publish After Commit](publish-after-commit.md)
