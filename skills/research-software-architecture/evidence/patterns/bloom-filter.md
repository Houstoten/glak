# Bloom Filter

Answer "certainly not in the set" or "maybe in the set" from a small bit array, so that most lookups for missing keys never reach the slow store.

Also called: Probabilistic Set Membership, Approximate Membership Filter, Negative Lookup Filter

## In a real project: grafana/tempo
Grafana Tempo, a store for distributed traces that keeps its data as blocks in object storage.

- What it does: Each block has a bloom filter over its trace ids, split into shards. A lookup by trace id reads one shard and skips the index and the data of the block when the filter says no.
- Limits: The filter is itself read from storage or a cache, so a check is cheap but not free. It helps a lookup by exact id, not a search by other fields.
- The filter is asked first. "Not found" ends the work for this block; "found" only means that the index is checked next. https://github.com/grafana/tempo/blob/6c2704842459/tempodb/encoding/vparquet4/block_findtracebyid.go#L120-L135
- The trace id decides which shard of the filter is read, so the whole filter is not loaded. https://github.com/grafana/tempo/blob/6c2704842459/tempodb/encoding/vparquet4/block_findtracebyid.go#L46-L64
- 2020-10-29 (pull request, merged): "Bloom filter sharding is implemented to reduce bloom sizes for larger blocks, this makes them easily cacheable." A filter for a large block became large itself. Splitting it made each part small enough to cache. https://github.com/grafana/tempo/pull/192
- 2020-12-16 (issue): "Currently we have Bloom FP rate of 5% which is extremely high." Fewer false positives need a larger filter. The authors wanted to set the number of shards so that both could be tuned. https://github.com/grafana/tempo/issues/419

## Problem
A service looks up keys that mostly do not exist, such as unknown short links, first visits, or keys that could be in any of twenty files on disk. Each miss costs a full disk read or a database call. A cache does not help, because missing keys are different each time.

## How it works
Keep an array of m bits, all 0. To add a key, compute k positions from its hash and set these bits. To test a key, compute the same positions. If one bit is 0, the key was never added; if all are 1, it may have been added, and the real store has to answer. Choose the size from the expected number of keys n and the accepted false positive rate p, with m = -n ln(p) / (ln 2)^2 and k = (m / n) ln 2. That is about 9.6 bits for each key at 1 percent, whatever the length of the keys. Two hash values h1 and h2 are enough, because position i can be h1 + i * h2.

## Fits when
- Many lookups are for keys that do not exist, and each of them is expensive
- A wrong "maybe" costs only one extra lookup
- The set does not change after it was built, as with files that are written once

## Leave it out when
- Most lookups are for keys that exist; the filter answers "maybe" and saves nothing
- The answer alone decides something, such as blocking a payment or calling a username taken; ask the exact store after a "maybe"
- Keys are removed often; use an exact set, a counting filter or a filter that is rebuilt regularly
- The set fits into memory as it is, or the store already does this, as RocksDB and Cassandra can for their files

## Costs
- Keys that exist become slightly slower, because the filter is asked as well as the store
- Deletes and growth need a rebuild, a counting filter or a chain of filters

## Instead of it
- [Composite Index](composite-index.md): Take a normal index when the data is in a database that can answer the lookup directly, or when you need exact answers or ranges.
