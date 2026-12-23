# Content-Addressable Storage

Name each stored blob by a cryptographic hash of its bytes, so that a name always means the same content, equal content is stored once, and every reader can check it.

Also called: CAS, Content-Addressed Storage, Hash-Addressed Blobs

## Problem
When a file is named by location, such as a path or "latest", its bytes can change under the name. Caches become stale, a build cannot be repeated exactly, and a reader cannot tell a damaged or replaced file from the right one. Equal content is also stored and sent many times.

## How it works
Hash the bytes with a strong function such as SHA-256 and use the result, with the algorithm in front, as the key. The store itself calculates the hash while receiving, writes to a temporary place, and gives the final name only when the bytes are complete and the hash is right. After that a blob never changes. Changed content gets a new key. Everything that can change lives outside: a small record maps a name, version or tag to a digest. A tree of content is itself a blob that lists the digests of its children, so one digest fixes the whole tree.

## Fits when
- Build outputs, packages, container layers, backups, model files or attachments that repeat often
- Consumers must pin an exact version or verify content from a mirror that they do not trust

## Leave it out when
- Content changes in place or is appended all the time; use normal files or a database
- Files are unique and private; random keys with a saved checksum are simpler and easier to delete
- Only change detection is needed; save a hash next to the normal key

## Costs
- A garbage collector is needed, and it can race with new references
- A one-byte change stores a whole new blob, unless content is split into chunks

## Instead of it
- [Snowflake ID](snowflake-id.md): Take a generated id when the content can change under the same name, or when equal content must stay separate records.
- [Cache Invalidation](cache-invalidation.md): After a committed change, make every cached copy built from the old data unusable, and stop slow cache fills from putting that old data back.

## Often used together in the pages
[Fan-Out / Fan-In](fan-out-fan-in.md), [Expand-Contract Migration](expand-contract-migration.md), [Automated Rollback](automated-rollback.md), [Canary Deployment](canary-deployment.md), [CI/CD Pipeline](ci-cd-pipeline.md), [Containerization](containerization.md)
