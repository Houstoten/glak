# Authorization Code Flow with PKCE

Bind each OAuth 2.0 authorization code to the originating public client via a cryptographic verifier-challenge pair, preventing intercepted codes from being exchanged for tokens.

Also called: PKCE, Proof Key for Code Exchange, Auth Code with PKCE, PKCE Flow, OAuth PKCE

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
