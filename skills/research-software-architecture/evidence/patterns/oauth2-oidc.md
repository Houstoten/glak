# OAuth 2.0 / OpenID Connect

Delegate authentication to a trusted identity provider and authorize scoped access to protected resources via tokens, enabling single sign-on and federated identity across trust boundaries.

Also called: OAuth2, OIDC, OpenID Connect, OAuth 2.0 Authorization Framework, Federated Identity with OAuth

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
