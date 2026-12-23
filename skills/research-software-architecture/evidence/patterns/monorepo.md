# Monorepo

House multiple projects and shared libraries in a single version-controlled repository, enabling atomic cross-project changes and eliminating internal dependency versioning overhead.

Also called: Mono-Repository, Single Repository, Unified Repository

## Seen in these pages
- [Keep related projects in one repository, or in several](../one-repository-or-several.md): The choice to keep several projects in one repository, with shared tools and changes that span projects.

## Problem
As organizations grow, codebases fragment across dozens or hundreds of repositories.

## How it works
Consolidate all related projects into a single repository with a structured directory layout (typically apps/, packages/, libs/, tools/). A directed-graph build system (Bazel, Nx, Turborepo) models inter-project dependencies, enabling three critical capabilities: affected detection (only build and test projects whose inputs changed), computation caching (store and replay task outputs based on input hashes), and task orchestration (execute independent tasks in parallel while respecting dependency ordering).

## Fits when
- Multiple projects share significant code such as shared libraries, domain models, or API contracts
- Teams need to make cross-cutting changes atomically across project boundaries
- Organization wants to enforce consistent tooling, code style, and engineering standards
- Projects have tightly coupled deployment dependencies or shared infrastructure

## Leave it out when
- Projects are truly independent with no shared code or coordinated releases
- Teams require complete autonomy over technology stacks, build tools, and release cadences
- Organization lacks resources to invest in monorepo tooling and CI infrastructure
- Repository would contain fundamentally incompatible technology ecosystems with no code sharing

## Costs
- Git operations degrade as repository size grows beyond tens of gigabytes without VCS optimizations
- Naive build-everything CI pipelines become prohibitively slow without affected detection and caching
- High-traffic shared code paths create frequent merge conflicts across teams
- Requires significant upfront investment in build orchestration and CI optimization tooling

## Instead of it
- [Polyrepo](polyrepo.md): Teams release separately and need separate access rights.

## Often used together in the pages
[Expand-Contract Migration](expand-contract-migration.md), [Architecture Fitness Function](architecture-fitness-function.md), [Polyrepo](polyrepo.md)
