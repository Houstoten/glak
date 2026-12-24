# Containerization

Package the application with its runtime and libraries in one image that starts the same way on a laptop, in tests and in production.

Also called: Docker, Dockerize the App, Container Image, Containers, Dockerfile

## Seen in these pages
- [Choose where to run an application: one server, managed platform, Kubernetes or functions](../choose-where-to-run-an-application.md): Keeps the way out open, because the same package can start on another platform.
- [Use a hosted service, or run ready-made open-source software on your own server](../run-ready-made-software-on-your-own-server.md): Packs the application with its libraries, so that several can share a server. Data must be outside the container.
- [Build and release software through a fast and safe pipeline](../build-a-deploy-pipeline.md): Is the one build that is tested and then moved from test to production.
- [Test code that needs a database or an outside service](../test-code-that-needs-a-database-or-service.md): Starts a real database of the same version as production for the tests.

## In a real project: DFE-Digital/apply-for-teacher-training
The UK service for applying to teacher training, a Ruby on Rails web application.

- What it does: One Dockerfile with two stages builds the image. The web server, the job workers and the clock process all start from this image with different commands.
- Limits: The second stage still contains Node.js and a browser, because the application makes PDF files with them. Test values for some settings are in the image, and real ones come from outside.
- The second stage copies the built result, records the commit, and changes to a user without root rights. https://github.com/DFE-Digital/apply-for-teacher-training/blob/67907e18dbed/Dockerfile#L76-L97
- The job worker uses the same image variable as the web server, with another start command. https://github.com/DFE-Digital/apply-for-teacher-training/blob/67907e18dbed/terraform/aks/application.tf#L53-L74
- 2026-07-31 (pull request, merged): "Without a specific Alpine version set, Docker will default to the latest version which may cause unintended upgrades." Alpine is the small Linux system under the image. Without a fixed version, two builds of the same code can differ. https://github.com/DFE-Digital/apply-for-teacher-training/pull/12161
- 2025-11-17 (pull request, merged): "Adding changes to ensure application runs as non root." Running without root rights was added years after the first image. It is easier to do at the start. https://github.com/DFE-Digital/apply-for-teacher-training/pull/11399

## Problem
The program works on one machine and fails on another, because the language version, a system library or a setting differs. Installing by hand on each server takes time, and two applications on one server may need different versions of the same thing.

## How it works
Describe the build in a file, usually a Dockerfile, and store it with the code. The build makes an image, which is a read-only package with the files, libraries and start command. A container is a process started from that image, with its own file system, network view and resource limits. Settings and secrets come from outside at start, so one image serves all environments. Containers share the kernel, the core of the operating system, with the host. They start fast, but separate programs less strongly than virtual machines.

## Fits when
- The application needs system libraries or a certain runtime version
- Several services in different languages are deployed the same way
- The target is Kubernetes, Amazon ECS, Cloud Run or a similar platform

## Leave it out when
- A managed platform builds and runs your code directly, and you have no special system libraries. Use that first
- The product is one self-contained binary on one server; a system service is enough
- You must run untrusted code from customers. A normal container is not a strong enough wall; use virtual machines or a sandbox made for it

## Costs
- Base images and system packages in them need regular rebuilds
- Images, a registry, networks and storage are more to learn and look after
- Data written inside the container is lost with it

## Instead of it
- [Serverless](serverless.md): Take functions when the work is short and irregular and the platform can run your code without an image.

## Often used together in the pages
[Database Backup and Restore](database-backup.md), [Secrets Management](secrets-management.md), [Connection Pooling](connection-pooling.md), [Serverless](serverless.md), [Twelve-Factor Config](twelve-factor-config.md), [Content Delivery Network (CDN)](cdn.md)
