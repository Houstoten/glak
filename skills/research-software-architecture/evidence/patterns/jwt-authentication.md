# Token-Based Authentication (JWT)

Authenticate and authorize requests across distributed services using signed, self-contained JSON Web Tokens that services verify independently without querying a central session store.

Also called: JWT, JSON Web Token, Bearer Token Authentication, Stateless Token Authentication, JWT Auth

## Seen in these pages
- [Sign users in with single sign-on and keep them signed in safely](../login-and-sessions.md): The identity token from the login provider is a JWT. The page checks its signature, issuer, audience and expiry before it creates a session.

## In a real project: distribution/distribution
The open-source container registry server behind many image registries, written in Go.

- What it does: A separate service signs a short-lived token that lists the allowed repositories and actions. The registry checks the signing key, issuer, audience and time by itself, without calling that service for each request.
- Limits: The check we read has no lookup of withdrawn tokens, so a token works until it expires. This suits machine access with short tokens better than long browser sessions.
- Key and signature come first, then issuer, audience, end time and start time. https://github.com/distribution/distribution/blob/ab0fcdad9a7f/registry/auth/token/token.go#L122-L166
- The key named in the token is only used to find a key the registry already trusts. https://github.com/distribution/distribution/blob/ab0fcdad9a7f/registry/auth/token/token.go#L188-L211
- 2025-02-01 (commit): "but doesn't verify that the actual key material matches." The registry had trusted a key sent inside the token when its id was known. Data in a token header is input from the caller, not proof. https://github.com/distribution/distribution/commit/f4a500caf681
- 2016-07-19 (commit): "account for clock skew between the registry servers and the" Clocks of two servers differ a little, so the time checks allow 60 seconds of difference. https://github.com/distribution/distribution/commit/db1bf9309813

## Problem
In distributed architectures — particularly microservices — multiple independent services must verify who the requester is and what they are allowed to do.

## How it works
Issue a signed token that encodes claims (identity, roles, permissions, expiration) as a self-contained JSON object. The architecture has three roles: an issuer (authentication service or identity provider) that creates and signs tokens, a bearer (client application) that stores and transmits tokens, and a verifier (any downstream service) that validates the signature and extracts claims without contacting the issuer.

## Fits when
- Microservice architectures where multiple services need to independently verify user identity and coarse-grained roles without calling a central auth server
- Stateless REST APIs that must scale horizontally without shared session state
- Single-page applications making API calls to backends on different domains where cookie-based sessions are impractical
- Mobile applications needing lightweight, platform-agnostic authentication tokens

## Leave it out when
- Systems requiring immediate session termination (banking, healthcare) where a compromised session must be revoked instantly
- Complex relationship-based authorization requiring entity traversal across services — token payloads cannot carry enough context
- Dynamic permission environments with frequently changing roles, time-based access, or real-time revocation requirements
- Zero-trust architectures where every request must be authorized against current state via real-time introspection

## Costs
- Once issued, a JWT is valid until expiration — revoking a compromised token requires auxiliary mechanisms like blacklists or very short TTLs
- JWT claims are a point-in-time snapshot that becomes stale if user permissions change mid-session
- Adding fine-grained permissions inflates token size, potentially exceeding practical HTTP header limits (~8 KB) and increasing per-request bandwidth
- Seven documented attack classes including algorithm confusion, none algorithm bypass, JWK header injection, and KID parameter traversal

## Instead of it
- [Session-Based Authentication](session-based-authentication.md): Take server-side sessions for people in a browser, when sign-out must work at once.
- [API Key Management](api-key-management.md): Manage the lifecycle of opaque client credentials — generation, validation, rotation, and revocation — to authenticate API consumers and enable usage tracking, access control, and quota enforcement.

## Special form of
- [OAuth 2.0 / OpenID Connect](oauth2-oidc.md): Delegate authentication to a trusted identity provider and authorize scoped access to protected resources via tokens, enabling single sign-on and federated identity across trust boundaries.

## Often used together in the pages
[Audit Log](audit-log.md), [Authorization Code Flow with PKCE](authorization-code-pkce.md), [CSRF Protection](csrf-protection.md), [External Identity Linking](external-identity-linking.md), [OAuth 2.0 / OpenID Connect](oauth2-oidc.md), [Rate Limiting](rate-limiting.md)
