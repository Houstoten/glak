# XSS Prevention

Make sure that data from outside is always shown as data and never run as code in a user's browser, by treating it correctly at the place where it enters the page.

Also called: Cross-Site Scripting Prevention, Contextual Output Encoding, HTML Sanitization

## Seen in these pages
- [Keep hidden instructions in outside text from causing harm or leaking data](../limit-prompt-injection-and-data-leaks.md): Treats the answer as text from a stranger. HTML is escaped or cleaned before a browser shows it.
- [Let users upload large files straight to object storage](../upload-large-files-directly-to-storage.md): Stops an uploaded HTML or SVG file from running as a page of your site. Needed when other people can open the files.

## In a real project: mastodon/mastodon
Social network server, written in Ruby on Rails. It shows HTML written on other servers.

- What it does: Posts from other servers pass through a sanitizer with a short list of allowed tags, attributes and link types. Local posts are plain text: the formatter escapes them and adds links itself.
- Limits: The list fits short posts. An editor with tables or embedded media needs a wider list, and each addition needs a review.
- The two paths: text from this server is escaped and linked, and HTML from other servers is sanitized. https://github.com/mastodon/mastodon/blob/aa681189f3ef/app/lib/html_aware_formatter.rb#L17-L37
- The full list of allowed tags and attributes. What is not named is removed. https://github.com/mastodon/mastodon/blob/aa681189f3ef/lib/sanitize_ext/sanitize_config.rb#L109-L125
- 2022-12-20 (pull request, merged): "any replacement node inserted in the sanitizer is re-sanitized" Text of a removed link was read again as HTML. The author says it was not a security problem, because the library cleans inserted parts too. https://github.com/mastodon/mastodon/pull/22558
- 2023-07-06 (commit): "Sanitize preview cards at render time" A security fix for HTML from link previews. We read it as a reason to clean data where it enters the page, so older stored data is covered too. https://github.com/mastodon/mastodon/commit/6d8e0fae3e96

## Problem
A customer enters a display name that contains HTML with an onerror attribute. The public profile escapes it, but the support tool builds a table row with innerHTML. When a support agent opens the ticket, the attacker's script runs with the agent's session and can do whatever the agent can do.

## How it works
Decide at output, not at input, because the right treatment depends on where the value goes. Text between tags and in quoted attributes: let the template engine escape it, or set textContent in the browser. Links: parse the URL and allow only the schemes you need. Escaping does not help here, since a javascript: address contains nothing to escape. Data for scripts: send JSON from an endpoint or put it in a data block, with every "<" escaped so that it cannot close the tag. HTML written by users: run it through a maintained sanitizer as the last step before it is inserted.

## Fits when
- A page shows anything that your code did not create, including names, file names, URL parameters and partner data
- A single-page application writes to the page with innerHTML, dangerouslySetInnerHTML, v-html or similar
- Output of a language model is shown as Markdown or HTML

## Leave it out when
- The output is not read by a browser, as in a CSV file or a shell command; these need their own escaping rules
- Users must run their own scripts, as in a code playground; serve that content from a separate origin in a sandboxed frame
- An endpoint returns only JSON with the type application/json; escape where the value is shown, not in the API

## Costs
- The sanitizer is security code and must be updated quickly when a bypass is published
- Old widgets that expect HTML strings have to be wrapped or replaced

## Often used together in the pages
[Guardrails](guardrails.md), [Human-in-the-Loop (Approval Gate)](human-in-the-loop.md), [Permission-Aware Retrieval](permission-aware-retrieval.md), [Red Teaming](red-teaming.md), [Process Isolation](process-isolation.md), [Audit Log](audit-log.md)
