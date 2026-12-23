# CSRF Protection

Refuse state-changing requests that another site made a signed-in user's browser send, by checking where the request came from and not only who it belongs to.

Also called: Cross-Site Request Forgery Prevention, Synchronizer Token, Cross-Origin Request Check

## Seen in these pages
- [Put nothing, a proxy, an API gateway or a backend per frontend between clients and services](../choose-an-api-gateway-or-a-backend-per-frontend.md): Refuses changes that another website sends with the user's cookie. Needed when a backend for a frontend keeps the login in a cookie.
- [Let support see what a customer sees](../let-support-see-what-a-customer-sees.md): Stops another website from starting a visit, or a change to writing, in the staff member's browser. Needed when the session is in a cookie.
- [Sign users in with single sign-on and keep them signed in safely](../login-and-sessions.md): A random state value bound to the browser stops another site from finishing a login in it, and the session cookie uses SameSite.

## In a real project: go-gitea/gitea
Self-hosted Git service, written in Go.

- What it does: One shared step runs Go's CrossOriginProtection on web routes. It reads headers that the browser sets and refuses unsafe requests from other sites with status 403. It replaced a token cookie.
- Limits: It relies on headers that current browsers send. Routes that other origins or Git clients must reach switch the check off, so each exception needs its own reason.
- The check runs before the route code, and a failed check ends the request. https://github.com/go-gitea/gitea/blob/04fa0f038399/routers/web/web.go#L222-L227
- The exceptions are named, with the reason written beside them. https://github.com/go-gitea/gitea/blob/04fa0f038399/routers/web/web.go#L325-L330
- 2025-12-25 (pull request, merged): "which relies purely on HTTP headers" The token cookie was removed, so forms and scripts no longer need to carry a token. The description does not discuss old browsers. https://github.com/go-gitea/gitea/pull/36183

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
