# Passkeys

Sign users in with a key pair whose private half never reaches your server and that the browser uses only on your domain, so there is no secret to phish or to leak.

Also called: WebAuthn Login, FIDO2 Credentials, Discoverable Credentials

## In a real project: go-gitea/gitea
Self-hosted Git service, written in Go.

- What it does: A user can sign in with a passkey instead of a password. The server keeps the challenge in the session, requires the device to verify the person, and finds the account from the answer.
- Limits: Passkeys are an extra way to sign in and an administrator can turn them off. While passwords and email recovery remain, those are still the weaker way in.
- The challenge is created on the server. Verification of the person is required, because the passkey is the only factor. https://github.com/go-gitea/gitea/blob/04fa0f038399/routers/web/auth/webauthn.go#L53-L73
- The stored challenge is removed after the attempt, whether it succeeds or not. https://github.com/go-gitea/gitea/blob/04fa0f038399/routers/web/auth/webauthn.go#L82-L121
- 2026-08-06 (pull request, merged): "the authenticator then hid it from the second-factor login, which asked for `discouraged`" Registration did not say how strictly the person must be verified, so some keys later stopped working as a second factor. Set this value for registration and for each kind of login. https://github.com/go-gitea/gitea/pull/38805
- 2026-10-15 (pull request, merged): "accept unsolicited client extension outputs from WebKit clients" The code comment says that a stricter library version had broken every login from Safari on iOS. Test real browsers when you update the library. https://github.com/go-gitea/gitea/pull/39792

## Problem
A user types a password and a six-digit code into a page that looks like yours. The attacker's server passes both on within seconds and gets a session. Longer passwords and more codes do not help, because a person can be made to type any of them into the wrong page.

## How it works
At registration the user's device creates a key pair for your domain, the RP ID, and you store the public key. At login the server sends a random challenge, the user unlocks the device, and the device signs the challenge together with data about the site. The browser writes the real origin into the signed data and refuses to use a key on another domain, so a look-alike page gets nothing useful. The server does the rest: it takes the challenge out of its own store so that it works once, and checks the type, challenge, origin, RP ID, the user-present and user-verified flags and the signature.

## Fits when
- People sign in with a browser or an app, and stolen passwords are a real risk
- Accounts control money, administration rights or private data
- You want to replace password plus code with one step

## Leave it out when
- The client is a program without a person; use mutual-tls or api-key-management
- Many people share one kiosk account and cannot use a device or security key of their own
- An identity provider already signs your users in; use passkeys there
- The final domain name is not decided yet; keys made for a test domain cannot be moved

## Costs
- Needs a second passkey or another recovery path from the first day
- Password login that stays available can still be phished

## Instead of it
- [Magic Link](magic-link.md): Take an email link for people who sign in rarely and will not set anything up.
- [TOTP Two-Factor Authentication](totp-two-factor.md): Take codes from an app when users cannot use passkeys. A false site can still ask for such a code.

## Needs
- [Single-Use Token](single-use-token.md): The login challenge must be random, short-lived and accepted once.
