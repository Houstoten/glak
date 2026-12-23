# Composite Index

Order several columns in one index to match a query's filter and sort, so that the database reads one short range instead of scanning or sorting.

Also called: Multicolumn Index, Compound Index, Concatenated Index

## Problem
A list such as "latest 50 open orders of this account" filters on some columns and sorts by another. With one index per column, the database either finds all matching rows and sorts them, or walks the sort order and discards rows of other accounts. Both look fast with little data. Then one large account needs seconds for its first page.

## How it works
Design the index from one important query. A B-tree is sorted by its first column, then by the second within equal values of the first, and so on. Put columns compared with equality first, then the ORDER BY columns in the same order and directions, then a unique column if the sort is not unique. All rows for the query are then next to each other and already sorted, so LIMIT 50 reads about 50 entries. A range condition ends this: columns after it no longer narrow the range or provide order.

## Fits when
- A frequent query filters on one or more columns and sorts or limits by another
- Keyset pagination needs a range read in cursor order
- Two or more columns must be unique together

## Leave it out when
- The table is small, or the query reads a large part of it; a scan is cheaper
- One column already narrows the result to a few rows; a single-column index is enough
- The list has no filter and is sorted by primary key; that index already exists
- Users combine many filters freely; use a search engine, or separate indexes that the database can combine

## Costs
- Inserts, deletes and updates of indexed columns must maintain it, and it takes disk space and memory
- It is tied to a query shape; a new filter or sort can make it useless without any error
- Building one on a large live table takes time and can block writes
