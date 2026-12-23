# Mutual TLS

Let both ends of a TLS connection prove who they are with certificates, so that a service knows its caller without a shared password or key in the request.

Also called: mTLS, Client Certificate Authentication, Two-Way TLS

## In a real project: etcd-io/etcd
Distributed key-value store used by Kubernetes, written in Go.

- What it does: Servers in a cluster and their clients can prove who they are with certificates. When a trusted authority is set, a listener refuses any connection without a valid client certificate. It can also accept only listed names.
- Limits: It is optional. Without a list of names, every certificate from the trusted authority is accepted, so use an authority that serves only this cluster.
- Setting a trusted authority turns on required client certificates. https://github.com/etcd-io/etcd/blob/f85a0b355cd1/client/pkg/transport/listener.go#L564-L578
- Both sides read their certificate files again for new connections, and a missing file is logged. https://github.com/etcd-io/etcd/blob/f85a0b355cd1/client/pkg/transport/listener.go#L497-L540
- 2017-04-27 (commit): "Always reloading the certificates allows changing the certificates via an external process without interrupting etcd." Certificates expire, so replacing them without a restart is part of the pattern. Connections that are already open are not checked again, in our reading. https://github.com/etcd-io/etcd/commit/4e21f87e3d01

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
- [OAuth Client Credentials Flow](client-credentials-flow.md): Let a program without a user log in with its own identity and get a short-lived access token that is limited to the APIs and actions it needs.
