# Let support see what a customer sees

Let support staff open the application as a customer sees it, without the customer's password, and repair things in a controlled way. Other names are "view as", "log in as" and impersonation.

## In short

**Usual way:** Our judgement is that ordinary teams start with an admin page and then add the ready-made "log in as" function of their framework or login provider, with the customer's full rights. Symfony, Clerk and WorkOS offer it, which suggests that the need is common, but we found no survey that counts teams. We also judge that reading only, blocked actions and masking are mostly left to you. The sign that you need more is a change that nobody can explain, or a customer who asks who looked at their data.

**Simpler option:** First build an admin page with the few facts that support needs. If that is not enough, use the ready-made part of your framework or login provider, such as switch_user in Symfony, django-loginas for Django, or impersonation in Better Auth, Clerk or WorkOS. They keep track of who the staff member is. Your application must still block actions, write both names in its logs and protect sensitive data. Start with a few named staff, a required reason, reading only, and a fixed end. We suggest 15 to 60 minutes. That number is our advice, not a standard. This stops being enough when support often changes data, or customers ask for control or proof.

**Too much when:** A read-only page in your admin area shows the plan, settings and recent errors, and that answers most tickets.

**Traps:**
- **Every change names both the person who acted and the customer for whom they acted.** Without both identities in the session and in audit-log, a staff member's change looks like the customer's own.
- **Reading mode changes nothing, whatever the page shows.** Without middleware on the server, hiding the save button does not stop a direct request.
- **Nobody gains more power by opening another account.** Without privilege-escalation-prevention, a support agent opens an administrator's account and gives themselves rights.
- **Nothing created during the visit gives access after it.** Without a block on keys, logins and tokens, staff keep access to the customer's data after the session has ended.

**Try first:** Send POST, PUT, PATCH and DELETE to many routes with the session cookie, and one GraphQL change. Then call every GET route, and compare the customer's data before and after. Expect: All writing requests are refused, except the listed exceptions. Nothing in the customer's data has changed.

**Sources:**
- Symfony documentation, how to impersonate a user: "This feature is only available to users with a special role called ROLE_ALLOWED_TO_SWITCH" https://symfony.com/doc/current/security/impersonating_user.html
- Retool, a tool for building internal applications, 2023: An attacker tricked one employee with a text message and a phone call, and reached the internal support tool. There the attacker changed the email addresses of customers and reset their passwords. Retool reports 27 account takeovers, all reversed. The report does not mention a "log in as" button. https://retool.com/blog/mfa-isnt-mfa
- chatwoot/chatwoot: The login token remembers the super admin, and lives for two days. https://github.com/chatwoot/chatwoot/blob/be0edf5b3306/app/controllers/devise_overrides/sessions_controller.rb#L89-L96
- PostHog/posthog: Limits of two hours in total and 30 minutes without activity. Staff cannot be opened, a user can refuse, and a reason is required. https://github.com/PostHog/posthog/blob/91bf421c3992/posthog/settings/web.py#L416-L435
- discourse/discourse: The administrator's own session stays, with the other user added. End time and right are checked whenever the user is loaded from it. https://github.com/discourse/discourse/blob/6693a3b5545d/app/models/user_auth_token.rb#L58-L75

## Fits when
- Support cannot reproduce a problem from a description or a screenshot.
- Staff ask customers for passwords, or reset them to look inside an account.
- Staff already have a "log in as" button, and nobody can say afterwards who did what.

## Too much when
- A read-only page in your admin area shows the plan, settings and recent errors, and that answers most tickets.

## Simpler option
First build an admin page with the few facts that support needs. If that is not enough, use the ready-made part of your framework or login provider, such as switch_user in Symfony, django-loginas for Django, or impersonation in Better Auth, Clerk or WorkOS. They keep track of who the staff member is. Your application must still block actions, write both names in its logs and protect sensitive data. Start with a few named staff, a required reason, reading only, and a fixed end. We suggest 15 to 60 minutes. That number is our advice, not a standard. This stops being enough when support often changes data, or customers ask for control or proof.

## What most teams do
Our judgement is that ordinary teams start with an admin page and then add the ready-made "log in as" function of their framework or login provider, with the customer's full rights. Symfony, Clerk and WorkOS offer it, which suggests that the need is common, but we found no survey that counts teams. We also judge that reading only, blocked actions and masking are mostly left to you. The sign that you need more is a change that nobody can explain, or a customer who asks who looked at their data.

**The examples below:** Chatwoot is closest to the usual way, with full access for a super admin. PostHog starts from a ready-made package too, but its reading mode and its long list of exceptions are more than most teams have. Discourse built its own form for administrators only.
- Symfony documentation, how to impersonate a user (official docs): "This feature is only available to users with a special role called ROLE_ALLOWED_TO_SWITCH" A widely used framework has the function built in, and ties it to a separate right. https://symfony.com/doc/current/security/impersonating_user.html
- WorkOS documentation, impersonation (official docs): "Impersonation sessions automatically expire after 60 minutes." A login provider sets a fixed limit. The same page says that a reason is required, and that the visitor usually has the same access as the user. https://workos.com/docs/authkit/impersonation
- Clerk documentation, user impersonation (official docs): "Impersonation sessions have a 10-minute inactivity timeout." Another login provider ends sessions without activity. It also puts the staff member's id into the session token. https://clerk.com/docs/guides/users/impersonation

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Retool, a tool for building internal applications, 2023:** An attacker tricked one employee with a text message and a phone call, and reached the internal support tool. There the attacker changed the email addresses of customers and reset their passwords. Retool reports 27 account takeovers, all reversed. The report does not mention a "log in as" button. "We have an internal Retool instance used to provide customer support; this is how the account takeovers were executed." **For you:** Whoever takes over one support account gets everything that the support tool can do, so protect it with a security key, and ask a second person before an email or password is changed. The author sells something here: Retool recommends the self-hosted version of its own product, and says that it plans approval steps in it. https://retool.com/blog/mfa-isnt-mfa
- **Facebook, a social network, 2018:** "View As" let people see their own profile as another person would. It was meant for looking only, but a video upload box still appeared in it and put a login token for the other person into the page. Attackers used such tokens to enter accounts. Facebook reset the tokens of almost 50 million accounts and turned the feature off for a time. "it generated the access token not for you as the viewer, but for the user that you were looking up" **For you:** This was a feature for users, not for support, but the danger is the same. Every part of the page that creates a token must know that somebody else is looking, also parts that are added later. https://about.fb.com/news/2018/09/security-update/
- **Jamie Lawrence, a developer who built this function in web applications, 2018:** When staff wrote to a customer in the support chat and then opened the customer's account, the chat counted the message as read, and the customer got no notification. Analytics also showed false activity where the support staff worked. He gives no numbers. "It's only after you've built an impersonation feature that you discover all the unintended side-effects." **For you:** Turn off chat, analytics and notifications during a visit. He also suggests about one hour as the limit, and a message in a team channel for each visit, so that colleagues see it. https://dev.to/ideasasylum/implementing-impersonation-10g0

Not found: We found no public report in which the "log in as" button itself was abused by staff or attackers, and no report by a team that removed such a button.

## Patterns in it
- [Session-Based Authentication](patterns/session-based-authentication.md): Keeps two identities on the server, the staff member who acts and the customer for whom they act, with an end time.
- [Role-Based Access Control (RBAC)](patterns/rbac.md): Gives the right to view, and separately the right to change, to named staff. Decides whose account may be opened.
- [Privilege Escalation Prevention](patterns/privilege-escalation-prevention.md): Refuses staff, administrators and any account with more power than the person who asks.
- [Middleware](patterns/middleware.md): Checks the end time, the staff member's right, reading only and blocked actions on every request, before the handler.
- [Audit Log](patterns/audit-log.md): Records start, reason, change to writing, end, and each change with both identities.
- [Fail Open or Fail Closed](patterns/fail-open-or-closed.md): Refuses a writing request that nobody has marked as safe.
- [CSRF Protection](patterns/csrf-protection.md) (optional): Stops another website from starting a visit, or a change to writing, in the staff member's browser. Needed when the session is in a cookie.
- [Single-Use Token](patterns/single-use-token.md) (optional): Makes a login link work once. Needed only when a visit starts with a link.
- [Task Queues](patterns/task-queues.md) (optional): Carries both identities with each background job, also when the job is tried again.

## Related pages
- [Control what each user can do with roles](role-based-permissions.md)
- [Sign users in with single sign-on and keep them signed in safely](login-and-sessions.md)
- [Keep each customer's data separate in one shared application](isolate-customer-data.md)
- [Let an AI agent run commands and change files without losing control](let-an-ai-agent-use-tools-safely.md)

## How it fits together
Our summary, not evidence.
1. Store two identities in the session, "actor" (staff) and "subject" (customer). Permission checks use the subject's rights. Every log line and history entry has both, as separate fields. Never replace the actor with the subject, and never let the browser say who the actor is.
2. Decide who may open whose account. Give the right to named staff who signed in with a second factor, best a security key, because one stolen support login opens many accounts. Refuse staff, administrators, every account with rights beyond its own organization, and a second impersonation inside the first. Check this on the server, for links and API calls too.
3. Ask for a reason or a ticket number and store it. Start with a POST request that is protected against forged requests, never with a plain link. A login link must work once and only for minutes.
4. Start in reading mode, and enforce it on the server. Refuse every request that can write, and keep a short, exact list of exceptions, such as a search sent as POST. The HTTP method alone is not enough. Look for GET requests that change data, such as confirm links, login approvals and exports, and refuse them by name or repair them. Check GraphQL, websockets, and every other service that accepts the same session.
5. Let staff change to writing as a separate step with its own right, reason and log entry. For common repairs, an action in the admin area under the staff member's own name is safer.
6. Always block some actions, also in writing mode: password, email, two-factor, passkeys and linked logins, API keys and tokens, payments and payout details, export, account deletion, and the support-access setting itself. Look for every route that creates a login or key. It would still work after the session ends. The same holds for invitations, share links and webhooks. If a visit needs a token, tie it to the visit, give it no more rights than the current mode, and let it end no later than the visit.
7. Set a hard end time that activity cannot extend, and a shorter limit for no activity. Show a banner on every page with the customer's name, the mode, the time left and an exit button that always works.
8. On each request check that the staff member still has the right and is not suspended, and that the customer's account may still be opened. When the visit ends for any reason, also by its time limit, or the right is removed, end the session on the server, and also tokens and open websocket connections made in it.
9. Pass both identities to background jobs, emails and other services as signed or trusted server data. A job that runs later must keep them, and must not take the actor from a session that is gone.
10. Stop the side effects of looking: last seen, online status, read marks, onboarding steps, product analytics, "new login" mails and automatic assignment. Keep the staff member's own log complete.
11. Hide what support does not need, such as card and identity numbers, health data, private messages and secrets. Remove it on the server, because hiding it on the page still sends it. Turn off session recording too.
12. Tell customers in your terms and help pages that support can do this. Show such visits in the customer's history if you can. Let sensitive customers switch it off, or give consent for each case with an end date. Decide who may enter in an emergency, and who reviews the list of visits. Send an alert when one staff member opens unusually many accounts.

## What must stay true
- **Every change names both the person who acted and the customer for whom they acted.** Without both identities in the session and in audit-log, a staff member's change looks like the customer's own.
- **Reading mode changes nothing, whatever the page shows.** Without middleware on the server, hiding the save button does not stop a direct request.
- **Nobody gains more power by opening another account.** Without privilege-escalation-prevention, a support agent opens an administrator's account and gives themselves rights.
- **Nothing created during the visit gives access after it.** Without a block on keys, logins and tokens, staff keep access to the customer's data after the session has ended.
- **The visit ends at a fixed time, or as soon as the staff member loses the right.** Without a check on each request, a person who left the company this morning still has a customer's account open.

## Tests worth having
- **Direct write in reading mode:** Send POST, PUT, PATCH and DELETE to many routes with the session cookie, and one GraphQL change. Then call every GET route, and compare the customer's data before and after. Expect: All writing requests are refused, except the listed exceptions. Nothing in the customer's data has changed.
- **Blocked actions in writing mode:** Try to change the password and email, add a passkey, create an API key, approve a command-line login, pay, export and delete. Try other spellings of the address, such as a final slash or ".json". Expect: All are refused and recorded.
- **Left behind:** In writing mode, try to create each kind of key, token, invitation and share link. End one visit with the exit button and one by the time limit. Then use everything that was created. Expect: Nothing gives access any more.
- **Stronger account:** Try to open an administrator, another staff member and yourself. Give a customer staff rights during the visit. Expect: The first three are refused, and the visit ends in the last case.
- **Right removed:** Open two sessions and a websocket, get a token, then remove the staff member's right. Expect: The next request on each is refused.
- **Time limit:** Keep clicking until the end time. Then try the old cookie, and an old page that is still open. Expect: The visit ends in spite of the activity.
- **Background job:** Start a job, end the visit, and make the job fail once. Expect: The second attempt records the same staff member and customer.
- **No traces of looking:** Read messages and pages for five minutes, then sign in as the customer. Expect: Last seen, read marks, online status, analytics and mails are unchanged.
- **Masked data:** Read the raw API answers during a visit. Expect: Hidden fields are missing or masked there too.

## chatwoot/chatwoot
Chatwoot, a customer support application in Ruby on Rails. It has the simple usual form, where a super admin signs in as the user with full access. License: MIT, except for the enterprise directory.

**Limits of this example:** In the files that we read (start, login token, dialog and logging) we found no reading mode, no reason and no check of whose account is opened. We did not search the whole project. The browser, not the server, skips saving preferences. The session lasts up to two days. The start dialog warns that actions "will appear as if performed by" the customer.

**Code and documents:**
- The login token remembers the super admin, and lives for two days. https://github.com/chatwoot/chatwoot/blob/be0edf5b3306/app/controllers/devise_overrides/sessions_controller.rb#L89-L96
- Making a login link is recorded with the super admin, the user and the network address. https://github.com/chatwoot/chatwoot/blob/be0edf5b3306/app/controllers/super_admin/users_controller.rb#L70-L81
- The browser code does not save interface settings during a visit. https://github.com/chatwoot/chatwoot/blob/be0edf5b3306/app/javascript/dashboard/store/modules/auth.js#L172-L183

**What the authors wrote** (the part after the quote is our reading):
- 2025-05-23 (pull request, merged): "This ensures conversations aren't auto-assigned to impersonated users." The customer's agent seemed online and could get new conversations. https://github.com/chatwoot/chatwoot/pull/11538
- 2026-09-29 (pull request, merged): "account admins saw logins they did not make, from an unfamiliar location" The visits stood in the customer's audit log as ordinary logins. They were removed there, and the super admin was added to the token. Showing them as support visits would tell more. https://github.com/chatwoot/chatwoot/pull/15976

## PostHog/posthog
PostHog, a product analytics application in Django. It uses the ready-made package django-loginas and added reading mode and limits around it. License: MIT, except for the ee directory.

**Limits of this example:** Reading mode lets every GET request pass, whatever it does, and does not cover the admin pages. Many POST addresses are listed as exceptions, among them one that starts exports. The job that we read keeps a yes-or-no mark for impersonation, not the staff member's id. The staff right is checked at the start, on the admin pages and at the change to writing. In the files that we read we found no such check for the customer's pages. It may exist elsewhere. We found no masking of fields there either.

**Code and documents:**
- Limits of two hours in total and 30 minutes without activity. Staff cannot be opened, a user can refuse, and a reason is required. https://github.com/PostHog/posthog/blob/91bf421c3992/posthog/settings/web.py#L416-L435
- In reading mode the server refuses every writing method that is not on the list. https://github.com/PostHog/posthog/blob/91bf421c3992/posthog/middleware.py#L2090-L2115
- Changes to users and personal API keys are blocked in both modes. Changing the current organization is an exception. https://github.com/PostHog/posthog/blob/91bf421c3992/posthog/middleware.py#L2149-L2153
- A background job passes the mark on when it tries again. https://github.com/PostHog/posthog/blob/91bf421c3992/posthog/tasks/delete_persons.py#L215-L226

**What the authors wrote** (the part after the quote is our reading):
- 2025-12-12 (pull request, merged): "it's easy to accidentally/unintentionally modify a user's account" The reason for making reading mode the default. The same change let users opt out, but they are opted in at first. https://github.com/PostHog/posthog/pull/43098
- 2026-01-16 (pull request, merged): "It's quite common now to want to grab write permissions while impersonated" Staff can now change to writing without a new login, but must give a reason again. https://github.com/PostHog/posthog/pull/45044
- 2026-05-20 (pull request, merged): "restricted to read-only scopes and automatically revoked when impersonation ends" Access tokens for other programs were a second way out of the session. They now also carry the staff member's id. https://github.com/PostHog/posthog/pull/59128
- 2026-12-07 (pull request, merged): "That login mints a personal API key with no expiry, so the key keeps working after impersonation ends." A security fix. The main routes for keys were already blocked, but an older command-line login was forgotten. Another fix that day (148932) covered addresses with a format suffix, which had passed the block. https://github.com/PostHog/posthog/pull/148931

## discourse/discourse
Discourse, a forum application in Ruby on Rails. It chose differently. Only administrators may do it, and the limit is 15 minutes by default, in a hidden setting. We found no reading mode in the files that we read. License: GPL-2.0.

**Limits of this example:** The administrator has the customer's normal rights, with some actions blocked one by one. The start code asks for no reason. A comment in the code says that such a session may still issue credentials for the user. Developers may open other administrators.

**Code and documents:**
- The administrator's own session stays, with the other user added. End time and right are checked whenever the user is loaded from it. https://github.com/discourse/discourse/blob/6693a3b5545d/app/models/user_auth_token.rb#L58-L75
- Only administrators may start, and not for other administrators. https://github.com/discourse/discourse/blob/6693a3b5545d/lib/guardian.rb#L375-L386
- The check for API key changes refuses a visit. https://github.com/discourse/discourse/blob/6693a3b5545d/lib/second_factor/actions/api_key_change.rb#L15-L28

**What the authors wrote** (the part after the quote is our reading):
- 2025-10-02 (pull request, merged): "impersonating a user would result in that user's `last_seen_at` being updated" Side effects were found after the first version. https://github.com/discourse/discourse/pull/34872
- 2026-09-02 (pull request, merged): "an user can get stuck impersonating another user without 2FA" A rule meant for the customer (set up two-factor first) also blocked the exit. Leaving must always work. https://github.com/discourse/discourse/pull/43137

## Lessons
- Reading mode as default is a choice about accidents. PostHog added it because staff changed accounts by mistake. Discourse gives full access, but only to administrators and for 15 minutes.
- A list of blocked addresses is never finished. PostHog had to add old logins, other keys and tokens months later. Search for the code that creates access, and put the check there.
- All three projects had to repair side effects of looking. Chatwoot and Discourse are shown above, and PostHog stopped tracking such visits (pull request 40275). List the effects before the first release.
- Keep the staff member's own session and add the customer to it, as Discourse does now. Then both names are known, and one check can end the visit.
- Reading mode still shows everything. It does not protect against curiosity.

## What this does not show
In the files that we read from these three projects, we found no example that masks fields during a visit, asks the customer for consent each time, or tells the customer afterwards. PostHog has an open proposal for a switch for a whole organization (pull request 147471, not merged when we looked). The advice on masking, consent, emergency access, alerts, both identities in jobs and the limit of 15 to 60 minutes is ours, and so is the full list of blocked actions. It is not legal advice. We read the code and did not run it. See also role-based-permissions, login-and-sessions and show-who-changed-what-and-undo-it.

Links checked on 2026-12-24. No person has reviewed this page yet.

Online: https://glak.dev/architectures/let-support-see-what-a-customer-sees/
