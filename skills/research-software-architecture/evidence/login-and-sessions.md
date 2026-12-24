# Sign users in with single sign-on and keep them signed in safely

Let users sign in through an external identity provider such as Google, Okta or Entra ID, match them to the right local account, and keep them signed in with a session that can be ended at any time.

## In short

**Usual way:** Most teams use the login and session parts of their framework, or a hosted login service. They do not write the protocol. Sessions stored on the server are the default in frameworks such as Django, and we are fairly sure this fits an ordinary web application. You need more when customers bring their own company login or one account can have several login methods.

**Simpler option:** Use a maintained OpenID Connect library with one provider, your framework's server-side sessions, and a table that maps (provider, subject id) to a local user. Create a new account on first sign-in and never join accounts by email.

**Too much when:** The service only talks to other services. Use API keys or service tokens. An authenticating proxy in front of the application already signs users in, and the application cannot be reached any other way.

**Traps:**
- **A login reply is accepted only in the browser that started that login.** oauth2-oidc with a checked state value. An attacker's link signs the victim in to the attacker's account, and the victim saves private data there.
- **A stolen login code cannot be exchanged by anyone else.** Someone who reads an unused code from a log or a redirect starts their own login, swaps in the stolen code, and is signed in as the user. State does not stop this, because the attacker's own state is valid. For OpenID Connect with a client secret, a checked nonce is an accepted alternative.
- **An external identity reaches only the local account that was linked to it with proof.** An attacker sets the victim's email address on their own provider account, signs in, and lands in the victim's account.
- **Signing out, or disabling an account, ends access on the server.** session-based-authentication with server-side state. The user signs out or is dismissed, but a copied cookie keeps working until it expires.

**Try first:** Start a login in browser A, copy the return URL, and open it in browser B. Expect: B gets an error and no session. No code exchange is attempted.

**Sources:**
- Django documentation, sessions: "By default, Django stores sessions in your database" https://docs.djangoproject.com/en/stable/topics/http/sessions/
- Matan Shidlov, a developer, about a past project, 2025: The application joined logins from different providers by email address. An outside researcher put another email address into their own Microsoft account and could enter an internal administrator account. The Microsoft login had been live for only 2-3 days. The team turned it off until it was fixed. https://dev.to/mshidlov/sso-gone-wrong-insights-from-a-real-breach-g3
- grafana/grafana: State is checked against a hashed value in the browser's cookie before the code is exchanged. The PKCE verifier is then added if it is enabled. https://github.com/grafana/grafana/blob/c1dd62687c58/pkg/services/authn/clients/oauth.go#L125-L150
- zulip/zulip: The login result stays on the server under a random token. It is deleted on use, and the account is checked again in case it was deactivated meanwhile. https://github.com/zulip/zulip/blob/1759994e4382/zproject/backends.py#L1976-L2014
- keycloak/keycloak: Reading the code removes it. The code must also match the session, user and client it was issued for, and not be expired. https://github.com/keycloak/keycloak/blob/7557281e499c/services/src/main/java/org/keycloak/protocol/oidc/utils/OAuth2CodeParser.java#L97-L133

## Fits when
- Users should sign in with a company or social account instead of a new password.
- The application needs its own sessions with sign-out, expiry and "sign out everywhere".
- More than one identity provider, or passwords plus single sign-on, can lead to the same account.

## Too much when
- The service only talks to other services. Use API keys or service tokens.
- An authenticating proxy in front of the application already signs users in, and the application cannot be reached any other way.
- A framework or hosted login product already covers this. Configure it instead of writing the protocol yourself.

## Simpler option
Use a maintained OpenID Connect library with one provider, your framework's server-side sessions, and a table that maps (provider, subject id) to a local user. Create a new account on first sign-in and never join accounts by email.

## What most teams do
Most teams use the login and session parts of their framework, or a hosted login service. They do not write the protocol. Sessions stored on the server are the default in frameworks such as Django, and we are fairly sure this fits an ordinary web application. You need more when customers bring their own company login or one account can have several login methods.

**The examples below:** Grafana and Zulip support many login providers because other organisations install them. Keycloak is a login provider itself, so an ordinary application should use such a product and not copy it.
- Django documentation, sessions (official docs): "By default, Django stores sessions in your database" The default of a widely used framework is a session on the server with a cookie in the browser. https://docs.djangoproject.com/en/stable/topics/http/sessions/
- OpenID Connect Core 1.0, claim stability and uniqueness (standard): "MUST NOT be used as unique identifiers for the End-User" The standard forbids email as the identity key. Use the issuer and subject together. https://openid.net/specs/openid-connect-core-1_0.html
- RFC 9700, best current practice for OAuth 2.0 security (standard): "For confidential clients, the use of PKCE [RFC7636] is RECOMMENDED" The current standard advice is to use PKCE also in a web application with a secret. https://www.rfc-editor.org/rfc/rfc9700.html

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Matan Shidlov, a developer, about a past project, 2025:** The application joined logins from different providers by email address. An outside researcher put another email address into their own Microsoft account and could enter an internal administrator account. The Microsoft login had been live for only 2-3 days. The team turned it off until it was fixed. "prioritizing the user email address received in the OAuth2 callback to identify user identity exposed our application to this vulnerability" **For you:** Identify a person by the provider and its fixed user id, never by email, and test this before you add the second login provider. https://dev.to/mshidlov/sso-gone-wrong-insights-from-a-real-breach-g3
- **Zenodo, a public archive for research data, 2026:** A new cache rule for a small image also stored the session of the person who asked for it, and gave it to the next visitor. Approximately 3,000 accounts had their session reused by a different IP address. The team removed the rule and signed everybody out. "the caching layer inadvertently cached the active session state (anonymous or authenticated) of the user requesting it" **For you:** Good login code does not help if a cache stores answers that set a session cookie, so test each cache change with two signed-in users. https://blog.zenodo.org/2026/05/21/2026-05-21-session-incident/
- **Ory, a company that sells a login service, 2022:** A browser sent two session cookies, for example because test and production shared a parent domain. The code expected one cookie, calculated a wrong cache key and stored a signed-in session as the answer for visitors who were not signed in. This lasted about 3 1/2 hours, until a customer reported it. "Subsequently, anonymous request hitting the same CloudFlare edge worker would return user A’s session." **For you:** A bought login service can fail too; keep test and production on separate cookie domains, and test a request with two session cookies. https://www.ory.com/postmortem/post-mortem-2022-12-20

Not found: A report by a small team that moved from its own login to a hosted service, or back, without selling one.

## Patterns in it
- [OAuth 2.0 / OpenID Connect](patterns/oauth2-oidc.md): Send the user to the identity provider, tie the reply to the browser that started the login (state), and validate the identity that comes back (signature, issuer, audience and expiry).
- [Authorization Code Flow with PKCE](patterns/authorization-code-pkce.md): Make a stolen or injected login code useless without a secret held by the browser session that started the login.
- [External Identity Linking](patterns/external-identity-linking.md): Find the local account by the provider and its permanent subject id. Join an existing account only after proof of ownership.
- [Session-Based Authentication](patterns/session-based-authentication.md): Create a new random session at login, keep it on the server, send it in a protected cookie, and check expiry, revocation and account status on use.
- [Single-Use Token](patterns/single-use-token.md) (optional): Hand a finished login to another host or application with a short-lived code that can be used once.
- [Refresh Token Rotation](patterns/refresh-token-rotation.md) (optional): Replace long-lived refresh or session tokens regularly, while handling concurrent requests that still carry the previous one.
- [Secrets Management](patterns/secrets-management.md) (optional): Store client secrets and signing keys outside the code, and allow them to be changed.
- [Rate Limiting](patterns/rate-limiting.md) (optional): Slow down repeated login attempts and token guesses.
- [Audit Log](patterns/audit-log.md) (optional): Record sign-ins, failures, account links and session revocations, without logging the tokens.
- [CSRF Protection](patterns/csrf-protection.md): A random state value bound to the browser stops another site from finishing a login in it, and the session cookie uses SameSite.
- [Token-Based Authentication (JWT)](patterns/jwt-authentication.md): The identity token from the login provider is a JWT. The page checks its signature, issuer, audience and expiry before it creates a session.

## Related pages
- [Let support see what a customer sees](let-support-see-what-a-customer-sees.md)
- [Store secrets outside the code and change them without downtime](store-and-rotate-secrets.md)
- [Use a hosted service, or run ready-made open-source software on your own server](run-ready-made-software-on-your-own-server.md)
- [Let an AI agent run commands and change files without losing control](let-an-ai-agent-use-tools-safely.md)

## How it fits together
Our summary, not evidence.
1. Create a random state value and a PKCE verifier. Keep both, and the name of the chosen provider, bound to this browser in short-lived protected cookies or a pre-login session.
2. Redirect to the identity provider with the state and the PKCE challenge.
3. On return, compare the state and the provider first. Stop if either is missing or different, and delete the temporary values either way. If the user reloads this page, start a new login instead of retrying the code.
4. Exchange the code and the PKCE verifier for tokens over a server-to-server call. Validate the identity token's signature, issuer, audience and expiry. If you sent a nonce (a random value for this login), check that the token contains it.
5. Look up the local account by provider and subject id.
6. If there is no link, create an account if sign-up is allowed. If an account with the same email exists, ask the user to prove they own it before linking. Signing in with the existing method is the strongest proof. A link sent by email proves only that they can read the mailbox.
7. Enforce one link per provider and subject id with a unique database constraint. If two first logins arrive together, the loser reads the link that the winner created.
8. Check that the account and its organisation are active.
9. Create a new session with a new random token. Store only a hash of the token, and send it in a Secure, HttpOnly, SameSite cookie. Never let a shared cache or a CDN store an answer that sets this cookie or that was made for one signed-in user, or another visitor can receive the session.
10. Redirect only to an address on your own site.
11. On each request, check that the session exists, has not expired or been revoked, and that the account is still active.
12. On sign-out, delete the server-side session as well as the cookie, then optionally sign out at the provider.

## What must stay true
- **A login reply is accepted only in the browser that started that login.** oauth2-oidc with a checked state value. An attacker's link signs the victim in to the attacker's account, and the victim saves private data there.
- **A stolen login code cannot be exchanged by anyone else.** Someone who reads an unused code from a log or a redirect starts their own login, swaps in the stolen code, and is signed in as the user. State does not stop this, because the attacker's own state is valid. For OpenID Connect with a client secret, a checked nonce is an accepted alternative.
- **An external identity reaches only the local account that was linked to it with proof.** An attacker sets the victim's email address on their own provider account, signs in, and lands in the victim's account.
- **Signing out, or disabling an account, ends access on the server.** session-based-authentication with server-side state. The user signs out or is dismissed, but a copied cookie keeps working until it expires.
- **The session token after login was never known to anyone before login.** session-based-authentication with a new token at login. An attacker plants a session id in the victim's browser, waits for them to sign in, and uses the same id.
- **If logins are handed to another host or application, the hand-off code works once, only for its intended recipient, and only for a short time.** single-use-token (when logins are handed between hosts or applications). A link copied from browser history or changed to name another client signs a second person in.

## Tests worth having
- **Login reply in the wrong browser:** Start a login in browser A, copy the return URL, and open it in browser B. Expect: B gets an error and no session. No code exchange is attempted.
- **Same email at another provider:** Create a local account for alice@example.com. Sign in from a different provider account that claims the same email but is not linked. Expect: The attacker does not enter Alice's account. They are refused or asked to prove ownership.
- **Code used twice at the same moment:** Send two simultaneous requests with the same login code or hand-off token. Expect: At most one succeeds, and the other creates no session. A provider that treats reuse as theft may also end the session of the one that succeeded.
- **Two first logins at once:** For a new user, complete two logins in two browsers at the same moment, so that both find no local account. Expect: One local account and one link exist afterwards. Both browsers are signed in to it, or one is asked to try again.
- **Copied cookie after sign-out:** Copy the session cookie, sign out, then send a request with the copy. Expect: 401 or a redirect to the login page.
- **Account disabled while signed in:** Disable a user, or their organisation, who has an open session and could sign in through every configured method. Expect: The next request is refused, and none of the login methods creates a new session.
- **Ten requests during token rotation:** When the session token is due to be replaced, send ten requests at once with the old token to two application servers. Keep using the returned cookies through the next rotation. Expect: The user stays signed in, and the old token stops working after its short grace period.
- **Planted session id:** Set a known session cookie before login, sign in, then use the known value from another browser. Expect: The known value is not signed in.

## grafana/grafana
Monitoring and dashboard platform, self-hosted and offered as a cloud service. It acts as the application that signs users in through external providers. License: AGPL-3.0.

**Limits of this example:** PKCE is a setting per provider. The shipped defaults turn it on for GitLab, Google, Azure AD and Okta, and off for generic OAuth. A missing subject id is only logged as deprecated unless a feature flag is set, and an operator can turn on the insecure email lookup. The rotation fix for concurrent requests is also behind a feature flag that defaults to off in the linked code. The previous token stays valid after a rotation, which is a deliberate trade-off for requests already in progress.

**Code and documents:**
- State is checked against a hashed value in the browser's cookie before the code is exchanged. The PKCE verifier is then added if it is enabled. https://github.com/grafana/grafana/blob/c1dd62687c58/pkg/services/authn/clients/oauth.go#L125-L150
- Email is used to find an existing account only when an operator turns on a setting that is named insecure. https://github.com/grafana/grafana/blob/c1dd62687c58/pkg/services/authn/clients/oauth.go#L214-L225
- The account is looked up first by provider and external id. The email lookup is tried only if that finds nothing and the setting above supplied an email. https://github.com/grafana/grafana/blob/c1dd62687c58/pkg/services/authn/authnimpl/sync/user_sync.go#L744-L776
- Session tokens are looked up by hash. Each lookup rejects unknown, revoked and expired sessions, and accepts the current or the previous token. https://github.com/grafana/grafana/blob/c1dd62687c58/pkg/services/auth/authimpl/auth_token.go#L178-L214
- A very recent rotation is not repeated. With the feature flag on, that shortcut applies only if the presented token is still the current one. https://github.com/grafana/grafana/blob/c1dd62687c58/pkg/services/auth/authimpl/auth_token.go#L365-L404

**What the authors wrote** (the part after the quote is our reading):
- 2016-10-08 (commit): "Added a state parameter for all OAuth requests" The commit gives no reason. We read it as closing the gap where a login reply was not tied to the browser that started it. https://github.com/grafana/grafana/commit/81443bf8b446
- 2016-10-20 (commit): "added support to login user oauth user by email only" Email matching already existed. The code changed from looking the email up as a login name or an email to email only. The commit gives no reason. In our view it still treated the provider's email claim as proof of ownership. https://github.com/grafana/grafana/commit/eda442dbf938
- 2023-06-23 (commit): "Remove email lookup from oauth integrations" Email matching became an opt-in setting named oauth_allow_insecure_email_lookup. The commit gives no reason. We link it to CVE-2023-3128, an account takeover through the Azure AD email claim, published the same week. https://github.com/grafana/grafana/commit/b8a336c9d76e
- 2025-05-27 (pull request, merged): "Avoid multiple instances in HA mode rotating tokens all at once" Rotation worked on one server, but several servers could each replace the token and push out one still in use. https://github.com/grafana/grafana/pull/106075
- 2026-08-20 (pull request, merged): "a forced logout with no prior warning" The previous fix checked only how recent the rotation was, not whether the token presented was still the current one. The description says no feature flag is involved, but the merged code applies the correction only when one is on. https://github.com/grafana/grafana/pull/131171

## zulip/zulip
Team chat server, run as a hosted service and self-hosted. External logins finish on one shared host and are handed to the organisation's own subdomain. License: Apache-2.0.

**Limits of this example:** By default accounts are matched by email address within the organisation. Matching by a permanent provider id is an optional setting for LDAP, SAML and OpenID Connect, and the first such login still links by email. For GitHub it accepts only addresses the provider marks as verified, so it trusts the provider for that. The hand-off token lives for 15 seconds, but it is read and then deleted in two Redis calls, so two exactly simultaneous requests could both succeed (from reading the code, not tested). The invalid-token path also writes the token to the log.

**Code and documents:**
- The login result stays on the server under a random token. It is deleted on use, and the account is checked again in case it was deactivated meanwhile. https://github.com/zulip/zulip/blob/1759994e4382/zproject/backends.py#L1976-L2014
- The token works only on the organisation it was issued for. Trying it on another organisation still uses it up. https://github.com/zulip/zulip/blob/1759994e4382/zerver/views/auth.py#L817-L845
- For providers that can return unverified addresses, only verified ones are accepted. https://github.com/zulip/zulip/blob/1759994e4382/zproject/backends.py#L2597-L2614
- With the optional setting on, the provider's id is looked up first. An account already linked to another id is refused, even if the email matches. https://github.com/zulip/zulip/blob/1759994e4382/zproject/backends.py#L816-L852
- The function that opens a browser session checks again that the account may sign in, then creates the session with Django. https://github.com/zulip/zulip/blob/1759994e4382/zerver/decorator.py#L500-L520

**What the authors wrote** (the part after the quote is our reading):
- 2016-05-10 (commit): "authentication mechanisms that did not use the login form (e.g. Google and REMOTE_USER auth) could succeed in granting a session" The active-account check lived in the password form, so single sign-on skipped it. The authors added the check to every login backend. https://github.com/zulip/zulip/commit/b28b3cd65cae
- 2020-01-27 (commit): "store the authenticated data in redis and return a token tied to the data" They replaced signed data in the URL with a short random token, because the desktop login needed a simple one-time value and two schemes were not worth keeping. https://github.com/zulip/zulip/commit/8d987ba5ae0b
- 2020-06-17 (commit): "leading to this registration ending up in the new user being a realm administrator." Signing up through a social account picked up an old, expired invitation with administrator rights. Stored invitations need the same expiry checks on every path. https://github.com/zulip/zulip/commit/8d2d64c10006
- 2026-10-25 (commit): "Relinking the account automatically would be unsafe, because the email address may have been reassigned to a different person" These logins used to crash with a server error, because a database constraint blocked the second link. The authors chose a clear refusal over automatic relinking, since an address can pass to another person. https://github.com/zulip/zulip/commit/835c0b70e1f0

## keycloak/keycloak
Identity and access management server, a Cloud Native Computing Foundation project. It plays the identity provider's side of single sign-on, and can itself use other providers. License: Apache-2.0.

**Limits of this example:** This is mostly the other side of the login. Use it to understand what codes must guarantee, not as a template for an ordinary application. PKCE is required only if the client is configured for it or started the login with it. What happens when an account already exists depends on the login flow the operator configures.

**Code and documents:**
- Reading the code removes it. The code must also match the session, user and client it was issued for, and not be expired. https://github.com/keycloak/keycloak/blob/7557281e499c/services/src/main/java/org/keycloak/protocol/oidc/utils/OAuth2CodeParser.java#L97-L133
- The storage interface requires that only one of two concurrent uses succeeds, even across servers. This is the written contract, not an implementation. https://github.com/keycloak/keycloak/blob/7557281e499c/server-spi/src/main/java/org/keycloak/models/SingleUseObjectProvider.java#L58-L67
- An invalid or reused code ends the client session it names, but only if the client making the request owns that session. https://github.com/keycloak/keycloak/blob/7557281e499c/services/src/main/java/org/keycloak/protocol/oidc/grants/AuthorizationCodeGrantType.java#L88-L105
- When an external login matches an existing account, it is not linked automatically. It needs earlier proof of ownership, goes to a further step, or ends with an error, depending on the configured flow. https://github.com/keycloak/keycloak/blob/7557281e499c/services/src/main/java/org/keycloak/authentication/authenticators/broker/IdpCreateUserIfUniqueAuthenticator.java#L137-L169

**What the authors wrote** (the part after the quote is our reading):
- 2023-04-14 (commit): "Make sure the code is bound to the user session" Being random and single-use was not enough. The code also had to match the session named next to it. https://github.com/keycloak/keycloak/commit/f4cabea08cef
- 2026-07-17 (issue): "OAuth 2.0 authorization codes are not properly bound to the client that originally requested them." The same weakness remained for the client part of the code, so another client could redeem it. Every field the caller can edit needs a stored copy to compare with. https://github.com/keycloak/keycloak/issues/51003
- 2026-08-26 (commit): "Authorization codes can be retargeted to another client session" The fix for this issue. The client is now stored with the code and compared when the code is used. https://github.com/keycloak/keycloak/commit/6eb0a6c46212
- 2026-09-17 (commit): "a collision is routed to the existing account flow where ownership must be proven before the accounts are linked." Comparing email with email and username with username missed an email that equals someone's username. The new account then hid the old one and locked its owner out. Check for a clash across everything users can sign in with. https://github.com/keycloak/keycloak/commit/aca2fbd134d1
- 2026-10-30 (issue): "the server should reject the request without detaching any client session that does not belong to the authenticated calling client." The protective reaction to a reused code could be triggered with a forged one to sign others out. Check ownership before punishing misuse. https://github.com/keycloak/keycloak/issues/54485

## Lessons
- Link accounts by provider and permanent subject id. Grafana matched external logins by email in 2016 and made that an opt-in setting, named insecure, in 2023.
- Do not leave the "may this account sign in?" check in one login form. Zulip found that single sign-on skipped it, added it to every backend, and now also repeats it in the function that creates sessions.
- A login code must be single-use and bound to its session, user and client. Keycloak added the session check in 2023, and an issue in 2026 reported that the client check was still missing. It was added that August.
- Token rotation is a concurrency problem. Grafana corrected it for several servers, and then again for requests that carried the token just replaced.
- Check who is asking before reacting to misuse, or the defence becomes a way to sign other people out.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/login-and-sessions/
