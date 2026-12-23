# Twelve-Factor Config

Externalize all deployment-varying configuration into environment variables, enforcing strict separation between code and config so the same codebase runs unchanged across any environment.

Also called: Environment Variable Configuration, Externalized Configuration, Config in the Environment, Factor III

## Seen in these pages
- [Choose where to run an application: one server, managed platform, Kubernetes or functions](../choose-where-to-run-an-application.md): Keeps settings outside the program, which makes a later move easier.
- [Manage settings for development, test and production](../manage-configuration-across-environments.md): Keeps values that differ between environments outside the code, so one build runs everywhere.

## Problem
Applications frequently embed configuration values such as database credentials, API keys, service endpoints, and per-deploy hostnames directly into source code or into tracked config files. This coupling creates several cascading problems.

## How it works
Store every value that differs between deployments as an operating system environment variable. Environment variables are language-agnostic, OS-agnostic, and orthogonal to one another — each variable is an independent control, never grouped into named environments. On startup the application reads configuration from the process environment rather than from files checked into the repository. A litmus test determines whether config separation is complete: the codebase could be open-sourced at any moment without compromising any credentials.

## Fits when
- Applications deploying to multiple environments such as dev, test, staging, and production
- Cloud-native and containerized services where config injection is a platform primitive
- Microservices architectures where each service has independent configuration surfaces
- CI/CD pipelines that parameterize builds and deployments across targets

## Leave it out when
- Simple single-environment scripts or utilities with no deployment variance
- Configuration that is structural to the application such as routing tables or module wiring
- Systems requiring encrypted-at-rest secrets where env vars alone are insufficient without a secrets manager
- Configurations requiring runtime hot-reload without restarts where a config server is more appropriate

## Costs
- Environment variables are plaintext and visible via process inspection on Unix systems
- Large numbers of env vars become difficult to manage, audit, and document across services
- No built-in type safety or validation since all values are strings requiring application-level parsing
- Configuration drift between environments becomes harder to detect without dedicated comparison tooling

## Instead of it
- [Secrets Management](secrets-management.md): The value gives access and must be protected and changed.

## Often used together in the pages
[Connection Pooling](connection-pooling.md), [Serverless](serverless.md), [Content Delivery Network (CDN)](cdn.md), [Horizontal Scaling](horizontal-scaling.md), [Scale to Zero](scale-to-zero.md), [Database Backup and Restore](database-backup.md)
