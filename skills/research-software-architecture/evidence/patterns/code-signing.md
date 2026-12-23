# Code Signing

Let a publisher sign a software package, and refuse to run it unless the signature comes from a publisher trusted for that package and every file is unchanged.

Also called: Package Signing, Artifact Signing, Signature Verification for Plugins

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
