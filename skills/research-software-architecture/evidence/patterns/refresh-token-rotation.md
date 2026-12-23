# Refresh Token Rotation

Issue a new single-use refresh token on every access token renewal and revoke the entire token family when reuse of an old token is detected, shrinking the compromise window from days to minutes.

Also called: Token Rotation, Rotating Refresh Tokens, Single-Use Refresh Tokens, Refresh Token Replay Prevention

## Seen in these pages
- [Sign users in with single sign-on and keep them signed in safely](../login-and-sessions.md): Replace long-lived refresh or session tokens regularly, while handling concurrent requests that still carry the previous one.

## Problem
Long-lived refresh tokens are high-value attack targets. If an attacker obtains a refresh token — through XSS in a single-page application, device theft on mobile, or log exposure on the server — they gain persistent access to protected resources for the token's entire lifetime, often 7 to 90 days.

## How it works
Implement refresh token rotation where each time a client exchanges a refresh token for a new access token, the authorization server also issues a brand-new refresh token and immediately invalidates the one just used. Tokens form a family — a lineage from the original refresh token through each successive rotation. Store token metadata (hash, family ID, used-at timestamp, expiry) server-side so the authorization server can track which tokens have been consumed.

## Fits when
- Single-page applications using Authorization Code Flow with PKCE where refresh tokens must live in the browser
- Mobile applications where device storage may be compromised through rooting, jailbreaking, or physical access
- Any OAuth 2.0 public client that cannot maintain a client secret and needs long-lived sessions
- Systems requiring compliance with OAuth 2.0 Security Best Current Practice (RFC 9700)

## Leave it out when
- Confidential server-side clients that can use client credentials with sender-constrained tokens (mTLS or DPoP) — sender binding provides stronger guarantees without rotation overhead
- Purely stateless architectures with no backing database — rotation requires server-side token metadata storage
- High-sensitivity applications (banking, healthcare PII) where the Backend-for-Frontend pattern provides strictly better security by keeping all tokens server-side
- Systems where access token lifetime is already measured in single-digit minutes and re-authentication on every expiry is acceptable

## Costs
- Requires server-side refresh token storage (database or distributed cache), partially negating the stateless advantage of JWT-based access tokens
- Race conditions in distributed systems — two concurrent requests using the same refresh token before the first rotation completes may both be treated as reuse, locking out the legitimate client
- Network failures between token issuance and client storage can strand users — the server invalidated the old token but the client never received the new one
- Increased database write load on every refresh cycle — each rotation performs a read, an update (mark used), and an insert (new token), scaling linearly with active session count

## Needs
- [Token-Based Authentication (JWT)](jwt-authentication.md): Authenticate and authorize requests across distributed services using signed, self-contained JSON Web Tokens that services verify independently without querying a central session store.

## Special form of
- [OAuth 2.0 / OpenID Connect](oauth2-oidc.md): Delegate authentication to a trusted identity provider and authorize scoped access to protected resources via tokens, enabling single sign-on and federated identity across trust boundaries.

## Often used together in the pages
[Audit Log](audit-log.md), [Authorization Code Flow with PKCE](authorization-code-pkce.md), [CSRF Protection](csrf-protection.md), [External Identity Linking](external-identity-linking.md), [Token-Based Authentication (JWT)](jwt-authentication.md), [OAuth 2.0 / OpenID Connect](oauth2-oidc.md)
