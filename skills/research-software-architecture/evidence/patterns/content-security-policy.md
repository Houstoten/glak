# Content Security Policy

Tell the browser which scripts a page may run, so that an injected script stays inactive even when an output-encoding bug exists.

Also called: CSP, Strict CSP, Nonce-Based Script Policy

## Seen in these pages
- [Keep hidden instructions in outside text from causing harm or leaking data](../limit-prompt-injection-and-data-leaks.md): Tells the browser which addresses a page may load from, as a second barrier behind the cleaning.

## In a real project: discourse/discourse
Forum software, written in Ruby on Rails.

- What it does: The policy lists no hosts for scripts. Each page gets a random nonce, and 'strict-dynamic' lets a script with that nonce load further scripts, so themes and tag managers keep working.
- Limits: A trusted script may load anything, so this does not protect against a bad third-party script. An administrator can also switch the policy off with a site setting.
- The script rule contains no host list and no 'unsafe-inline'. https://github.com/discourse/discourse/blob/6693a3b5545d/lib/content_security_policy/default.rb#L27-L31
- Pages that may be cached hold a placeholder. It is replaced by a new nonce in the page and in the header for each response. https://github.com/discourse/discourse/blob/6693a3b5545d/lib/middleware/csp_script_nonce_injector.rb#L12-L30
- 2024-02-13 (pull request, merged): "Instead of allowlisting paths, we use a per-request nonce to authorize `<script>` tags" The authors say this makes the configuration much simpler, above all for external scripts that load many others. https://github.com/discourse/discourse/pull/25664
- 2023-07-28 (commit): "SECURITY: Don't reuse CSP nonce between anonymous requests" A page cache can repeat the nonce. In our reading, a repeated nonce can be learned and used by an attacker, so caching and nonces must be designed together. https://github.com/discourse/discourse/commit/0976c8fad697

## Problem
One template forgets to escape a value and an attacker's script runs in the page of every visitor. To the browser it looks the same as your own code. Many sites send a policy that would not help: it contains 'unsafe-inline', or it lists large script hosts on which an attacker can find a usable file.

## How it works
Send a Content-Security-Policy header that trusts single script tags and not whole hosts. For pages built per request, create a new random nonce for each response, put it in the header and on every script tag that your templates write. An injected tag does not know the value, and inline event attributes and javascript: links are blocked as well. For static pages list the hash of each inline script instead. Add 'strict-dynamic', so that a trusted script may load further scripts; browsers that support it then ignore host lists and 'unsafe-inline' in script-src.

## Fits when
- Pages show user content or act for a signed-in user
- You can change the templates or the build, so that scripts get a nonce or a hash
- The page must not be framed by other sites; frame-ancestors is useful even without a script policy

## Leave it out when
- As the only answer to a known injection bug; fix the bug
- Responses are JSON for programs and are never opened as pages; a correct content type matters more there
- A nonce policy on pages from a shared cache; use hashes, or every visitor gets the same nonce
- One policy for all applications of a company; each application needs its own

## Costs
- Inline event attributes and javascript links must be rewritten
- Reports are noisy, since browser extensions also cause them

## Often used together in the pages
[Guardrails](guardrails.md), [Human-in-the-Loop (Approval Gate)](human-in-the-loop.md), [Permission-Aware Retrieval](permission-aware-retrieval.md), [Red Teaming](red-teaming.md), [Process Isolation](process-isolation.md), [Audit Log](audit-log.md)
