# Privilege Escalation Prevention

Let people delegate access, but refuse any change that would give somebody permissions the person making the change does not hold or may not explicitly grant.

Also called: Grant Check, No Granting Beyond Your Own Rights, Safe Delegation

## Problem
Customers and team leads need to manage access themselves, so they get a permission such as "manage users". An ordinary permission check then asks only whether they may edit role assignments, not what the edit contains. A support lead assigns the administrator role to themselves, or creates a harmless-looking role that includes it.

## How it works
Treat every change that affects access as a grant, and check its content as well as the right to make it. Work out everything that somebody would gain, with nested roles and groups fully expanded. Allow the change only if the actor holds each gained permission at the same or a wider scope. Delegation sometimes needs an exception, for example a helpdesk that assigns a role it does not hold. Make that exception its own narrow permission, "may assign role X in scope Y", and never a general bypass.

## Fits when
- Anyone other than full administrators can assign roles, edit roles, invite people or issue credentials
- Roles can be nested, or customers can define their own
- Users can start jobs, workflows or plugins that run under another identity

## Leave it out when
- Only full administrators can change access and the roles are fixed in code; one check on that right is enough

## Costs
- Each new way to gain access must call the check, and new features are easy to forget
- The first administrator needs a separate way in, such as a deployment command and never an open endpoint
