# Cursor-Based Pagination

Navigate large result sets using opaque cursor pointers instead of numeric offsets, delivering constant-time page retrieval and stable results under concurrent data mutations.

Also called: Keyset Pagination, Seek Pagination, Token-Based Pagination, Relay-Style Pagination, Cursor Pagination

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
