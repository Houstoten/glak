# Token-Based Authentication (JWT)

Authenticate and authorize requests across distributed services using signed, self-contained JSON Web Tokens that services verify independently without querying a central session store.

Also called: JWT, JSON Web Token, Bearer Token Authentication, Stateless Token Authentication, JWT Auth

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
