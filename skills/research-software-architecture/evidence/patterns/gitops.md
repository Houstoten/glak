# GitOps

Use Git as the single source of truth for declarative infrastructure and application configuration, with automated agents that continuously reconcile actual system state toward the desired state.

Also called: Git-Based Operations, Declarative Continuous Delivery, Pull-Based Deployment, Reconciliation-Based Deployment

## Seen in these pages
- [Manage settings for development, test and production](../manage-configuration-across-environments.md): Keeps the settings of each environment in a repository, so changes are reviewed and can be undone.
- [Organize infrastructure code for several environments](../organize-infrastructure-code.md): Manages what runs inside a cluster from the repository, separately from the cloud resources under it.
- [Keep a running system matching its declared state](../reconcile-desired-state.md): Keeps the desired state in version control, with review and history.

## Problem
Traditional deployment workflows grant CI/CD pipelines direct write access to production environments, expanding the attack surface and creating credential management burdens.

## How it works
Store all infrastructure and application configuration as declarative manifests in a Git repository, making Git the single source of truth for the entire system. Deploy a reconciliation agent (operator) inside the target environment that continuously polls or watches the Git repository for changes. When the agent detects a difference between the declared desired state in Git and the actual state of the running system, it automatically applies the necessary changes to converge the system back to the declared state.

## Fits when
- Kubernetes-native environments where declarative manifests and controllers are the standard operating model
- Organizations requiring compliance audit trails for all infrastructure and deployment changes
- Multi-cluster or multi-environment deployments that must maintain consistent configuration across sites
- Teams that want to enforce pull-request review workflows on infrastructure changes with the four-eyes principle

## Leave it out when
- Environments requiring high-frequency programmatic configuration updates from many concurrent automated processes
- Organizations without mature Git workflows branching strategies or code review culture to support the process
- Systems where the majority of infrastructure is not declaratively configurable such as legacy imperative-only platforms
- Small teams managing simple single-environment deployments where reconciliation infrastructure overhead is disproportionate

## Costs
- Git is designed for manual editing and conflict resolution not for high-frequency programmatic updates from multiple concurrent CI processes
- Repository proliferation at enterprise scale creates management overhead with some teams spending significant development time on repo provisioning automation
- Secrets management is not natively solved because secrets persist in Git history and require external encryption or vault integration
- Visibility degrades at scale since querying deployment history requires searching through text files across many repositories rather than structured databases

## Special form of
- [Infrastructure as Code](infrastructure-as-code.md): Define computing infrastructure through version-controlled source code rather than manual processes, enabling automated provisioning, drift detection, and repeatable deployments across environments.

## Often used together in the pages
[Secrets Management](secrets-management.md), [Reconciliation Loop](reconciliation-loop.md), [Distributed Lock](distributed-lock.md), [Twelve-Factor Config](twelve-factor-config.md), [Audit Log](audit-log.md), [Expand-Contract Migration](expand-contract-migration.md)
