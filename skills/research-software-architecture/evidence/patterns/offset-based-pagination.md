# Offset-Based Pagination

Return a long list in numbered pages by skipping the rows of earlier pages, so people can jump to any page and see how many there are.

Also called: Page Number Pagination, Limit/Offset Pagination, Skip and Take, Numbered Pages

## Seen in these pages
- [Let clients page through a large, changing list](../paginate-large-lists.md): The simpler option of that page: numbered pages for a small internal list, with a unique last sort column and a maximum size and offset.

## In a real project: go-gitea/gitea
Self-hosted Git service with issues and pull requests, written in Go.

- What it does: Issue lists use a page number and a page size. Each sort order for issues ends with the issue id, so issues with the same time or number of comments keep a fixed order.
- Limits: The size is limited by a setting, but the depth is not. A very high page is only kept inside the number range, so deep pages remain possible.
- Default and maximum page size, and correction of a page number that is too low or too high. https://github.com/go-gitea/gitea/blob/6dc95c384f00/models/db/list.go#L64-L72
- The id is the last sort column in each order. https://github.com/go-gitea/gitea/blob/6dc95c384f00/models/issues/issue_search.go#L86-L98
- 2026-08-23 (pull request, merged): "Paginated queries had no unique sort key, so rows could repeat or vanish between pages." Several lists had no fixed order. The change made an order required for the shared paging functions. https://github.com/go-gitea/gitea/pull/39017
- 2026-10-22 (commit): "Issues with several labels were listed repeatedly and pushed others off the page" A join gave one row for each label. Paging needs exactly one row for each item before the limit is applied. https://github.com/go-gitea/gitea/commit/cf7050b91dba

## Problem
A list has more rows than one response should carry. Users of an admin table or a search page want to go to page 7, go back, and see "312 results". Returning everything is slow and uses much memory. Without a fixed order, the database may return the rows in a different order for each page.

## How it works
Take a page number and a page size, or a limit and an offset. Order the rows, skip (page - 1) * size of them and return the next ones. End the order with a unique column, usually the id, so rows with equal values keep one order. Give the size a default and a maximum, and refuse or correct negative and huge values. For page links, count the matching rows with the same filter. If only "next" is needed, read one row more than the page size and leave out the count. The database still reads and throws away all skipped rows, so page 5000 costs much more than page 1.

## Fits when
- Admin tables, search results and reports with up to some ten thousand rows, read by people
- The screen needs page numbers, a total or a jump to the last page

## Leave it out when
- The list is short and stays short; return all of it, with a fixed upper limit
- Feeds, endless scrolling or lists that change while they are read; use cursor-based-pagination
- Clients or jobs copy the whole table; use cursor-based-pagination or an export

## Costs
- Deep pages are slow, because skipped rows are still read
- Rows are repeated or missed when data changes between two pages
- An exact total can cost more than the page itself

## Instead of it
- [Cursor-Based Pagination](cursor-based-pagination.md): Take it for feeds, endless scrolling and programs that read the whole list, where deep pages and moving rows matter.
- [Virtualized List](virtualized-list.md): Create screen elements only for the rows near the visible part of a long list, so that scrolling stays smooth with thousands of rows.

## Often used together in the pages
[Composite Index](composite-index.md), [Read Replica](read-replica.md), [Snowflake ID](snowflake-id.md), [Iterator](iterator.md), [Cursor-Based Pagination](cursor-based-pagination.md), [Rate Limiting](rate-limiting.md)
