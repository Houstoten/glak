# CSRF Protection

Refuse state-changing requests that another site made a signed-in user's browser send, by checking where the request came from and not only who it belongs to.

Also called: Cross-Site Request Forgery Prevention, Synchronizer Token, Cross-Origin Request Check

## Seen in these pages
- [Sign users in with single sign-on and keep them signed in safely](../login-and-sessions.md): A random state value bound to the browser stops another site from finishing a login in it, and the session cookie uses SameSite.

## Problem
A user is signed in to your site with a cookie and opens another page. That page submits a hidden form to your "change email" address. The browser adds your cookie by itself, so the request looks exactly like a real one and the account now has the attacker's email. Nothing was stolen and no script ran on your site.

## How it works
First keep GET, HEAD and OPTIONS free of side effects, because every check below lets them pass. Then put one check in front of all other methods. Browsers send Sec-Fetch-Site, which page scripts cannot set. Accept same-origin, and none, which means that the user started the request. Refuse cross-site, and also same-site unless you trust every subdomain. If the header is missing, compare the Origin header with your own configured origin.

## Fits when
- The browser sends the credential by itself, as with cookies, HTTP Basic authentication or client certificates
- The site has a login form; an attacker can otherwise sign the victim in to the attacker's account
- Access depends only on the network, as with an internal admin page without a login

## Leave it out when
- Your script adds the credential to each request, for example a bearer token in the Authorization header, and no cookie is accepted
- The callers are servers, not browsers; use webhook-signature-verification or api-key-management
- The request only reads data; protect its answer with a strict CORS policy instead

## Costs
- Routes that really accept cross-origin posts need a written exception and their own authentication
- Proxies that remove Origin or Sec-Fetch headers can block real users

## Often used together in the pages
[Rate Limiting](rate-limiting.md), [Audit Log](audit-log.md), [Session-Based Authentication](session-based-authentication.md), [Single-Use Token](single-use-token.md), [Correlation ID Propagation](correlation-id-propagation.md), [Graceful Degradation](graceful-degradation.md)
