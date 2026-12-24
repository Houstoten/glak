# Keep an outside API from leaking into the code

Call an outside service, such as payments, tax or translation, through one small part of your code. The rest of the application uses your own names, types and errors, so a change or failure of the provider is handled in one place.

## In short

**Usual way:** Most teams use the provider's official library, or one small client class, and keep the calls and settings in one place. That part is well supported by framework documentation. Using the provider's own types in the rest of the code is common too; this is our judgement. Add your own types when a second provider arrives, or when the provider's words do not fit yours.

**Simpler option:** Put all calls in one module, using the provider's official library. Set the API version, timeouts and keys there, and turn its errors into two or three of your own. Let the module return the provider's objects at first. Add your own types when a second provider, a test problem or a painful upgrade gives you a reason.

**Too much when:** One place makes one simple call. A function with a timeout and error handling is enough. The provider's objects are what your product is about, and you have no plan to change. Copying a large API into your own types costs much and hides useful features.

**Traps:**
- **Code outside the wrapper can act on every failure without knowing the provider.** Without anti-corruption-layer, one unhandled provider error reaches the user as a server error, or skips the fallback that was meant for it.
- **Every call ends within a known time.** Without timeout, a provider that answers slowly holds all workers, and pages that do not need the provider stop too.
- **A write that is repeated has one effect.** Without idempotent-operations, the provider charges the card, the answer is lost, and the retry charges it again.
- **Each stored result names the provider that made it.** After the change of provider, a refund for an old sale is sent to the new provider, which does not know it.

**Try first:** Make the fake server accept the connection and send one byte per second. Then refuse connections. Expect: The call ends at the total time limit with your "try again later" error. Other pages still work.

**Sources:**
- Microsoft, HTTP requests with IHttpClientFactory in ASP.NET Core: "The ability to define a single location to configure and interact with a particular HttpClient instance." https://learn.microsoft.com/en-us/aspnet/core/fundamentals/http-requests
- Obsidian Clad Labs, a small group of friends who run five web products, 2026: Their email provider closed their account overnight, because marketing emails from the same account bounced too often. Password resets stopped in all five products. All sending went through one thin wrapper, so they moved to a new provider in about four hours, mostly by changing settings. https://dev.to/obsidiancladlabs/our-email-provider-banned-us-overnight-heres-what-we-learned-4df6
- polarsource/polar: The interface uses Polar's own words for address, tax code and result. https://github.com/polarsource/polar/blob/3d956edc7e1d/server/polar/tax/calculation/base.py#L199-L210
- mastodon/mastodon: Five own errors and one place that chooses the provider from the settings. https://github.com/mastodon/mastodon/blob/aa681189f3ef/app/lib/translation_service.rb#L3-L24
- zulip/zulip: One wrapper function is meant to separate card problems, temporary connection problems and all others. https://github.com/zulip/zulip/blob/4351355c35c1/corporate/lib/stripe.py#L488-L521

## Fits when
- Several parts of the application need the same outside service.
- You use, or have a real plan to use, more than one provider.
- The provider's errors, limits or formats already appear in business code or in answers to users.

## Too much when
- One place makes one simple call. A function with a timeout and error handling is enough.
- The provider's objects are what your product is about, and you have no plan to change. Copying a large API into your own types costs much and hides useful features.
- You only want to be able to change providers one day. An interface made from one provider usually has the shape of that provider.

## Simpler option
Put all calls in one module, using the provider's official library. Set the API version, timeouts and keys there, and turn its errors into two or three of your own. Let the module return the provider's objects at first. Add your own types when a second provider, a test problem or a painful upgrade gives you a reason.

## What most teams do
Most teams use the provider's official library, or one small client class, and keep the calls and settings in one place. That part is well supported by framework documentation. Using the provider's own types in the rest of the code is common too; this is our judgement. Add your own types when a second provider arrives, or when the provider's words do not fit yours.

**The examples below:** Zulip and Polar's Stripe code follow the usual way and use Stripe's objects directly. Polar's tax code and Mastodon's translation code have a full interface because each really has two providers.
- Microsoft, HTTP requests with IHttpClientFactory in ASP.NET Core (official docs): "The ability to define a single location to configure and interact with a particular HttpClient instance." ASP.NET Core offers one client class per outside service as a standard way to keep the calls together. https://learn.microsoft.com/en-us/aspnet/core/fundamentals/http-requests
- Azure Architecture Center, Anti-corruption Layer pattern (official docs): "The new and legacy systems have no significant semantic differences." Microsoft lists this as a case where a full translation layer might not be suitable. https://learn.microsoft.com/en-us/azure/architecture/patterns/anti-corruption-layer

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Obsidian Clad Labs, a small group of friends who run five web products, 2026:** Their email provider closed their account overnight, because marketing emails from the same account bounced too often. Password resets stopped in all five products. All sending went through one thin wrapper, so they moved to a new provider in about four hours, mostly by changing settings. "we had built our email sending through a thin abstraction layer rather than calling the provider's API directly everywhere, the actual code changes were minimal." **For you:** A thin module for each outside service is enough to change a provider quickly when the job is simple, such as sending an email. Also keep the domain settings and the steps for a change ready, because code is only part of the move. https://dev.to/obsidiancladlabs/our-email-provider-banned-us-overnight-heres-what-we-learned-4df6
- **Slack, a team chat product, 2026:** They began with one provider of language models and later added a second cloud, to survive an outage and to choose the best model for each feature. One layer turns the errors of each provider into the same kinds and sends requests elsewhere when one is slow. Monitoring, cost tracking and on-call work became harder. "Each provider has its own unique API patterns, proprietary error codes, and distinct rate-limiting behaviors." **For you:** Turn provider errors into your own kinds from the first day, because it is cheap. A second provider is a large project with costs outside the code, so add it only for a real need. https://slack.engineering/slack-ai-the-path-to-multi-cloud/

Not found: A company that regrets its wrapper or removed it, and a dated report on changing a payment provider.

## Patterns in it
- [Anti-Corruption Layer](patterns/anti-corruption-layer.md) (optional): Translates the provider's words, types and errors into yours, in both directions. Most teams start with one client module that returns the provider's objects, and add this when a second provider, tests or an upgrade need it.
- [Timeout](patterns/timeout.md): Limits how long a call may take, including the total time of a slow answer.
- [Idempotent Operations](patterns/idempotent-operations.md): Gives each write a fixed key, so a repeated call after a lost answer does not charge or record twice.
- [Adapter](patterns/adapter.md) (optional): One class per provider behind the same interface. Needed when there are really two providers.
- [Retry](patterns/retry.md) (optional): Repeats calls that failed for a temporary reason, a few times and with growing, random waits.
- [Circuit Breaker](patterns/circuit-breaker.md) (optional): Stops calling a provider that keeps failing, so its problem does not use up your workers.
- [Consumer-Driven Contract Testing](patterns/consumer-driven-contract-testing.md) (optional): Checks that your idea of the API still matches the real one. For an outside provider, this is usually your own test against its test system.

## Related pages
- [Survive a failing dependency](survive-a-failing-dependency.md)
- [Run background jobs with retries](background-jobs-with-retries.md)
- [Connect an application to a language model and keep the model replaceable](connect-an-app-to-language-models.md)
- [Convert uploaded videos and deliver them](convert-and-deliver-video.md)

## How it fits together
Our summary, not evidence.
1. Write down what your application needs, in its own words, such as "calculate tax for this sale". Do not start from the provider's list of endpoints.
2. Put the calls in one module. It owns the keys, the base address, the fixed API version, and limits for connecting, reading and total time.
3. Translate your input to the provider's format. Send only the personal data that is needed.
4. Translate the answer into your own type. Check the fields you use, and decide what an unknown value means. If you need the raw answer for support, store it with limited access.
5. Translate errors into a few kinds that callers can act on: the user must correct something, try again later, our setup is wrong, or the result is unknown. Keep the original error as the cause for logs.
6. Retry in one place only. Retry temporary failures, follow the provider's waiting time, and check whether its library already retries. Never retry a write without a fixed key or a lookup.
7. After a timeout on a write, do not assume that it failed. Repeat it with the same key, or look it up by your own reference. Do not send it to a second provider before you know the result, or both may do it. Check how long the provider remembers a key. Stripe may remove it after 24 hours.
8. Do not hold a database transaction open during the call. Save the intention, call, then save the result with the provider's identifier and name.
9. In business tests, use a simple fake of your own interface. Test the wrapper itself with recorded or written HTTP answers, including errors and slow answers.
10. On a schedule, and before each version change, run a small set of tests against the provider's test system. Compare the answers with your recordings.
11. To change providers, store which provider made each record. Send new work to the new one, and keep the old one for refunds and lookups until its records are finished.

## What must stay true
- **Code outside the wrapper can act on every failure without knowing the provider.** Without anti-corruption-layer, one unhandled provider error reaches the user as a server error, or skips the fallback that was meant for it.
- **Every call ends within a known time.** Without timeout, a provider that answers slowly holds all workers, and pages that do not need the provider stop too.
- **A write that is repeated has one effect.** Without idempotent-operations, the provider charges the card, the answer is lost, and the retry charges it again.
- **Each stored result names the provider that made it.** After the change of provider, a refund for an old sale is sent to the new provider, which does not know it.
- **Test answers are checked against the real API from time to time.** Tests stay green with an answer that the provider no longer sends, and the first real call fails.

## Tests worth having
- **Provider is slow or down:** Make the fake server accept the connection and send one byte per second. Then refuse connections. Expect: The call ends at the total time limit with your "try again later" error. Other pages still work.
- **Answer lost after a write:** Let the provider save the write, then cut the connection. Run the retry. Expect: There is one charge or record at the provider, and your database has its identifier.
- **Save fails after the call:** Raise a database error directly after a successful write at the provider, then run the job again. Expect: The existing result is found and saved. No second one is made.
- **Strange answers:** Return HTML instead of JSON, an unknown status value, a missing field, and an answer with status 429 (too many requests). Expect: Each becomes one of your own errors. No raw answer reaches the user.
- **Change of provider:** Create a sale with the old provider, switch, then refund the sale. Expect: The refund goes to the right provider, or is recorded by a documented path.
- **Leaks:** Search the code outside the wrapper for the provider's library. Expect: Only the places that you allowed appear. Make this a check in the build if it matters.

## polarsource/polar
Polar, a payment platform for software sellers, with a Python server. It uses two tax providers behind one interface, and Stripe directly for payments. License: Apache-2.0.

**Limits of this example:** The two parts chose differently. Tax has its own types and errors. The Stripe class returns Stripe's own objects, and more than 30 server files outside its folder import the library. The tax wrapper also has gaps. Some Stripe errors pass through unchanged, so they do not start the fallback. Some Numeral calls let raw HTTP errors out. Answers are given a type but are not checked when the program runs. Polar sets no time limit of its own in the tax or Stripe code, so the library defaults apply. In stripe-python 17.1.0 this is 80 seconds for each network step, with up to two retries. In httpx2 2.18.1, used for Numeral, it is 5 seconds for each step. Neither limits the total time. We found no reason written for keeping Stripe's objects.

**Code and documents:**
- The interface uses Polar's own words for address, tax code and result. https://github.com/polarsource/polar/blob/3d956edc7e1d/server/polar/tax/calculation/base.py#L199-L210
- One list of own tax codes, with a translation for each provider. https://github.com/polarsource/polar/blob/3d956edc7e1d/server/polar/tax/calculation/base.py#L80-L98
- Server errors and rate limits become a technical error. A wrong address or tax number becomes an error about the customer's data. https://github.com/polarsource/polar/blob/3d956edc7e1d/server/polar/tax/calculation/numeral.py#L261-L314
- Only technical errors lead to the next provider. Each failure is counted. https://github.com/polarsource/polar/blob/3d956edc7e1d/server/polar/tax/calculation/__init__.py#L132-L161
- The gap. Other Stripe errors are raised again without translation. https://github.com/polarsource/polar/blob/3d956edc7e1d/server/polar/tax/calculation/stripe.py#L192-L195
- The payment class collects the calls in one place but returns the library's objects. https://github.com/polarsource/polar/blob/3d956edc7e1d/server/polar/integrations/stripe/service.py#L80-L106
- The API version is fixed in code. https://github.com/polarsource/polar/blob/3d956edc7e1d/server/polar/integrations/stripe/service.py#L54-L55

**What the authors wrote** (the part after the quote is our reading):
- 2026-09-23 (pull request, closed without a merge on GitHub): "which is the only error we catch in the refund flow" This pull request was closed without being merged, because a new version of the provider's API was coming. It shows the problem, not a fix. The refund code did not catch the second provider's error. In the code linked above, Numeral's refund errors are still not translated. https://github.com/polarsource/polar/pull/14757
- 2026-10-30 (pull request, merged): "Numeral rejects the repeated recording, leaving the task stuck" The provider saved the sale and Polar's own save then failed. The wrapper now looks up the existing record by Polar's reference. https://github.com/polarsource/polar/pull/16111
- 2026-10-27 (pull request, merged): "Prefer Numeral for calculations, with Stripe as fallback, and record through Numeral after the cutoff." The change happened on a fixed date without a restart. Our reading is that the common interface made this easier. It still needed a path for sales calculated by the old provider. https://github.com/polarsource/polar/pull/15727
- 2026-11-01 (pull request, merged): "payment handling for older Stripe-calculated orders can fail when Numeral rejects the billing country" On the day of the change, old records met rules that only the new provider has. Test old data against the new provider before the switch. https://github.com/polarsource/polar/pull/16181
- 2026-12-17 (pull request, merged): "since they're no longer dict-like in v15" This is the price of using the library's objects. An upgrade needed changes in several services and in the stored data code. https://github.com/polarsource/polar/pull/18257

## mastodon/mastodon
Mastodon, a social network server written in Ruby on Rails. The example translates posts with DeepL or LibreTranslate, chosen by the server owner. License: AGPL-3.0.

**Limits of this example:** This is a small, read-only case, so it needs no keys against double writes. We saw no retry in it. Connection errors are not turned into translation errors, but a general API handler answers them with 503. The tests use answers written by hand. We found no scheduled test against the real services. Some missing fields in an answer would still give an unplanned error.

**Code and documents:**
- Five own errors and one place that chooses the provider from the settings. https://github.com/mastodon/mastodon/blob/aa681189f3ef/app/lib/translation_service.rb#L3-L24
- DeepL's special status for a used-up quota becomes an own error. https://github.com/mastodon/mastodon/blob/aa681189f3ef/app/lib/translation_service/deepl.rb#L45-L59
- Mastodon treats status 403 from LibreTranslate as the same problem, and callers do not see the difference. https://github.com/mastodon/mastodon/blob/aa681189f3ef/app/lib/translation_service/libre_translate.rb#L34-L43
- The controller handles only the own errors. https://github.com/mastodon/mastodon/blob/aa681189f3ef/app/controllers/api/v1/statuses/translations_controller.rb#L8-L17
- The shared HTTP class sets limits for connecting, each read and the whole read. https://github.com/mastodon/mastodon/blob/aa681189f3ef/app/lib/request.rb#L83-L86
- A test gives the wrapper an unreadable answer and expects the own error. https://github.com/mastodon/mastodon/blob/aa681189f3ef/spec/lib/translation_service/deepl_spec.rb#L21-L33

**What the authors wrote** (the part after the quote is our reading):
- 2022-09-22 (pull request, merged): "Server owners can configure a translation backend" Two providers were a real need from the first day, because each server owner chooses. That justifies the common interface. https://github.com/mastodon/mastodon/pull/19218
- 2023-08-29 (pull request, merged): "makes it look like the Mastodon server has an internal server error when the quota is exceeded" One general error was too little. Users reported the server as broken, so the authors gave quota and rate limits their own errors and messages. https://github.com/mastodon/mastodon/pull/26704

## zulip/zulip
Zulip, a team chat server written in Python. The example is its billing code, which uses only Stripe. License: Apache-2.0.

**Limits of this example:** Zulip translates errors but not types. Stripe's objects are used through the billing code. The recorded answers are many files (more than 1,600), and a new test needs access to a Stripe test account. The documentation says the process is not prepared for upgrades with breaking changes. The billing code sets no time limit, so the default of stripe-python 16.0.0 applies, which is 80 seconds for each network step with up to two retries. The error wrapper expects an answer body, but a failed connection has none. By our reading the check then fails first, and the "try again" message is not reached. The code marks that branch as untested.

**Code and documents:**
- One wrapper function is meant to separate card problems, temporary connection problems and all others. https://github.com/zulip/zulip/blob/4351355c35c1/corporate/lib/stripe.py#L488-L521
- In a special mode the tests call Stripe's test system and save the answers. https://github.com/zulip/zulip/blob/4351355c35c1/corporate/lib/test_stripe_class.py#L143-L156
- Normal test runs replay the saved answers, including errors, through the real library. https://github.com/zulip/zulip/blob/4351355c35c1/corporate/lib/test_stripe_class.py#L192-L209
- For an API upgrade, developers record all answers again and read the differences. This works as a contract check. https://github.com/zulip/zulip/blob/4351355c35c1/docs/subsystems/billing.md#L161-L182
- Incoming events with another API version are refused and logged. https://github.com/zulip/zulip/blob/4351355c35c1/corporate/views/webhook.py#L51-L54

**What the authors wrote** (the part after the quote is our reading):
- 2025-05-10 (commit): "which removes and adds various parameters and attributes to the invoice related objects" One Stripe version changed how invoices work. The authors changed the billing code and added a test for the currency. https://github.com/zulip/zulip/commit/e04a32dee6d8
- 2024-04-08 (commit): "other tests failing due to changed stripe data" Recorded answers need care. Tests influenced each other through the shared test account. https://github.com/zulip/zulip/commit/8715ead8bc9b
- 2026-06-10 (pull request, merged): "no new fixtures are generated if there are no test changes" Two years later the authors made recording repeatable, so that a difference in the files means a real change. https://github.com/zulip/zulip/pull/39314

## Lessons
- Always wrap errors, timeouts, keys and the API version. This is cheap, and each of the three projects does part of it. Only Mastodon sets its own time limits in the code we read. The others use the library's default, which can be more than a minute. Own types for everything are a separate, larger choice.
- A second real provider is the best reason for a full interface. Polar has own types where it has two providers, and uses the library's objects where it has one.
- Let errors say what the caller should do. Mastodon's quota problem looked like a broken server until it had its own error.
- Test each provider for the same error kinds. An error that is not translated skips the fallback or stops a flow.
- Expect the answer to a write to get lost. Use your own fixed reference and be able to look the record up.
- A change of provider is mostly about old records, not about the interface. Store the provider's name with each result.
- Hand-written fakes are fast but only repeat what you believe. Recorded answers are closer to the truth but cost work. Use a few real calls to check either kind.
- We read the code and did not run it. No project here measures how much work its wrapper saved.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/wrap-a-third-party-api/
