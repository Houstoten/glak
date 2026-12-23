# Zero Trust Architecture

Eliminate implicit network trust by continuously verifying identity, device health, and context for every access request before granting least-privilege access to individual resources.

Also called: ZTA, Zero Trust, Zero Trust Security, Never Trust Always Verify, BeyondCorp

## In a real project: pomerium/pomerium
Access proxy that stands in front of internal applications, written in Go.

- What it does: The proxy asks an authorization service about every request. That service loads the session and evaluates the policy for the route, which can look at the user, the device and a client certificate. Being on the internal network gives no access by itself.
- Limits: It covers only traffic that passes the proxy. The applications behind it must refuse direct connections, and calls between them need their own identity check.
- Each check loads the session again, then evaluates the policy. https://github.com/pomerium/pomerium/blob/6fff45181cec/authorize/grpc.go#L91-L109
- A deny rule wins over an allow rule, and a request that no rule allows is refused. https://github.com/pomerium/pomerium/blob/6fff45181cec/authorize/check_response.go#L46-L76
- 2023-07-10 (commit): "regardless of whether the user is authenticated via the identity provider or not." A missing client certificate now ends the request before login. Signing in does not make up for a missing proof about the device. https://github.com/pomerium/pomerium/commit/5459e6940a52

## Problem
Traditional perimeter-based security grants broad trust to any entity that has passed the outer boundary. Once an attacker or compromised insider is inside the network, they can move laterally with little resistance because internal traffic is implicitly trusted.

## How it works
Replace the trusted-network assumption with a resource-centric model built on three foundational principles: verify explicitly by authenticating and authorizing every request using all available signals including identity, device health, location, and behavioral patterns; use least-privilege access by granting minimum permissions for the specific task via just-in-time and just-enough-access policies; and assume breach by designing as if adversaries have already penetrated the network through microsegmentation, end-to-end encryption, and continuous threat detection.

## Fits when
- Hybrid or multi-cloud environments where resources span multiple trust boundaries and no single perimeter exists
- Organizations with distributed or remote workforces accessing resources from uncontrolled networks
- Regulated industries requiring compliance mandates for strong access controls and audit trails
- Systems handling sensitive data requiring defense-in-depth beyond perimeter firewalls

## Leave it out when
- Small isolated networks with a handful of users and no external access where ZTA overhead exceeds the threat surface
- Air-gapped systems with no network connectivity to external resources where physical isolation provides inherent security
- Environments with exclusively legacy systems that cannot support modern authentication at acceptable cost
- Prototyping or development sandboxes where rapid iteration speed matters more than production-grade security

## Costs
- Multi-year rollout (typically 3-5 years) requiring coordinated changes across identity, network, application, and data layers
- Significant upfront investment in identity platforms, ZTNA solutions, monitoring infrastructure, and policy engine tooling
- Continuous verification and encryption of all traffic introduce latency overhead problematic for ultra-low-latency systems
- Legacy systems lacking MFA, structured logging, or encrypted communication require proxy or wrapper solutions

## Needs
- [Fail Open or Fail Closed](fail-open-or-closed.md): A missing rule, session or device state must mean no.
