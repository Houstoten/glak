# Authorization Code Flow with PKCE

Bind each OAuth 2.0 authorization code to the originating public client via a cryptographic verifier-challenge pair, preventing intercepted codes from being exchanged for tokens.

Also called: PKCE, Proof Key for Code Exchange, Auth Code with PKCE, PKCE Flow, OAuth PKCE

## Seen in these pages
- [Sign users in with single sign-on and keep them signed in safely](../login-and-sessions.md): Make a stolen or injected login code useless without a secret held by the browser session that started the login.

## Problem
Public clients — single-page applications, native mobile apps, desktop tools, and CLI utilities — cannot securely store a client secret because their source code is fully accessible. Browser DevTools expose SPA code, decompilation reveals mobile app secrets, and CLI binaries can be reverse-engineered.

## How it works
Before redirecting the user to the authorization server, the client generates a cryptographically random string called the code_verifier — 43 to 128 characters drawn from the unreserved character set [A-Za-z0-9-._~]. The client computes a code_challenge by applying SHA-256 to the verifier and Base64URL- encoding the digest (the S256 method). The client includes the code_challenge and code_challenge_method=S256 in the authorization request but never transmits the verifier over the network during this step.

## Fits when
- Single-page applications authenticating users via OAuth 2.0 or OpenID Connect
- Native mobile applications (iOS, Android) performing authorization code flow
- Desktop applications and CLI tools that cannot securely store client secrets
- Any OAuth 2.0 client using authorization code flow under OAuth 2.1 compliance

## Leave it out when
- Machine-to-machine communication using the client credentials grant with no user interaction
- Confidential backend services that can securely store and rotate client secrets as their sole auth mechanism
- Simple internal tools where API key authentication provides sufficient security
- Systems that do not use OAuth 2.0 or OpenID Connect at all

## Costs
- Requires cryptographic primitives (SHA-256, Base64URL, CSPRNG) available in the client runtime
- Code verifier must be stored securely between the authorization request and token exchange (memory or session storage)
- Adds implementation complexity over simple API key or session cookie authentication
- SPA refresh tokens have limited lifetimes (24h in some providers) requiring periodic silent re-authentication

## Instead of it
- [API Key Management](api-key-management.md): Manage the lifecycle of opaque client credentials — generation, validation, rotation, and revocation — to authenticate API consumers and enable usage tracking, access control, and quota enforcement.
- [OAuth Client Credentials Flow](client-credentials-flow.md): Let a program without a user log in with its own identity and get a short-lived access token that is limited to the APIs and actions it needs.

## Needs
- [OAuth 2.0 / OpenID Connect](oauth2-oidc.md): Delegate authentication to a trusted identity provider and authorize scoped access to protected resources via tokens, enabling single sign-on and federated identity across trust boundaries.

## Special form of
- [OAuth 2.0 / OpenID Connect](oauth2-oidc.md): Delegate authentication to a trusted identity provider and authorize scoped access to protected resources via tokens, enabling single sign-on and federated identity across trust boundaries.

## Often used together in the pages
[Audit Log](audit-log.md), [CSRF Protection](csrf-protection.md), [External Identity Linking](external-identity-linking.md), [Token-Based Authentication (JWT)](jwt-authentication.md), [OAuth 2.0 / OpenID Connect](oauth2-oidc.md), [Rate Limiting](rate-limiting.md)
