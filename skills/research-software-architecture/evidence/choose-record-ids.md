# Choose ids for records

Decide what the main id of a database row looks like, whether users see it, and how to change it later.

## In short

**Usual way:** The usual default is a growing 64-bit integer. Django and Ruby on Rails create it unless you ask for something else. We are sure about these defaults, but we found no survey that counts what teams choose. UUIDs are common when several systems create records, and UUIDv7 is the form that the current standard prefers over older time-based versions. The sign that you need more is an id that outsiders see, or records that are created outside one database.

**Choices:**
- A growing 64-bit integer made by the database. Fits when: One main database creates the rows. This is the usual default. Start here, with 64 bits from the first day.
- A growing integer inside, and a separate random public id. Fits when: Users or other companies see the id, but you want small keys and fast joins inside.
- UUIDv7 or ULID (128 bits, with the creation time first). Fits when: Several servers, databases or offline clients create records, or the id must be known before the insert.
- Random UUID (version 4). Fits when: As the last choice, plus the id must not show its age. Also for small and medium tables where insert speed does not matter.

**Traps:**
- **Two records never get the same id.** Without the rules in snowflake-id, two servers use the same machine number and one insert fails or, without a unique rule, two records are mixed.
- **Knowing or guessing an id gives no access.** Without rbac or a similar check, a user changes 1041 to 1042 in the address and reads another customer's order.
- **An id has enough room, in every column that holds it.** Without expand-contract-migration done in time, the table reaches 2147483647 and all inserts fail. A foreign key or sequence that was forgotten fails later.
- **An old id keeps pointing to the same record, or to nothing.** Without a stored link from old to new ids during expand-contract-migration, saved links break or open another record.

**Try first:** In a test database, set every 64-bit sequence above 2147483647 and run all tests. Expect: Inserts, foreign keys, search, exports and clients still work. Discourse added this to its tests in 2024.

**Sources:**
- Django documentation, settings: "Default primary key field type to use for models that don’t have a field with primary_key=True." https://docs.djangoproject.com/en/6.0/ref/settings/
- 37signals, the company that makes the project tool Basecamp, 2018: A tracking table reached the highest 32-bit number, 2147483647. Nobody could save anything for almost five hours, while the team changed the column and checked eight databases. The framework had used 64 bits for new tables for two years, but old tables stayed as they were. https://signalvnoise.com/svn3/update-on-basecamp-3-being-stuck-in-read-only-as-of-nov-8-922am-cst/
- discourse/discourse: Growing integers, the framework's default. Busy tables were moved from 32 to 64 bits. https://github.com/discourse/discourse/blob/6693a3b5545d/db/migrate/20240820123402_add_big_int_notifications_id.rb#L13-L32
- saleor/saleor: Random UUIDs for orders, and a separate growing number for people. It moved there from integers. https://github.com/saleor/saleor/blob/30e96205b5ec/saleor/order/models.py#L102-L112
- mastodon/mastodon: 64-bit ids that start with the time, made inside the database, for posts, accounts and some other tables. Other tables keep growing integers. https://github.com/mastodon/mastodon/blob/aa681189f3ef/lib/mastodon/snowflake.rb#L31-L63

## Choices
- **A growing 64-bit integer made by the database.** Fits when: One main database creates the rows. This is the usual default. Start here, with 64 bits from the first day. Costs: The id exists only after the insert. Visible ids show how many records there are, how fast they grow, and are easy to guess. Rows from two databases clash when you merge them.
- **A growing integer inside, and a separate random public id.** Fits when: Users or other companies see the id, but you want small keys and fast joins inside. Costs: One more column and unique index on each public table, and one more lookup. People must know which id to use where.
- **UUIDv7 or ULID (128 bits, with the creation time first).** Fits when: Several servers, databases or offline clients create records, or the id must be known before the insert. Costs: Twice the size of a 64-bit integer, in every foreign key and every index that holds it. Anyone who sees the id can read the creation time.
- **Random UUID (version 4).** Fits when: As the last choice, plus the id must not show its age. Also for small and medium tables where insert speed does not matter. Costs: Same size as UUIDv7. New ids land everywhere in the index, so a large table needs more memory and more disk writes. No order by time.
- **Snowflake id (64 bits made of time, machine number and counter).** Fits when: Very many rows are created on several machines, and 64 bits and time order both matter. Costs: Someone must give each machine its own number, and clocks matter. The id shows the creation time. JavaScript cannot hold the value exactly as a number.

## What most teams do
The usual default is a growing 64-bit integer. Django and Ruby on Rails create it unless you ask for something else. We are sure about these defaults, but we found no survey that counts what teams choose. UUIDs are common when several systems create records, and UUIDv7 is the form that the current standard prefers over older time-based versions. The sign that you need more is an id that outsiders see, or records that are created outside one database.

**The examples below:** Discourse follows the usual way. Saleor moved one public record to random ids. Mastodon and n8n are special, because posts arrive late from other servers and because workflows move between installations.
- Django documentation, settings (official docs): "Default primary key field type to use for models that don’t have a field with primary_key=True." The default is BigAutoField, a growing 64-bit integer. Before Django 6.0 (2025) the setting's default was the 32-bit AutoField, although new projects were created with BigAutoField since Django 3.2. https://docs.djangoproject.com/en/6.0/ref/settings/
- Ruby on Rails guide, Active Record Basics (official docs): "By default, Active Record will use an integer column named id as the table's primary key" Rails also starts with an integer, which has 64 bits on PostgreSQL, MySQL and MariaDB. https://guides.rubyonrails.org/active_record_basics.html
- RFC 9562, Universally Unique IDentifiers (standard): "UUID versions that are not time ordered, such as UUIDv4 (described in Section 5.4), have poor database-index locality." The standard from 2024 explains why random UUIDs slow down inserts and why UUIDv7 puts the time first. https://www.rfc-editor.org/rfc/rfc9562.html

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **37signals, the company that makes the project tool Basecamp, 2018:** A tracking table reached the highest 32-bit number, 2147483647. Nobody could save anything for almost five hours, while the team changed the column and checked eight databases. The framework had used 64 bits for new tables for two years, but old tables stayed as they were. "the column in database was configured as an integer rather than a big integer" **For you:** Look today at the highest id in your largest tables, and also in log and event tables. An upgrade of the framework does not change old columns. https://signalvnoise.com/svn3/update-on-basecamp-3-being-stuck-in-read-only-as-of-nov-8-922am-cst/
- **Buildkite, a build service, 2023:** Buildkite had a number inside and a random UUID outside. It put the time first in the UUIDs and, together with other changes, saw 50% less data in the database's change log. New tables now use UUIDv7 as the only id, because it wants to split the database. "discovered this broke some downstream customer systems which validated UUIDs but didn’t know about UUIDv7 yet" **For you:** Splitting a database is a good reason for UUIDv7. If customers already receive your UUIDs, test that a new version number does not break them. https://buildkite.com/resources/blog/goodbye-integers-hello-uuids/
- **PlanetScale, a database service, about its Rails application, 2022:** The team did not want to show how many records exist, and found UUIDs too long for addresses. Each public table got a second column with a random text of 12 characters and a unique rule. If the same text appears twice, the code makes a new one. "We still use standard auto-incrementing BigInts for our primary key. The public_id is only used as an external identifier." **For you:** A number inside plus a short random public id is little work in one shared piece of code. It suits most products with one database. https://planetscale.com/blog/why-we-chose-nanoids-for-planetscales-api

## Patterns in it
- [Snowflake ID](patterns/snowflake-id.md): Explains how to build 64-bit ids from time, machine number and counter, and how to keep them unique.
- [Expand-Contract Migration](patterns/expand-contract-migration.md): Moves from one id type to another in steps. Both ids exist until every reader uses the new one.
- [Cursor-Based Pagination](patterns/cursor-based-pagination.md): Uses an ordered id to break ties when a list is read page by page. A random UUID gives a stable order, but not order by time.
- [Role-Based Access Control (RBAC)](patterns/rbac.md): Checks whether the user may open the record. An id that is hard to guess does not replace this check.
- [Attribute-Based Access Control (ABAC)](patterns/attribute-based-access-control.md): Adds the rule that a role alone cannot express, such as "only orders of your own account".
- [Composite Index](patterns/composite-index.md): Keeps rows findable by time or customer when the id itself has no useful order.

## Related pages
- [Let clients page through a large, changing list](paginate-large-lists.md)
- [Find out why a page or query is slow and cut database calls](find-and-fix-slow-queries.md)
- [Control what each user can do with roles](role-based-permissions.md)

## How it fits together
Our summary, not evidence.
1. Ask who creates the row, who sees the id, how many rows will exist in ten years, and whether two databases may be merged one day.
2. If one database creates the rows and nobody outside sees the id, use a growing 64-bit integer. Check foreign keys, sequences and application types too. All of them must have 64 bits.
3. If people see the id, decide what it may show. A growing number shows how many orders you have. UUIDv7, ULID and Snowflake show the creation time.
4. Check permission on every read and write, whatever the id looks like. For secret links use a separate long random token that can expire, not the record id.
5. If other machines must create ids, use a library or database function for UUIDv7. Store it in the database's own UUID type, or as 16 bytes where there is none, such as in MySQL. Do not store it as text of 36 characters. Ask customers who store your ids whether their checks accept version 7, because some validators refuse it.
6. Do not use the id as the only order. Clocks differ and transactions finish in another order. Sort by a time column and use the id for equal times.
7. In APIs send ids as text, also integers. Then a later change of the format, or numbers above 53 bits in JavaScript, does not break clients. Do it from the first version, because changing numbers to text later breaks clients too.
8. Keep numbers for people, such as invoice or order numbers, in their own column. A database sequence leaves gaps, so use another method if the law asks for numbers without gaps.
9. To widen or change ids in a live system, add a new column, fill it for new rows, copy old rows in small batches, build the unique index without blocking, change the foreign keys, then swap in one short step. See zero-downtime-schema-change and backfill-a-large-table.
10. Accept old ids at the edges for as long as links, emails, exports and other companies still use them. Mark which records may be found by an old id.

## What must stay true
- **Two records never get the same id.** Without the rules in snowflake-id, two servers use the same machine number and one insert fails or, without a unique rule, two records are mixed.
- **Knowing or guessing an id gives no access.** Without rbac or a similar check, a user changes 1041 to 1042 in the address and reads another customer's order.
- **An id has enough room, in every column that holds it.** Without expand-contract-migration done in time, the table reaches 2147483647 and all inserts fail. A foreign key or sequence that was forgotten fails later.
- **An old id keeps pointing to the same record, or to nothing.** Without a stored link from old to new ids during expand-contract-migration, saved links break or open another record.

## Tests worth having
- **Past the 32-bit limit:** In a test database, set every 64-bit sequence above 2147483647 and run all tests. Expect: Inserts, foreign keys, search, exports and clients still work. Discourse added this to its tests in 2024.
- **Guess the next id:** Log in as one customer and request ids near your own. Expect: The answer is the same as for a record that does not exist.
- **Large id in the browser:** Send an id above 9007199254740991 to each client and back. Expect: Every digit is the same.
- **Merge two databases:** Import a copy of one installation into another. Expect: No id clashes, or a table of old and new ids is used for every foreign key.
- **Insert into a full table:** Compare insert time and index size of the possible id types at the expected number of rows, with the index larger than memory. Expect: You know the price for your own data before you choose.
- **Old link after the change:** Open an address and call the API with an id from before the change. Expect: The right record appears, or a clear answer that the id is no longer supported.

## discourse/discourse
Discourse, a forum application in Ruby on Rails with PostgreSQL. License: GPL-2.0.

**Chose:** Growing integers, the framework's default. Busy tables were moved from 32 to 64 bits.

**Limits of this example:** The change came table by table, when a limit was in sight. The migrations cannot be undone. The authors do not report how long the change takes on a large site.

**Code and documents:**
- A new column is added, and a trigger (a function that the database runs on each insert) fills it for new rows. https://github.com/discourse/discourse/blob/6693a3b5545d/db/migrate/20240820123402_add_big_int_notifications_id.rb#L13-L32
- Old rows are copied in groups. https://github.com/discourse/discourse/blob/6693a3b5545d/db/migrate/20240820123403_copy_notifications_id_values.rb#L15-L22
- The sequence, the column names and the primary key are switched. The old column stays for a while and is read-only. https://github.com/discourse/discourse/blob/6693a3b5545d/db/migrate/20240820123405_swap_big_int_notifications_id.rb#L20-L35

**What the authors wrote** (the part after the quote is our reading):
- 2024-08-20 (pull request, merged): "is the most probable column to run out of" Notifications grow fastest, so their 32-bit id was changed first. The authors avoided a direct change of the column type, because it would lock the whole table. https://github.com/discourse/discourse/pull/28444
- 2024-09-18 (pull request, merged): "This should uncover issues with bigint sequences that are tied to int columns." The test setup was changed so that some sequences start above the 32-bit limit, to find columns that are still too small. We did not find this setup in the current test file, so it may have moved or ended. https://github.com/discourse/discourse/pull/28961
- 2026-08-10 (pull request, merged): "The column is already bigint, but the sequence was still integer" Another table had been widened in 2025, but only its column. The sequence would have stopped at the old limit. https://github.com/discourse/discourse/pull/42485

## saleor/saleor
Saleor, an online shop backend in Python and Django. License: BSD-3-Clause.

**Chose:** Random UUIDs for orders, and a separate growing number for people. It moved there from integers.

**Limits of this example:** The order number is still a growing integer, and a 32-bit one, so it still shows roughly how many orders exist wherever it is visible. For a time the hidden id was meant to protect data that had no permission check. The pull requests do not compare index size or speed.

**Code and documents:**
- The id is random. The number comes from a database sequence. A flag marks orders that may still be found by the old id. https://github.com/saleor/saleor/blob/30e96205b5ec/saleor/order/models.py#L102-L112
- The old id of each existing order became its number. https://github.com/saleor/saleor/blob/30e96205b5ec/saleor/order/migrations/0128_set_order_number.py#L7-L9
- Today changing the extra public data of an order needs a permission. The random id is no longer the only protection. https://github.com/saleor/saleor/blob/30e96205b5ec/saleor/graphql/meta/permissions.py#L316-L335

**What the authors wrote** (the part after the quote is our reading):
- 2022-01-03 (pull request, closed without a merge on GitHub): "Currently anyone (even unauthenticated users)" The report says that anyone could change the extra data of any order. This pull request was closed without merging, in favour of another one that accepted only the random token. https://github.com/saleor/saleor/pull/8898
- 2022-01-10 (pull request, closed without a merge on GitHub, comment): "as they are hard to guess, while order IDs are just database IDs" A maintainer's reason for random values. Changing this data needed no permission at that time, so the hidden id was the only protection. Do not copy that. https://github.com/saleor/saleor/pull/8898#issuecomment-1008665883
- 2022-02-17 (pull request, merged): "Instead, we will change order IDs to tokens" The team had stopped accepting the integer id for this data, but that was a breaking change. It took the restriction back and changed the ids instead. https://github.com/saleor/saleor/pull/9179
- 2022-03-03 (pull request, merged): "all relations have been rewritten to refer to" The work was mostly in the foreign keys. Each related table needed a new column, a copy step and a switch. https://github.com/saleor/saleor/pull/9281
- 2022-03-04 (pull request, merged): "Allow using old order id for orders with" Old ids kept working for old orders only. https://github.com/saleor/saleor/pull/9294

## mastodon/mastodon
Mastodon, a social network server in Ruby on Rails with PostgreSQL. License: AGPL-3.0-only.

**Chose:** 64-bit ids that start with the time, made inside the database, for posts, accounts and some other tables. Other tables keep growing integers.

**Limits of this example:** This is a special form of Snowflake id without a machine number, because one database makes the ids. The id shows when an account was created or first seen, and the authors accept that.

**Code and documents:**
- The id has 48 bits of time and 16 bits from a hash and a counter. The comment explains that a reader cannot learn the number of rows. https://github.com/mastodon/mastodon/blob/aa681189f3ef/lib/mastodon/snowflake.rb#L31-L63
- A post that arrives late gets an id that fits its original time. If the id is taken, the code tries another. https://github.com/mastodon/mastodon/blob/aa681189f3ef/lib/mastodon/snowflake.rb#L7-L25
- The API sends the id as text. https://github.com/mastodon/mastodon/blob/aa681189f3ef/app/serializers/rest/status_serializer.rb#L44-L46

**What the authors wrote** (the part after the quote is our reading):
- 2017-09-04 (pull request, merged): "My motivation is purely to hide the total number of entries in each table." The author's reason. The same text explains why ids became text in the API, because JavaScript numbers are exact only up to 53 bits. https://github.com/mastodon/mastodon/pull/4801
- 2017-09-04 (pull request, merged, comment): "finally be able to backload old statuses without messing up chronology" The maintainer had another reason. Older posts from other servers can be added later and still have the right order. https://github.com/mastodon/mastodon/pull/4801#issuecomment-326955039
- 2017-09-18 (pull request, merged, comment): "But we only need chronological sorting for statuses. I'd like to minimize the surface area of this change." The maintainer limited the new ids to where they helped. More tables followed later. https://github.com/mastodon/mastodon/pull/4801#issuecomment-330261362
- 2021-03-06 (pull request, merged): "account enumeration can still be used to list all accounts known to an instance" The later change for accounts. Growing numbers let anyone walk through all accounts. Accounts that existed before keep their old ids. https://github.com/mastodon/mastodon/pull/15844

## n8n-io/n8n
n8n, a tool for automating workflows in TypeScript. Many companies run several copies of it. License: Sustainable Use License, with separate terms for enterprise files.

**Chose:** Random text ids for workflows and credentials, made in the application. A newer engine uses UUIDv7 for runs.

**Limits of this example:** The random ids are stored as text, not in a compact type. Three kinds of ids now exist side by side. The authors give no measurements. The license is not an open-source license by the usual definition.

**Code and documents:**
- The application sets a random text id before the insert, unless the record already has one. https://github.com/n8n-io/n8n/blob/77c4e637e388/packages/@n8n/db/src/entities/abstract-entity.ts#L58-L71
- The reason for UUIDv7 in tables with many inserts. New ids stay together in the index. https://github.com/n8n-io/n8n/blob/77c4e637e388/packages/@n8n/engine/src/database/generate-id.ts#L3-L10

**What the authors wrote** (the part after the quote is our reading):
- 2023-05-31 (pull request, merged): "This will make merging and referencing other workflows/credentials consistent between multiple instances." With growing integers, two copies of n8n could have different workflows with the same id. The change of type cannot be undone, but old ids kept their value. https://github.com/n8n-io/n8n/pull/6345
- 2026-08-27 (pull request, merged): "The control plane mints the execution id, registers the session," One service creates the id first and prepares for messages about the run, and only then asks another service to start it. Before, early messages were lost. A growing integer from the database cannot be known that early. https://github.com/n8n-io/n8n/pull/37224

## Lessons
- The default is fine for most tables, but check the size. Discourse had to rebuild a large table because 32 bits were not enough, and one sequence was missed for almost a year.
- Name the problem before you change ids. The four projects had different ones, which were room, open access to order data, hidden counts and late posts, and merging installations.
- Hidden ids and access checks are two things. Saleor first relied on ids that are hard to guess, and today it also checks a permission for the same data.
- Change only the tables that need it. Mastodon began with posts and added other tables over several years.
- A later change is expensive. Saleor had to rewrite every relation to orders, and the migrations of Discourse and n8n cannot be undone.
- Keep old ids working. Saleor marks old orders, Mastodon keeps old account ids, and n8n keeps old values.

## What this does not show
No project here publishes a measured comparison of index size or insert speed. Statements about these come from the sizes of the types and from the UUID standard, so measure with your own data. None uses a private integer together with a random public id for all tables. Saleor has the reverse, a random main id and a readable number. The flow, invariants, tests, the advice about public ids and the order of the choices are ours. We read the code and did not run it. For ids across many databases see shard-and-rebalance.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/choose-record-ids/
