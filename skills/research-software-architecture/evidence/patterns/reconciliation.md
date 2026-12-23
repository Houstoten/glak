# Reconciliation

Compare two records of the same facts, in two stores or in ours and a provider's, and repair or report every difference.

Also called: Data Reconciliation, Out-of-Band Validation, Anti-Entropy Check

## Problem
Two systems hold the same facts and are updated separately: an old and a new table, a database and its search index, or our payments and the bank's. A lost message, a crash after a timeout, a manual fix or a bug makes them disagree. Neither system reports an error, because each is consistent on its own.

## How it works
On a schedule, or before a migration step, read both sides for a defined range, match records by a stable key, and look for three kinds of difference: missing here, missing there, and different values. Read again after a delay to drop changes that were only in flight. Decide in advance which side is right for each field. Repair through the normal write path, and send what the rules cannot decide to a person. Finish with a result: range covered, records compared, differences found, repaired and open. For two stores that you own, one is normally the source and the other is repaired from it.

## Fits when
- Before reads move to a copied or dual-written store, and before the old one is dropped
- Money, stock or access rights are recorded both here and at a provider
- Calls to a provider can time out, or its callbacks can be lost
- A derived store, such as a search index, must not stay wrong for longer than a known time

## Leave it out when
- Both facts are in one database for good; use a constraint or one transaction. A migration still needs the check
- The other side cannot be read or listed; only idempotent-operations and stored replies help there

## Costs
- Differences exist until the next run, so it does not replace correct writes
- Full comparisons are expensive, and live data makes exact comparison hard
