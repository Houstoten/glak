# Decide what to log, measure and raise an alarm for

Notice that users have a problem before they have to tell you, find the cause quickly, and wake a person only when that person can do something about it. Do this without storing secrets, collecting personal data nobody needs, or paying more for monitoring than for the application.

## In short

**Usual way:** Most teams start with logs and a few numbers from the hosting platform, and add an error tracking service. In one survey nearly all had metrics and most had logs, while little more than half used traces. The common written advice is a small set of numbers for each service and alarms on what users feel. That error tracking belongs to the usual start is our judgement. You need more when problems pass the existing alarms unseen.

**Simpler option:** Write one structured log line for each request and each background job to standard output, and let the hosting platform store it for some weeks. Use an error tracking service that groups equal errors. Let a check from outside open the most important page every minute. Raise three or four alarms: the outside check fails, too many requests fail, requests are too slow, and the oldest waiting job is too old. You need more when a problem was not seen by these alarms, when several teams share the system, or when one request passes through several services.

**Too much when:** It is a prototype or an internal tool that may be broken until tomorrow. Error reports by email and the platform's own log view are enough. You already have the signals and want to follow one request through several services. See trace-a-request-across-services. To design messages for customers, see notify-people-without-flooding-them.

**Traps:**
- **A failure that users feel raises an alarm even if its cause is new.** Without numbers for user actions taken from structured-logging or metrics, every server looks healthy while the login page returns an error.
- **All lines of one request or job can be found with one id.** Without correlation-id-propagation, a person compares times by hand among thousands of mixed lines.
- **Secrets never reach logs, numbers, traces or error reports.** Without central hiding of fields in structured-logging, everybody with access to the logs can use a customer's session.
- **Every page asks a person to do something now.** Without an owner and a rule for removing alarms, people switch the sound off, and the one important page is missed.

**Try first:** In a test environment, make the payment or search return errors, but leave the server healthy. Expect: An alarm arrives within the promised minutes and names the action, not only a server.

**Sources:**
- Site Reliability Engineering, chapter on monitoring distributed systems: "The four golden signals of monitoring are latency, traffic, errors, and saturation." https://sre.google/sre-book/monitoring-distributed-systems/
- GitLab, a platform for source code, 2017: An engineer deleted the main database by mistake, and the daily backups were missing. The backup job had been failing with an error. Its warning emails were rejected by the mail server, so nobody saw them. https://about.gitlab.com/blog/2017/02/10/postmortem-of-database-outage-of-january-31/
- rust-lang/crates.io: One page tells developers what each log level means and what must never be logged. https://github.com/rust-lang/crates.io/blob/40f9c00b5b47/docs/LOGGING.md#L57-L82
- alphagov/govuk-helm-charts: A page is sent when more than 10 percent of answers are errors for 10 minutes, and only if there is more than one request per second. https://github.com/alphagov/govuk-helm-charts/blob/d712328f5323/charts/monitoring-config/rules/router.yaml#L24-L37
- pypi/warehouse: The request id is set once at the start, and every log line written during the request then carries it. https://github.com/pypi/warehouse/blob/7dc151045aed/warehouse/logging.py#L73-L90

## Fits when
- Real users depend on the application, and problems are found by accident or by complaints.
- There are logs and charts, but during a problem nobody can answer which users, which action and since when.
- Alarms arrive so often that people ignore them.

## Too much when
- It is a prototype or an internal tool that may be broken until tomorrow. Error reports by email and the platform's own log view are enough.
- You already have the signals and want to follow one request through several services. See trace-a-request-across-services. To design messages for customers, see notify-people-without-flooding-them.

## Simpler option
Write one structured log line for each request and each background job to standard output, and let the hosting platform store it for some weeks. Use an error tracking service that groups equal errors. Let a check from outside open the most important page every minute. Raise three or four alarms: the outside check fails, too many requests fail, requests are too slow, and the oldest waiting job is too old. You need more when a problem was not seen by these alarms, when several teams share the system, or when one request passes through several services.

## What most teams do
Most teams start with logs and a few numbers from the hosting platform, and add an error tracking service. In one survey nearly all had metrics and most had logs, while little more than half used traces. The common written advice is a small set of numbers for each service and alarms on what users feel. That error tracking belongs to the usual start is our judgement. You need more when problems pass the existing alarms unseen.

**The examples below:** crates.io and PyPI are single web applications with structured logs, as many teams have. GOV.UK is special, because many teams share one large set of tested alarm rules.
- Site Reliability Engineering, chapter on monitoring distributed systems (guide): "The four golden signals of monitoring are latency, traffic, errors, and saturation." A widely used book from Google names the small set of numbers to start with. Saturation means how full a limited resource is. https://sre.google/sre-book/monitoring-distributed-systems/
- Prometheus documentation, alerting practices (official docs): "keep alerting simple, alert on symptoms, have good consoles to allow pinpointing causes, and avoid having pages where there is nothing to do." A widely used monitoring tool recommends few alarms, based on what users feel. https://prometheus.io/docs/practices/alerting/
- Grafana Labs observability survey 2025 (survey): "Traces are growing in popularity, with more than half (57%) of organizations including them in their stacks" In 2025, 95 percent of the answers named metrics, 87 percent logs and 57 percent traces. A seller of monitoring ran the survey, so its readers are probably more advanced than an average team. https://grafana.com/observability-survey/2025/

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **GitLab, a platform for source code, 2017:** An engineer deleted the main database by mistake, and the daily backups were missing. The backup job had been failing with an error. Its warning emails were rejected by the mail server, so nobody saw them. "This means we were never aware of the backups failing, until it was too late." **For you:** Watch for the success of important jobs, not only for error messages. Raise an alarm when the last good backup is too old, and test that the message reaches a person. https://about.gitlab.com/blog/2017/02/10/postmortem-of-database-outage-of-january-31/
- **GitLab, a platform for source code, with its own on-call engineers, 2022:** One broken service sent the person on call 11 messages in 5 minutes, and a large outage sent more than 50. They grouped alarms by service and silenced a service when something it depends on is already failing. After a month they saw fewer messages. "we went from 11 pages to 1 page!" **For you:** Group alarms by service early; this is a setting in common tools. A map of which service depends on which is only worth it when you run many services. https://about.gitlab.com/blog/reducing-pager-fatigue-and-improving-on-call-life/

Not found: No first-hand report was found from a small team that removed most of its alarms and gives numbers. The results were guides by sellers of alarm tools.

## Patterns in it
- [Structured Logging](patterns/structured-logging.md): Writes each event with named fields such as route, status, duration and version, so that you can filter and count, not only read.
- [Correlation ID Propagation](patterns/correlation-id-propagation.md): Gives every request and job an id and puts it in each log line, so that all lines of one failure can be found together.
- [Metrics Collection](patterns/metrics-collection.md): Records numbers at short intervals, such as requests, failures and time needed. Charts and alarms use them.
- [Centralized Logging](patterns/centralized-logging.md): Sends the logs of all processes to one place that can be searched, with a storage time and limited access.
- [SLO-Based Alerting](patterns/slo-based-alerting.md) (optional): Agrees with the product owner how many failures are acceptable, and pages only when they are used up too fast.
- [Health Check](patterns/health-check.md) (optional): Tells the platform whether an instance can take traffic. It does not show that users succeed, so also check a real action from outside.
- [OpenTelemetry Instrumentation](patterns/opentelemetry.md) (optional): Gives common names and one way to send logs, numbers and traces, so that changing the monitoring service does not mean changing all the code.
- [Distributed Tracing](patterns/distributed-tracing.md) (optional): Shows where the time went when a request passes through several services or many database calls.
- [Trace Sampling](patterns/trace-sampling.md) (optional): Keeps only some of the traces to limit the cost. Counts and alarms must come from numbers that include every request.
- [Audit Log](patterns/audit-log.md) (optional): Records who did what in the product, for customers and investigations. It has its own rules for access and storage time and must not be lost, unlike ordinary logs.

## Related pages
- [Trace a request across services](trace-a-request-across-services.md)
- [Roll out features gradually](roll-out-features-gradually.md)
- [Change a public API without breaking the programs that use it](change-a-public-api-without-breaking-clients.md)
- [Handle errors the same way in the whole application](handle-errors-consistently.md)

## How it fits together
Our summary, not evidence.
1. Write down the five to ten things users come for, such as log in, search, pay and receive an email. For each one, decide what counts as success and how slow is too slow.
2. Use each kind of signal for its own question. Numbers (metrics) say that something is wrong and since when. Logs say what happened to one request. Traces say where the time went. Error tracking groups equal errors and shows which version brought them.
3. For requests, count them, count the failed ones, and measure the time as a distribution. Look at the slowest few percent and not only at the average. For background jobs, measure the age of the oldest waiting job, because the length of a queue does not say whether it moves.
4. Measure what will run out, such as disk space, memory, database connections, certificates, keys and paid limits. Warn days before, not at the end.
5. Write one main line for each finished request or job, with time in UTC, route pattern, status, duration, version, request id and job id. Keep the event name constant and put changing values in fields. Remove line breaks from user input, or write JSON, so that nobody can fake a log line.
6. Agree what the levels mean. Error means that somebody must look. A wrong input from a user is not an error of the system. Log a failure once, where it is handled.
7. Never log passwords, tokens, cookies, complete request bodies or payment data. Hide fields by name in one central place, and also check addresses, headers and error messages. Prefer an internal user id to an email address. If a secret reaches the logs, treat it as leaked and replace it.
8. Give labels of numbers only few possible values, such as route pattern, method and status class. Each combination is stored as its own series. A user id, full address or error text as a label can make thousands of them and raise the bill or stop the server. Put such values in logs.
9. Set a storage time for each kind of data, for example weeks for detailed logs and a year for a few numbers. Limit who may read them. Include logs in your rules for deleting personal data.
10. Send alarms to one of two places. A page interrupts a person now, and is only for harm to users that cannot wait and that a person can reduce. Everything else is a ticket or message for working hours. If nobody has to do anything, delete the alarm and keep a chart.
11. Raise pages on what users feel, not on every possible cause. High processor use alone is not a problem. An exception is something that will certainly break soon, such as a disk that is almost full.
12. Let an alarm wait some minutes, so that a short disturbance does not wake anybody. With few requests, one failure is a large percentage, so add a minimum number of requests or use a longer period.
13. Notice silence. A job that never started and a counter that no longer arrives produce no error. Compare the time of the last success with the clock, and let an outside service notice when the monitoring itself is down.
14. Every alarm has an owner, one sentence on what users feel, a link to a chart, and first steps. Decide who answers at which hours and who is next. If nobody answers at night, say so openly instead of sending pages.
15. Treat alarm rules like code, with review and tests, both for a problem and for normal numbers. Send a test page regularly through the whole path to the phone.
16. Protect the application from its monitoring. Send in the background with a limited buffer, drop data when it is full, and count what was dropped.
17. After each incident ask which signal would have shown it earlier, and which alarms were useless. Once a month, look at the largest sources of cost and noise and remove some.

## What must stay true
- **A failure that users feel raises an alarm even if its cause is new.** Without numbers for user actions taken from structured-logging or metrics, every server looks healthy while the login page returns an error.
- **All lines of one request or job can be found with one id.** Without correlation-id-propagation, a person compares times by hand among thousands of mixed lines.
- **Secrets never reach logs, numbers, traces or error reports.** Without central hiding of fields in structured-logging, everybody with access to the logs can use a customer's session.
- **Every page asks a person to do something now.** Without an owner and a rule for removing alarms, people switch the sound off, and the one important page is missed.
- **Broken monitoring does not break the application, and somebody notices it.** Without limits on sending and an outside health-check, a slow log service blocks requests, or a quiet screen is taken for a good day.

## Tests worth having
- **Break one user action:** In a test environment, make the payment or search return errors, but leave the server healthy. Expect: An alarm arrives within the promised minutes and names the action, not only a server.
- **Find one request:** Take the id from an error page and give it to someone who did not write the code. Expect: In a few minutes this person finds the route, version, user id, error and the related background job.
- **Look for secrets:** Send known test values as password, token, cookie, address parameter and in a body that causes an error. Search all monitoring systems for them. Expect: None of the values is found.
- **Silent job:** Stop the scheduler of an important job without causing an error. Expect: An alarm about the age of the last success arrives.
- **Quiet night:** Replay a night with ten requests, one of which fails. Expect: Nobody is paged.
- **Monitoring service is down:** Make the log and metric service refuse connections, then make it very slow. Expect: Users notice nothing, memory stays limited, and an outside check reports the missing data.
- **Test page:** Send a page through the real path at an announced time. Expect: The right person confirms it, and if nobody does, the next person is called.
- **Many different values:** Request ten thousand addresses that do not exist. Expect: The number of stored series hardly changes.

## rust-lang/crates.io
crates.io, the package site of the Rust language. It is one web application with a database and background jobs, so it is close to many ordinary products. License: Apache-2.0.

**Limits of this example:** It moved its alarm limits out of the code into Datadog, a paid monitoring service, so we cannot see today's alarms or who answers them. Its written rules name IP addresses as data not to log, but the request log still contains the client's address. We read the code and did not run it.

**Code and documents:**
- One page tells developers what each log level means and what must never be logged. https://github.com/rust-lang/crates.io/blob/40f9c00b5b47/docs/LOGGING.md#L57-L82
- There is one line per request with method, address, route pattern, status, duration and request id. Tokens and cookies appear only as hashes. https://github.com/rust-lang/crates.io/blob/40f9c00b5b47/src/middleware/log_request.rs#L103-L121
- The counter of login checks uses labels with few values, such as method, route and error type. The user is not one of them. https://github.com/rust-lang/crates.io/blob/40f9c00b5b47/src/metrics/server.rs#L78-L91
- The number of unfinished jobs and the age of the oldest are sent every few seconds. Empty queues are sent as zero. https://github.com/rust-lang/crates.io/blob/40f9c00b5b47/src/metrics/collector.rs#L50-L56

**What the authors wrote** (the part after the quote is our reading):
- 2019-08-07 (issue): "no one caught it until someone mentioned their crate's download counts weren't updating days later." A background script had failed several times without anybody noticing. The author asked for a page when it stops or when too much work is waiting. https://github.com/rust-lang/crates.io/issues/1797
- 2026-06-19 (pull request, merged): "That is fine for Prometheus pull but freezes the value on a push backend" When a queue became empty, its number was no longer sent, and the new service kept showing the last value. The change sends zero instead. https://github.com/rust-lang/crates.io/pull/14005
- 2025-10-31 (pull request, merged): "This came up when responding to the recent phishing incidents" The team wanted to see all actions made with one stolen token. A hash allows this without storing the token itself. https://github.com/rust-lang/crates.io/pull/12255
- 2026-09-21 (pull request, merged): "Queue-age metrics let us move background-job health thresholds out of application code and configure them in Datadog." Limits can then be changed without a release. Our reading of the other side is that they are no longer reviewed together with the code. https://github.com/rust-lang/crates.io/pull/14746

## alphagov/govuk-helm-charts
The deployment settings of GOV.UK, the website of the British government. It chose differently, with alarm rules as files in the repository, each reviewed and many of them tested. License: MIT.

**Limits of this example:** It has dozens of rules for many teams, far more than one application needs. In the routing file, an alarm that matches no route is dropped without a message. The warning about low Redis disk space names no destination, and we found no route for it in that file. Some alarms have no link to first steps.

**Code and documents:**
- A page is sent when more than 10 percent of answers are errors for 10 minutes, and only if there is more than one request per second. https://github.com/alphagov/govuk-helm-charts/blob/d712328f5323/charts/monitoring-config/rules/router.yaml#L24-L37
- The rule has a test with made-up numbers for a short disturbance that must not wake anybody. https://github.com/alphagov/govuk-helm-charts/blob/d712328f5323/charts/monitoring-config/rules/router_tests.yaml#L49-L60
- Another page is about the work itself. Texts that should have been published are late. https://github.com/alphagov/govuk-helm-charts/blob/d712328f5323/charts/monitoring-config/rules/whitehall.yaml#L34-L46
- A planned test page goes through the real path once a week. https://github.com/alphagov/govuk-helm-charts/blob/d712328f5323/charts/monitoring-config/rules/pagerdutydrill.yaml#L5-L13
- Only alarms marked as page reach the service that calls a person. The default receiver does nothing. https://github.com/alphagov/govuk-helm-charts/blob/d712328f5323/charts/kube-prometheus-stack-bootstrap/templates/alertmanagerconfig.yaml#L8-L19

**What the authors wrote** (the part after the quote is our reading):
- 2026-12-10 (pull request, merged): "Bad requests are the result of user error rather than an error with site search." The team stopped counting wrong requests as failures of the search. The author expected fewer useless alarms, and gives no measured result. https://github.com/alphagov/govuk-helm-charts/pull/4861
- 2026-11-11 (pull request, merged): "whilst I figure out how to make them less noisy" Some noisy alarms were removed for a time. The same change repaired a delay alarm in which the comparison with a limit had been forgotten. The rule already had a test, which did not show the mistake. https://github.com/alphagov/govuk-helm-charts/pull/4703
- 2023-03-15 (commit): "Recording rules and QPS gate for Router alert." QPS means requests per second. This change added the minimum traffic to the main alarm. The message gives no reason, but a comment on a later rule in the same repository says that such a minimum avoids noise. https://github.com/alphagov/govuk-helm-charts/commit/aaf7c3050f43

## pypi/warehouse
Warehouse, the web application behind PyPI, the package site of the Python language. The code is its logging setup. License: Apache-2.0.

**Limits of this example:** It logs the full query and part of the arguments of old-style calls, so a secret in an address would be logged too. If no hash of the client's address is available, the real address is written. The page shows only logging. We did not find its alarm rules in the repository.

**Code and documents:**
- The request id is set once at the start, and every log line written during the request then carries it. https://github.com/pypi/warehouse/blob/7dc151045aed/warehouse/logging.py#L73-L90
- The line for each request has named fields, and normally a hash instead of the client's address. https://github.com/pypi/warehouse/blob/7dc151045aed/warehouse/logging.py#L40-L69
- Developers see readable columns, and production writes JSON. https://github.com/pypi/warehouse/blob/7dc151045aed/warehouse/logging.py#L106-L111

**What the authors wrote** (the part after the quote is our reading):
- 2026-07-29 (pull request, merged): "so ambient context reaches every log line, and can be tracked across log lines for a given request/task." Lines from the web server, the job runner and libraries now have the same form and carry an id. The authors warn that programs reading the old format must change. https://github.com/pypi/warehouse/pull/20341
- 2026-07-29 (pull request, merged): "names stay constant and values become queryable fields." Older code put values into the sentence. Now the event has a fixed name and separate values. https://github.com/pypi/warehouse/pull/20343
- 2026-09-25 (pull request, merged): "carry the method and arguments in the POST body, so every call reached the access log as the same" The log had a line for each call, but not the one fact needed to tell them apart. The fix adds the method and the shortened arguments. https://github.com/pypi/warehouse/pull/20602

## Lessons
- Watch background work as carefully as pages. Measure the age of the oldest job, and send zero for an empty queue. The crates.io team learned about a failed script from users, days later.
- Do not count a user's mistake as your failure. Give an alarm a waiting time and a minimum number of requests. GOV.UK does both.
- Test the way to the phone, as GOV.UK does every week. Test also that a rule stays silent with normal numbers. A GOV.UK rule had a test, but nobody saw that its limit was missing.
- Send an alarm without a destination to a person or a channel by default, not to nothing.
- Separate fields make logs countable. PyPI uses a fixed event name with fields. crates.io asks for a readable sentence and the same values as fields.
- A hash lets you follow a stolen token through the logs without storing it. Limit access all the same, because the hash still points to one user.

## What this does not show
None of the projects publishes a measured result, such as fewer pages or faster repairs. We saw no costs. The limits in the examples are choices of those teams, not recommended values. The advice on two kinds of alarm, storage time, night duty, outside checks and monthly cleaning is ours, supported by the guides under What most teams do. Rules on personal data differ by country, and this page is not legal advice.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/decide-what-to-log-measure-and-alert-on/
