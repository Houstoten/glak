# CI/CD Pipeline

Check every change automatically, and take the same tested build to each environment by script, so that a release is frequent and ordinary.

Also called: Continuous Integration, Continuous Delivery, Continuous Deployment, Deployment Pipeline, Build Pipeline, GitHub Actions Workflow

## Seen in these pages
- [Build and release software through a fast and safe pipeline](../build-a-deploy-pipeline.md): Is the subject of the page, from the first check to the return to an older build.
- [Make a web application load faster and keep it fast](../cut-load-time-and-bundle-size.md): Runs the check that stops a change when the first load becomes too large.
- [Organize infrastructure code for several environments](../organize-infrastructure-code.md): Runs the plan for each proposed change and applies the reviewed change, so that nobody needs to do it from a laptop.

## In a real project: DFE-Digital/apply-for-teacher-training
The UK service for applying to teacher training, a Ruby on Rails web application.

- What it does: One workflow builds the image, checks and tests it, deploys main to two test environments, and then to production without a manual step that we could see.
- Limits: The whole workflow has several write rights, not each job. A failed check after a deploy sends a message, and we saw no automatic return to the old version.
- After the checks, the same commit goes to the qa and staging environments. https://github.com/DFE-Digital/apply-for-teacher-training/blob/67907e18dbed/.github/workflows/build-and-deploy.yml#L338-L363
- Production waits for the test environments and gets the same commit. https://github.com/DFE-Digital/apply-for-teacher-training/blob/67907e18dbed/.github/workflows/build-and-deploy.yml#L365-L386
- 2026-06-08 (commit): "It impacts how quickly we can deploy code." Tests that fail by chance blocked releases. The team allowed more repeats, and says that this does not repair the cause. https://github.com/DFE-Digital/apply-for-teacher-training/commit/fb8c939c7bf7

## Problem
Changes from several people fit together only at the end, and errors are found late. Releases follow a list of manual steps that one person knows. They are rare, large and stressful, and nobody is sure that the tested version is the one that runs.

## How it works
A server reacts to each push. Continuous integration (CI) means that changes are merged often and each one is built and tested. Continuous delivery (CD) means that every good build could go to production. The pipeline is a row of stages. Quick checks come first and slower ones later. One stage makes the package, and the later stages use this same package in a test environment and then in production. The last step may start by itself, which is called continuous deployment, or wait for a person. A failed stage stops the change.

## Fits when
- More than one person changes the code, or releases happen every week or more often
- Every release must leave a record of who changed what

## Leave it out when
- A prototype or small site on a hosting platform. Let the platform build and deploy the main branch, and add one test job
- There are no automated tests yet. Build and test on each change first, and deploy automatically later

## Costs
- Slow or unreliable tests stop the whole team
- Workflow files, runners and outside actions need care and updates
- Automatic release without good tests brings errors to users faster

## Often used together in the pages
[Least Privilege](least-privilege.md), [Secrets Management](secrets-management.md), [Fan-Out / Fan-In](fan-out-fan-in.md), [Content-Addressable Storage](content-addressable-storage.md), [Expand-Contract Migration](expand-contract-migration.md), [Automated Rollback](automated-rollback.md)
