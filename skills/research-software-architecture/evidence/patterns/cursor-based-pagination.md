# Cursor-Based Pagination

Navigate large result sets using opaque cursor pointers instead of numeric offsets, delivering constant-time page retrieval and stable results under concurrent data mutations.

Also called: Keyset Pagination, Seek Pagination, Token-Based Pagination, Relay-Style Pagination, Cursor Pagination

## Seen in these pages
- [Choose ids for records](../choose-record-ids.md): Uses an ordered id to break ties when a list is read page by page. A random UUID gives a stable order, but not order by time.
- [Fill or copy a large live table safely](../backfill-a-large-table.md): Walk the table by ranges of an indexed unique key, so each batch is small and no existing row is skipped.
- [Find out why a page or query is slow and cut database calls](../find-and-fix-slow-queries.md): Continues a long list after the last row seen. Skipping thousands of rows (OFFSET) gets slower on every page.
- [Keep a growing HTTP API consistent](../keep-an-api-consistent.md): One form for long lists that change while they are read. Page numbers are simpler and enough for short lists.
- [Let clients page through a large, changing list](../paginate-large-lists.md): Continue from the sort values of the last row returned, with a unique column as the final tiebreaker, instead of counting rows to skip.

## Problem
APIs and applications returning large collections must break results into pages. The standard approach of offset-based pagination via LIMIT/OFFSET suffers from two fundamental flaws that worsen as data grows. First, performance degrades linearly with depth because the database must scan and discard all rows before the offset point.

## How it works
Replace numeric offsets with a pointer to a specific record in the result set. Instead of requesting "skip N rows," the client requests "give me rows after this specific record." The server encodes sort key values into an opaque cursor token (typically Base64-encoded) and returns it alongside each page. On the next request, the server decodes the cursor into column values and uses an indexed WHERE clause with keyset conditions to seek directly to the correct position.

## Fits when
- Large datasets exceeding ten thousand records where deep pagination is expected
- Real-time or frequently changing data such as social feeds, activity streams, and event logs
- Mobile or web clients using infinite scroll interfaces
- APIs requiring consistent pagination performance regardless of dataset growth

## Leave it out when
- Small static datasets under ten thousand records where offset pagination is simpler
- Admin dashboards requiring arbitrary page number navigation
- Prototypes where implementation speed matters more than scale
- Datasets requiring complex non-indexed sort orders that cannot support keyset conditions

## Costs
- No random page access; clients cannot jump to an arbitrary page and must traverse sequentially from a known cursor position
- Increased server-side complexity for cursor encoding and decoding, compound key comparisons, index design, and edge case handling
- Sort order must be backed by indexed columns with a total ordering, which constrains the sort options available to API consumers
- Cursors can become stale if the referenced record is deleted or if sort key values change between requests, requiring graceful error handling

## Instead of it
- [Iterator](iterator.md): The data is walked through inside one program.
- [Snapshot Then Subscribe](snapshot-then-subscribe.md): The client needs the present state and every later change.
- [Offset-Based Pagination](offset-based-pagination.md): Return a long list in numbered pages by skipping the rows of earlier pages, so people can jump to any page and see how many there are.
- [Virtualized List](virtualized-list.md): Create screen elements only for the rows near the visible part of a long list, so that scrolling stays smooth with thousands of rows.

## Needs
- [Composite Index](composite-index.md): Reading the next page is only fast if an index has the same order.
- [Snowflake ID](snowflake-id.md): The sort key must be unique. An id that grows with time is one way.

## Special form of
- [Iterator](iterator.md): Provide a way to access elements of an aggregate object sequentially without exposing its underlying representation, decoupling traversal logic from collection structure.

## Often used together in the pages
[Composite Index](composite-index.md), [Snowflake ID](snowflake-id.md), [Expand-Contract Migration](expand-contract-migration.md), [Attribute-Based Access Control (ABAC)](attribute-based-access-control.md), [Role-Based Access Control (RBAC)](rbac.md), [Backpressure](backpressure.md)
