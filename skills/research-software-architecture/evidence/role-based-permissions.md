# Control what each user can do with roles

Decide on the server whether a user may perform an action on a resource, based on the roles they hold, and let administrators delegate access without anyone being able to give themselves more power.

## In short

**Usual way:** Most applications start with a few fixed roles or groups from their framework, plus a check that the user owns the record or belongs to its team. Built-in support in Django and ASP.NET shows how normal this is, but we have no count of teams. OWASP prefers rules based on attributes or relationships, because roles alone do not express access to single records. You need roles that customers can edit when they ask to define their own.

**Simpler option:** Store one role column (admin, member, viewer) and keep one function, can(user, action, resource), with the role table in code. Call it on the server for every action and refuse unknown actions. Only admins may change roles. Move to stored roles when customers need to define their own. A role alone is not enough: also check that this record belongs to the user or their team. Missing this check is the usual way in which people see data of others.

**Too much when:** Every signed-in user can do the same things. There are only owners and non-owners. Compare owner_id instead.

**Traps:**
- **An action runs only if a rule explicitly allows it.** A new endpoint or a misspelled action has no matching rule, and every signed-in user can use it until someone notices.
- **Every protected action is checked on the server, whichever client sent it.** middleware. The button is hidden in the interface, but a viewer who sends the same request directly deletes the record.
- **Nobody can grant, directly or through a nested role, permissions they do not hold or have not been explicitly allowed to grant.** A support lead who may "manage users" assigns themselves full administrator, or creates a harmless-looking role that contains it.
- **What a user can do is the sum of their current roles, and can be explained from them.** rbac. Permissions are copied to each user. After someone changes jobs they keep old access, and nobody can say where it came from.

**Try first:** Call a protected route as a signed-in user with no roles, then as a user whose roles do not mention the route's action. Expect: Both get 403 and the handler does not run.

**Sources:**
- Django documentation, using the authentication system: "A user in a group automatically has the permissions granted to that group." https://docs.djangoproject.com/en/stable/topics/auth/default/
- Figma, a company with a design tool, 2024: Figma had one function with if and else for each kind of record. It worked well for a long time. Then roles as rising numbers were not enough, so people added options, and engineers were afraid to change it. They moved to many small rules that allow or deny, where a deny wins. https://www.figma.com/blog/how-we-rolled-out-our-own-permissions-dsl-at-figma/
- kubernetes/kubernetes: Only a matching rule allows. Errors while loading roles are collected in the reason and never become permission. https://github.com/kubernetes/kubernetes/blob/be76cbd32f69/plugin/pkg/auth/authorizer/rbac/rbac.go#L78-L130
- keycloak/keycloak: The check walks through nested roles, handles loops, and refuses if any administrator role inside is more than the caller has. https://github.com/keycloak/keycloak/blob/7557281e499c/services/src/main/java/org/keycloak/services/resources/admin/fgap/RolePermissions.java#L154-L176
- grafana/grafana: A missing action or a scope that does not match returns false. If the route names no scope, holding the action is enough. https://github.com/grafana/grafana/blob/c1dd62687c58/pkg/services/accesscontrol/evaluator.go#L36-L55

## Fits when
- Several kinds of user need different, stable sets of actions.
- Customers or team leads must be able to grant access themselves.
- You must be able to answer "who can do this, and why?".
- The same permission is checked in many endpoints.

## Too much when
- Every signed-in user can do the same things.
- There are only owners and non-owners. Compare owner_id instead.
- Access depends mainly on relationships or attributes (shared with a friend, document state, time). Roles alone will multiply; use a relationship or attribute model.

## Simpler option
Store one role column (admin, member, viewer) and keep one function, can(user, action, resource), with the role table in code. Call it on the server for every action and refuse unknown actions. Only admins may change roles. Move to stored roles when customers need to define their own. A role alone is not enough: also check that this record belongs to the user or their team. Missing this check is the usual way in which people see data of others.

## What most teams do
Most applications start with a few fixed roles or groups from their framework, plus a check that the user owns the record or belongs to its team. Built-in support in Django and ASP.NET shows how normal this is, but we have no count of teams. OWASP prefers rules based on attributes or relationships, because roles alone do not express access to single records. You need roles that customers can edit when they ask to define their own.

**The examples below:** None of the three examples is an ordinary case. Kubernetes and Keycloak are platforms for managing access, and Grafana lets customers grant detailed rights. Their check against giving away more than you have is useful as soon as non-administrators can assign roles.
- Django documentation, using the authentication system (official docs): "A user in a group automatically has the permissions granted to that group." A widely used framework includes groups with permissions, which work as roles. https://docs.djangoproject.com/en/stable/topics/auth/default/
- ASP.NET Core documentation, role-based authorization (official docs): "the user may belong to one or more roles" Another widely used framework has role checks built in. https://learn.microsoft.com/en-us/aspnet/core/security/authorization/roles
- OWASP Authorization Cheat Sheet (guide): "Prefer Attribute and Relationship Based Access Control over RBAC" The security guide goes against roles as the only model, so add checks on the record itself. https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Figma, a company with a design tool, 2024:** Figma had one function with if and else for each kind of record. It worked well for a long time. Then roles as rising numbers were not enough, so people added options, and engineers were afraid to change it. They moved to many small rules that allow or deny, where a deny wins. "Engineers had to know about all these variations, what they meant, and when to consider them." **For you:** One function in code is a good start. Move on when extra options appear in it, and keep the rules apart from the database queries. Your own rule language is not needed at your size. https://www.figma.com/blog/how-we-rolled-out-our-own-permissions-dsl-at-figma/
- **Slack, a team chat company, 2021:** Large customers wanted a person who manages only channels, but the only choice was a full admin. Slack split the admin into smaller roles, each for the whole company or one workspace. They ran old and new checks side by side, compared the answers, and switched when they agreed. "delegating a generic admin role can grant someone with too much power" **For you:** Split the admin role when customers ask for it. When you replace a permission check, compare old and new answers in production first. The separate service is for a much larger company. https://slack.engineering/role-management-at-slack/

Not found: No first-hand report by a small company about a user who could give himself a higher role. Search results were code issues, guides, and texts by companies that sell permission products. A useful report by Carta about too many roles is on Medium, which often refuses scripts.

## Patterns in it
- [Role-Based Access Control (RBAC)](patterns/rbac.md): Map users and groups to roles, and roles to allowed actions on a scope. Permissions from several roles add up.
- [Middleware](patterns/middleware.md): Run the permission check at one shared point before the handler, on the server, for every protected route.
- [Fail Open or Fail Closed](patterns/fail-open-or-closed.md): Refuse when no rule matches, when the action is unknown, or when the lookup fails.
- [Privilege Escalation Prevention](patterns/privilege-escalation-prevention.md): When someone creates or assigns a role, check that they already hold everything it contains, or have an explicit right to grant it.
- [Cache-Aside](patterns/cache-aside.md) (optional): Cache a user's resolved permissions for a short time, and clear them after a grant or removal commits.
- [Request Batching](patterns/request-batching.md) (optional): Let concurrent requests for the same user share one permission lookup (request coalescing).
- [Audit Log](patterns/audit-log.md) (optional): Record role changes and refused actions, with the rule or role that decided.
- [Attribute-Based Access Control (ABAC)](patterns/attribute-based-access-control.md): The page names this as the model to use instead when access depends on attributes such as document state or time, because roles alone would multiply.

## Related pages
- [Let support see what a customer sees](let-support-see-what-a-customer-sees.md)
- [Keep each customer's data separate in one shared application](isolate-customer-data.md)
- [Let an AI agent run commands and change files without losing control](let-an-ai-agent-use-tools-safely.md)
- [Choose ids for records](choose-record-ids.md)

## How it fits together
Our summary, not evidence.
1. Define small actions with a scope (for example "dashboards:write" on one folder), then group them into roles.
2. Declare the required action and scope next to each route. Refuse to start, or refuse the request, if a protected route declares none.
3. On each request, authenticate the user and load permissions from their own roles and their groups' roles.
4. Allow if any permission matches the action and the scope. Otherwise refuse with 403 and run nothing.
5. If roles cannot be loaded, do not treat the missing data as permission. Allow only on a rule that was actually found.
6. Before saving a role or a role assignment, expand it fully, including nested roles, and compare it with what the person making the change holds. Apply the same check when permissions are added to a role that is already assigned.
7. Do the comparison and save the change and its audit record in one transaction, then clear affected permission caches after the commit. Keep a short expiry as well, because the process can crash between the commit and the clearing.
8. Hide buttons in the user interface for convenience only. The server check is the one that counts.

## What must stay true
- **An action runs only if a rule explicitly allows it.** A new endpoint or a misspelled action has no matching rule, and every signed-in user can use it until someone notices.
- **Every protected action is checked on the server, whichever client sent it.** middleware. The button is hidden in the interface, but a viewer who sends the same request directly deletes the record.
- **Nobody can grant, directly or through a nested role, permissions they do not hold or have not been explicitly allowed to grant.** A support lead who may "manage users" assigns themselves full administrator, or creates a harmless-looking role that contains it.
- **What a user can do is the sum of their current roles, and can be explained from them.** rbac. Permissions are copied to each user. After someone changes jobs they keep old access, and nobody can say where it came from.
- **If permissions are cached, old permissions stop applying within a known, short time after a change.** cache-aside with expiry and invalidation after commit (applies only when permissions are cached). A removed user keeps access, or a user is refused on something they just created.

## Tests worth having
- **Unknown action:** Call a protected route as a signed-in user with no roles, then as a user whose roles do not mention the route's action. Expect: Both get 403 and the handler does not run.
- **Route with no declared permission:** Add a protected route without declaring its action, start the application, and call the route as an ordinary user. Expect: The application refuses to start or the call is refused. The handler does not run.
- **Grant more than you hold:** As a user who may edit role assignments but cannot delete projects, assign yourself a role that includes "delete projects". Expect: The request is refused, names the missing permission, and saves nothing.
- **Hide power in a nested role:** Repeat the previous test with an ordinary-looking role that contains an administrator role two levels down. Expect: It is refused in the same way.
- **Role store fails:** Make the database return an error while loading one of the user's roles, then call an action that only that role allows. Expect: The action is refused or returns a server error. It is never allowed, and nothing incomplete is cached as the final answer.
- **Change during a cache rebuild:** Start a slow permission load for a user. Commit a grant and clear the cache before the load finishes. Then let the load finish. Expect: The next request sees the new grant. The old result does not overwrite it.
- **Removal takes effect:** Remove a role from a user with an open session and warm caches on two application servers. Retry the action on both. Expect: Both refuse within the documented time limit.

## kubernetes/kubernetes
Container orchestration system run in production by many organisations. Its API server uses role-based access control (RBAC) to authorise requests. License: Apache-2.0.

**Limits of this example:** Several authorisers can be combined, so RBAC answers "no opinion" instead of "deny", and the HTTP layer refuses if nobody allows. If no authoriser is configured at all, that filter lets requests through with a warning. A second filter, behind a feature gate, can let a conditionally allowed request continue to a later check. Users in the system:masters group skip the escalation check. Decisions use a cache that is updated by events, so a change can take a moment to apply.

**Code and documents:**
- Only a matching rule allows. Errors while loading roles are collected in the reason and never become permission. https://github.com/kubernetes/kubernetes/blob/be76cbd32f69/plugin/pkg/auth/authorizer/rbac/rbac.go#L78-L130
- The standard HTTP filter runs the handler only after an explicit allow. It records the decision and reason for auditing. https://github.com/kubernetes/kubernetes/blob/be76cbd32f69/staging/src/k8s.io/apiserver/pkg/endpoints/filters/authorization.go#L91-L126
- The rules being granted are compared with the rules the person already holds. If role lookup is incomplete, fewer held rules are counted, so the check gets stricter. https://github.com/kubernetes/kubernetes/blob/be76cbd32f69/pkg/registry/rbac/validation/rule.go#L52-L89
- The check runs before a role assignment is stored, unless the user has an explicit right to assign that role or belongs to the system:masters superuser group. https://github.com/kubernetes/kubernetes/blob/be76cbd32f69/pkg/registry/rbac/clusterrolebinding/policybased/storage.go#L69-L92

**What the authors wrote** (the part after the quote is our reading):
- 2016-05-15 (pull request, merged): "Still need to add restrictions to role bindings to prevent privilege escalation." The first version of the pull request listed escalation as an open gap. The authors then added the protection before it was merged. https://github.com/kubernetes/kubernetes/pull/25634
- 2016-12-05 (pull request, merged): "Cleaning up cruft and duplicated capabilities as we transition from RBAC alpha to beta." They removed a separate RBAC super user because the system:masters group already had full power. We read this as wanting one bypass to guard instead of two. https://github.com/kubernetes/kubernetes/pull/38121
- 2017-01-03 (pull request, merged): "This PR also allows them to create/update a role binding if they’ve been given explicit permission to perform the `bind` verb" Requiring people to hold everything they grant was too strict for delegation. The exception is itself a permission, and it can be limited to named roles. https://github.com/kubernetes/kubernetes/pull/39383
- 2017-07-31 (pull request, merged): "This allows the garbage collector to delete roles that grant permissions such as "create", which it will never have." The strict check blocked an internal cleanup process. The authors exempted only the fields it needs, not the whole process. https://github.com/kubernetes/kubernetes/pull/49902

## keycloak/keycloak
Identity and access management server, a Cloud Native Computing Foundation project. Administrators use it to assign roles to users of many applications. License: Apache-2.0.

**Limits of this example:** The escalation check covers Keycloak's own administrator roles. Someone who may manage users can assign ordinary application roles without holding them, so applications must not assume otherwise. Two versions of the fine-grained permission code exist side by side and need the same fixes. The admin event is recorded after the grants, and only this success path is linked here.

**Code and documents:**
- The check walks through nested roles, handles loops, and refuses if any administrator role inside is more than the caller has. https://github.com/keycloak/keycloak/blob/7557281e499c/services/src/main/java/org/keycloak/services/resources/admin/fgap/RolePermissions.java#L154-L176
- The newer implementation checks nested administrator roles before the general "manage users" shortcut. https://github.com/keycloak/keycloak/blob/7557281e499c/services/src/main/java/org/keycloak/services/resources/admin/fgap/RolePermissionsV2.java#L51-L74
- The server checks each role before granting it, then records an admin event. https://github.com/keycloak/keycloak/blob/7557281e499c/services/src/main/java/org/keycloak/services/resources/admin/RoleMapperResource.java#L281-L306

**What the authors wrote** (the part after the quote is our reading):
- 2017-06-22 (commit): "restricting admin role mapping" The commit gives no reason. We read it as separating "may manage users" from "may hand out administrator roles". https://github.com/keycloak/keycloak/commit/39dea4b07813
- 2025-11-21 (issue): "403 Forbidden when assigning realm-management client roles despite FGAP disabled (regression in 26.4.0+)" Being too strict also hurts. According to the report, an upgrade blocked automation that could assign these roles before. It was fixed in January 2026 (PR 45194). Our conclusion is to test permitted grants as well as refused ones. https://github.com/keycloak/keycloak/issues/44371
- 2026-11-05 (issue): "FGAP v2 composite-blind role mapping lets manage-users assign a wrapper containing realm-admin" The issue has a title but no description. Read together with the fix, it says that only the role's own name was checked, so an ordinary-looking role could carry the realm administrator role inside it. https://github.com/keycloak/keycloak/issues/54710
- 2026-11-10 (commit): "Checking for admin roles in non-admin composite roles" The fix expands nested roles before deciding, and it changed both the older and the newer permission code. We read this as a gap in the original rule, not only in the rewrite. https://github.com/keycloak/keycloak/commit/559c69cb51d5

## grafana/grafana
Monitoring and dashboard platform, self-hosted and offered as a cloud service. Users get permissions from organisation roles, teams and direct grants. License: AGPL-3.0.

**Limits of this example:** The linked permission-setting route requires the "write permissions" action on that resource. We did not find a comparison with the caller's own permission level there, so use Kubernetes or Keycloak as the model for escalation checks. The permission cache is in process memory, so clearing it on one server does not clear it on others; they rely on a 60-second expiry. Permissions set for a team or a built-in role through the linked service do not clear the cache there, so they also wait for expiry. Part of this code is moving to a separate authorisation engine.

**Code and documents:**
- A missing action or a scope that does not match returns false. If the route names no scope, holding the action is enough. https://github.com/grafana/grafana/blob/c1dd62687c58/pkg/services/accesscontrol/evaluator.go#L36-L55
- The route middleware refuses on "no" and on any evaluation error. https://github.com/grafana/grafana/blob/c1dd62687c58/pkg/services/accesscontrol/middleware.go#L66-L85
- Each permission-setting route declares the action and scope it needs. It asks for the right to write permissions on that resource, not for the permission being granted. https://github.com/grafana/grafana/blob/c1dd62687c58/pkg/services/accesscontrol/resourcepermissions/api.go#L133-L149
- Permissions are cached with an expiry. A lock per key makes concurrent requests share one lookup, and errors are not cached. https://github.com/grafana/grafana/blob/c1dd62687c58/pkg/services/accesscontrol/acimpl/service.go#L516-L561
- For users whose permissions were set directly, the cache is cleared after the transaction commits. Clearing it earlier would let a reader put the old data back before the commit. https://github.com/grafana/grafana/blob/c1dd62687c58/pkg/services/accesscontrol/resourcepermissions/service.go#L604-L625

**What the authors wrote** (the part after the quote is our reading):
- 2022-09-14 (commit): "RBAC: Add cache for oss rbac permissions" The starting point for the later cache fixes. The commit does not say why; we assume permission lookups were too slow or too frequent. https://github.com/grafana/grafana/commit/870929b46375
- 2022-11-22 (pull request, merged): "This would allow the creator to immediately access the created resource" Waiting for expiry was not enough for tools such as Terraform, which create a resource and use it at once. Creating a resource now refreshes the creator's cache. https://github.com/grafana/grafana/pull/59101
- 2024-08-28 (pull request, merged): "permission cache for RBAC is having issues describing the correct permissions for some user-created service accounts" A faster cache design was reverted because the authors suspected it of causing wrong permissions; they called it the most likely cause, not a proven one. A second attempt was merged the following week. https://github.com/grafana/grafana/pull/92548
- 2026-02-18 (pull request, merged): "This PR fixes a race when setting cached permissions when multiple clients are trying to create and read resources" Clearing the cache was still not enough, because a slow reader could put old permissions back. Writes and deletes for a key now take the same lock. https://github.com/grafana/grafana/pull/118339
- 2026-09-11 (pull request, merged): "resolving one org overwrote permissions already handed out to another" Cached lists shared memory between organisations. Treat cached permissions as read-only and copy them before adding to them. https://github.com/grafana/grafana/pull/132395

## Lessons
- Design the "who may grant this?" rule together with the roles. Kubernetes listed it as unfinished in its first pull request and closed the gap before merging.
- Expand nested roles before comparing them. Keycloak had to fix an escalation hidden inside an ordinary-looking role, in both versions of its permission code.
- Make exceptions into narrow permissions of their own, such as the Kubernetes "bind" right, instead of a general bypass.
- Permission caches fail in both directions. Grafana's history covers delayed access, a race that restored old data, a reverted optimisation and mixed-up organisations.
- Test allowed grants too. A Keycloak upgrade was reported to block automation that had worked before.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/role-based-permissions/
