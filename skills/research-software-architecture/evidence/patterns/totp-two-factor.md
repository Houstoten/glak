# TOTP Two-Factor Authentication

Ask for a short code from an authenticator app after the password, so that a stolen password alone does not open the account.

Also called: Authenticator App Codes, Time-Based One-Time Password, 2FA with TOTP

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
