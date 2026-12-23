# Bloom Filter

Answer "certainly not in the set" or "maybe in the set" from a small bit array, so that most lookups for missing keys never reach the slow store.

Also called: Probabilistic Set Membership, Approximate Membership Filter, Negative Lookup Filter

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
