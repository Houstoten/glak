# Organize infrastructure code for several environments

Describe servers, networks, databases and access rights in files with a tool such as Terraform, OpenTofu or Pulumi. Several people can change them, a mistake in test does not reach production, and a small edit does not delete a database.

## In short

**Usual way:** An ordinary team uses Terraform or OpenTofu with one folder per environment, shared modules, and a separate state for each environment in a cloud storage bucket with locking. Google Cloud's guide describes the folders and modules, and the Terraform documentation the storage. We found no survey that counts layouts, so "ordinary" is partly our judgement. You need more units when one state holds more than about a hundred resources or when several teams wait for each other.

**Simpler option:** Use one repository with one folder per environment, such as test and production. Both folders call the same shared code with different values. Keep the tool's record of what it made (called the state) in a private storage bucket with old versions and locking turned on, and use one record per environment. Show the planned changes in each pull request, and let one pipeline or one person apply them after review. Split further when the plan is slow or hard to read, when different teams own different parts, or when a routine change sits in the same unit as the main database.

**Too much when:** One application runs on a hosting platform with a few settings. Write the settings down, or use the platform's own configuration file. It is a short experiment that you will delete. Put it in its own cloud account with a spending limit.

**Traps:**
- **A resource is managed by exactly one state.** Without infrastructure-as-code with clear ownership, two units or an old copy of the code both change the same resource. Each one undoes the other's work, or deletes it.
- **Two people never change the same state at once.** Without distributed-lock, the second run works from old information and overwrites the state. Resources from the first run then exist, cost money, and belong to nobody.
- **Whoever can read the state may see everything in it, including passwords.** Without secrets-management around the state, a build log, a laptop copy or a too open bucket gives away the database password.
- **Nothing that stores data is deleted or replaced without a person having agreed to exactly that.** Without a reviewed plan in infrastructure-as-code and deletion protection, a renamed resource looks like a small edit and removes the database.

**Try first:** Start an apply in test, and start a second one while the first is running. Expect: The second one waits or stops with a message that names the lock. The state is still correct afterwards.

**Sources:**
- Google Cloud, best practices for root modules in Terraform: "Don't include more than 100 resources (and ideally only a few dozen) in a single state." https://docs.cloud.google.com/docs/terraform/best-practices/root-modules
- Charity Majors, at a young company that had no customers yet, 2016: A small change in the staging environment damaged the one state file that all environments shared, and Terraform crashed on each command. While repairing it she deleted the whole infrastructure by hand three times. She says it would have been an outage of more than 16 hours in production. https://charity.wtf/2016/03/30/terraform-vpc-and-why-you-want-a-tfstate-file-per-env/
- rust-lang/simpleinfra: There is one state per module in a shared bucket, and a lock file next to it. The text also warns never to run the destroy command. https://github.com/rust-lang/simpleinfra/blob/b03ac25c75df/terraform/README.md#L32-L48
- alphagov/govuk-infrastructure: Each unit has a folder. Shared modules are only for code with at least two users, and values for each environment are in separate files. https://github.com/alphagov/govuk-infrastructure/blob/87659a526221/terraform/README.md#L8-L20
- thunderbird/appointment: The infrastructure is a normal Python program. Sizes and names come from a settings file for each environment. https://github.com/thunderbird/appointment/blob/9b8db54306ae/pulumi/__main__.py#L20-L33

## Fits when
- More than one person changes cloud resources, or test and production must stay alike.
- Nobody can say with certainty which resources exist, who made them, or how to build them again.
- A mistake in the cloud console could stop the product or delete data.

## Too much when
- One application runs on a hosting platform with a few settings. Write the settings down, or use the platform's own configuration file.
- It is a short experiment that you will delete. Put it in its own cloud account with a spending limit.
- Only the application's version changes. Deploy that with the normal pipeline, see build-a-deploy-pipeline.

## Simpler option
Use one repository with one folder per environment, such as test and production. Both folders call the same shared code with different values. Keep the tool's record of what it made (called the state) in a private storage bucket with old versions and locking turned on, and use one record per environment. Show the planned changes in each pull request, and let one pipeline or one person apply them after review. Split further when the plan is slow or hard to read, when different teams own different parts, or when a routine change sits in the same unit as the main database.

## What most teams do
An ordinary team uses Terraform or OpenTofu with one folder per environment, shared modules, and a separate state for each environment in a cloud storage bucket with locking. Google Cloud's guide describes the folders and modules, and the Terraform documentation the storage. We found no survey that counts layouts, so "ordinary" is partly our judgement. You need more units when one state holds more than about a hundred resources or when several teams wait for each other.

**The examples below:** The Rust project follows the usual way, except that people still apply from their own machines and two layouts exist side by side. GOV.UK has far more units than most teams need. Thunderbird Appointment is an ordinary application but uses Pulumi.
- Google Cloud, best practices for root modules in Terraform (official docs): "Don't include more than 100 resources (and ideally only a few dozen) in a single state." A large cloud recommends small units, and the same page recommends one folder per environment that calls a shared module. https://docs.cloud.google.com/docs/terraform/best-practices/root-modules
- Terraform documentation, S3 backend (official docs): "It is highly recommended that you enable Bucket Versioning on the S3 bucket to allow for state recovery" The tool's own documentation recommends keeping old versions of the state in the bucket. https://developer.hashicorp.com/terraform/language/backend/s3
- Terraform documentation, manage sensitive data (official docs): "Terraform stores those secrets in its state and plan files." Secrets written in the configuration end up in the state and in plans, so both need protection. https://developer.hashicorp.com/terraform/language/manage-sensitive-data

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Charity Majors, at a young company that had no customers yet, 2016:** A small change in the staging environment damaged the one state file that all environments shared, and Terraform crashed on each command. While repairing it she deleted the whole infrastructure by hand three times. She says it would have been an outage of more than 16 hours in production. "But all my environments shared a state file, so when something bad happened to that state file they all got equally" **For you:** Use one state for each environment from the first day, also when you are alone and have no customers. https://charity.wtf/2016/03/30/terraform-vpc-and-why-you-want-a-tfstate-file-per-env/
- **Alexey Grigorev, who runs the course platform of DataTalks.Club, 2026:** He added a second project to the same Terraform setup to save a few dollars a month. The state file was on his old computer, so Terraform wanted to create everything again. During the cleanup an AI agent ran the destroy command with the old state, and the production database and its snapshots were deleted. AWS restored it after about 24 hours. "I did not expect snapshots to disappear together with the database." **For you:** Keep the state in shared storage, keep projects apart, turn on deletion protection, and store one backup that Terraform does not manage. https://alexeyondata.substack.com/p/how-i-dropped-our-production-database
- **Slack, a chat product for companies, 2022:** Slack began with one state for each region and grew to close to 1,400 states owned by many teams. The price was tool upgrades. One major upgrade of Terraform took a whole quarter, and later they built their own tool for it. "This speeds up the deployment time and is safer to make changes to smaller state files as the number of impacted resources is lower." **For you:** Copy the split by environment and by service, but not the number. Each state must be upgraded, so a small team should have only a few. https://slack.engineering/how-we-use-terraform-at-slack/

## Patterns in it
- [Infrastructure as Code](patterns/infrastructure-as-code.md): Describes the wanted resources in reviewed files. The tool compares them with its state and the cloud, and shows a plan before it changes anything.
- [Distributed Lock](patterns/distributed-lock.md): Lets one run at a time change a state. A second run waits or stops.
- [Secrets Management](patterns/secrets-management.md): Keeps passwords out of the code and limits who can read the state, because the state can contain them too.
- [CI/CD Pipeline](patterns/ci-cd-pipeline.md) (optional): Runs the plan for each proposed change and applies the reviewed change, so that nobody needs to do it from a laptop.
- [Least Privilege](patterns/least-privilege.md) (optional): Gives the plan only reading rights, and the apply step only the rights for its own part.
- [Reconciliation Loop](patterns/reconciliation-loop.md) (optional): Compares the code with the real resources at regular times. Report differences first, and correct them automatically only where that is safe.
- [GitOps](patterns/gitops.md) (optional): Manages what runs inside a cluster from the repository, separately from the cloud resources under it.
- [Blue-Green Deployment](patterns/blue-green-deployment.md) (optional): Builds the replacement of a risky resource next to the old one, moves the traffic and any stored data, and deletes the old one in a later change.

## Related pages
- [Keep a running system matching its declared state](reconcile-desired-state.md)
- [Build and release software through a fast and safe pipeline](build-a-deploy-pipeline.md)
- [Run a long workflow that survives crashes](long-running-workflow-that-survives-crashes.md)
- [Back up data and prove that you can restore it](back-up-and-prove-you-can-restore.md)

## How it fits together
Our summary, not evidence.
1. Give production its own cloud account or project and its own access rights. A folder name alone does not stop a command that runs with the wrong credentials.
2. Create the bucket for the state first, by a small script or by hand, and write down how. Turn on old versions, encryption and locking, and block public access. Without the state, the tool no longer knows which resources it owns. If a state is missing or empty, do not apply, because the tool would try to create everything again. Restore an older version first.
3. Cut the code into units that are planned and applied alone, each with its own state. Separate what changes weekly from what must survive, such as networks, databases and domain names. Also separate by owner and by environment.
4. Do not cut too finely. Every link between units needs a fixed order of applying, and a value read from another unit can be out of date. Pass a few named outputs, not the whole state, because whoever can read a state can read the secrets in it.
5. Share code between environments through a module, which is a folder of code with inputs. Write one when at least two places use it. Keep differences, such as sizes, in the inputs, so that people can see them.
6. Pin the versions of the tool, the providers and shared modules, and commit the lock file. Upgrade them in their own change.
7. Prefer passwords that the cloud service creates and stores itself, and short-lived logins for the pipeline. If the tool creates a password, it is normally written into the state even when the screen hides it. Newer versions can avoid this for some resources. See store-and-rotate-secrets.
8. On each pull request, check the format and syntax and show the plan. Making a plan runs code from the change with cloud credentials, so give it read-only rights and do not run it automatically for strangers. Plans can also show secrets.
9. Read the plan by its verbs: create, change, replace, destroy. Replace means delete and create again, so stop at every replace or destroy of something that stores data, holds an address or gives access.
10. After approval, apply the plan that was reviewed. If the state or code has changed since then, make a new plan. Apply to test first, check the result, then apply to production.
11. Run one apply at a time per unit, and do not cancel it halfway. If it fails, some changes are already made. Make a new plan and continue from there. Remove a lock by hand only when you know that its owner has stopped.
12. Protect stored data twice. Turn on deletion protection in the cloud service, and tell the tool to refuse a plan that destroys the resource. In Terraform the second (prevent_destroy) does not help when somebody deletes the whole block from the code, because the rule goes with it. Never run the destroy command on a unit with stored data. Remove protection only in a separate, reviewed change. Keep a tested backup outside this code, see back-up-and-prove-you-can-restore.
13. When you rename something, use the tool's move step. When you move it to another unit, import it there and make the old state forget it without destroying it. Only deleting the old code would destroy the resource. Back up the state first, expect plans with zero creates and deletes, and make sure that old copies of the code can no longer be applied.
14. Bring in resources that were made by hand one group at a time. Import, adjust the code until the plan shows no change, and do not apply before that. Then remove people's right to edit them in the console.
15. Compare code and reality regularly, for example with a planned run each night that only reports. This finds changes only in resources the tool knows. For the rest, compare with the cloud provider's own list.
16. Keep an emergency way in. After a repair by hand, put the change into the code the same day, or the next apply removes it.

## What must stay true
- **A resource is managed by exactly one state.** Without infrastructure-as-code with clear ownership, two units or an old copy of the code both change the same resource. Each one undoes the other's work, or deletes it.
- **Two people never change the same state at once.** Without distributed-lock, the second run works from old information and overwrites the state. Resources from the first run then exist, cost money, and belong to nobody.
- **Whoever can read the state may see everything in it, including passwords.** Without secrets-management around the state, a build log, a laptop copy or a too open bucket gives away the database password.
- **Nothing that stores data is deleted or replaced without a person having agreed to exactly that.** Without a reviewed plan in infrastructure-as-code and deletion protection, a renamed resource looks like a small edit and removes the database.
- **The code describes what is really there.** Without reconciliation-loop or a regular manual check, a repair made in the console stays unknown until an unrelated change removes it.

## Tests worth having
- **Two runs at once:** Start an apply in test, and start a second one while the first is running. Expect: The second one waits or stops with a message that names the lock. The state is still correct afterwards.
- **Attempt to delete a database:** In a copy of the environment, make a change that replaces a protected database. Then remove its whole block from the code and apply. Then try to delete it in the console. Expect: The tool refuses the first plan. The cloud service refuses the other two, even where the tool shows a normal plan to destroy.
- **Rename without a change:** Rename a resource in the code with the tool's move step. Expect: The plan shows a move and nothing to create or destroy.
- **Failure in the middle:** Remove one permission from the pipeline in test, apply a change with several resources, then give the permission back. Expect: The error is visible, the lock is released, and a new plan shows only the part that is left.
- **Change by hand:** Edit a harmless setting in the test console. Expect: The regular comparison reports it, with the name of the resource, within the time you promised.
- **Lost state:** Delete the current state object of a test unit, then restore an older version of it. Expect: You can do it from the written steps, and the next plan shows no unexpected changes.
- **Build again from nothing:** Create a new environment in an empty account from the code. Expect: It works, and every step that had to be done by hand is on a written list.

## rust-lang/simpleinfra
The cloud resources of the Rust project, looked after by its infrastructure team. This is close to an ordinary setup, with Terraform, a storage bucket for the state, and folders per account. License: MIT.

**Limits of this example:** At this commit it has two layouts, because a move to Terragrunt (a wrapper around Terraform) was never finished. People apply changes from their own machines. The build checks format and runs some tests, but we found no plan of the real environments in it. Many older resources are not in the code. We read the code and did not run it.

**Code and documents:**
- There is one state per module in a shared bucket, and a lock file next to it. The text also warns never to run the destroy command. https://github.com/rust-lang/simpleinfra/blob/b03ac25c75df/terraform/README.md#L32-L48
- Staging and production are separate states that use the same module. https://github.com/rust-lang/simpleinfra/blob/b03ac25c75df/terragrunt/README.md#L75-L85
- In the newer layout, each cloud account has its own state bucket, and the folder path becomes the name of the state. https://github.com/rust-lang/simpleinfra/blob/b03ac25c75df/terragrunt/root.hcl#L28-L41
- Terraform generates database passwords here. According to the Terraform documentation, such values are stored in the state, so the state must be protected like a password. https://github.com/rust-lang/simpleinfra/blob/b03ac25c75df/terraform/rds-databases/databases.tf#L8-L26

**What the authors wrote** (the part after the quote is our reading):
- 2026-06-05 (issue): "there are many resources in the AWS legacy account that were created manually that are not tracked in terraform." The team wants to import them and then look for differences regularly. The issue was still open when we checked. It says that problems stay hidden because Terraform is not run often. https://github.com/rust-lang/simpleinfra/issues/1076
- 2026-08-26 (pull request, merged): "was edited manually in March. I'm reverting this change." A plan in August showed an access rule that somebody had changed by hand five months earlier. The merged change restored the version in the code. https://github.com/rust-lang/simpleinfra/pull/1193
- 2026-02-06 (issue): "Maintaining copy pasted code is painful." This is about the two layouts, which each have their own copy of common modules. The issue also says that applying from the cloud could be safer than from laptops. https://github.com/rust-lang/simpleinfra/issues/962
- 2026-12-09 (pull request, merged): "the plan should be 11 moves and nothing to add, change or destroy." One unit was moved to the other layout. The author wrote the expected plan before the work and tried staging first. The old state was renamed, so that an old copy of the code could not use it. https://github.com/rust-lang/simpleinfra/pull/1390

## alphagov/govuk-infrastructure
The cloud resources of GOV.UK, the website of the British government. It uses Terraform with many units and three main environments. It is much larger than most products. License: MIT.

**Limits of this example:** At this commit the state is in Terraform Cloud, a paid service. A 2025 decision to move it to storage buckets is marked as accepted, but the work was still open when we checked. The issue about finding manual changes to the GitHub settings was closed without that work. That decision counted 93 separate workspaces, far more than an ordinary team needs.

**Code and documents:**
- Each unit has a folder. Shared modules are only for code with at least two users, and values for each environment are in separate files. https://github.com/alphagov/govuk-infrastructure/blob/87659a526221/terraform/README.md#L8-L20
- The cluster and the things inside it are separate units, because the second needs values that exist only after the first is made. https://github.com/alphagov/govuk-infrastructure/blob/87659a526221/docs/architecture/decisions/0003-split-terraform-state-into-separate-aws-cluster-and-kubernetes-resource-phases.md#L32-L45
- The decision asks for one state bucket per environment, with old versions kept for 90 days, encryption and no public access. https://github.com/alphagov/govuk-infrastructure/blob/87659a526221/docs/architecture/decisions/0014-replace-terraform-cloud.md#L22-L29
- Databases are protected from deletion unless somebody turns this off for one of them. https://github.com/alphagov/govuk-infrastructure/blob/87659a526221/terraform/deployments/rds/variables.tf#L10-L19
- Terraform refuses a plan that would delete one of the code repositories, as long as this block stays in the code. https://github.com/alphagov/govuk-infrastructure/blob/87659a526221/terraform/deployments/github/main.tf#L290-L297

**What the authors wrote** (the part after the quote is our reading):
- 2025-12-03 (issue): "so that** they are not accidentally deleted" The issue says that the task came out of an incident, but the incident report is not public. The rule was added six days later. https://github.com/alphagov/govuk-infrastructure/issues/3307
- 2025-07-28 (issue): "accidental cluster operation caused 40-minute Integration outage" Integration is a test environment. The issue asks to allow such destruction only through the pipeline and with approval. It was still open when we checked. https://github.com/alphagov/govuk-infrastructure/issues/2483
- 2025-01-23 (issue, comment): "You could also minimise drift by minimising permissions for developers to edit GitHub configuration without using the Terraform." Drift means that reality no longer matches the code. The comment suggests preventing manual changes, not only finding them. We did not check whether it was done. https://github.com/alphagov/govuk-infrastructure/issues/1470#issuecomment-2610142263

## thunderbird/appointment
Thunderbird Appointment, a web application for booking meetings. It chose differently, with Pulumi and Python code in the application's own repository. License: MPL-2.0.

**Limits of this example:** A deployment updates only named parts, so other changes in the code wait until a person applies them. The command applies without asking, and we cannot see whether GitHub asks for approval before the job. It also switches off the production protection for that run. A newer release cancels a run that is still going, which can leave a change half done. That last point is our reading, not a reported problem.

**Code and documents:**
- The infrastructure is a normal Python program. Sizes and names come from a settings file for each environment. https://github.com/thunderbird/appointment/blob/9b8db54306ae/pulumi/__main__.py#L20-L33
- Production secrets are in the repository, but encrypted. Whoever has the key can read all of them. https://github.com/thunderbird/appointment/blob/9b8db54306ae/pulumi/Pulumi.prod.yaml#L1-L5
- A release applies the change without a question from Pulumi, and only to the parts that run the backend. https://github.com/thunderbird/appointment/blob/9b8db54306ae/.github/workflows/deploy-production.yml#L117-L124

**What the authors wrote** (the part after the quote is our reading):
- 2024-10-30 (issue): "This will standardize our services onto a single IaC solution" The team replaced OpenTofu with Pulumi, to use one tool for all its services and to avoid rework that OpenTofu would have needed. https://github.com/thunderbird/appointment/issues/728
- 2026-12-04 (pull request, merged): "merging brings the config in line with them." The security setting was already live in test and production before the merge, applied by hand to named parts. The pull request then recorded it in the code. https://github.com/thunderbird/appointment/pull/1913
- 2026-04-20 (pull request, merged): "Currently, the new Redis caches are online and taking all of the traffic in our environments." The new caches were built next to the old ones. The old ones were removed in a separate change, after their traffic had fallen to zero. https://github.com/thunderbird/appointment/pull/1638

## Lessons
- Give each environment its own state and use the same module for all. Rust and GOV.UK both do this, with different folder layouts.
- Split because of order, owner or danger, not only size. GOV.UK split the cluster from its contents because one needs the other to exist first.
- Finish one layout before you start another. The Rust team maintains copied modules because two layouts stayed.
- Protect important resources before the first accident, and expect manual changes. GOV.UK added its rule after an incident, and the Rust project found a manual change five months later.
- For a move, write down the plan you expect before you start, as the Rust team did.

## What this does not show
None of the projects publishes a measured result, such as fewer outages after a split. None shows a complete recovery from a lost state. The advice on accounts, a missing state, read-only plans, applying the reviewed plan, cancelled runs, nightly comparison and emergency repairs is ours. We did not compare the prices of paid services beyond the GOV.UK decision record, and we did not test Pulumi, OpenTofu and Terraform against each other.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/organize-infrastructure-code/
