# Index: from a question to a page

Each line is a page with real projects, followed by the ways people ask for it. Match the meaning, not the word. Open one to three pages, not all.

- Every page lists its patterns. A pattern card in `patterns/` names alternatives and the other pages that use the pattern.
- You know a pattern or a technical word: search `PATTERNS.md`.
- You know a project: search for its name, such as `grep -l sentry *.md`.

## Structure of the code
- [Split a service into several, or keep one with clear parts](split-or-keep-one-service.md): microservices or monolith; should we split this service; distributed monolith; merge services back
- [Decide which part of the code may use which other part](limit-what-parts-may-import.md): spaghetti imports; circular dependency; module boundaries; modular monolith; everything depends on everything
- [Let parts of one application call each other directly, or through events](direct-calls-or-events.md): event bus; call another module directly; decouple modules; publish an event inside the app
- [Keep related projects in one repository, or in several](one-repository-or-several.md): monorepo or polyrepo; share code between projects; one repo per service
- [Put business logic in controllers, services, models or the database](where-business-logic-lives.md): fat controller; fat model; service layer; logic in views or the database; where do I put this code
- [Merge duplicated code or leave the copies](merge-or-keep-duplicated-code.md): duplicate code; DRY; copy-paste; shared library between services; wrong abstraction
- [Let other people extend your product without breaking it](extend-a-product-with-plugins.md): plugin system; extensions; let customers add code
- [Share one database, or let each part own its data](share-a-database-or-own-the-data.md): two services use the same tables; one database for all services; database per service; who owns this table; join across services

## Changing old code
- [Add a feature to messy code, or split a huge file, without breaking it](add-a-feature-to-messy-code.md): split a huge function; class or file; god object; refactor safely; messy code; long function
- [Add tests to code that nobody understands before changing it](add-tests-to-code-nobody-understands.md): legacy code without tests; golden tests; characterization tests; afraid to change it
- [Replace a legacy module without a big-bang switch](replace-a-legacy-module-gradually.md): rewrite or refactor; big-bang rewrite; strangler; compare old and new; migrate callers
- [Adopt a language, framework or library, or write it yourself](adopt-a-framework-or-library.md): which framework; which language; build or buy; add a dependency; is this library a good choice
- [Upgrade a major framework version or replace a dead dependency](upgrade-a-framework-or-replace-a-dependency.md): major version upgrade; deprecated or dead library; outdated dependencies
- [Break a circular dependency between modules or services](break-a-circular-dependency.md): circular import; import cycle; two modules need each other; cyclic dependency
- [Split a huge file, class or function](split-a-huge-file-or-function.md): god class; 5000 line file; very long function; how do I cut this up; huge component
- [Remove code, jobs, endpoints and columns that look unused](remove-code-that-looks-unused.md): dead code; can I delete this; is this still used; unused endpoint or column; clean up old flags
- [Replace a pile of conditions or business rules](replace-a-pile-of-conditions.md): long if else; giant switch; nested conditions; business rules everywhere; rule engine; strategy pattern
- [Add types, a linter or strict checks to an old codebase step by step](add-types-or-strict-checks-gradually.md): migrate to TypeScript; add type hints; turn on strict mode; thousands of lint errors
- [Handle errors the same way in the whole application](handle-errors-consistently.md): try catch everywhere; swallowed exceptions; error handling; error codes; exceptions or result type; user sees a stack trace

## APIs and other systems
- [Choose an API style: REST, GraphQL, gRPC or messages](choose-an-api-style.md): REST or GraphQL or gRPC; API for mobile and web; internal API
- [Change a public API without breaking the programs that use it](change-a-public-api-without-breaking-clients.md): API versioning; breaking change; deprecate a field or endpoint
- [Let clients page through a large, changing list](paginate-large-lists.md): pagination; cursor or offset; infinite scroll; duplicates or gaps between pages
- [Check input and data from outside systems](validate-input-at-the-edges.md): validation; bad data from a partner; parse into types; schema check
- [Keep an outside API from leaking into the code](wrap-a-third-party-api.md): adapter; vendor lock-in; switch provider; SDK used everywhere
- [Accept webhooks from another company without losing, faking or repeating them](receive-webhooks-safely.md): incoming webhooks; signature check; same webhook twice
- [Send webhooks to customers' servers reliably and safely](send-webhooks-reliably.md): outgoing webhooks; notify customers' servers; retries to customers
- [Keep a copy of your data in another team's or company's system up to date](keep-a-copy-in-another-system-up-to-date.md): send only changed records; sync data to a partner; we resend everything every time; full resync; their copy is out of date; they answered 200 but the record is missing; compress messages
- [Rate-limit a public API](rate-limit-a-public-api.md): rate limiting; quota; abuse; too many requests; status 429
- [Keep a growing HTTP API consistent](keep-an-api-consistent.md): every endpoint looks different; API guidelines; error format; naming; OpenAPI; filter and sort parameters
- [Put nothing, a proxy, an API gateway or a backend per frontend between clients and services](choose-an-api-gateway-or-a-backend-per-frontend.md): API gateway; BFF; reverse proxy; one entry point; mobile and web need different data
- [Make a request safe to repeat](make-a-request-safe-to-repeat.md): idempotency key; pressed the button twice; double submit; charged twice; job ran twice; retry created a duplicate

## Background work and events
- [Run background jobs with retries](background-jobs-with-retries.md): job queue; Celery; Sidekiq; worker; database as a queue; retry failed jobs
- [Run a scheduled job once when several servers are up](scheduled-jobs-across-servers.md): cron; nightly job; job runs twice; missed run; several servers
- [Run a long workflow that survives crashes](long-running-workflow-that-survives-crashes.md): Temporal; saga; durable workflow; multi-step process; resume after a crash; split activities
- [Take a payment or order and reliably tell other services](pay-and-notify.md): payment; order; event lost after commit; outbox; dual write; idempotency key
- [Take in a stream of events and count each one once, even after crashes and resends](ingest-events-without-double-counting.md): event stream; Kafka; exactly once; analytics events; duplicates
- [Absorb a flood of messages without losing any or blocking normal work](absorb-a-flood-of-messages.md): queue is full; messages are dropped; import blocks all other jobs; replay a million events; backlog or lag keeps growing; how many workers; autoscaling workers
- [Know when an item that passes through several services is finished](know-when-an-item-is-finished-across-services.md): stuck in processing; are all parallel steps done; two places show different totals; item never gets a result; worker looks healthy but does nothing; processing status
- [Tell people about events without flooding them](notify-people-without-flooding-them.md): notifications; email digest; too many emails; alert fatigue
- [Keep parallel jobs, their data and their costs apart](keep-parallel-jobs-and-their-costs-apart.md): data of one customer in another's result; shared state in async code; race between requests; cost per job is wrong
- [Measure what each item, request or customer costs](measure-what-each-item-or-customer-costs.md): cost per request; cost per customer; track OpenAI spend; our cost numbers do not match the invoice; two workers paid for the same call

## Data and storage
- [Keep all data in one relational database, or move some of it to a different kind of store](choose-where-to-store-data.md): which database; Postgres or Mongo; add Redis or Elasticsearch; relational or document
- [Change a live database schema without stopping the application](zero-downtime-schema-change.md): migration on a live database; rename a column; locks during deploy
- [Fill or copy a large live table safely](backfill-a-large-table.md): fill a new column; copy millions of rows; long migration
- [Find out why a page or query is slow and cut database calls](find-and-fix-slow-queries.md): slow page; slow query; N+1; missing index; too many database calls; make it fast
- [Cache expensive reads without leaving stale data behind after a write](cache-with-safe-invalidation.md): cache; stale data; Redis cache; invalidation; cache stampede
- [Stop two users from booking the same thing or overwriting each other's changes](prevent-double-booking-and-lost-edits.md): race condition; two users edit the same record; overselling; reservation; optimistic locking; lost update
- [Read from database replicas without hiding a user's own changes](read-replicas-without-stale-reads.md): read replica; user does not see own change; replication lag
- [Split data across servers and move it safely](shard-and-rebalance.md): sharding; partitioning; database too big for one server
- [Keep a search index in step with the database without losing or reversing changes](keep-search-in-sync-with-the-database.md): Elasticsearch out of date; search index sync; reindex
- [Let users upload large files straight to object storage](upload-large-files-directly-to-storage.md): file upload; S3; presigned URL; store files
- [Import a large file from a user in the background and report the bad rows](import-a-large-file-from-a-user.md): CSV import; Excel upload; bad rows; bulk import
- [Choose how application data reaches a warehouse for reports](move-app-data-to-a-warehouse.md): reporting database; ETL; BigQuery or Snowflake; change data capture; analytics slows the app
- [Delete everything about a user or customer, in every store, and be able to show it](delete-a-users-data-completely.md): GDPR; delete account; right to be forgotten; personal data
- [Choose ids for records](choose-record-ids.md): UUID or integer; auto increment; public id; guessable ids; ULID; UUIDv7; primary key
- [Show who changed what, and undo it](show-who-changed-what-and-undo-it.md): audit log; change history; who edited this; undo; restore an old version; auditor
- [Build pipeline steps that can run again and fill in past days](build-pipeline-steps-that-can-run-again.md): ETL; rerun a failed day; backfill; Airflow; dbt; data pipeline; late data
- [Handle bad records and source data that changes](handle-bad-records-and-changed-source-data.md): invalid rows; a column disappeared; schema drift; data contract; data quality; pipeline stopped by one record
- [Show reports and dashboards without slowing the live application](reports-without-slowing-the-live-app.md): slow dashboard; analytics on the production database; materialized view; reporting database; numbers do not match

## Security and customers
- [Sign users in with single sign-on and keep them signed in safely](login-and-sessions.md): login; SSO; OAuth; JWT or session; log out everywhere
- [Control what each user can do with roles](role-based-permissions.md): roles; permissions; who may do what; access control; admin rights
- [Let support see what a customer sees](let-support-see-what-a-customer-sees.md): log in as a customer; impersonate a user; view as; support asks for the password; admin opens a customer account
- [Keep each customer's data separate in one shared application](isolate-customer-data.md): multi-tenant; tenant isolation; one customer sees another's data; row-level security
- [Store secrets outside the code and change them without downtime](store-and-rotate-secrets.md): API keys; .env; leaked key; vault; rotate credentials
- [Sell in more countries, currencies and languages](sell-in-more-countries.md): internationalization; i18n; translations; several currencies; tax rules; time zones; new market

## Language models and agents
- [Connect an application to a language model and keep the model replaceable](connect-an-app-to-language-models.md): add AI to the app; OpenAI or Anthropic API; switch model; LLM gateway; prompt management; token cost
- [Generate and deliver scheduled reports written by an LLM](write-scheduled-reports-with-an-llm.md): LLM report pipeline; reports service; generated newsletter or digest; wrong numbers in generated text
- [Answer questions from your own documents, with sources](answer-questions-from-your-documents.md): RAG; chat with documents; vector search; cite sources
- [Let an AI agent run commands and change files without losing control](let-an-ai-agent-use-tools-safely.md): agent tools; sandbox; approval; prompt injection; agent runs commands
- [Give an AI agent your knowledge or tools](give-an-ai-agent-knowledge-and-tools.md): MCP server or skill; AGENTS.md or CLAUDE.md; Claude Code plugin; the agent does not use my skill; give the agent our internal docs; share prompts and skills with the team
- [Get data in a fixed form from a language model, and trust only what was checked](get-reliable-structured-output-from-a-model.md): model returns broken JSON; structured output; JSON schema; parse the answer
- [Find out whether a prompt or model change makes the answers better](test-the-quality-of-model-answers.md): evals; LLM as judge; prompt regression; did the new prompt make it worse; measure answer quality
- [Build a dataset for training or fine-tuning a model, and know when it is good enough](build-a-dataset-for-training-a-model.md): fine-tuning data; train and test split; data leak between splits; label or generate training data; clean the dataset; dataset versions
- [Keep hidden instructions in outside text from causing harm or leaking data](limit-prompt-injection-and-data-leaks.md): prompt injection; jailbreak; model leaks data; untrusted text in the prompt
- [Choose a ready-made model, adapt an open one, or train your own](choose-a-model-or-train-your-own.md): which model should I use; API or open model; fine-tune or prompt; train my own classifier; do I need AI for this; may I use this model commercially; compare model prices; the model is being retired; keep data private
- [Run models on your own or rented GPUs](run-models-on-your-own-gpus.md): self-host an LLM; vLLM out of memory; GPU cold start; scale to zero; spot GPU and checkpoints; batch inference; GPU sits idle; rent or buy GPUs; cost per token; limit GPU use per customer

## Frontend and mobile
- [Build a single-page app, render pages on a server, or build static pages](choose-where-pages-are-rendered.md): SPA or SSR; Next.js; static site; SEO
- [Choose where frontend state lives, and whether you need a state library](choose-where-frontend-state-lives.md): Redux; state management; React Query; global store; props drilling
- [Make a web application load faster and keep it fast](cut-load-time-and-bundle-size.md): slow website; large bundle; Core Web Vitals; code splitting
- [Show changes in open browser tabs at once, without gaps after a lost connection](push-live-updates-to-browsers.md): websocket; server-sent events; live updates; real time
- [Let several people edit the same document at the same time](edit-one-document-together.md): collaborative editing; CRDT; Google Docs style; merge edits
- [Structure a mobile app: modules, state, offline data and shared code](structure-a-mobile-app.md): Android or iOS architecture; MVVM; offline in the app; share code between platforms
- [Run background work in a desktop app](run-a-background-process-in-a-desktop-app.md): Mac or Windows app uses too much memory; tray or menu bar app; daemon or helper process; runs only while needed; allow only one instance; unload the model when idle
- [Keep an application usable without a connection and send the changes later](work-offline-and-sync-later.md): offline mode; sync conflicts; no connection; local first; PWA
- [Animate a web page without slowing it down](animate-a-web-page-without-slowing-it.md): animated background; ASCII art animation; hover effect; scroll animation; CSS or canvas or WebGL; animation is choppy; reduced motion; particles; Lottie; page gets slow or drains the battery
- [Show a 3D scene in a web page and keep it light](show-a-3d-scene-in-a-web-page.md): three.js scene is slow; 3D model on a website; WebGL performance; too many draw calls; product viewer or configurator; 3D scene drains the battery; instancing or merged geometry; make a 3D visualization lightweight; 3D page crashes on phones; react three fiber performance

## Audio, images, video and games
- [Talk with a voice assistant in real time](talk-with-a-voice-assistant-in-real-time.md): voice agent; voice bot; talk to AI; phone call assistant; speech to speech; interrupt the assistant; turn detection; voice answer takes too long
- [Translate and dub video or audio](translate-and-dub-video-or-audio.md): dub a video; AI dubbing; translate a video; voice-over; clone a voice; translate subtitles; automatic subtitles; transcribe and translate; speech does not fit the time
- [Convert uploaded videos and deliver them](convert-and-deliver-video.md): users upload videos; transcode with ffmpeg; HLS streaming; several video qualities; video thumbnails; ffmpeg job is stuck; GPU video encoding; private video links; video service or build it
- [Choose how to organise the code of a game](structure-a-game.md): game architecture; Godot or Unity or own engine; ECS or objects; scenes and nodes; game loop; fixed time step; old saves break; modding; test game logic without graphics; items in data files
- [Keep players in sync in a multiplayer game](keep-players-in-sync.md): multiplayer game; netcode; authoritative server; client prediction; rubber banding; lockstep; desync; rollback; reconnect or join late; stop cheating; matchmaking; turn-based multiplayer

## Testing
- [Choose a mix of unit, integration and end-to-end tests, and keep it stable and fast](choose-a-mix-of-tests.md): unit or integration or end-to-end; flaky tests; slow test suite; test coverage
- [Test code that needs a database or an outside service](test-code-that-needs-a-database-or-service.md): mock the database; test containers; fakes; recorded responses; hard to test

## Running it reliably
- [Survive a failing dependency](survive-a-failing-dependency.md): service we call is slow or down; circuit breaker; timeout; retry storm; fallback
- [Shed load under pressure](shed-load-under-pressure.md): overload; traffic spike; too many requests at once; backpressure
- [Restart without dropping requests](restart-without-dropping-requests.md): graceful shutdown; deploy drops requests; rolling restart
- [Trace a request across services](trace-a-request-across-services.md): logging; tracing; observability; correlation id; find where it failed
- [Elect one leader among several servers](elect-one-leader.md): only one server may do this; distributed lock; split brain
- [Keep a running system matching its declared state](reconcile-desired-state.md): controller; operator; keep things in sync with configuration; drift
- [Decide what to log, measure and raise an alarm for](decide-what-to-log-measure-and-alert-on.md): logging; monitoring; metrics; alerts; too many alarms; SLO; on call
- [Back up data and prove that you can restore it](back-up-and-prove-you-can-restore.md): backup; restore test; disaster recovery; someone deleted the table; RPO and RTO; ransomware

## Release and hosting
- [Choose where to run an application: one server, managed platform, Kubernetes or functions](choose-where-to-run-an-application.md): Kubernetes or a server; serverless; PaaS; hosting; containers
- [Use a hosted service, or run ready-made open-source software on your own server](run-ready-made-software-on-your-own-server.md): self-hosted or cloud service; host it ourselves; open-source alternative; run a wiki or chat ourselves; SaaS is too expensive
- [Build and release software through a fast and safe pipeline](build-a-deploy-pipeline.md): CI/CD; GitHub Actions; slow build; automate deployment; supply chain
- [Roll out features gradually](roll-out-features-gradually.md): feature flag; canary; rollback; dark launch
- [Manage settings for development, test and production](manage-configuration-across-environments.md): settings; environment variables; staging differs from production
- [Organize infrastructure code for several environments](organize-infrastructure-code.md): Terraform; Pulumi; state file; environments; modules; drift; infrastructure as code
