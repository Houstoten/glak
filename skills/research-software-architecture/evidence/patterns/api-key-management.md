# API Key Management

Manage the lifecycle of opaque client credentials — generation, validation, rotation, and revocation — to authenticate API consumers and enable usage tracking, access control, and quota enforcement.

Also called: API Key Authentication, API Credential Lifecycle, API Token Management

## Seen in these pages
- [Store secrets outside the code and change them without downtime](../store-and-rotate-secrets.md): For keys you issue to others. Gives them a recognisable prefix, stores only a hash, and allows several active keys and quick removal.

## Problem
APIs exposed to external or internal consumers need a mechanism to identify callers, enforce access policies, and meter usage.

## How it works
Assign each client a unique, cryptographically random opaque token (the API key) through a self-service provisioning flow. Store only a cryptographic hash of the key server-side and return the raw key to the client exactly once at creation time. Attach scopes, metadata (owner, environment, expiry), and rate limit policies to each key record. At request time, extract the key from the Authorization or X-API-Key header, hash it, look up the matching record, and enforce scope, rate limit, and expiry constraints before forwarding the request.

## Fits when
- Machine-to-machine integrations where OAuth redirect-based flows are unnecessary
- Public APIs with subscription tiers requiring per-client usage tracking and quota enforcement
- Internal services needing lightweight caller identification without full identity provider setup
- Developer platforms and SaaS products offering programmatic access to third-party developers

## Leave it out when
- Client-side applications (mobile apps, SPAs) where the key cannot be kept confidential
- Scenarios requiring delegated user-level authorization (use OAuth 2.0 with scoped tokens)
- High-security environments where short-lived auto-expiring credentials are mandatory
- Systems already using mutual TLS or certificate-based authentication for all clients

## Costs
- Static credentials with no inherent expiry remain valid until explicitly rotated or revoked
- Keys embedded in client-side applications can be extracted via reverse engineering
- Full lifecycle management (generation, rotation, revocation, audit) adds operational complexity
- Does not provide delegated authorization — cannot act on behalf of a user like OAuth can

## Instead of it
- [OAuth 2.0 / OpenID Connect](oauth2-oidc.md): Delegate authentication to a trusted identity provider and authorize scoped access to protected resources via tokens, enabling single sign-on and federated identity across trust boundaries.
- [Token-Based Authentication (JWT)](jwt-authentication.md): Authenticate and authorize requests across distributed services using signed, self-contained JSON Web Tokens that services verify independently without querying a central session store.
- [Authorization Code Flow with PKCE](authorization-code-pkce.md): Bind each OAuth 2.0 authorization code to the originating public client via a cryptographic verifier-challenge pair, preventing intercepted codes from being exchanged for tokens.
- [Session-Based Authentication](session-based-authentication.md): Authenticate users by storing session state server-side and transmitting an opaque session ID via an HTTP cookie, enabling immediate revocation and centralized security policy enforcement.
- [OAuth Client Credentials Flow](client-credentials-flow.md): Let a program without a user log in with its own identity and get a short-lived access token that is limited to the APIs and actions it needs.
- [Mutual TLS](mutual-tls.md): Let both ends of a TLS connection prove who they are with certificates, so that a service knows its caller without a shared password or key in the request.

## Often used together in the pages
[Audit Log](audit-log.md), [Expand-Contract Migration](expand-contract-migration.md), [Structured Logging](structured-logging.md), [Fail Open or Fail Closed](fail-open-or-closed.md), [OAuth 2.0 / OpenID Connect](oauth2-oidc.md), [Secrets Management](secrets-management.md)
