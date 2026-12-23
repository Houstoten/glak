# TOTP Two-Factor Authentication

Ask for a short code from an authenticator app after the password, so that a stolen password alone does not open the account.

Also called: Authenticator App Codes, Time-Based One-Time Password, 2FA with TOTP

## In a real project: go-gitea/gitea
Self-hosted Git service, written in Go.

- What it does: After the password, the user enters a code from an app. One helper checks the code, allows 5 failed attempts for each account, and marks the code as used with a conditional update.
- Limits: The count of attempts is kept in a cache. In our reading, someone who knows the password can also block the codes of that account for 15 minutes.
- A lock covers check, validation and counting. The update changes a row only if this code was not the last one used, so a repeated code fails. https://github.com/go-gitea/gitea/blob/04fa0f038399/models/auth/twofactor.go#L144-L186
- 2026-11-07 (commit): "so anyone holding an account's password could enumerate the 6-digit code in minutes." A second factor without a limit on attempts gives little protection once the password is known. https://github.com/go-gitea/gitea/commit/c54ec52f0f02
- 2026-12-13 (commit): "A spent TOTP passcode can no longer be replayed by adding whitespace around it" Validation ignored spaces and the check for used codes did not. Bring the input to one form before both steps. https://github.com/go-gitea/gitea/commit/a5a323cccec7

## Problem
Passwords from a leak at another site are tried against yours, and some of them work. The team adds six-digit codes, and the first version has holes. The session is already valid before the code is entered, so calling the API directly skips the second step. A script tries codes without a limit.

## How it works
Server and app share a random secret. Both compute an HMAC over the number of 30-second steps since 1970 and shorten it to six digits (RFC 6238). After a correct password, create only a pending login that can do one thing: submit a code. On each attempt count it first, atomically, then compare the code with the current step and the one before. On success store the step that matched, in one conditional update that requires it to be higher than the last one used, so each code works once even when two requests arrive together. Then start the real session with a new id.

## Fits when
- The product keeps password login and needs a second factor that works on almost any phone
- Users cannot or do not want to use passkeys yet
- It replaces codes sent by SMS

## Leave it out when
- Real-time phishing is a likely attack, as for administrators and payments; require passkeys
- Login is delegated to an identity provider; switch the second factor on there
- The caller is a program; a stored TOTP secret beside a stored password is no second factor

## Costs
- A copy of the secrets with their key lets an attacker compute all codes until each user enrols again
- Recovery needs a process that is as strict as the login

## Instead of it
- [Passkeys](passkeys.md): Take passkeys when false login pages are the main danger, because a passkey does not work on another domain.

## Needs
- [Atomic Read-Modify-Write](atomic-read-modify-write.md): Accepting a code and marking it as used must be one step, or two requests can use the same code.
