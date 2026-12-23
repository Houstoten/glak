# Infrastructure as Code

Define computing infrastructure through version-controlled source code rather than manual processes, enabling automated provisioning, drift detection, and repeatable deployments across environments.

Also called: IaC, Programmable Infrastructure, Declarative Infrastructure, Configuration as Code

## Seen in these pages
- [Choose where to run an application: one server, managed platform, Kubernetes or functions](../choose-where-to-run-an-application.md): Describes the setup in files, so that it can be reviewed and built again.
- [Organize infrastructure code for several environments](../organize-infrastructure-code.md): Describes the wanted resources in reviewed files. The tool compares them with its state and the cloud, and shows a plan before it changes anything.

## Problem
Organizations managing infrastructure manually accumulate configuration drift as ad-hoc changes create snowflake servers that no one fully understands or dares to recreate. Provisioning new environments takes days to weeks through error-prone console interactions and undocumented procedures.

## How it works
Codify all infrastructure definitions in version-controlled files that declare the desired state of the system. An IaC engine reads these definitions and converges actual infrastructure toward the declared state through automated provisioning, configuration, and teardown. Declarative state definitions describe what the infrastructure should look like rather than how to get there; the reconciliation engine computes the delta between current and desired state and executes the minimum operations to converge.

## Fits when
- Cloud-native or hybrid infrastructure requiring consistent repeatable deployments across multiple environments
- Microservices architectures where dozens to hundreds of services each require independent infrastructure stacks
- Organizations adopting DevOps and continuous delivery where infrastructure changes must flow through CI/CD pipelines
- Multi-cloud or multi-region strategies where environment consistency across providers is critical

## Leave it out when
- Truly one-off throwaway infrastructure with no reuse potential such as a single temporary VM for a one-day experiment
- Organizations lacking version control culture or discipline where IaC without Git discipline is worse than careful manual management
- Extremely simple infrastructure such as a single static website where IaC overhead exceeds the benefit
- Early prototyping phases where infrastructure requirements change every few hours before the shape stabilizes

## Costs
- Teams must learn IaC languages, toolchain workflows, and a new mental model requiring significant organizational investment
- State management complexity with state file corruption, concurrent access conflicts, and state-reality divergence
- Refactoring IaC resources is harder than application code because changes map to real stateful cloud resources
- Infrastructure code may inadvertently contain or reference secrets requiring dedicated secrets management

## Often used together in the pages
[Connection Pooling](connection-pooling.md), [Serverless](serverless.md), [Twelve-Factor Config](twelve-factor-config.md), [Content Delivery Network (CDN)](cdn.md), [Horizontal Scaling](horizontal-scaling.md), [Scale to Zero](scale-to-zero.md)
