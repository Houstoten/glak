# Virtualized List

Create screen elements only for the rows near the visible part of a long list, so that scrolling stays smooth with thousands of rows.

Also called: List Virtualization, Windowing, Virtual Scrolling, Virtual List, Virtualized Table, Recycler View

## In a real project: mattermost/mattermost
Mattermost, a team chat application with long channels.

- What it does: Messages have different heights, so each row is measured when it appears. The list renders the visible rows and up to 80 more on each side, and corrects the scroll position when rows are added above.
- Limits: The project keeps its own list code, which began as a copy of a library and is over 1,300 lines long. Rows of one height need only a library and a few lines.
- The reason for own code instead of the plain library. https://github.com/mattermost/mattermost/blob/2b8ad742a8e5/webapp/channels/src/components/dynamic_virtualized_list/README.md#L3-L10
- The message list receives only the ids of the posts and the number of extra rows. https://github.com/mattermost/mattermost/blob/2b8ad742a8e5/webapp/channels/src/components/post_view/post_list_virtualized/post_list_virtualized.tsx#L730-L738
- 2025-04-28 (pull request, merged): "leverages a shared `ResizeObserver` for tracking size changes" Measuring each row has a cost of its own. The title says that removed rows stayed in memory. One shared observer replaced the measuring part of each row. https://github.com/mattermost/mattermost/pull/30864

## Problem
A table with 20,000 rows, a chat or a log creates an element for each row. The browser or phone must lay out and keep all of them, so opening, scrolling and typing become slow. Loading more rows while the user scrolls only delays this, because old rows stay in the page.

## How it works
Keep all row data in memory, or load it by page, but render only the window that is visible plus a few rows on each side, called overscan. An inner element has the full height, so the scroll bar looks normal, and each rendered row is placed at its calculated position. On scroll, rows that leave are removed or reused, and new ones are created. With a fixed row height the position is a multiplication. With unknown heights, start from an estimate, measure each row when it appears, and correct the scroll position so that the content does not jump. Use a library.

## Fits when
- Users really scroll through many hundreds of rows or more, and a measurement shows that rendering is slow
- Logs, chats, spreadsheets and large trees

## Leave it out when
- Pages of 25 to 100 rows with search and filters do the job. Users seldom want to scroll through thousands
- The rows are slow because each one is heavy or renders again too often; repair that first
- The content must be searchable in the browser and is mostly static; try content-visibility: auto in CSS

## Costs
- The search of the browser, select all and printing see only the rendered rows
- Screen readers and keyboard focus need extra work
- Rows with changing heights, such as loading images, can make the list jump

## Instead of it
- [Cursor-Based Pagination](cursor-based-pagination.md): Take pages alone when people look at a few rows and then search. For a long chat use both, so that data and screen elements stay limited.
- [Offset-Based Pagination](offset-based-pagination.md): Return a long list in numbered pages by skipping the rows of earlier pages, so people can jump to any page and see how many there are.
