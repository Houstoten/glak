# Mutual TLS

Let both ends of a TLS connection prove who they are with certificates, so that a service knows its caller without a shared password or key in the request.

Also called: mTLS, Client Certificate Authentication, Two-Way TLS

## Problem
Service A calls service B with a shared key in a header. The key is in five configuration files, one build log and the laptop of a former colleague, and B cannot tell who is using it. B also accepts any call from inside the network, so one hacked container can ask it for everything.

## How it works
Run a private certificate authority for this one purpose and give each service its own key and a short-lived certificate that names the service, for example with a URI in the subjectAltName. During the handshake the server asks for a certificate, checks the chain, the dates and the allowed usage, and the client signs the handshake, which proves that it holds the key. The client checks the server's name as in normal TLS. This proves identity only. The easy mistake is to stop here: the server must still compare the name with a list of callers that may use this operation.

## Fits when
- Services call each other and you control both ends, or a service mesh does it for you
- A small number of business partners call an API that handles money or personal data
- Devices get a key and a certificate when they are made or enrolled
- Access tokens should work only for the client that received them (RFC 8705)

## Leave it out when
- People use a public website with a browser; installing certificates is hard for them, so use passkeys
- Many unknown developers call a public API; use api-key-management or oauth2-oidc
- A CDN or load balancer that you cannot configure ends TLS in front of the service
- Nobody can own the certificate authority and its renewal; an expired CA stops every call at once

## Costs
- Issuing, renewing and watching certificates is permanent work
- Handshake errors are short and hard to read for the team on the other side

## Instead of it
- [API Key Management](api-key-management.md): Take API keys for outside developers, who cannot easily run a certificate setup.
