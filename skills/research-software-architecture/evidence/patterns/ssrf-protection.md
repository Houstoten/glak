# SSRF Protection

Let the server call addresses that users supply without letting them reach internal services, by checking the actual address of every connection.

Also called: Server-Side Request Forgery Prevention, Safe Outbound Fetch, Egress Filtering for User-Supplied URLs

## Seen in these pages
- [Keep hidden instructions in outside text from causing harm or leaking data](../limit-prompt-injection-and-data-leaks.md): Stops a web tool from opening internal addresses. Required when the model can choose an address.
- [Send webhooks to customers' servers reliably and safely](../send-webhooks-reliably.md): Blocks private, loopback and cloud metadata addresses when connecting, including after DNS lookup and redirects.

## Problem
Webhooks, link previews, image imports, PDF rendering, "test connection" buttons and agent tools all make the server request a URL that somebody else chose. The server sits inside your network, so the request can reach admin pages, databases and the cloud metadata service that hands out credentials. Checking the text of the URL does not stop this.

## How it works
First try not to take a URL. If the possible destinations are known, let users choose from a list and build the URL yourself. If any public address must work, send all such requests through one client that enforces the rule when it opens a connection: after name resolution, compare the address that will really be used with the ranges that are not public, and refuse before connecting. Allow only the schemes and ports you need, do not follow redirects or repeat every check for each one, and limit time and size.

## Fits when
- A user, customer, document, or language model can influence the host of a request made by your server
- A browser or converter on the server renders content from users

## Leave it out when
- All destinations are fixed in configuration; keep user input out of the host and encode it in the path and query

## Costs
- Internal destinations need an exception that only an operator controls

## Needs
- [Timeout](timeout.md): A foreign address may answer very slowly or never.

## Often used together in the pages
[Audit Log](audit-log.md), [Guardrails](guardrails.md), [Human-in-the-Loop (Approval Gate)](human-in-the-loop.md), [Permission-Aware Retrieval](permission-aware-retrieval.md), [Red Teaming](red-teaming.md), [Process Isolation](process-isolation.md)
