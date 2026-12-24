# Choose where to run an application: one server, managed platform, Kubernetes or functions

Decide where a web application and its background work run in production, given the size of the team, who gets called at night, the kind of work, the cost at low and high use, and how hard it would be to move again.

## In short

**Usual way:** A small team with one web application usually does well with a managed platform or one server with containers. Containers are common, but Kubernetes is used by a minority of developers in the survey below. We found no survey that counts small teams separately, so the first sentence is our judgement. You need more when several teams or many services share one platform and somebody can look after a cluster.

**Choices:**
- One server, with the application and its helpers on it. Fits when: Traffic fits on one machine, a short outage is acceptable, and someone can update and restore the machine.
- A managed platform that runs your program or container. Fits when: A small team wants to run ordinary web and worker processes without looking after servers.
- Containers on your own servers, without Kubernetes. Fits when: You have a few services, steady load, or customers who install the product themselves.
- Kubernetes, a system that places and restarts containers on many machines. Fits when: Many services or teams share one platform, and named people look after it.

**Traps:**
- **A stopped or replaced process loses no accepted work.** Without a stored queue and repeatable jobs, each deploy drops the emails that were being sent.
- **The number of database connections has a known maximum.** Without a shared limit, a traffic peak starts more copies, and the database refuses all of them.
- **The application can be built and started somewhere else from what is in version control, the backups and the stored secrets.** Without a tested restore, a closed account or a lost machine ends the service.

**Try first:** Delete a test server and restore the service from backups on a new one. Measure the time. Expect: The time and the lost data are within what the owner accepted.

**Sources:**
- Stack Overflow Developer Survey 2026, technology data: "Kubernetes 26% Microsoft Azure 25%" https://survey.stackoverflow.co/2026/technology/data
- Unkey, a service that checks API keys for other products, 2025: Their API ran on functions at the network edge for two years. Functions keep no memory between calls, so they added outside caches, queues and helper services. They rebuilt it as ordinary Go servers on a managed container service and report a 6 times lower response time and fewer parts. https://www.unkey.com/blog/serverless-exit
- rust-lang/crates.io: A managed platform, Heroku, with a web process and a separate worker process. https://github.com/rust-lang/crates.io/blob/40f9c00b5b47/docs/ARCHITECTURE.md#L7-L9
- openstatusHQ/openstatus: Started its backend on functions, then moved it to small servers that always run. In the posts we read, the web frontend stayed on Vercel. https://github.com/openstatusHQ/openstatus/blob/705729fb6278/apps/web/src/content/pages/blog/migration-backend-from-vercel-to-fly.mdx#L58-L73
- PostHog/posthog.com: Kubernetes for its own cloud service, but no longer for customers who host the product themselves. They are pointed to the cloud service or Docker Compose. https://github.com/PostHog/posthog.com/blob/50aea15ed7b3/contents/blog/sunsetting-helm-support-posthog.md#L35-L43

## Choices
- **One server, with the application and its helpers on it.** Fits when: Traffic fits on one machine, a short outage is acceptable, and someone can update and restore the machine. Costs: You do system updates, backups and recovery. The machine is a single point of failure, so practise a restore on a new one.
- **A managed platform that runs your program or container.** Fits when: A small team wants to run ordinary web and worker processes without looking after servers. Costs: A higher price per unit of computing, the platform's limits (such as the time allowed for shutdown), and its add-ons are hard to take with you.
- **Containers on your own servers, without Kubernetes.** Fits when: You have a few services, steady load, or customers who install the product themselves. Costs: You must arrange deploys, restarts, certificates, logs and a second machine.
- **Kubernetes, a system that places and restarts containers on many machines.** Fits when: Many services or teams share one platform, and named people look after it. Costs: Regular cluster upgrades, extra parts for logs, secrets and network rules, and knowledge that must be available on call.
- **Serverless functions, which start for a request or event.** Fits when: Work is short, irregular or often zero, and it can be repeated safely. Costs: Slower first requests, a time limit, no work after the answer unless the platform supports it, and a bill that grows with every call.

## What most teams do
A small team with one web application usually does well with a managed platform or one server with containers. Containers are common, but Kubernetes is used by a minority of developers in the survey below. We found no survey that counts small teams separately, so the first sentence is our judgement. You need more when several teams or many services share one platform and somebody can look after a cluster.

**The examples below:** crates.io on Heroku, with a web process and a worker, is closest to the usual way. PostHog's own Kubernetes setup, the many regions of openstatus, and Zulip's advice for people who install a finished product are special cases.
- Stack Overflow Developer Survey 2026, technology data (survey): "Kubernetes 26% Microsoft Azure 25%" In 2026, 26 percent of 10,889 respondents to the cloud development question had used Kubernetes, and 59 percent Docker. It counts developers, not applications or teams. https://survey.stackoverflow.co/2026/technology/data
- Azure Architecture Center, choose an Azure compute service (official docs): "Low: Platform handles infrastructure" The table gives a managed web platform a low operating effort and a Kubernetes service a high one, and links Kubernetes with teams that already know it. https://learn.microsoft.com/en-us/azure/architecture/guide/technology-choices/compute-decision-tree

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Unkey, a service that checks API keys for other products, 2025:** Their API ran on functions at the network edge for two years. Functions keep no memory between calls, so they added outside caches, queues and helper services. They rebuilt it as ordinary Go servers on a managed container service and report a 6 times lower response time and fewer parts. "The biggest lesson from our migration is understanding the complexity tax of working around platform limitations." **For you:** If you keep adding services only to get around the limits of functions, a normal long-running server is simpler. The authors still recommend functions for rare or irregular work. The author sells something here: Unkey now also sells a platform to deploy APIs. https://www.unkey.com/blog/serverless-exit
- **Healthchecks.io, a service that watches scheduled jobs, described by its founder, 2022:** The product runs on nine rented servers: four for incoming traffic, three for the web application and two for PostgreSQL. System services and deploy scripts replace a container platform. The hosting bill was 484 euros a month. "Since 2017, Healthchecks.io runs on dedicated servers at Hetzner." **For you:** A small product can run for years on a few plain servers, if someone knows how to look after them. Changing to the second database server is a manual decision there, so a person must be reachable. https://blog.healthchecks.io/2022/02/healthchecks-io-hosting-setup-2022-edition/
- **Jack Lindamood, who led infrastructure at a startup, 2024:** He looks back on four years with many tools on AWS. He would choose managed Kubernetes and a managed database again. He regrets that the team did not use functions more for ordinary work. "any system with a lot of ways to use has a lot of ways to use wrong" **For you:** This disagrees with teams that avoid Kubernetes and functions. It worked where one person had infrastructure as a job. Without such a person, start with a simpler option. https://cep.dev/posts/every-infrastructure-decision-i-endorse-or-regret-after-4-years-running-infrastructure-at-a-startup/

## Patterns in it
- [Serverless](patterns/serverless.md): Runs short work on demand and costs little when nothing happens.
- [Task Queues](patterns/task-queues.md): Moves slow work out of the request into a separate worker process.
- [Connection Pooling](patterns/connection-pooling.md): Limits database connections when many copies of the application run.
- [Twelve-Factor Config](patterns/twelve-factor-config.md): Keeps settings outside the program, which makes a later move easier.
- [Graceful Shutdown](patterns/graceful-shutdown.md): Finishes or returns work in the time the platform allows before it stops a process.
- [Infrastructure as Code](patterns/infrastructure-as-code.md): Describes the setup in files, so that it can be reviewed and built again.
- [Content Delivery Network (CDN)](patterns/cdn.md): In the crates.io example, answers most read traffic, so that the managed platform sees only a small part.
- [Horizontal Scaling](patterns/horizontal-scaling.md): Makes the number of copies multiply the database connections, so the page asks for a known maximum.
- [Scale to Zero](patterns/scale-to-zero.md): Explains what the choice of functions gives and costs, which is no idle cost and a slower first request.
- [Database Backup and Restore](patterns/database-backup.md): On your own server you make the backups, and practise a restore on a new machine.
- [Containerization](patterns/containerization.md): Keeps the way out open, because the same package can start on another platform.

## Related pages
- [Run background jobs with retries](background-jobs-with-retries.md)
- [Convert uploaded videos and deliver them](convert-and-deliver-video.md)
- [Read from database replicas without hiding a user's own changes](read-replicas-without-stale-reads.md)
- [Remove code, jobs, endpoints and columns that look unused](remove-code-that-looks-unused.md)

## How it fits together
Our summary, not evidence.
1. Write down who is called when it breaks. If that is one or two developers, start with one server or a managed platform.
2. List the kinds of work, which are requests, slow jobs, scheduled jobs, open connections and large files. Check each against the time and memory limits of the option.
3. Use a separate worker for slow jobs. Make jobs safe to repeat, because every platform stops processes for deploys and repairs.
4. Calculate the largest number of database connections as copies multiplied by pool size, plus workers and deploy overlap. Functions can open one connection per running copy, so they usually need a shared pooler.
5. Estimate the bill at today's use, at ten times that, and with an error that calls the service in a loop. Include logs, traffic, the database and people's time. Set a spending alert.
6. Keep the way out open with a container or a plain program, settings from outside, a standard database, and files behind one small interface. Time one real restore somewhere else.
7. Move one part at a time. Look at the result under real load and keep the old way ready until then.
8. Change the option when a measured limit or cost forces it, not because of expected growth.

## What must stay true
- **A stopped or replaced process loses no accepted work.** Without a stored queue and repeatable jobs, each deploy drops the emails that were being sent.
- **The number of database connections has a known maximum.** Without a shared limit, a traffic peak starts more copies, and the database refuses all of them.
- **The application can be built and started somewhere else from what is in version control, the backups and the stored secrets.** Without a tested restore, a closed account or a lost machine ends the service.

## Tests worth having
- **Lose the machine:** Delete a test server and restore the service from backups on a new one. Measure the time. Expect: The time and the lost data are within what the owner accepted.
- **Stop during a job:** Deploy while a long job is running. Expect: The job finishes, or another worker repeats it without a double effect.
- **Peak:** Start the maximum number of copies and send load at the same second, not spread over the minute. Expect: Database connections and the limits of outside services hold.
- **Idle start:** Send a request after a long quiet time from the regions where users are. Expect: The slowest answers are still acceptable.

## rust-lang/crates.io
crates.io, the public package registry for Rust, with an API server, a PostgreSQL database and a background worker. License: MIT or Apache-2.0.

**Chose:** A managed platform, Heroku, with a web process and a separate worker process.

**Limits of this example:** Two content delivery networks answer most read traffic, so the servers on Heroku see only a small part of it. We found no decision record that compares Heroku with other options, and no cost.

**Code and documents:**
- The whole setup is a content delivery network in front, a server, a database and a worker with a queue in the database. https://github.com/rust-lang/crates.io/blob/40f9c00b5b47/docs/ARCHITECTURE.md#L7-L9
- One program runs in three roles, for database changes, for web requests and for jobs. https://github.com/rust-lang/crates.io/blob/40f9c00b5b47/Procfile#L1-L3
- The worker has its own connection limit and a longer query limit, and it fits its shutdown into the platform's 30 seconds. https://github.com/rust-lang/crates.io/blob/40f9c00b5b47/src/bin/crates-io/background_worker.rs#L45-L59

**What the authors wrote** (the part after the quote is our reading):
- 2019-05-13 (commit): "there's no reason for us to do any of this work on the web server" Work of unknown length moved from the request to the worker. The authors accepted that a page is incomplete for a moment. https://github.com/rust-lang/crates.io/commit/56dc69d378b3
- 2026-11-30 (commit): "Previously the process kept claiming and running jobs until Heroku sent" Even with a managed platform, a clean shutdown is your own task. Before this, running jobs were killed in the middle. https://github.com/rust-lang/crates.io/commit/125ae9eb279d

## openstatusHQ/openstatus
openstatus, a service that checks websites from many regions and shows status pages. It can also be self-hosted. License: AGPL-3.0-only.

**Chose:** Started its backend on functions, then moved it to small servers that always run. In the posts we read, the web frontend stayed on Vercel.

**Limits of this example:** Checks run all day in many regions, which is a poor fit for paying per call. An ordinary website with quiet hours may come to the opposite result. The numbers come from the project's own posts, are partly estimates, and use prices from 2023 to 2026.

**Code and documents:**
- The estimate was 150 dollars a month for 1000 monitors on functions, against about 23 dollars for six small servers. The authors also wanted a predictable bill. https://github.com/openstatusHQ/openstatus/blob/705729fb6278/apps/web/src/content/pages/blog/migration-backend-from-vercel-to-fly.mdx#L58-L73
- The price of moving was large images, deploys that timed out and no quick way back to the old version. https://github.com/openstatusHQ/openstatus/blob/705729fb6278/apps/web/src/content/pages/blog/migration-backend-from-vercel-to-fly.mdx#L79-L101
- The old hosting had shaped the queue as well, and the queue was replaced years later. https://github.com/openstatusHQ/openstatus/blob/705729fb6278/apps/web/src/content/pages/blog/migration-from-google-cloud-task-to-pubsub.mdx#L20-L28
- One small test in 2025 compared the slowest 1 percent of answers, with 639 ms for a function called hourly and 524 ms for one called every minute. https://github.com/openstatusHQ/openstatus/blob/705729fb6278/apps/web/src/content/pages/blog/hono-vercel-fluid-compute.mdx#L212

**What the authors wrote** (the part after the quote is our reading):
- 2026-09-27 (pull request, merged): "Liveness is a TCP check, so a database outage drops readiness without restarting pods." The project added a Kubernetes setup next to its container files for self-hosting. A health check that includes the database could restart every copy during a database outage. https://github.com/openstatusHQ/openstatus/pull/2784

## PostHog/posthog.com
The public website and handbook of PostHog, a product analytics application. It explains how the company runs and ships the product. License: MIT for the contents folder.

**Chose:** Kubernetes for its own cloud service, but no longer for customers who host the product themselves. They are pointed to the cloud service or Docker Compose.

**Limits of this example:** The post is about customers running a complex product with several databases, not about one ordinary web application. PostHog also sells the cloud service that it recommends instead. The numbers are its own. We found no reason in these texts why its own service uses Kubernetes.

**Code and documents:**
- The reasons for stopping. Automation did not remove the need for experts, a full disk could stop a customer's system for hours or days, and support for 3.5% of users took far too much of a small team's time. https://github.com/PostHog/posthog.com/blob/50aea15ed7b3/contents/blog/sunsetting-helm-support-posthog.md#L35-L43
- Customers got a date, at least 12 months of security updates, and three ways to go on. Docker Compose is recommended for smaller volumes only. https://github.com/PostHog/posthog.com/blob/50aea15ed7b3/contents/blog/sunsetting-helm-support-posthog.md#L49-L64
- The company's own cloud service runs on Kubernetes managed by Amazon (EKS). https://github.com/PostHog/posthog.com/blob/50aea15ed7b3/contents/handbook/engineering/how-to-access-posthog-cloud-infra.md#L17-L23
- Three of four outages in October 2025 came from wrong size settings for machines and containers. Our reading is that experienced teams need time and alerts for this too. https://github.com/PostHog/posthog.com/blob/50aea15ed7b3/contents/handbook/company/post-mortems/2025-10-21-feature-flags-recurring-outages.md#L15

**What the authors wrote** (the part after the quote is our reading):
- 2023-02-08 (pull request, merged): "Sunsetting k8s blog post" The decision was published after about four weeks of discussion in two pull requests. The reasons are in the post, about two years after the Kubernetes option was first offered. https://github.com/PostHog/posthog.com/pull/5223

## zulip/zulip
Zulip, a team chat server that organisations can host themselves. License: Apache-2.0.

**Chose:** Differently from the others: one server with a normal installer is the standard. Docker Compose and Kubernetes are supported for those who prefer them.

**Limits of this example:** This is advice for people who install a finished product, not for a team that deploys its own code every day. The sizes are the project's own guidance for this product and cannot be used for another application.

**Code and documents:**
- A real community with 12,000 accounts and about 300 daily users ran on one server with 4 cores and 16 GB of memory. https://github.com/zulip/zulip/blob/4351355c35c1/docs/production/requirements.md#L218-L223
- Giving each service its own machine rarely helps. The first useful step is a separate database server. https://github.com/zulip/zulip/blob/4351355c35c1/docs/production/requirements.md#L174-L183
- For most who want more safety, a second server that waits is preferred to sharing traffic between two. https://github.com/zulip/zulip/blob/4351355c35c1/docs/production/requirements.md#L238-L241
- Containers are said to need moderately more effort. The backup tool can move data between both ways. https://github.com/zulip/zulip/blob/4351355c35c1/docs/production/docker.md#L3-L19

**What the authors wrote** (the part after the quote is our reading):
- 2024-11-05 (commit): "It's not an accurate descripton for an image that's been used in production for many years" Docker is a fully supported way. The advice to use the normal installer is about effort, not about missing quality. https://github.com/zulip/zulip/commit/81476308f514

## Lessons
- Choose by who will look after it. PostHog runs Kubernetes itself, but stopped supporting it for customers, because customers without that experience got stuck when something failed.
- One server is a serious option. Zulip gives sizes for it and recommends a waiting spare before sharing traffic.
- Paying per call suits quiet or irregular work. openstatus runs all the time and estimated a much lower cost with servers.
- Separate slow work early. crates.io uses one program with a web role and a worker role, which works on every option here.
- Expect moving to cost more than changing the address. openstatus met new problems with large images, deploys and going back to an old version.
- If you support several ways to install a product, name one as the standard and provide a way to move data between them.

## What this does not show
We did not run or measure any of these systems. No example compares all options for the same application, and none gives the cost of people's time. The advice on database connections for functions, spending alerts and regular cluster upgrades is our general knowledge, not something these examples show. Prices and platform limits change, so check them again.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/choose-where-to-run-an-application/
