# External Identity Linking

Map an identity from an external provider to one local account by the provider and its permanent subject id, and link to an existing account only after proof of ownership.

Also called: Account Linking, Federated Identity Mapping, Social Login Account Matching

## Seen in these pages
- [Sign users in with single sign-on and keep them signed in safely](../login-and-sessions.md): Find the local account by the provider and its permanent subject id. Join an existing account only after proof of ownership.

## Problem
A user returns from Google, GitHub or a company login, and the application must decide which local account this is. The easy answer is to look for the same email address. But an email in a provider's reply is a claim, not proof. Some providers do not verify it, some let a tenant administrator set it, and addresses pass to new people.

## How it works
Store external identities in their own table with a unique key on issuer and subject, each pointing to one local account. At login, validate the provider's reply first, then look up only by that key. If a link exists, use its account whatever the email now says. If there is no link and the address is unknown, create the account and the link in one transaction, and keep the address marked as unverified until you or an authoritative provider confirm it. If an account with that address exists, do not link and do not sign in.

## Fits when
- Users can sign in through at least one external provider, and accounts hold data worth protecting
- Customers bring their own identity provider

## Leave it out when
- One trusted provider is the only way in; use its issuer and subject directly as the account key
- The connection only reads data, such as a calendar, and is never used to sign in

## Costs
- Some users create a second account by accident, and merging is hard
- Changing the provider or its client registration can change subject ids

## Needs
- [OAuth 2.0 / OpenID Connect](oauth2-oidc.md): Delegate authentication to a trusted identity provider and authorize scoped access to protected resources via tokens, enabling single sign-on and federated identity across trust boundaries.

## Often used together in the pages
[Audit Log](audit-log.md), [Authorization Code Flow with PKCE](authorization-code-pkce.md), [CSRF Protection](csrf-protection.md), [Token-Based Authentication (JWT)](jwt-authentication.md), [OAuth 2.0 / OpenID Connect](oauth2-oidc.md), [Rate Limiting](rate-limiting.md)
