# Immutable Infrastructure

Never change a running server or container. Build a new image with the change, start new copies from it, and remove the old ones.

Also called: Immutable Servers, Replace Instead of Patch, Golden Image, Cattle not Pets, Baked Machine Image

## Seen in these pages
- [Build and release software through a fast and safe pipeline](../build-a-deploy-pipeline.md): Stores each build so that it cannot be overwritten. Going back starts an older one.

## In a real project: alphagov/forms-deploy
The infrastructure code of GOV.UK Forms, a service for making online government forms.

- What it does: The services run as containers on Amazon ECS. A new image or a changed setting makes a new version of the task definition, and ECS starts new copies from it. The container's own disk can be set to read-only.
- Limits: The platform does most of the work. The image is changed outside Terraform, so this code does not show every version that ran.
- Even a changed helper setting replaces the copies. A fingerprint of the setting is part of the definition for this purpose. https://github.com/alphagov/forms-deploy/blob/f1fd3ad78e63/infra/modules/ecs-service/ecs.tf#L127-L132
- The option that stops a running container from changing its own files. https://github.com/alphagov/forms-deploy/blob/f1fd3ad78e63/infra/modules/ecs-service/ecs.tf#L88-L93
- 2025-05-21 (commit): "We want to make root filesystems readonly by default as a security measure" The images had to change first, so the option began as off. Find out early where your program writes files. https://github.com/alphagov/forms-deploy/commit/2a5edde35143

## In a real project: kubernetes/kops
kOps, a tool that creates and updates Kubernetes clusters on cloud machines.

- What it does: To update a node, it moves the work away, deletes the machine and lets the cloud start a new one from the current description.
- Limits: It replaces machines a few at a time, so old and new ones run together for a while.
- The old machine is deleted and not repaired, and the tool checks the cluster before the next one. https://github.com/kubernetes/kops/blob/f75cb808bcdc/docs/operations/rolling-update.md#L66-L75

## Problem
Servers that live for years are changed by updates, scripts and quick repairs by hand. After some time no two are equal, which is called configuration drift. An update works on one and fails on another, and nobody can build the same server again.

## How it works
Put the operating system packages, the runtime and the application into an image, made by a script and given a version. Servers or containers start from it and get only settings and secrets from outside. For any change, also a security update, build a new image, test it, start new copies, move the traffic and delete the old copies. To go back, start the previous image. Data that must survive lives elsewhere, in a database, a volume or object storage. Teams that use containers on Kubernetes, Amazon ECS or a similar platform already work this way for the application.

## Fits when
- Several equal servers or containers run the same application
- Copies are added and removed automatically
- Servers differ from each other and updates fail for unclear reasons

## Leave it out when
- One server runs everything. First write its setup as a script (infrastructure-as-code), turn on automatic security updates, and test a restore
- The machine holds the data itself, such as a database server you run yourself; update it in place with a plan and a backup
- The platform is serverless or managed, so the supplier already does this

## Costs
- Every small change needs a build and a replacement of copies
- Images and registries need storage, cleaning up and regular rebuilds
- Databases and other parts with state do not fit and need their own plan

## Often used together in the pages
[Fan-Out / Fan-In](fan-out-fan-in.md), [Content-Addressable Storage](content-addressable-storage.md), [Expand-Contract Migration](expand-contract-migration.md), [Automated Rollback](automated-rollback.md), [Canary Deployment](canary-deployment.md), [CI/CD Pipeline](ci-cd-pipeline.md)
