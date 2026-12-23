# Content-Addressable Storage

Name each stored blob by a cryptographic hash of its bytes, so that a name always means the same content, equal content is stored once, and every reader can check it.

Also called: CAS, Content-Addressed Storage, Hash-Addressed Blobs

## Seen in these pages
- [Build and release software through a fast and safe pipeline](../build-a-deploy-pipeline.md): The registry stores an image under a hash of its content. The digest names one exact package, so the package that was tested is the one that is released.

## In a real project: containerd/containerd
containerd, the program that runs containers under Docker and Kubernetes.

- What it does: Image layers and manifests are stored under the digest of their bytes. A blob gets its final name only after the digest is checked, and a blob that already exists is not stored again.
- Limits: Labels, which can change, are kept outside the blob and guide the cleanup. Names that people use, such as image tags, need a separate table that points to digests.
- Bytes that do not match the expected digest are refused. https://github.com/containerd/containerd/blob/10bcc4b9eede/plugins/content/local/writer.go#L134-L136
- If the digest is already stored, the new copy is removed and the caller is told. Otherwise the file is renamed into place. https://github.com/containerd/containerd/blob/10bcc4b9eede/plugins/content/local/writer.go#L148-L158
- 2018-09-14 (pull request, merged): "This was leading to labels getting stripped allowing a garbage collection while a blob was getting read" The content was never wrong, but writing the same blob twice replaced its labels, so cleanup could delete a blob in use. "Already exists" has to be reported in every case. https://github.com/containerd/containerd/pull/2642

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
