# Row-Level Security

Attach access rules to tables, so the database itself decides which rows each user may read or change, whatever query arrives.

Also called: RLS, Row Security Policies, Database Row Policies

## Problem
Rules such as "authors see their own drafts and what was shared with them" are usually repeated as WHERE conditions in every query. Reports, exports, generated APIs and raw SQL each need the same condition, and one that forgets it returns everything.

## How it works
Enable row security on the table, which hides all rows by default, and add one policy for each kind of command. For reads and deletes, a policy says which existing rows count. For inserts, it says which new rows are allowed. Updates need both: which rows may be changed, and what they may look like afterwards. The policy compares columns with the identity of the current user, which trusted code sets for the transaction. Row security only narrows what GRANT already allows, so grant only the commands and columns that each role needs, and never TRUNCATE, which ignores policies.

## Fits when
- Clients reach the database through a generated API or a shared reporting tool
- Many code paths read the same sensitive tables, and the rule depends on columns of the row

## Leave it out when
- One service owns the table and few queries touch it; a mandatory filter in the repository is simpler
- The rule needs remote calls, request details or long logic; use attribute-based-access-control in the application
- Users may run their own SQL under an identity they can set themselves; give each a real database role

## Costs
- Updates and deletes of hidden rows report zero rows and no error
- A policy runs for each row, so a slow one can cost far more than the query
- Policies do not hide columns, and cannot compare old and new values of a row
- Backups need a role that bypasses the rules
