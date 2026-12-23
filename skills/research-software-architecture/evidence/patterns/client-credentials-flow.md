# OAuth Client Credentials Flow

Let a program without a user log in with its own identity and get a short-lived access token that is limited to the APIs and actions it needs.

Also called: Client Credentials Grant, Machine-to-Machine Authentication, M2M Token, Service-to-Service OAuth, App-Only Access

## In a real project: prometheus/common
Shared Go code of the Prometheus monitoring tools, including the HTTP client that reads metrics from other systems.

- What it does: Monitoring runs without a user. The operator sets a client id, a secret, scopes and a token address, and the HTTP client gets tokens and adds them to its requests.
- Limits: It is only the client side. It also supports a grant with a signed statement (JWT bearer), and leaves the choice of scopes to the operator.
- The standard Go library receives the id, secret, scopes and token address. https://github.com/prometheus/common/blob/4480bd0833ee/config/http_config.go#L1056-L1062
- The token source is made again only when the secret changed, so tokens are used for many requests. https://github.com/prometheus/common/blob/4480bd0833ee/config/http_config.go#L1098-L1111
- 2024-06-27 (commit): "token was fetched on every request through the HTTP client." Two typing errors, one in the test and one in the code, turned off the reuse of tokens when the secret came from a file. Test the number of token requests. https://github.com/prometheus/common/commit/249682f62460
- 2026-06-11 (commit): "cross-host redirects bypass token-source initialisation entirely" When a server redirects to another host, the client neither fetches nor sends a token. https://github.com/prometheus/common/commit/2b55b3e9e7e8

## Problem
A nightly job, a backend service or a partner system must call an API. No person is there to log in. Using the password of an employee breaks when that person leaves, and hides who did what. One API key shared by all services, without an end date, gives everybody the same rights and is hard to replace.

## How it works
Register each program as its own client in the authorization server, the system that issues tokens. The client proves its identity at the token endpoint with grant_type=client_credentials and asks for scopes, which are named rights. It gets an access token that is valid for minutes, and sends it with each API call. The API checks the signature or asks the server about the token. It also checks issuer, audience (the API it was made for), expiry and scope. The client keeps the token in memory, uses it for many calls and gets a new one shortly before it expires.

## Fits when
- Several services or partners call several APIs, and one authorization server already exists
- A partner API or cloud API asks for it

## Leave it out when
- One or two internal callers and no authorization server; use api-key-management or the identity of the cloud platform
- The program acts for a person; use authorization-code-pkce, so the person's rights apply
- The code runs in a browser or a mobile app, which cannot keep a secret

## Costs
- The authorization server must be up, or calls fail after the tokens expire
- The client secret still has to be stored and replaced

## Instead of it
- [API Key Management](api-key-management.md): Take it for a few callers when you have no authorization server.
- [Authorization Code Flow with PKCE](authorization-code-pkce.md): Take it when a person is present and the call must use that person's rights.
- [Mutual TLS](mutual-tls.md): Let both ends of a TLS connection prove who they are with certificates, so that a service knows its caller without a shared password or key in the request.

## Special form of
- [OAuth 2.0 / OpenID Connect](oauth2-oidc.md): It is the OAuth flow without a user, a login page or consent.
