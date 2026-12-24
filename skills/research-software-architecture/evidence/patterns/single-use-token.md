# Single-Use Token

Authorize one specific action once with a short-lived secret that is bound to its purpose and recipient and is consumed in one atomic step.

Also called: One-Time Token, One-Time Code, Magic Link Token

## Seen in these pages
- [Keep players in sync in a multiplayer game](../keep-players-in-sync.md): The matchmaker gives each player a short ticket for one match, and the game server checks it. Needed when matchmaking and game servers are separate.
- [Let support see what a customer sees](../let-support-see-what-a-customer-sees.md): Makes a login link work once. Needed only when a visit starts with a link.
- [Sign users in with single sign-on and keep them signed in safely](../login-and-sessions.md): Hand a finished login to another host or application with a short-lived code that can be used once.

## Problem
Password resets, email confirmations, invitations and login hand-offs between hosts all pass a secret through places you do not control: mailboxes, browser history, logs, referrer headers, chat previews. Whoever finds it later can use it again. Marking it as used helps only if the check and the mark are one step.

## How it works
Generate a long random token and store only its hash, together with the purpose, the subject, the intended recipient (client, host or browser session) and an expiry. To redeem it, run one conditional operation that marks it as used only if it is unused, unexpired and matches the expected purpose and recipient, and that returns the stored data. Act only on what that operation returned, never on user ids or roles sent beside the token. If the effect is in the same database, commit both together, so a crash leaves either both or neither.

## Fits when
- A link or code sent by mail or message allows one action, such as a reset, confirmation or invitation
- A finished login is handed to another host, application or device
- A one-time ticket opens a WebSocket or a download that cannot send normal credentials

## Leave it out when
- The same client must repeat calls safely; use idempotent-operations
- The action is harmless when repeated and the link may be shared; a signed URL with an expiry is enough
- A standard flow already defines the code; use authorization-code-pkce from a maintained library

## Costs
- Needs a shared store that decides one winner; a signature alone cannot do it
- A lost response after a successful use looks like an invalid link to the user
- Whoever uses a stolen token first still wins; only binding to a client or browser stops that

## Needs
- [Atomic Read-Modify-Write](atomic-read-modify-write.md): Send the store one operation that reads the current value, decides and writes the result as a single step, so concurrent callers cannot act on the same old value.

## Often used together in the pages
[Audit Log](audit-log.md), [CSRF Protection](csrf-protection.md), [Session-Based Authentication](session-based-authentication.md), [Authoritative Server](authoritative-server.md), [Heartbeat and Lease](heartbeat-lease.md), [Checkpointing](checkpointing.md)
