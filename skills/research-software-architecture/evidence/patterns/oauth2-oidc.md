# OAuth 2.0 / OpenID Connect

Delegate authentication to a trusted identity provider and authorize scoped access to protected resources via tokens, enabling single sign-on and federated identity across trust boundaries.

Also called: OAuth2, OIDC, OpenID Connect, OAuth 2.0 Authorization Framework, Federated Identity with OAuth

## Seen in these pages
- [Use a hosted service, or run ready-made open-source software on your own server](../run-ready-made-software-on-your-own-server.md): Lets people sign in with the company account, so that a leaver loses access in one place. Some free editions leave it out.
- [Sign users in with single sign-on and keep them signed in safely](../login-and-sessions.md): Send the user to the identity provider, tie the reply to the browser that started the login (state), and validate the identity that comes back (signature, issuer, audience and expiry).
- [Store secrets outside the code and change them without downtime](../store-and-rotate-secrets.md): Lets a build or a server prove who it is and receive a short-lived token, so no long-lived key is stored.

## Problem
Applications across different trust domains need to authenticate users and authorize access to resources without directly handling credentials. Credential proliferation forces users to maintain separate passwords for every application, leading to password fatigue, reuse, and security vulnerabilities.

## How it works
Delegate authentication to a trusted authorization server (identity provider) and use token-based authorization to grant scoped access to protected resources. The client application registers with the authorization server, receiving a client ID and configuring redirect URIs. When access is needed, the client redirects the resource owner to the authorization server with requested scopes. The resource owner authenticates directly with the authorization server and grants consent. The server issues an authorization code, which the client exchanges for an access token at the token endpoint.

## Fits when
- Third-party applications need limited access to user resources on another platform
- Enterprise SSO across multiple applications within or across organizational boundaries
- Multitenant SaaS where each tenant authenticates via their own corporate identity provider
- Microservices requiring machine-to-machine authentication between backend services

## Leave it out when
- Simple first-party applications with a single auth method and no third-party integration
- Internal tools where all users authenticate via a single directory within the network boundary
- Small team projects where OAuth2/OIDC specification overhead exceeds the security benefit
- Applications where the answer to displaying a consent screen to users is always no

## Costs
- The specification ecosystem spans dozens of RFCs and drafts, creating significant protocol complexity
- Multiple session layers (app session, authorization server session, IdP session) require separate logout mechanisms
- The authorization server becomes a single point of failure for all dependent applications
- Strict refresh token rotation can invalidate all tokens during concurrent requests

## Instead of it
- [API Key Management](api-key-management.md): Manage the lifecycle of opaque client credentials — generation, validation, rotation, and revocation — to authenticate API consumers and enable usage tracking, access control, and quota enforcement.
- [Session-Based Authentication](session-based-authentication.md): Authenticate users by storing session state server-side and transmitting an opaque session ID via an HTTP cookie, enabling immediate revocation and centralized security policy enforcement.
- [SAML Single Sign-On](saml-sso.md): Let employees of a customer sign in to your product with their company account, by accepting a signed XML statement from the company's login system.

## Often used together in the pages
[Secrets Management](secrets-management.md), [Audit Log](audit-log.md), [Bulkhead](bulkhead.md), [Reverse Proxy](reverse-proxy.md), [Database Backup and Restore](database-backup.md), [Containerization](containerization.md)
