# Keep parallel jobs, their data and their costs apart

Run several jobs for different customers in one process, so that none sees the data of another and each is charged for exactly its own model calls.

## In short

**Usual way:** The usual way in most languages is to pass the data of one request or job as an argument, and to share only settings and connections. Context variables are also common, mainly for ids in logs and traces. We are fairly sure of this for data. For the cost of model calls there is no settled practice yet; saving the token counts of each answer with the customer and job is our judgement. You need more when customers pay for their exact use.

**Simpler option:** Create one object per job that holds its data and its cost list, and pass it to every function. Keep only settings and connection pools on shared objects. This needs no library.

**Too much when:** Each job runs in its own process and shares nothing. Cost is only a rough internal estimate for the whole service. Label it as an estimate.

**Traps:**
- **A job reads only its own data.** Without dependency-injection of a job object, a second job overwrites a field on the shared object while the first one waits for a reply. The first report is then finished with the data of the second.
- **A cache hit belongs to the customer who asks.** Without tenant-isolation, a cache that searches by similarity can return the answer of another customer to a similar question.
- **Every attempt that the provider may charge has a record.** Without an audit-log per attempt, retries and timeouts disappear, and the recorded cost is too low.
- **The costs of all jobs add up to the total, and each part is right.** A correct total proves nothing about the parts. Two parallel jobs can each be charged for both.

**Try first:** Start two jobs with different customers and sizes, and make every model call wait, so that they alternate. Use fake replies. Expect: Text, counts and cost equal those of each job run alone.

**Sources:**
- Go documentation, package context: "Do not store Contexts inside a struct type; instead, pass a Context explicitly to each function that needs it." https://pkg.go.dev/context
- A developer at monday.com, a product for planning work, 2025: A service that writes reports with AI kept the id of the current document on an object shared by all requests. With about 200 reports a day on up to about 60 servers nobody noticed. A load test with up to 16 users at once made requests fail, because they mixed the ids of two reports. https://engineering.monday.com/?p=11354
- openai/openai-agents-python: A new scope for each run, which is always reset at the end, also after an error. https://github.com/openai/openai-agents-python/blob/0d4a52b56f84/src/agents/run_internal/agent_runner_helpers.py#L110-L118
- BerriAI/litellm: Old cache entries without an owner are not trusted. An entry counts only if its key matches. https://github.com/BerriAI/litellm/blob/fb0078971897/litellm/caching/qdrant_semantic_cache.py#L227-L236

## Fits when
- An async or threaded service handles several customers or reports at once.
- A long-lived object, such as a generator, client or cache, is shared by all jobs.
- Cost or token use is recorded per job, customer or feature.

## Too much when
- Each job runs in its own process and shares nothing.
- Cost is only a rough internal estimate for the whole service. Label it as an estimate.

## Simpler option
Create one object per job that holds its data and its cost list, and pass it to every function. Keep only settings and connection pools on shared objects. This needs no library.

## What most teams do
The usual way in most languages is to pass the data of one request or job as an argument, and to share only settings and connections. Context variables are also common, mainly for ids in logs and traces. We are fairly sure of this for data. For the cost of model calls there is no settled practice yet; saving the token counts of each answer with the customer and job is our judgement. You need more when customers pay for their exact use.

**The examples below:** Both examples are special, because one is a library and the other is a proxy for many teams. An ordinary application can use a simple job object and one table of calls.
- Go documentation, package context (official docs): "Do not store Contexts inside a struct type; instead, pass a Context explicitly to each function that needs it." The Go rule for request data is to pass it openly and not to keep it on a shared object. https://pkg.go.dev/context
- Python documentation, contextvars (official docs): "Context managers that have state should use Context Variables instead of threading.local() to prevent their state from bleeding to other code unexpectedly, when used in concurrent code." Python offers context variables as the normal tool when state cannot be passed as an argument. https://docs.python.org/3/library/contextvars.html

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **A developer at monday.com, a product for planning work, 2025:** A service that writes reports with AI kept the id of the current document on an object shared by all requests. With about 200 reports a day on up to about 60 servers nobody noticed. A load test with up to 16 users at once made requests fail, because they mixed the ids of two reports. "Every pod kept exactly one WorkdocsAPIService, so concurrent reports overrode each other’s workdocId." **For you:** Low traffic hides this fault, so run a test with two jobs at the same time on the same server, and keep job data out of shared objects. https://engineering.monday.com/?p=11354
- **OpenAI, the maker of ChatGPT, 2023:** A cancelled request left its answer in a shared Redis connection, and the next request could read it. Some users saw chat titles of others. Payment details of 1.2% of the ChatGPT Plus subscribers active in a nine-hour window may have been visible. OpenAI fixed the library and now checks that cached data belongs to the user who asks. "the next response that’s dequeued for an unrelated request can receive data left behind in the connection" **For you:** Your own code can be right and a shared connection can still mix users, so store the owner with cached data and check it when you read. https://openai.com/index/march-20-chatgpt-outage/
- **GitHub, a service for hosting code, 2021:** GitHub moved some work to a background thread to make pages faster. The thread kept a reference to an object that the web server used again for each request, and a few users were signed in as somebody else. GitHub removed the thread, made the server create a new object for each request, and signed all users out. "Because the Rack environment is the same object for all requests, the controller found Request #2’s session cookie." **For you:** When you add a thread or async work to an old application, look first for objects that are used again from one request to the next. https://github.blog/engineering/how-we-found-and-fixed-a-rare-race-condition-in-our-session-handling/

Not found: A report by a team that charged customers wrongly because parallel model calls were counted together. The reports here are about mixed data, not about mixed costs.

## Patterns in it
- [Dependency Injection](patterns/dependency-injection.md): Passes the job object explicitly, so that no function has to look for the current job in shared state.
- [Tenant Isolation](patterns/tenant-isolation.md): Puts the customer into every cache key and checks the owner when shared data is read.
- [Audit Log](patterns/audit-log.md): One cost record for each model attempt, added and never changed.
- [Agent Cost Budgeting](patterns/agent-cost-budgeting.md) (optional): Limits spend per job or customer, based on the same records.
- [Correlation ID Propagation](patterns/correlation-id-propagation.md) (optional): Carries the job id into logs and into work in other threads and processes.
- [Model Gateway (LLM Gateway)](patterns/model-gateway.md) (optional): One place that all model calls pass through, so that no attempt is missed. LiteLLM is such a proxy, but one function in your code is enough.
- [Reconciliation](patterns/reconciliation.md) (optional): Compares the recorded cost of a day with the bill of the provider and shows missing records.

## Related pages
- [Show reports and dashboards without slowing the live application](reports-without-slowing-the-live-app.md)
- [Connect an application to a language model and keep the model replaceable](connect-an-app-to-language-models.md)
- [Decide what to log, measure and raise an alarm for](decide-what-to-log-measure-and-alert-on.md)
- [Delete everything about a user or customer, in every store, and be able to show it](delete-a-users-data-completely.md)

## How it fits together
Our summary, not evidence.
1. Create a job object with job id, customer, input data and an empty cost list.
2. Pass it to every step. Do not store it on a shared generator, class or module.
3. If a library gives no other way than a context variable, set a new collector inside each job and reset it at the end, also after an error.
4. Put the customer into the key of every shared cache, also caches that search by similarity, and check it again on a hit. Compare the customer in the cached value itself too, because a shared connection can return the answer to another request.
5. Send all model and embedding calls through one function that adds a cost record per attempt: job, step, attempt, model, tokens, status.
6. Count requests and attempts separately. Three attempts for one request are three costs, but one request.
7. Record a timed-out or cancelled call as unknown or estimated, never as zero.
8. Add up the records of a job for its price. Compare the total of a day with the bill of the provider.

## What must stay true
- **A job reads only its own data.** Without dependency-injection of a job object, a second job overwrites a field on the shared object while the first one waits for a reply. The first report is then finished with the data of the second.
- **A cache hit belongs to the customer who asks.** Without tenant-isolation, a cache that searches by similarity can return the answer of another customer to a similar question.
- **Every attempt that the provider may charge has a record.** Without an audit-log per attempt, retries and timeouts disappear, and the recorded cost is too low.
- **The costs of all jobs add up to the total, and each part is right.** A correct total proves nothing about the parts. Two parallel jobs can each be charged for both.

## Tests worth having
- **Two different jobs together:** Start two jobs with different customers and sizes, and make every model call wait, so that they alternate. Use fake replies. Expect: Text, counts and cost equal those of each job run alone.
- **Error in the middle:** Let one job fail after two calls, then run another in the same process. Expect: The failed job keeps two cost records. The next one starts at zero.
- **Timeouts:** Let the model time out twice and answer on the third try. Expect: Three records exist, two of them marked as timed out.
- **Same question, other customer:** Fill the cache as customer A, then ask nearly the same as customer B. Expect: B gets no answer from the entry of A.

## openai/openai-agents-python
OpenAI's Python library for building agents. The example is how token use is assigned to agents that run at the same time. License: MIT.

**Limits of this example:** The error was in the trace of each child run, not in customer data or in the total. The fix keeps a shared counter and separates the parts with a context variable, which is more complex than passing one object per job.

**Code and documents:**
- A new scope for each run, which is always reset at the end, also after an error. https://github.com/openai/openai-agents-python/blob/0d4a52b56f84/src/agents/run_internal/agent_runner_helpers.py#L110-L118
- The rule: a child sees its parents, never the runs beside it. https://github.com/openai/openai-agents-python/blob/0d4a52b56f84/src/agents/usage.py#L335-L338

**What the authors wrote** (the part after the quote is our reading):
- 2026-12-01 (issue): "Parallel Agent.as_tool() siblings include each other's usage in their task and turn spans" Each of two parallel runs reported the tokens of both, although the total was right. https://github.com/openai/openai-agents-python/issues/6314
- 2026-12-01 (pull request, merged): "children using 10 and 200 input tokens can each report 210" The difference between a counter before and after a job is wrong as soon as another job adds to the same counter. https://github.com/openai/openai-agents-python/pull/6323

## BerriAI/litellm
LiteLLM, a proxy in front of many model providers that records cost per key, team and user. License: MIT, with the enterprise directory under its own license.

**Limits of this example:** It is a proxy for many teams, so it needs more than one service does. The cost of a timed-out attempt is an estimate from the prompt, and only a limited number of earlier attempts is kept.

**Code and documents:**
- Old cache entries without an owner are not trusted. An entry counts only if its key matches. https://github.com/BerriAI/litellm/blob/fb0078971897/litellm/caching/qdrant_semantic_cache.py#L227-L236
- One cost row for each attempt that the provider also billed. https://github.com/BerriAI/litellm/blob/fb0078971897/litellm/proxy/hooks/proxy_track_cost_callback.py#L474-L478

**What the authors wrote** (the part after the quote is our reading):
- 2026-09-03 (pull request, merged): "Users sharing one virtual key get each other's cached responses" The cache that searches by similarity was separated by key, team and organisation, but not by end user. The authors added that as an option. The default is still one shared pool per key, so check at which level your customers are separate. https://github.com/BerriAI/litellm/pull/39590
- 2026-10-19 (pull request, merged): "one row priced for the final attempt only (24 tokens for 3 billed calls in the repro)" Two of three paid attempts were missing. The authors now write one row per attempt, so that the rows can be compared with the bill. https://github.com/BerriAI/litellm/pull/47416
- 2026-10-20 (pull request, merged): "every attempt row also counted as one more request in the daily spend tables" The new rows caused two mistakes that were fixed within hours of the merge. They named the model of the last attempt, even when an earlier attempt had used another one, and one request looked like three failed requests. https://github.com/BerriAI/litellm/pull/47658

## Lessons
- Look for fields that are set during a job on an object that outlives it. That is where data mixes.
- Do not measure the cost of a job as the change of a shared counter. In OpenAI's library each parallel run reported the tokens of both.
- Test with two different jobs that run together. A test with one job never shows this.
- Count attempts, not successful calls. LiteLLM recorded one of three billed calls.
- Search caches need the customer check too, even if normal caches already have it.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/keep-parallel-jobs-and-their-costs-apart/
