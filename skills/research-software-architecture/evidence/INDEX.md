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
- [Let other people extend your product without breaking it](extend-a-product-with-plugins.md): plugin system; extensions; let customers add code

## Changing old code
- [Replace a legacy module without a big-bang switch](replace-a-legacy-module-gradually.md): rewrite or refactor; big-bang rewrite; strangler; compare old and new; migrate callers

## APIs and other systems
- [Change a public API without breaking the programs that use it](change-a-public-api-without-breaking-clients.md): API versioning; breaking change; deprecate a field or endpoint
- [Let clients page through a large, changing list](paginate-large-lists.md): pagination; cursor or offset; infinite scroll; duplicates or gaps between pages
- [Accept webhooks from another company without losing, faking or repeating them](receive-webhooks-safely.md): incoming webhooks; signature check; same webhook twice
- [Send webhooks to customers' servers reliably and safely](send-webhooks-reliably.md): outgoing webhooks; notify customers' servers; retries to customers
- [Rate-limit a public API](rate-limit-a-public-api.md): rate limiting; quota; abuse; too many requests; status 429

## Background work and events
- [Run background jobs with retries](background-jobs-with-retries.md): job queue; Celery; Sidekiq; worker; database as a queue; retry failed jobs
- [Run a scheduled job once when several servers are up](scheduled-jobs-across-servers.md): cron; nightly job; job runs twice; missed run; several servers
- [Run a long workflow that survives crashes](long-running-workflow-that-survives-crashes.md): Temporal; saga; durable workflow; multi-step process; resume after a crash; split activities
- [Take a payment or order and reliably tell other services](pay-and-notify.md): payment; order; event lost after commit; outbox; dual write; idempotency key
- [Take in a stream of events and count each one once, even after crashes and resends](ingest-events-without-double-counting.md): event stream; Kafka; exactly once; analytics events; duplicates
- [Tell people about events without flooding them](notify-people-without-flooding-them.md): notifications; email digest; too many emails; alert fatigue
- [Keep parallel jobs, their data and their costs apart](keep-parallel-jobs-and-their-costs-apart.md): data of one customer in another's result; shared state in async code; race between requests; cost per job is wrong

## Data and storage
- [Keep all data in one relational database, or move some of it to a different kind of store](choose-where-to-store-data.md): which database; Postgres or Mongo; add Redis or Elasticsearch; relational or document
- [Change a live database schema without stopping the application](zero-downtime-schema-change.md): migration on a live database; rename a column; locks during deploy
- [Fill or copy a large live table safely](backfill-a-large-table.md): fill a new column; copy millions of rows; long migration
- [Cache expensive reads without leaving stale data behind after a write](cache-with-safe-invalidation.md): cache; stale data; Redis cache; invalidation; cache stampede
- [Read from database replicas without hiding a user's own changes](read-replicas-without-stale-reads.md): read replica; user does not see own change; replication lag
- [Split data across servers and move it safely](shard-and-rebalance.md): sharding; partitioning; database too big for one server
- [Keep a search index in step with the database without losing or reversing changes](keep-search-in-sync-with-the-database.md): Elasticsearch out of date; search index sync; reindex
- [Let users upload large files straight to object storage](upload-large-files-directly-to-storage.md): file upload; S3; presigned URL; store files
- [Import a large file from a user in the background and report the bad rows](import-a-large-file-from-a-user.md): CSV import; Excel upload; bad rows; bulk import
- [Delete everything about a user or customer, in every store, and be able to show it](delete-a-users-data-completely.md): GDPR; delete account; right to be forgotten; personal data

## Security and customers
- [Sign users in with single sign-on and keep them signed in safely](login-and-sessions.md): login; SSO; OAuth; JWT or session; log out everywhere
- [Control what each user can do with roles](role-based-permissions.md): roles; permissions; who may do what; access control; admin rights
- [Keep each customer's data separate in one shared application](isolate-customer-data.md): multi-tenant; tenant isolation; one customer sees another's data; row-level security

## Language models and agents
- [Generate and deliver scheduled reports written by an LLM](write-scheduled-reports-with-an-llm.md): LLM report pipeline; reports service; generated newsletter or digest; wrong numbers in generated text
- [Answer questions from your own documents, with sources](answer-questions-from-your-documents.md): RAG; chat with documents; vector search; cite sources
- [Let an AI agent run commands and change files without losing control](let-an-ai-agent-use-tools-safely.md): agent tools; sandbox; approval; prompt injection; agent runs commands

## Frontend and mobile
- [Show changes in open browser tabs at once, without gaps after a lost connection](push-live-updates-to-browsers.md): websocket; server-sent events; live updates; real time
- [Let several people edit the same document at the same time](edit-one-document-together.md): collaborative editing; CRDT; Google Docs style; merge edits

## Running it reliably
- [Survive a failing dependency](survive-a-failing-dependency.md): service we call is slow or down; circuit breaker; timeout; retry storm; fallback
- [Shed load under pressure](shed-load-under-pressure.md): overload; traffic spike; too many requests at once; backpressure
- [Restart without dropping requests](restart-without-dropping-requests.md): graceful shutdown; deploy drops requests; rolling restart
- [Trace a request across services](trace-a-request-across-services.md): logging; tracing; observability; correlation id; find where it failed
- [Elect one leader among several servers](elect-one-leader.md): only one server may do this; distributed lock; split brain
- [Keep a running system matching its declared state](reconcile-desired-state.md): controller; operator; keep things in sync with configuration; drift

## Release and hosting
- [Roll out features gradually](roll-out-features-gradually.md): feature flag; canary; rollback; dark launch
