# Let clients page through a large, changing list

Return a long list in small pages that stay fast at any depth, without skipping or repeating rows when items are added or removed while the client is reading. This is for lists that are large or change while they are read. Short lists and screens with page numbers normally use OFFSET.

## In short

**Usual way:** Page numbers or LIMIT and OFFSET are still the usual start, because frameworks support them directly. Guidelines for large public APIs prefer cursors. We are fairly sure of both points. Move to cursors when deep pages become slow, when rows are added while people read, or when clients read the whole list.

**Simpler option:** Use LIMIT and OFFSET with an ORDER BY that ends in a unique column, a maximum page size and a maximum offset. Move to cursors when deep pages become slow or users report repeated or missing items.

**Too much when:** The list is small and has a known limit. Return all of it, with a hard cap. An internal screen needs numbered pages over a few thousand rows. OFFSET is simpler and fast enough.

**Traps:**
- **A row that exists for the whole walk and keeps its sort values is returned exactly once.** cursor-based-pagination with a unique tiebreaker. With OFFSET, a new item pushes a row onto the next page and the user sees it twice. With a cursor on a timestamp alone, rows that share the timestamp at a page edge disappear.
- **The cost of a page does not depend on how deep it is.** composite-index, or cursor-based-pagination. With OFFSET the database reads and discards every earlier row, even with a good index. With a cursor but no matching index, the database sorts or scans the whole filtered set for each page. The first pages look fine in testing, but large accounts get timeouts.
- **The next cursor always moves forward, and the walk ends.** cursor-based-pagination built from the last row read. If a page is empty after filtering and has no next link, the client stops early. If the cursor does not move, a sync client loops for ever.

**Try first:** Read page 1, insert ten newer rows, then follow the next link to the end. Expect: Every original row appears exactly once.

**Sources:**
- Laravel documentation, pagination: "The simplest is by using the paginate method on the query builder or an Eloquent query." https://laravel.com/docs/12.x/pagination
- Shopify, a platform for online shops, 2019: Apps that read all products of a large shop made the database slow for other shops. In a test shop with 14 million products, a page at offset 100,000 took about 2,222 ms, and 5 ms with the last id. At offset 100 there was almost no difference. Shopify added cursors and planned to end page numbers in its API. https://shopify.engineering/pagination-relative-cursors
- mastodon/mastodon: Older pages use "id less than". Pages directly after min_id are read in ascending order and then reversed. https://github.com/mastodon/mastodon/blob/6e98c3131289/app/models/concerns/paginable.rb#L7-L30
- wikimedia/mediawiki: The cursor is split into columns and compared as one combined key, in the same order as ORDER BY. https://github.com/wikimedia/mediawiki/blob/516bddd2fded/includes/Pager/IndexPager.php#L514-L560
- getsentry/sentry: If the whole page shares one sort value, the offset grows. Otherwise the cursor moves to the new value and counts the rows already shown. https://github.com/getsentry/sentry/blob/3f59f736a653/src/sentry/utils/cursors.py#L138-L175

## Fits when
- The list can grow to many thousands of rows, or clients read it to the end (sync, export, infinite scroll).
- Rows are added or removed while clients are paging.
- The API is public, so page size and cost must be limited.

## Too much when
- The list is small and has a known limit. Return all of it, with a hard cap.
- An internal screen needs numbered pages over a few thousand rows. OFFSET is simpler and fast enough.
- The order comes from a search ranking that changes with each query. Use the search engine's own paging or a snapshot.

## Simpler option
Use LIMIT and OFFSET with an ORDER BY that ends in a unique column, a maximum page size and a maximum offset. Move to cursors when deep pages become slow or users report repeated or missing items.

## What most teams do
Page numbers or LIMIT and OFFSET are still the usual start, because frameworks support them directly. Guidelines for large public APIs prefer cursors. We are fairly sure of both points. Move to cursors when deep pages become slow, when rows are added while people read, or when clients read the whole list.

**The examples below:** All three examples use cursors because their lists are very large and change all the time. An admin screen or a small API does not need this.
- Laravel documentation, pagination (official docs): "The simplest is by using the paginate method on the query builder or an Eloquent query." The first method that Laravel shows uses LIMIT and OFFSET; its cursor method comes later, for large data sets. https://laravel.com/docs/12.x/pagination
- Zalando RESTful API Guidelines, pagination (guide): "Offset-based pagination is more widely known than cursor-based pagination, so it has more framework support and is easier to use for API clients." The guideline recommends cursors but says that offsets are better known and better supported. https://opensource.zalando.com/restful-api-guidelines/

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Shopify, a platform for online shops, 2019:** Apps that read all products of a large shop made the database slow for other shops. In a test shop with 14 million products, a page at offset 100,000 took about 2,222 ms, and 5 ms with the last id. At offset 100 there was almost no difference. Shopify added cursors and planned to end page numbers in its API. "If the sort value is not unique, then if we used it alone we would potentially be skipping records." **For you:** Page numbers are fine for a few thousand rows. For a public list that programs read to the end, start with cursors, because changing it later needs work from every client. https://shopify.engineering/pagination-relative-cursors
- **Slack, a chat product for companies, 2017:** Some endpoints had no pages at all, others used offsets. Slack added one cursor parameter for all of them. The cursor is a text that clients cannot read, so an old endpoint can hide a simple offset in it and change the method later without breaking clients. "Endpoints that were designed around the expectation that they would, in the most extreme cases, return several hundred records, are now returning hundreds of thousands of records." **For you:** Give every list a limit and a cursor that clients treat as unreadable text. What is behind it can stay simple until you need more. https://slack.engineering/evolving-api-pagination-at-slack/
- **Brandur Leach, a developer who writes about APIs and databases, about his own export program, 2021:** He exported his data from an API with page numbers. By reading six pages at the same time he cut the run from 35 to 6 seconds, which a cursor does not allow. With cursors, clients can do the same if the list has a filter by creation time, as in the API of Stripe. "Cursor-based pagination is difficult for a client to parallelize because it can’t know what cursor to send for the next page" **For you:** If clients must copy long lists quickly, add a time filter to a cursor list so that they can split the work. https://brandur.org/fragments/offset-pagination

## Patterns in it
- [Cursor-Based Pagination](patterns/cursor-based-pagination.md): Continue from the sort values of the last row returned, with a unique column as the final tiebreaker, instead of counting rows to skip.
- [Composite Index](patterns/composite-index.md): Provide an index on the filter columns, then the sort columns, then the tiebreaker, so that each page is a short range read. If the list has no filter and is sorted by its unique id, the primary key index already does this.
- [Snowflake ID](patterns/snowflake-id.md) (optional): Use unique ids that sort by creation time, so that a single column is both the sort key and the tiebreaker.
- [Rate Limiting](patterns/rate-limiting.md) (optional): Limit how fast one client can walk the whole list.
- [Read Replica](patterns/read-replica.md) (optional): Runs the count of all rows, which is slow and may be slightly old, away from the main database.
- [Iterator](patterns/iterator.md) (optional): Hide the "fetch next page until done" loop inside the client library.
- [Offset-Based Pagination](patterns/offset-based-pagination.md): The simpler option of that page: numbered pages for a small internal list, with a unique last sort column and a maximum size and offset.

## Related pages
- [Choose ids for records](choose-record-ids.md)
- [Show reports and dashboards without slowing the live application](reports-without-slowing-the-live-app.md)
- [Find out why a page or query is slow and cut database calls](find-and-fix-slow-queries.md)

## How it fits together
Our summary, not evidence.
1. Choose a fixed order that ends in a unique column, for example created_at then id. No column in it may be empty (NULL), because comparisons with NULL silently drop rows.
2. Create an index that matches the filter and that order.
3. Limit the requested page size on the server, and reject a malformed cursor with a client error.
4. Without a cursor, read from the start. With one, ask for rows strictly after its values, comparing all columns together.
5. Apply the filter and the reader's permissions again on every page. A cursor says where to continue, not what the client may see.
6. Fetch one row more than the page size. If it exists there is another page, and it is not returned.
7. Build the next cursor from the last row returned, before any filtering that happens after the query. Keep full precision. A timestamp cut to milliseconds skips or repeats rows.
8. Return complete next and previous links, so that clients never build cursors themselves. If you ship a client library, let it follow the links. A cursor can only be followed one page after the other. If clients must export everything quickly, also offer a time filter, so that they can read several ranges at once.
9. For the previous page, query in the opposite order from the first row, then reverse the result.
10. If clients also poll for new rows, re-read a short overlap. Ids and timestamps are assigned before commit, so a slow transaction can add a row behind a cursor that has already passed.
11. Leave out the exact total, or return a capped count.
12. Limit how many pages one client can request per minute, because reading everything is expensive even when each page is fast.

## What must stay true
- **A row that exists for the whole walk and keeps its sort values is returned exactly once.** cursor-based-pagination with a unique tiebreaker. With OFFSET, a new item pushes a row onto the next page and the user sees it twice. With a cursor on a timestamp alone, rows that share the timestamp at a page edge disappear.
- **The cost of a page does not depend on how deep it is.** composite-index, or cursor-based-pagination. With OFFSET the database reads and discards every earlier row, even with a good index. With a cursor but no matching index, the database sorts or scans the whole filtered set for each page. The first pages look fine in testing, but large accounts get timeouts.
- **The next cursor always moves forward, and the walk ends.** cursor-based-pagination built from the last row read. If a page is empty after filtering and has no next link, the client stops early. If the cursor does not move, a sync client loops for ever.

## Tests worth having
- **Insert while paging:** Read page 1, insert ten newer rows, then follow the next link to the end. Expect: Every original row appears exactly once.
- **Ties across a page edge:** Create 50 rows with the same timestamp and read them with a page size of 7, forwards and then backwards. Expect: All 50 rows are returned once in each direction.
- **Cursor row is deleted:** Read page 1, delete its last row, then request the next page. Expect: Page 2 starts at the next row. There is no error and no gap.
- **Late commit while polling for new rows:** Start transaction A and let it take an id. Insert and commit row B with a higher id, poll past B, then commit A and poll again. Expect: A is delivered by the overlapping re-read, or the API documents that polling can miss it.
- **Deep page cost:** Load a million rows and compare the query plan and rows read for page 1 and for a page near the end. Expect: Both read about one page of index entries and do not sort.
- **Exact last page:** Use a list whose length is an exact multiple of the page size, and read to the end. Expect: The last full page has no next link, or leads to one empty page that ends the walk.
- **Cursor from another user:** Take a cursor from one account and send it with the login of another account. Expect: Only rows that the second account may see are returned.
- **Bad input:** Send a huge page size, a negative offset, a truncated cursor and a non-numeric cursor. Expect: The page size is limited, bad cursors give a 400 response, and none cause a 500.

## mastodon/mastodon
Federated social network server, run in production by many independent operators. License: AGPL-3.0-or-later.

**Limits of this example:** Cursors are plain ids that clients can read and set, not opaque tokens. On timelines, the next link is built from the last item whenever a page is not empty, so a final empty request is normal. Ids of backdated posts are set from their creation time, so a post that arrives late from another server can land in a part of the list that the client has already passed.

**Code and documents:**
- Older pages use "id less than". Pages directly after min_id are read in ascending order and then reversed. https://github.com/mastodon/mastodon/blob/6e98c3131289/app/models/concerns/paginable.rb#L7-L30
- The next and previous links keep the original filters and add the last or first id of the page. https://github.com/mastodon/mastodon/blob/6e98c3131289/app/controllers/api/v1/timelines/base_controller.rb#L3-L18
- The server limits the page size, whatever the client asks for. https://github.com/mastodon/mastodon/blob/6e98c3131289/app/controllers/api/base_controller.rb#L33-L37
- Status ids start with the time and end with sequence data, so one unique column also gives time order. Rows created within the same millisecond may be out of order. https://github.com/mastodon/mastodon/blob/6e98c3131289/lib/mastodon/snowflake.rb#L31-L48
- Indexes shaped for the lists. The account list has account_id first and then id in descending order, and the public lists have partial indexes led by id. https://github.com/mastodon/mastodon/blob/6e98c3131289/db/schema.rb#L1361-L1366

**What the authors wrote** (the part after the quote is our reading):
- 2016-03-22 (commit): "Add pagination by max_id instead of offset/limit" Offsets were replaced early, about a month after the repository was created. The message gives no reason. Our interpretation is that a feed changes too often for offsets. https://github.com/mastodon/mastodon/commit/12559b01eae4
- 2017-09-04 (pull request, merged): "The API now returns strings for IDs rather than IDs." Larger time-based ids no longer fitted exactly in JavaScript numbers. A client that rounds an id also corrupts its cursor. The stated motive for the new ids was hiding record counts, not paging. https://github.com/mastodon/mastodon/pull/4801
- 2017-10-05 (issue): "there is a small chance of the counter wrapping" Two posts in the same millisecond can get ids in the wrong order, so a client that has already read the higher id misses the other one. A project member answered that this is too rare to act on. https://github.com/mastodon/mastodon/issues/5228
- 2018-09-28 (commit): "Support min_id-based pagination in REST API" since_id returned the newest items above a point, not the ones directly after it, so a client could not walk upwards without gaps. The commit gives no reason. This reading comes from the comment in the code linked above. https://github.com/mastodon/mastodon/commit/f0fff3eb1051
- 2020-09-12 (pull request, merged): "response is not in min-max range." A client developer wanted to fill a gap from the bottom, and found that one bound was silently ignored when both were sent. https://github.com/mastodon/mastodon/pull/14776

## wikimedia/mediawiki
The wiki software that runs Wikipedia. GitHub hosts a mirror of the Gerrit repository, so discussion lives in Gerrit and Phabricator rather than in pull requests. License: GPL-2.0-or-later.

**Limits of this example:** The base class supports multi-column cursors, but each list must opt in. The contributions list still sorts by timestamp and revision id while its cursor holds only the timestamp. From reading the code, rows that share a timestamp at a page edge can be skipped. We did not reproduce this. The offset is readable text in the URL. Finding out whether a previous page exists costs one extra query. The page size may be as high as 5,000.

**Code and documents:**
- The cursor is split into columns and compared as one combined key, in the same order as ORDER BY. https://github.com/wikimedia/mediawiki/blob/516bddd2fded/includes/Pager/IndexPager.php#L514-L560
- One extra row reveals the next page. A one-row query in the opposite direction reveals the previous page. https://github.com/wikimedia/mediawiki/blob/516bddd2fded/includes/Pager/IndexPager.php#L254-L293
- The documented rule that the cursor columns must be unique in combination. https://github.com/wikimedia/mediawiki/blob/516bddd2fded/includes/Pager/IndexPager.php#L937-L944
- A list that follows the rule, with a timestamp and then a unique id. https://github.com/wikimedia/mediawiki/blob/516bddd2fded/includes/Specials/Pager/BlockListPager.php#L542-L544
- A list that does not follow it. The revision id is only an extra sort field, so it is missing from the cursor. https://github.com/wikimedia/mediawiki/blob/516bddd2fded/includes/Specials/Pager/ContribsPager.php#L145-L187

**What the authors wrote** (the part after the quote is our reading):
- 2006-07-07 (commit): "Split off index paging code from PageHistory.php to a new abstract class hierarchy" Paging by index value already worked for page history. It was moved into a shared class so that other lists could use it. https://github.com/wikimedia/mediawiki/commit/20949b0961f6
- 2013-05-01 (commit): "The only way to really determine whether we're at the first entry when" Having a cursor does not prove that a previous page exists. The authors accepted one more small query to get the links right. https://github.com/wikimedia/mediawiki/commit/75a923386853
- 2020-02-07 (commit): "The offset is built using values from those fields," Cursors gained several columns almost 14 years after the shared class. Our interpretation is that before this, lists built on the class could not page safely by a sort key that was not unique. https://github.com/wikimedia/mediawiki/commit/6786aa5d8e2e
- 2022-09-03 (commit): "effectively only the first field of the index is compared." A handwritten multi-column comparison was wrong in its inclusive form. The commit message sets out the correct logic and is worth reading before you write your own. https://github.com/wikimedia/mediawiki/commit/c3d952cf13e4

## getsentry/sentry
Error tracking and performance monitoring platform, run as a hosted service and self-hosted. License: FSL-1.1-ALv2.

**Limits of this example:** The cursor holds one sort value plus an offset among rows with that value, not a unique tiebreaker. This works for any sortable field, but many equal values make it behave like OFFSET, and inserts among them can shift rows. A comment in the code says that previous pages do not yet work correctly for keys that are not unique. The licence is source-available, not OSI-approved.

**Code and documents:**
- If the whole page shares one sort value, the offset grows. Otherwise the cursor moves to the new value and counts the rows already shown. https://github.com/getsentry/sentry/blob/3f59f736a653/src/sentry/utils/cursors.py#L138-L175
- Negative offsets are rejected, the limit is capped, an extra row is fetched, and a row whose sort value has changed is kept when paging back. https://github.com/getsentry/sentry/blob/3f59f736a653/src/sentry/api/paginator.py#L181-L231
- The total is counted only up to a maximum, and on a replica, so that it cannot dominate the request. https://github.com/getsentry/sentry/blob/3f59f736a653/src/sentry/api/paginator.py#L30-L48

**What the authors wrote** (the part after the quote is our reading):
- 2017-08-28 (commit): "the logic becomes reversed, so it needs to `ceil` instead of `floor`" Rounding the sort value in the cursor caused errors when paging backwards. Our interpretation is that exact values in the cursor avoid this kind of bug. https://github.com/getsentry/sentry/commit/becd0b8f10c3
- 2018-12-03 (commit): "Paginator doesn't expect that the same row that" Issues are sorted by last_seen, which keeps changing. A row could move past its own cursor and was then dropped, so its count looked frozen. https://github.com/getsentry/sentry/commit/1d906bf4abaf
- 2019-11-26 (commit): "If a user gets or creates a cursor with a negative offset we should not" Cursors are user input. The change treats a bad one as a client error instead of a server failure. https://github.com/getsentry/sentry/commit/35548e2d2851
- 2022-03-01 (commit): "This can be an expensive query, and it doesn't need to be 100% accurate" Totals were judged less important than their cost, so the count moved to a replica. https://github.com/getsentry/sentry/commit/c7209a338424

## Lessons
- Put a unique column at the end of the cursor from the start. MediaWiki added multi-column cursors about 14 years later, and Sentry still documents a limit for keys that are not unique.
- Paging backwards needs its own tests. All three projects had to correct or extend it after the first version.
- Sort by a value that does not change. Sentry's last_seen order needed special handling because rows move while users read.
- Cursor values must survive the client. Mastodon returns ids as strings because JavaScript numbers would round them.
- Treat totals as optional. Sentry caps the count and runs it on a replica.

## What this does not show
The advice on empty values, precision, permissions on each page and request limits is our own, and so are the failure tests. We read the code and did not run it. No example gives a measured gain from cursors.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/paginate-large-lists/
