# Plugin Architecture

Keep a small core that defines extension points, and let separately built and released plugins add features through them without changes to the core.

Also called: Microkernel Architecture, Extension Point Architecture, Add-in Architecture

## Seen in these pages
- [Give an AI agent your knowledge or tools](../give-an-ai-agent-knowledge-and-tools.md): Packs skills and tools to install, update and switch off together.
- [Choose how to organise the code of a game](../structure-a-game.md): Gives mods fixed places to add content or rules. Needed only if you support mods.
- [Let other people extend your product without breaking it](../extend-a-product-with-plugins.md): Defines named extension points and a manifest for each plugin. The core calls plugins only through these points.

## Problem
A product must support many variants, such as file formats, providers, checks or commands, and many of them come from other teams or outside companies. If every variant lives in the core, each one needs a core release, the core collects every dependency, and outsiders have to fork it.

## How it works
Split the system into a core, which owns the workflow, shared state and plugin lifecycle, and plugins, which implement published extension points. An extension point is a narrow, versioned contract: what the core calls, when, with which data, and what it does with the result, including order and errors. Each plugin has a manifest with its identity, the contract versions it supports, what it contributes and which capabilities it needs. The core reads manifests without running plugin code, checks them, and activates a plugin only when it is first needed.

## Fits when
- Editors, build tools, gateways, CI servers and data tools with an open set of integrations
- People outside the core team must extend the product

## Leave it out when
- The variants are few and written by the same team; an interface with strategy or factory is enough
- The goal is only clean internal boundaries; use modular-monolith
- Parts must scale or be deployed separately on the network; use microservices
- No second implementation exists yet, so the contract would be a guess

## Costs
- The contract is a public API that needs versions, deprecation periods and documentation
- Each user has a different set of plugins, so no test run covers them all
- Plugins are third-party code and add a supply-chain risk

## Instead of it
- [Process Isolation](process-isolation.md): The code is not trusted, or a crash must not spread.
- [Modular Monolith](modular-monolith.md): Organize a single-deployment-unit application into loosely coupled, domain-oriented modules with enforced boundaries and stable facade APIs.

## Often used together in the pages
[Semantic Versioning](semantic-versioning.md), [Finite State Machine](finite-state-machine.md), [Agent Evaluation](agent-evaluation.md), [Context Engineering](context-engineering.md), [Model Context Protocol](model-context-protocol.md), [Tool Use (Function Calling)](tool-use.md)
