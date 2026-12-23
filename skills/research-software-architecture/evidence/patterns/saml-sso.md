# SAML Single Sign-On

Let employees of a customer sign in to your product with their company account, by accepting a signed XML statement from the company's login system.

Also called: SAML, SAML 2.0, Enterprise SSO, Okta SAML Login, Assertion Consumer Service

## In a real project: getsentry/sentry
Error monitoring product, run as a hosted service and self-hosted.

- What it does: Each organisation can have its own SAML connection, with its own reply address and certificate. The python3-saml library checks the response. Sentry then maps the attributes to a user id and an email, and uses its normal login steps.
- Limits: It also accepts logins that start at the identity provider. By design, those cannot be tied to a request from the same browser.
- The strict mode of the library is always on, and the reply address belongs to one organisation. https://github.com/getsentry/sentry/blob/16d9b182dbe5/src/sentry/auth/providers/saml2/provider.py#L419-L438
- The library processes the response first. Any error stops the login before attributes are read. https://github.com/getsentry/sentry/blob/16d9b182dbe5/src/sentry/auth/providers/saml2/provider.py#L161-L168
- 2026-12-23 (commit): "Reject SAML responses that use signature or encryption options we don't support." XML signatures have many options. Our interpretation is that allowing only the few that real logins need leaves less to go wrong. https://github.com/getsentry/sentry/commit/0b94cd69c0f4
- 2022-12-05 (commit): "I've also added a test that covers the SAML flow with login redirects as we didn't have any of those before." The complete login, with its redirects, needs its own test. https://github.com/getsentry/sentry/commit/1a8f1b62b62f

## Problem
Large customers want one login for all products, with their own rules for second factors, and access that ends when a person leaves. They do not want separate passwords in your product. Many of their login systems offer SAML, and their purchase rules often name it.

## How it works
Your product is the service provider (SP). The customer's login system, such as Okta or Entra ID, is the identity provider (IdP). Store one connection for each customer with the IdP's name, login address and signing certificate. When a user starts to log in, find the connection and send the browser to the IdP with a request id. The IdP logs the user in and lets the browser post a signed response to your assertion consumer service (ACS) address.

## Fits when
- Business customers ask for single sign-on, and their identity provider or rules need SAML
- You connect to an existing company login system that has no OpenID Connect

## Leave it out when
- The identity provider also offers OpenID Connect; use oauth2-oidc, which is simpler
- Consumers or small teams log in; use a social login, passkeys or passwords
- You would write the XML checks yourself; use a maintained library, or a login service that turns SAML into OpenID Connect

## Costs
- XML signatures are hard to check correctly, so the library must be kept up to date
- Certificates expire, and each customer connection needs support

## Instead of it
- [OAuth 2.0 / OpenID Connect](oauth2-oidc.md): Take OpenID Connect when the customer's login system offers it. It uses JSON tokens and is easier to check.
