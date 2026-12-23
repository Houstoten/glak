# Web Application Firewall

Inspect HTTP requests before they reach the application and block those that match rules for known attacks, bad sources or too many requests.

Also called: WAF, AWS WAF, Cloudflare WAF, ModSecurity, OWASP Core Rule Set, Managed Rules

## In a real project: cds-snc/notification-terraform
Infrastructure code of GC Notify, the service with which the Canadian government sends emails and text messages.

- What it does: AWS WAF with managed rules and own rules, kept as code. New rules count first. Rules that often match good content only mark the request, and a later rule blocks it except on paths where users write templates.
- Limits: The team also keeps a list of valid addresses, so many new pages of the application need a change here. That is more work than most sites need.
- One rule of the managed group is set to count, so it does not block by itself. https://github.com/cds-snc/notification-terraform/blob/ef002957c5b5/aws/eks/waf.tf#L1462-L1467
- The rule for SQL patterns leaves out the API, because normal messages can contain such words. https://github.com/cds-snc/notification-terraform/blob/ef002957c5b5/aws/eks/waf.tf#L1946-L1968
- 2022-09-01 (pull request, merged): "We might have blocked what appears as a few requests today." The team looked at blocked traffic after a change and turned one managed rule off for the time being. https://github.com/cds-snc/notification-terraform/pull/523
- 2026-08-18 (pull request, merged): "AWS WAF only reads the first 8kb of the body" The WAF could not tell a slightly large request from a very large one, so the size limit for the API was removed there. The application or proxy must limit size. https://github.com/cds-snc/notification-terraform/pull/2739

## Problem
A public site is scanned by programs all day. They try known holes in common software, guess passwords and send floods of requests. Some of the software behind the site cannot be fixed on the day a hole becomes known. Each application would have to refuse this traffic itself.

## How it works
Put a filter for HTTP in front of the application, usually as a service of your CDN or load balancer, or as a module in the reverse proxy. Start with a managed rule set, which experts keep up to date, and add a few rules of your own: request limits by address, blocked paths, a size limit. New rules first only count matches. Read the matches from real traffic, add narrow exceptions for false positives (good requests that look bad), and then switch to block. Repeat this for every new rule and after large changes of the application.

## Fits when
- A public site or API with real users, especially with bought or old software behind it
- A contract or standard asks for one
- Many applications share one entry point

## Leave it out when
- The site is small and new; first update packages, use query parameters and rate-limiting, and switch on the basic rules that your CDN includes
- The service is internal and only known clients can reach it; restrict the network and use authentication
- It would be used instead of fixing a known hole or missing permission checks

## Costs
- False positives block real users, often without any trace in the application's own logs
- Rules, exceptions and logs need an owner
- One more part that can fail, cost money and slow requests

## Instead of it
- [Rate Limiting](rate-limiting.md): Take it alone when the problem is too many requests and not their content.
