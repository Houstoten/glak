# Session-Based Authentication

Authenticate users by storing session state server-side and transmitting an opaque session ID via an HTTP cookie, enabling immediate revocation and centralized security policy enforcement.

Also called: Server-Side Sessions, Cookie-Based Authentication, Stateful Authentication, Session Auth

## Seen in these pages
- [Let support see what a customer sees](../let-support-see-what-a-customer-sees.md): Keeps two identities on the server, the staff member who acts and the customer for whom they act, with an end time.
- [Sign users in with single sign-on and keep them signed in safely](../login-and-sessions.md): Create a new random session at login, keep it on the server, send it in a protected cookie, and check expiry, revocation and account status on use.

## Problem
HTTP is a stateless protocol, yet applications need to track authenticated users across multiple requests. Embedding credentials in every request exposes them to interception and replay.

## How it works
On successful credential verification, the server generates a cryptographically random session ID (minimum 128-bit entropy), stores associated session data (user identity, roles, permissions, CSRF token, timestamps) in a server-side store, and returns the session ID to the client in a Set-Cookie header with HttpOnly, Secure, and SameSite attributes. On subsequent requests the browser automatically attaches the cookie; the server extracts the session ID, looks up the session data from the store, validates idle and absolute timeouts, and proceeds with the authenticated context.

## Fits when
- Server-rendered web applications where the browser manages cookies natively
- Systems requiring immediate session termination on logout, account lock, or credential compromise
- Monolithic architectures with a single deployment domain and no cross-service propagation needs
- Applications with dynamic permissions that change during a session and must take effect instantly

## Leave it out when
- Microservice architectures where multiple services need to verify identity independently without a shared session store
- Cross-domain or cross-origin API authentication where cookie scope is insufficient
- Native mobile applications where cookie handling is awkward and bearer tokens are the standard
- Highly distributed stateless systems optimized for horizontal scaling without shared state

## Costs
- Requires a shared session store (Redis, database) for multi-instance deployments, adding infrastructure dependency and a potential single point of failure
- Session store lookup on every request adds latency (typically 1-5ms for Redis, 5-20ms for database)
- Cookie-scoped to a single domain or subdomain — cross-domain and native mobile authentication requires workarounds or alternative mechanisms
- Inherently vulnerable to CSRF attacks because the browser auto-attaches cookies to cross-origin requests, requiring dedicated CSRF token mitigation

## Instead of it
- [API Key Management](api-key-management.md): Manage the lifecycle of opaque client credentials — generation, validation, rotation, and revocation — to authenticate API consumers and enable usage tracking, access control, and quota enforcement.
- [Token-Based Authentication (JWT)](jwt-authentication.md): Authenticate and authorize requests across distributed services using signed, self-contained JSON Web Tokens that services verify independently without querying a central session store.
- [OAuth 2.0 / OpenID Connect](oauth2-oidc.md): Delegate authentication to a trusted identity provider and authorize scoped access to protected resources via tokens, enabling single sign-on and federated identity across trust boundaries.

## Often used together in the pages
[Audit Log](audit-log.md), [CSRF Protection](csrf-protection.md), [Single-Use Token](single-use-token.md), [Middleware](middleware.md), [Task Queues](task-queues.md), [Fail Open or Fail Closed](fail-open-or-closed.md)
