# Secrets Management

Centralize storage, rotation, and access control of credentials in a vault service providing encryption, dynamic secret generation, and lease-based access to eliminate secret sprawl.

Also called: Vault Pattern, Credential Vaulting, Secret Store, Centralized Secrets

## Seen in these pages
- [Use a hosted service, or run ready-made open-source software on your own server](../run-ready-made-software-on-your-own-server.md): Keeps the server login, backup key and domain login where two people can reach them without this server.
- [Back up data and prove that you can restore it](../back-up-and-prove-you-can-restore.md): Keeps the keys that decrypt backups and stored credentials in a second safe place, apart from the backups and from the system that may be lost.
- [Build and release software through a fast and safe pipeline](../build-a-deploy-pipeline.md): Gives each job short-lived access to one environment instead of a shared permanent key.
- [Let an AI agent run commands and change files without losing control](../let-an-ai-agent-use-tools-safely.md): Keeps passwords and keys out of the files, variables and prompts that the agent can read.
- [Keep hidden instructions in outside text from causing harm or leaking data](../limit-prompt-injection-and-data-leaks.md): Keeps keys in the program that calls the tool. They never stand in a prompt or a tool result.
- [Sign users in with single sign-on and keep them signed in safely](../login-and-sessions.md): Store client secrets and signing keys outside the code, and allow them to be changed.
- [Manage settings for development, test and production](../manage-configuration-across-environments.md): Keeps passwords and keys apart from ordinary settings, with their own access rights.
- [Organize infrastructure code for several environments](../organize-infrastructure-code.md): Keeps passwords out of the code and limits who can read the state, because the state can contain them too.
- [Store secrets outside the code and change them without downtime](../store-and-rotate-secrets.md): Holds each secret outside the code, limits who can read it, and gives it an owner and a way to replace it.

## Problem
Applications require credentials to connect to databases, external APIs, cloud providers, and peer services. Without structured management, secrets accumulate in scattered locations — environment variables, plain-text configuration files, version control history, CI/CD pipeline definitions, and developer wikis.

## How it works
Deploy a dedicated vault service that acts as the single source of truth for all sensitive credentials. Encrypt secrets at rest using AES-256 and in transit via TLS 1.2+. Authenticate requesting applications and humans through pluggable auth methods — Kubernetes service accounts, cloud IAM roles, AppRole tokens, or OIDC providers — so that no hardcoded bootstrap credential is required. Map authenticated identities to granular access policies that restrict which secret paths each consumer can read, list, or mutate.

## Fits when
- Microservices architectures with dozens of services each requiring database and API credentials
- Compliance-regulated environments demanding auditable credential access logs
- CI/CD pipelines that need secure credential injection without persisting secrets in build artifacts
- Multi-cloud or hybrid deployments requiring a cloud-agnostic credential management layer

## Leave it out when
- Small single-developer projects with fewer than ten secrets and no compliance requirements
- Environments where the operational cost of running a vault exceeds the security benefit gained
- Prototyping or local development where encrypted environment files are sufficient
- Systems already using mutual TLS with automated certificate management for all service authentication

## Costs
- Vault becomes a critical infrastructure dependency — unavailability blocks all secret-consuming services
- Operational complexity of running a vault cluster including unsealing, HA consensus, backup, and TLS rotation
- Dynamic secrets require secret engine configuration per backend and lease renewal logic in consumers
- Policy language learning curve and risk of misconfigured policies granting overly broad access

## Instead of it
- [Twelve-Factor Config](twelve-factor-config.md): The value is an ordinary setting.

## Often used together in the pages
[Least Privilege](least-privilege.md), [Audit Log](audit-log.md), [Fail Open or Fail Closed](fail-open-or-closed.md), [OAuth 2.0 / OpenID Connect](oauth2-oidc.md), [Expand-Contract Migration](expand-contract-migration.md), [Database Backup and Restore](database-backup.md)
