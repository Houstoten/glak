# Use a hosted service, or run ready-made open-source software on your own server

Decide whether a small team pays for a hosted tool (password manager, document archive, helpdesk, chat) or runs an open-source one, and how to run it so that an update, a dead server or an absent colleague does not cost the data.

## In short

**Usual way:** In our judgement, an ordinary small team pays for hosted tools and runs few or none itself. We found no neutral survey of small teams about this. A government rule and the setup guides of the products show the usual ways. Teams that do run a tool mostly use Docker on one server. You have a reason to look at self-hosting when the price per user jumps, when data must stay with you, or when the supplier ends your plan.

**Choices:**
- Pay for a hosted service. Fits when: This is the usual start. Nobody has regular time for updates, or the tool must work when your own systems are down.
- Pay for hosting of an open-source product. Fits when: You want a way out without the upkeep.
- Run it yourself on a private network. Fits when: Only your team uses it over a VPN, two people can look after it, and price, data location or a missing feature is a real reason.
- Run it yourself, open to the internet. Fits when: Customers or partners must reach it, or its phone apps cannot use the private network.

**Traps:**
- **Two people can log in, update and restore without asking each other.** One person is on holiday when the disk fills, and nobody else sees the message.
- **The way back in does not depend on the thing that is broken.** The server password and the backup key are only in the password manager that ran on that server.
- **Important records can be read without the application and without the server.** A backup exists, but it needs an old version of a program that nobody can install any more.
- **Removing and starting the container again loses nothing.** Data was written inside the container. A restart keeps it, so all looks well, and the next update deletes it.

**Try first:** The deputy, with only the written steps, updates the application and restores yesterday's backup on an empty machine, while the old server is off. Expect: Both work, the logins and backup key are at hand, and old records open.

**Sources:**
- UK Government Cloud First policy: "Using Software as a Service (SaaS) should always be considered, particularly for enterprise IT and back office functions." https://www.gov.uk/guidance/government-cloud-first-policy
- Piwigo, a small company that makes photo library software, with three support agents, 2025: Their hosted helpdesk cost 60 dollars a month, and a new price model would have made it 150 to 250. They moved to an open-source helpdesk on a rented server. They found no usable export or import, and the only way they saw to bring the old data was a third party for 1,100 dollars. https://piwigo.org/blog/2025/04/08/why-we-moved-our-support-from-helpscout-to-freescout/
- NixOS/infra: Self-hosting. Its hosted chat plan was ended by the supplier, and the new one would have cost at least 100 dollars a month. https://github.com/NixOS/infra/blob/9591a56b7d96/non-critical-infra/modules/vaultwarden.nix#L7-L51
- dani-garcia/vaultwarden: Made for self-hosting. It has no hosted service of its own. https://github.com/dani-garcia/vaultwarden/blob/113e7addf507/THREAT_MODEL.md#L13-L23
- paperless-ngx/paperless-ngx: Self-hosting with Docker Compose, and an export that keeps the documents as ordinary files. https://github.com/paperless-ngx/paperless-ngx/blob/b9f2f33544fb/README.md#L22

## Choices
- **Pay for a hosted service.** Fits when: This is the usual start. Nobody has regular time for updates, or the tool must work when your own systems are down. Costs: A price per user that can change, less control over where data is, and a supplier that can end your plan. You still need your own regular export and a second administrator.
- **Pay for hosting of an open-source product.** Fits when: You want a way out without the upkeep. Costs: Often fewer settings. The way out is real only if you have loaded an export into your own copy once.
- **Run it yourself on a private network.** Fits when: Only your team uses it over a VPN, two people can look after it, and price, data location or a missing feature is a real reason. Costs: Updates, backups, monitoring and access are your work, every month.
- **Run it yourself, open to the internet.** Fits when: Customers or partners must reach it, or its phone apps cannot use the private network. Costs: Every security hole in it can be tried by anyone. You need fast updates and sign-in with a second factor.

## What most teams do
In our judgement, an ordinary small team pays for hosted tools and runs few or none itself. We found no neutral survey of small teams about this. A government rule and the setup guides of the products show the usual ways. Teams that do run a tool mostly use Docker on one server. You have a reason to look at self-hosting when the price per user jumps, when data must stay with you, or when the supplier ends your plan.

**The examples below:** Paperless-ngx and Vaultwarden are installed in the usual way, with Docker on one server. NixOS is special because its volunteers are experienced administrators, and Python because it is a very large public project.
- UK Government Cloud First policy (guide): "Using Software as a Service (SaaS) should always be considered, particularly for enterprise IT and back office functions." The British government tells its organisations to consider hosted software first for office tools. It was reviewed in 2023 and is a rule for public bodies, not a survey. https://www.gov.uk/guidance/government-cloud-first-policy
- Paperless-ngx documentation, setup (official docs): "For most users, Docker is the best option." A common self-hosted application recommends Docker, and describes installing without it as a way for advanced users. https://raw.githubusercontent.com/paperless-ngx/paperless-ngx/b9f2f33544fb149736eb35244d3c097987d9c540/docs/setup.md
- Docker documentation, port publishing (official docs): "Publishing container ports is insecure by default." The usual tool opens a published port to the outside unless you add the server's own address 127.0.0.1. https://docs.docker.com/engine/network/port-publishing/

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Piwigo, a small company that makes photo library software, with three support agents, 2025:** Their hosted helpdesk cost 60 dollars a month, and a new price model would have made it 150 to 250. They moved to an open-source helpdesk on a rented server. They found no usable export or import, and the only way they saw to bring the old data was a third party for 1,100 dollars. "We host it on an OVH server for less than €5/month, with unlimited agents and no extra fees." **For you:** Test the export before you need it. The 5 euros are only the server; the post does not count hours for updates and backups. The author sells something here: Piwigo sells hosting of its own open-source software and argues for software that customers can leave. It does not sell the helpdesk. https://piwigo.org/blog/2025/04/08/why-we-moved-our-support-from-helpscout-to-freescout/
- **Nikita Popov, a maintainer of the PHP language, 2021:** Somebody pushed two harmful changes to PHP's own code server, which used the ready-made program gitolite. The team moved to GitHub. Later they found that the changes came in by a second, password-based way that the author had not known about. The login system behind it ran very old code, and its user list may have leaked. "our own Git infrastructure was mostly a security liability and complication to the development workflow" **For you:** List every way into a server and who keeps each part up to date. An old helper system can open the door to a well-kept one. https://news-web.php.net/php.internals/113981
- **Pēteris Caune, who runs the monitoring service Healthchecks.io alone, 2026:** Two hosted file stores became slow, so he moved to a simple open-source one on his own server. It is reachable only on a private address, copied every two hours, and copied encrypted to another place each day. It became faster, but costs more than before. He wrote this after only a few weeks. "I would really like to avoid taking up the responsibility of running another non-trivial system." **For you:** Self-hosting can be right for speed and control even when it costs more. Choose the program with the simplest update and backup, not the one with the most features. https://blog.healthchecks.io/2026/04/healthchecks-io-now-uses-self-hosted-object-storage/

Not found: We found no first-hand report of a small company that lost data because the only person who knew a self-hosted tool was away, and none that counts the hours of upkeep over several years.

## Patterns in it
- [Reverse Proxy](patterns/reverse-proxy.md): One entry point that handles HTTPS and passes requests to applications that listen only on the server itself.
- [Containerization](patterns/containerization.md): Packs the application with its libraries, so that several can share a server. Data must be outside the container.
- [OAuth 2.0 / OpenID Connect](patterns/oauth2-oidc.md): Lets people sign in with the company account, so that a leaver loses access in one place. Some free editions leave it out.
- [Database Backup and Restore](patterns/database-backup.md): Copies the data to another account or supplier and proves it with a restore.
- [Secrets Management](patterns/secrets-management.md): Keeps the server login, backup key and domain login where two people can reach them without this server.
- [Bulkhead](patterns/bulkhead.md): Memory, disk and log limits for each application, so that one cannot stop its neighbours.

## Related pages
- [Choose where to run an application: one server, managed platform, Kubernetes or functions](choose-where-to-run-an-application.md)
- [Build and release software through a fast and safe pipeline](build-a-deploy-pipeline.md)
- [Sign users in with single sign-on and keep them signed in safely](login-and-sessions.md)
- [Store secrets outside the code and change them without downtime](store-and-rotate-secrets.md)

## How it fits together
Our summary, not evidence.
1. Write down what data the tool holds, who needs it, and how long it may be down. Get a hosted price for today's size and for three times that.
2. Compare it with your real cost: server, backup storage, a few hours each month, and one bad day a year. If nobody owns those hours, choose hosted.
3. Do not start with email, sign-in, or the password manager that holds the way into your own servers.
4. Check that the project will last: licence, features kept for a paid edition, more than one person who can release, recent releases and security fixes, written upgrade steps. Stars do not show this.
5. Test the way out before the way in. Export ten real records, open them without the application, then load them into an empty copy.
6. Name an owner and a deputy, each with an administrator login. Notices go to a shared address. The deputy does every second update.
7. Decide who can reach it, starting with a private network. The application listens only on 127.0.0.1 behind the reverse proxy, because a port published by Docker is open on all addresses and goes around the ufw firewall.
8. Turn off open registration, change first passwords, require a second factor and protect the administrator page. An extra login page in the proxy can break phone apps, so test them.
9. Keep data on named storage outside the container. Give each application its own database, login, and limits for memory, disk and logs. Keep it off the server that runs your product.
10. Copy database, files, settings and keys every day to another account or supplier. Restore them on another machine before real data goes in. Details are in back-up-and-prove-you-can-restore.
11. Name an exact version, not "latest". Subscribe to releases and security notices. Look every week, and update at once when a hole can be used without a login.
12. For each update: read the notes, back up, try a major version on a restored copy, update, log in and open an old record. An update often changes the database, so going back means restoring the backup, not only starting the old version.
13. Watch from outside this server. Alarm on the page, certificate end, free disk, age of the last good backup, and a waiting security update. A page that answers does not prove that jobs, email or backups run.
14. Decide again once a year. Move when updates are skipped, the project goes quiet, or no deputy is left. Then delete the old system and its open address.

## What must stay true
- **Two people can log in, update and restore without asking each other.** One person is on holiday when the disk fills, and nobody else sees the message.
- **The way back in does not depend on the thing that is broken.** The server password and the backup key are only in the password manager that ran on that server.
- **Important records can be read without the application and without the server.** A backup exists, but it needs an old version of a program that nobody can install any more.
- **Removing and starting the container again loses nothing.** Data was written inside the container. A restart keeps it, so all looks well, and the next update deletes it.
- **A protection counts only after it has blocked a test.** A login blocker has a mistake, writes one line in a log, and protects nothing.

## Tests worth having
- **The owner is away:** The deputy, with only the written steps, updates the application and restores yesterday's backup on an empty machine, while the old server is off. Expect: Both work, the logins and backup key are at hand, and old records open.
- **Remove and start again:** On a test copy, delete the container and create it again from the settings file. Expect: Records, uploaded files and logins are still there.
- **Look from outside:** From another network, over IPv4 and IPv6, scan the server's ports and enter ten wrong passwords. Expect: Only the planned ports answer, and the block really happens.
- **Failed update:** On a copy, stop an update in the middle of its database change, then go back. Expect: The backup from before the update restores the old version within the accepted time.

## NixOS/infra
The server settings of the NixOS project, run by volunteers. Besides its build machines it hosts ready-made tools, among them Vaultwarden and a chat server. License: MIT.

**Chose:** Self-hosting. Its hosted chat plan was ended by the supplier, and the new one would have cost at least 100 dollars a month.

**Limits of this example:** Its administrators are experienced. The settings show no address limit for the password server. We found no record of a restore test. We read the settings and did not run them.

**Code and documents:**
- Registration is off, the application listens on 127.0.0.1 behind a proxy with HTTPS, and its backup folder is part of the shared backup. https://github.com/NixOS/infra/blob/9591a56b7d96/non-critical-infra/modules/vaultwarden.nix#L7-L51
- Daily encrypted copies go to another machine. Seven daily, four weekly and three monthly ones are kept. https://github.com/NixOS/infra/blob/9591a56b7d96/modules/backup.nix#L162-L188

**What the authors wrote** (the part after the quote is our reading):
- 2024-01-06 (issue): "the default is the data gets deleted" The supplier planned to delete the data 11 days later, and the notices had reached one person, who also held a backup. The date was later moved by a month. The team preferred its own server to the new plan and finished the setup in May 2024. https://github.com/NixOS/infra/issues/325
- 2025-10-18 (issue, comment): "skipped, because of wrong configuration" The rule against password guessing on the password server was not running, because of one wrong character. An outside reader found it. We do not know for how long it was off. https://github.com/NixOS/infra/issues/871#issuecomment-3418688421

## dani-garcia/vaultwarden
Vaultwarden, a small password server for teams and families that works with the Bitwarden apps. It is not made by Bitwarden. License: AGPL-3.0.

**Chose:** Made for self-hosting. It has no hosted service of its own.

**Limits of this example:** The apps come from another company and update themselves, so the server must follow. A successful built-in backup covers only the SQLite database. Attached files, keys and a copy elsewhere are your work. We read the code and did not run it.

**Code and documents:**
- Vault contents are encrypted before they reach the server, but whoever controls the server can change the web page that asks for the password. https://github.com/dani-garcia/vaultwarden/blob/113e7addf507/THREAT_MODEL.md#L13-L23
- The program refuses to start in a container without lasting storage. https://github.com/dani-garcia/vaultwarden/blob/113e7addf507/src/main.rs#L469-L482
- The backup file is written into the folder of the live database, and other databases are refused. https://github.com/dani-garcia/vaultwarden/blob/113e7addf507/src/db/mod.rs#L511-L526

**What the authors wrote** (the part after the quote is our reading):
- 2026-08-20 (issue): "Bitwarden clients since version 2026.8.0 fails" After an app update, several users could not see their passwords. One said that the browser extension had updated by itself. Server release 1.37.2 fixed it two days later. https://github.com/dani-garcia/vaultwarden/issues/7607

## paperless-ngx/paperless-ngx
Paperless-ngx, an archive for scanned papers such as invoices and tax records. License: GPL-3.0.

**Chose:** Self-hosting with Docker Compose, and an export that keeps the documents as ordinary files.

**Limits of this example:** Its standard files use the "latest" version, although a release series can be named. We read the documents and did not run it.

**Code and documents:**
- This is the third project of its line. A team continued it. https://github.com/paperless-ngx/paperless-ngx/blob/b9f2f33544fb/README.md#L22
- The project itself warns that anyone with access to the server can read everything. https://github.com/paperless-ngx/paperless-ngx/blob/b9f2f33544fb/README.md#L98
- An export goes back only into the same version, so the version belongs to the backup. https://github.com/paperless-ngx/paperless-ngx/blob/b9f2f33544fb/docs/administration.md#L24-L28
- Documents and their descriptions are exported as files. Our reading is that people can still open them without the application. https://github.com/paperless-ngx/paperless-ngx/blob/b9f2f33544fb/docs/administration.md#L309-L311

**What the authors wrote** (the part after the quote is our reading):
- 2023-09-02 (issue, comment): "You will need to start from your previous version, import, then upgrade in place." A user had only an export that was a year old, and installed the new version. The first attempt at the longer way failed too. https://github.com/paperless-ngx/paperless-ngx/issues/4115#issuecomment-1703964568

## python/peps
The decision records of the Python language. Two of them cover the move of its bug tracker, which ran on the ready-made open-source program Roundup. License: Public domain.

**Chose:** The opposite: from its own server to a hosted service, GitHub Issues.

**Limits of this example:** Its code was already on GitHub, which made the move more attractive. No hours were measured. Accepted in 2019, the move was made in April 2022.

**Code and documents:**
- Few people could look after the tracker. The record also lists the time saved by not running it. https://github.com/python/peps/blob/d4e9da7d3c24/peps/pep-0581.rst#L86-L98
- Dependence on one supplier is named as a cost, and the hosted data is copied every day. https://github.com/python/peps/blob/d4e9da7d3c24/peps/pep-0581.rst#L171-L183

**What the authors wrote** (the part after the quote is our reading):
- 2019-06-27 (pull request, merged): "clarify the downsides of GitHub" The record was corrected after the decision, to describe the costs of the hosted service more clearly. https://github.com/python/peps/pull/1114

## Lessons
- Both ways need an export, a deputy and a shared address for notices. At NixOS, the notice that hosted data would be deleted had reached one person.
- Choose hosted when few people can look after the tool and it is not your product. Python did.
- For sensitive data, ask what a person with access to the server can read. For Paperless-ngx it is everything. For Vaultwarden it is less, but the server must still be trusted.
- Apps update by themselves. A server that is never updated breaks one day without any change on your side.
- Store the version number and the installation file with each backup. Once a year, also save the most important records as PDF or CSV, encrypted.
- For the server itself see choose-where-to-run-an-application, for libraries adopt-a-framework-or-library, and for keys store-and-rotate-secrets.

## What this does not show
No example measures the hours of upkeep or shows a full restore. The advice on hours, a deputy, private networks, limits, weekly checks, update tests, readable copies and the password manager is ours. The examples are public projects, not small companies; the reports come closer. Laws about personal data and contracts are not covered.

Links checked on 2026-12-24. No person has reviewed this page yet.

Online: https://glak.dev/architectures/run-ready-made-software-on-your-own-server/
