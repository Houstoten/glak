# Code Signing

Let a publisher sign a software package, and refuse to run it unless the signature comes from a publisher trusted for that package and every file is unchanged.

Also called: Package Signing, Artifact Signing, Signature Verification for Plugins

## Seen in these pages
- [Build and release software through a fast and safe pipeline](../build-a-deploy-pipeline.md): Lets production check that an image came from your pipeline. It helps only if something refuses unsigned images.
- [Let other people extend your product without breaking it](../extend-a-product-with-plugins.md): Proves who published the package and that no file changed. Needed when plugins come from outside your own build. Leave it out for plugins of your own team.

## Problem
Packages pass through registries, mirrors, build machines and disks before they run. Anyone who can replace one file on that way gets the rights of the program that loads it. A checksum stored beside the package does not help, because the attacker replaces both. HTTPS protects one download, not the server that it comes from.

## How it works
The publisher makes a manifest with the package id, version and a hash of every file, and signs its exact bytes with a private key. The host holds the trusted public keys, or signer identities, and which packages each may sign. Before any package code runs, the host checks the signature on the raw bytes, then the id and version, then that the files are exactly those listed, with no change, no missing file and no extra file. The host runs the copy that it checked, from a place that only it can write. Any failure means refuse, with the reason shown.

## Fits when
- The program loads plugins, updates or models from outside its own build
- Packages come through a store, mirror or disk that others can write to

## Leave it out when
- All code is built and deployed together from one repository; protect the pipeline and pin image digests
- You use a package manager, app store or container platform with signature checks; turn on and enforce its policy
- You need one exact known version; pin its hash in your own reviewed source
- You need full update security with many publishers; use an implementation of The Update Framework

## Costs
- A stolen signing key makes malicious code look genuine until it is revoked
- Key storage, rotation, expiry and revocation need continuous work
- Each exception, such as a developer mode, is a way around the check

## Needs
- [Secrets Management](secrets-management.md): Whoever has the signing key can sign anything.

## Often used together in the pages
[Health Check](health-check.md), [Fan-Out / Fan-In](fan-out-fan-in.md), [Content-Addressable Storage](content-addressable-storage.md), [Expand-Contract Migration](expand-contract-migration.md), [Automated Rollback](automated-rollback.md), [Canary Deployment](canary-deployment.md)
