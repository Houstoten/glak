# Polyrepo

Keep each project in its own repository with its own access rights, build and releases, and connect projects only through versioned packages and APIs.

Also called: Multi-Repo, Many Repositories, One Repository per Project

## Seen in these pages
- [Keep related projects in one repository, or in several](../one-repository-or-several.md): The choice to give each project its own repository, history and release.

## Problem
All products share one repository. An outside company that works on one of them can read the code of all others, because the host gives access to a whole repository. Every team must agree on one build setup, one branch policy and one time for upgrades. Splitting the repository without further rules only moves the pain.

## How it works
Draw the repository border where ownership, access and release dates really differ, not around each small library. Inside a repository a team decides alone. Between repositories there are only published things: a package with a semantic version, an image, or an API with a schema. Nobody uses another repository by branch name or by copying files. A published version never changes. A change that crosses repositories is done in steps that each work on their own. First the provider adds the new form beside the old one, then each consumer moves, and at the end the old form is removed.

## Fits when
- Some code must be hidden from people who work on other code, for example for contractors or a public open source part
- Projects share little code and are released at different times by different teams
- Teams use very different languages and tools and would gain little from one build

## Leave it out when
- Most features change several projects at once; put those projects into one repository
- One small team owns everything; many repositories only add work
- The parts are one program that is deployed together; use modules in one repository
- Nobody will maintain the update bot, the shared build steps and the list of repositories

## Costs
- A change to shared code needs a release and one update in each consumer
- Versions drift apart, so several versions of the same library must be supported
- A developer or coding agent in one repository does not see who uses the code that is being changed

## Instead of it
- [Monorepo](monorepo.md): Parts change together and one change must cover them all.

## Often used together in the pages
[Expand-Contract Migration](expand-contract-migration.md), [Architecture Fitness Function](architecture-fitness-function.md), [Monorepo](monorepo.md)
