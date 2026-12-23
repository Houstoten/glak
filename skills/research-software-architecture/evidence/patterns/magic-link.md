# Magic Link

Sign a user in without a password by mailing a short-lived link that works once and only in the browser that asked for it.

Also called: Email Link Login, Passwordless Email Login, Sign-In Link

## Problem
Users who come twice a year reset their password every time, so the mailbox is already the real key to the account. A team replaces the password with a mailed link and meets new failures. A mail scanner opens the link first, and the user sees "link already used". Someone forwards the mail and the receiver is signed in.

## How it works
When the user enters an address, set a random secret in a cookie of that browser and always show the same answer. A background job looks up the account, makes a random token, stores only its hash together with the user, the address, the hash of the browser secret and an expiry of some minutes, and sends the link. The link opens a page and changes nothing. The page sends the token with a POST, and one conditional update marks it as used if token, browser and expiry all match. Then a new session starts. This follows single-use-token; what is special here is the browser.

## Fits when
- Users sign in rarely and the account holds nothing of high value
- The product already depends on mail, for example invitations to a shared document
- As a first step for new users, who add a passkey afterwards

## Leave it out when
- Accounts with money, health data or administration rights; use passkeys. NIST does not accept email as an out-of-band authenticator
- Users sign in several times a day; waiting for a mail each time costs too much
- Users share one mailbox, such as info@ or support@, but need separate accounts
- Login must work while the mail provider is down

## Costs
- When mail delivery fails, nobody can sign in
- The account is never safer than the mailbox and all devices on which it is open

## Instead of it
- [Passkeys](passkeys.md): Take passkeys when a person signs in often or a taken-over mailbox must not open the account.

## Needs
- [Single-Use Token](single-use-token.md): The link is only as safe as its token: random, short-lived and used up in one atomic step.
