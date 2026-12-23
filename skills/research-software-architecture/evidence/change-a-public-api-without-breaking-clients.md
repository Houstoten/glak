# Change a public API without breaking the programs that use it

Change an API that other people's programs use. Programs that work today must keep working while their authors move, and the old form must have an end, so that you do not keep every old version forever.

## In short

**Usual way:** The usual way is to add only optional fields and new endpoints, and to avoid breaking changes. Many public APIs also have a major version such as v1 in the address, and create v2 only when a break cannot be avoided. Published guidelines agree on compatible changes but not on version numbers, and we found no count of real APIs. You need the full process when you cannot contact every client.

**Simpler option:** Do not create a new version. Add the new field or endpoint next to the old one, mark the old one as deprecated in the documentation, and log which client still uses it. Remove it after an announced date, when the log shows no use that matters. Add version numbers or per-client options when old and new behaviour cannot exist side by side.

**Too much when:** You release the only client together with the server. Change both, and keep the old form only during the rollout. The change only adds an optional field or a new endpoint, and old requests keep their meaning. Document it and release it.

**Traps:**
- **A client that does not change its requests sees the same behaviour until the announced date when the old form is turned off.** An installed mobile app that nobody updated shows wrong data or stops after a server release.
- **The new form is available before the old one is removed.** Users have to update their programs in the same minute as the server, or see errors.
- **Reading and saving through the old form does not lose data written through the new one.** adapter. A user changes a label with an old tool, and settings made with the new version disappear or the save is refused.
- **An incompatible change does not reach a release by accident.** A renamed field passes review, and the first report comes from a customer whose program stopped.

**Try first:** Run the last supported client release, or its recorded requests, against the new server. Expect: Every request gives the same result as before.

**Sources:**
- Zalando RESTful API Guidelines: "When changing your RESTful APIs, do so in a compatible way and avoid generating additional API versions." https://opensource.zalando.com/restful-api-guidelines/
- Intercom, a customer messaging product with a public API, 2018: Without versions, Intercom avoided most changes that could break clients. It then added versions. The code works only with the newest form, and small functions change requests and answers for older versions. Developers move when they want and can go back. https://www.intercom.com/blog/api-versioning
- kubernetes/kubernetes: The warning is built from facts stored with each API type. It names the release of the deprecation, the release of the removal and the replacement. https://github.com/kubernetes/kubernetes/blob/e44457dc020f/staging/src/k8s.io/apiserver/pkg/endpoints/deprecation/deprecation.go#L100-L134
- zulip/zulip: The project's rule. An incompatible change is off by default, and the old form should later be removed because it costs work. https://github.com/zulip/zulip/blob/4351355c35c1/docs/processes/api-design.md#L239-L272
- envoyproxy/envoy: The policy and its reason. So many projects use the API that a new major version is no longer realistic. https://github.com/envoyproxy/envoy/blob/948d65759bc0/api/API_VERSIONING.md#L79-L92

## Fits when
- Programs that you cannot update yourself call the API, such as customer scripts, partner systems or installed mobile apps.
- You need to rename, remove or change the meaning of something that these programs already use.
- Old and new clients will call the same server for months.

## Too much when
- You release the only client together with the server. Change both, and keep the old form only during the rollout.
- The change only adds an optional field or a new endpoint, and old requests keep their meaning. Document it and release it.
- The API is clearly marked as experimental, and its users accepted that it can change.

## Simpler option
Do not create a new version. Add the new field or endpoint next to the old one, mark the old one as deprecated in the documentation, and log which client still uses it. Remove it after an announced date, when the log shows no use that matters. Add version numbers or per-client options when old and new behaviour cannot exist side by side.

## What most teams do
The usual way is to add only optional fields and new endpoints, and to avoid breaking changes. Many public APIs also have a major version such as v1 in the address, and create v2 only when a break cannot be avoided. Published guidelines agree on compatible changes but not on version numbers, and we found no count of real APIs. You need the full process when you cannot contact every client.

**The examples below:** Kubernetes follows a strict form of the usual versions and notice periods. Zulip's rising number with client checks is less common, and Envoy keeping every old field forever is special.
- Zalando RESTful API Guidelines (guide): "When changing your RESTful APIs, do so in a compatible way and avoid generating additional API versions." A public guideline that asks for compatible changes first and a new version only as a last step. https://opensource.zalando.com/restful-api-guidelines/
- Google AIP-185, API versioning (standard): "must go through a reasonable, well-communicated deprecation period" Google requires a major version in every API and an announced period before an old one is shut down. https://google.aip.dev/185

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Intercom, a customer messaging product with a public API, 2018:** Without versions, Intercom avoided most changes that could break clients. It then added versions. The code works only with the newest form, and small functions change requests and answers for older versions. Developers move when they want and can go back. "We weren’t able to fix bugs, improve the functionality of our APIs or even keep up with our constantly growing products." **For you:** Converting at the edge keeps one copy of the business code. Ask some API users first what they need to move, such as a clear changelog and a way back. https://www.intercom.com/blog/api-versioning
- **Will Larson, who worked at Stripe, a payment company, and describes its rules at that time, 2025:** Stripe decided to keep old forms working and to pay for this. One implementation serves all versions through conversion steps. The reason was business. Small customers without engineers find a forced change hard, and a forced change is a moment to leave. "We never deprecate APIs without an unavoidable requirement to do so." **For you:** This disagrees with the advice that every old form needs an end. If your customers cannot easily change their programs, compare the cost of keeping the old form with the cost of losing them. https://lethain.com/api-deprecation-strategy/
- **Troy Hunt, who built the service Have I Been Pwned alone, 2014:** The first API returned a plain list of names, which left no place for more details. The richer answer would have broken clients, so he added a second version. He let clients choose it in the address or in one of two headers. "The API for HIBP lasted about 2 months" **For you:** Return objects and not plain lists of text from the first day, so that you can add fields. Where the version stands matters less than keeping old clients working. https://www.troyhunt.com/your-api-versioning-is-wrong-which-is/

## Patterns in it
- [API Versioning](patterns/api-versioning.md): Lets a client say which form it expects, by a version in the address or by an option that is off by default. A client that says nothing keeps the old form.
- [Expand-Contract Migration](patterns/expand-contract-migration.md): Sets the order of work. Add the new form, move the clients, and only then remove the old form.
- [Adapter](patterns/adapter.md): Converts between the old form and one internal form at the edge, so the business code exists only once.
- [Architecture Fitness Function](patterns/architecture-fitness-function.md): Compares every change with the published API in the automated checks, and stops an accidental break before release.
- [Structured Logging](patterns/structured-logging.md): Records which client still uses which deprecated form. A metric with the same labels also works. The removal decision needs these numbers.
- [Feature Toggle](patterns/feature-toggle.md) (optional): Turns the old form off by default but lets an operator turn it on again for a limited time.
- [Consumer-Driven Contract Testing](patterns/consumer-driven-contract-testing.md) (optional): Lets known clients state the requests and fields they rely on, and checks them against each server change. It cannot cover clients you do not know.
- [Problem Details](patterns/problem-details.md) (optional): Answers a call to a removed form with a clear error that names the replacement.
- [Metrics Collection](patterns/metrics-collection.md): Counts which old forms are still used, so that removal is not a guess.
- [OpenAPI Contract](patterns/openapi-contract.md): In the Zulip example, real responses are checked against the API description.

## Related pages
- [Remove code, jobs, endpoints and columns that look unused](remove-code-that-looks-unused.md)
- [Keep a growing HTTP API consistent](keep-an-api-consistent.md)
- [Roll out features gradually](roll-out-features-gradually.md)
- [Sell in more countries, currencies and languages](sell-in-more-countries.md)

## How it fits together
Our summary, not evidence.
1. Decide whether the change can break a client. A new meaning, a new default, a stricter check and a new kind of item in an existing list can all break one.
2. If it cannot, release it and write it in the changelog.
3. If it can, add the new form next to the old one. Clients that do not ask for it see no difference.
4. Convert the old form to the internal form on the way in, and back on the way out. If the old form cannot hold a new value, keep the value or refuse the write. Do not drop it silently.
5. Test that saved requests and responses from earlier releases still work. If you know some clients well, also run the expectations they give you.
6. Mark the old form as deprecated. State the replacement, the date when it is turned off by default, and the earliest removal date in the documentation and in each response that uses it. The standard HTTP headers for this are Deprecation (RFC 9745) and Sunset (RFC 8594).
7. Do not give the old form to new clients, or the number of its users keeps growing.
8. Measure who still uses the old form, and contact those you can reach. A short, announced switch-off before the real date finds clients whose authors read no messages.
9. On the announced date, turn the old form off by default and leave a temporary way to turn it on. For clients that cannot use that way, this is already the removal.
10. When the removal date has passed and the remaining use is acceptable, delete the old form, its conversion code and its tests. Announce this as an API change of its own. Some companies, such as Stripe, keep old forms for as long as they can and convert them, because every removal costs customers work. If the conversion is cheap to keep, that is a good choice too.
11. If a client that matters breaks, put the old form back, set a new date, and find out why the measurement missed that client.

## What must stay true
- **A client that does not change its requests sees the same behaviour until the announced date when the old form is turned off.** An installed mobile app that nobody updated shows wrong data or stops after a server release.
- **The new form is available before the old one is removed.** Users have to update their programs in the same minute as the server, or see errors.
- **Reading and saving through the old form does not lose data written through the new one.** adapter. A user changes a label with an old tool, and settings made with the new version disappear or the save is refused.
- **An incompatible change does not reach a release by accident.** A renamed field passes review, and the first report comes from a customer whose program stopped.
- **An old form is removed only when its remaining use is known.** The team believes that nobody uses the field, removes it, and breaks an app.

## Tests worth having
- **Old client, new server:** Run the last supported client release, or its recorded requests, against the new server. Expect: Every request gives the same result as before.
- **Client that asks for nothing:** Call a changed endpoint without a version or option. Expect: The response has the old form, and also names the deprecation if there is one.
- **Save through the old form:** Create an object that uses a new field, then read it and save it with the old version. Expect: The new field keeps its value, or the save is refused with a clear reason. It is not lost silently.
- **Breaking change in a pull request:** Rename a published field in a test branch. Expect: The automated check fails and names the field.
- **Use is visible:** Call a deprecated form with a known client. Expect: The log or metric shows the form and the client.
- **After the removal date:** Call the old form on a server where it was removed. Expect: The client gets a clear error that names the replacement, not a wrong result.

## kubernetes/kubernetes
System that runs containers on many machines. Its API is used by command-line tools, controllers and many other programs. License: Apache-2.0.

**Limits of this example:** The linked removal check looks at the release number and not at real use. A metric shows which deprecated APIs were requested, but not how often or by which client, and each cluster operator has to look at it. A client that ignores the warnings stops working after an upgrade. Some conversions store new fields as text in annotations of the old version, which keeps the data but needs extra code. A bug in converting the autoscaling type stayed open for six years.

**Code and documents:**
- The warning is built from facts stored with each API type. It names the release of the deprecation, the release of the removal and the replacement. https://github.com/kubernetes/kubernetes/blob/e44457dc020f/staging/src/k8s.io/apiserver/pkg/endpoints/deprecation/deprecation.go#L100-L134
- The server adds the warning to responses, and passes "deprecated" and the removal release to the request metrics. https://github.com/kubernetes/kubernetes/blob/e44457dc020f/staging/src/k8s.io/apiserver/pkg/endpoints/installer.go#L789-L816
- The server stops serving an API when its removal release arrives. An operator can keep it for one more release. https://github.com/kubernetes/kubernetes/blob/e44457dc020f/staging/src/k8s.io/apiserver/pkg/server/deleted_kinds.go#L150-L171
- Metrics that have no field in the old version are saved in an annotation during conversion, so they are not lost. https://github.com/kubernetes/kubernetes/blob/e44457dc020f/pkg/apis/autoscaling/v1/conversion.go#L288-L337
- Objects saved from earlier releases are kept as test data and are expected to be read and written back unchanged. https://github.com/kubernetes/kubernetes/blob/e44457dc020f/staging/src/k8s.io/api/testdata/README.md#L48-L60

**What the authors wrote** (the part after the quote is our reading):
- 2017-03-16 (issue): "announce the deprecated types are no longer served by default, describe how to re-enable serving them if required" The text was edited later, and its plan covers releases from 2019 on. Removing the old API groups took several releases. It announces twice, turns the types off by default, and later removes the way to turn them on. https://github.com/kubernetes/kubernetes/issues/43214
- 2019-01-17 (pull request, merged): "records a metric when a deprecated API is requested" The same change warns the person who calls the old API and sets a metric for the operator. We read these as two different readers who both need to know. https://github.com/kubernetes/kubernetes/pull/73032
- 2020-01-31 (issue): "This error only happens when calling `kubectl label` on the existing HPA object." The user changed only a label, but the save was refused because of a metric value. The later fix shows that the conversion through the old version had added a zero. https://github.com/kubernetes/kubernetes/issues/87733
- 2026-03-18 (pull request, merged): "Fix bug where users can't update HPAv2 resources that use object metrics with averageValue via the v1 HPA API" The old type cannot leave the value empty and writes zero. The fix treats that zero as "not set" and adds a test for it. https://github.com/kubernetes/kubernetes/pull/137856

## zulip/zulip
Open-source team chat. Mobile, desktop and terminal apps and many bots use its API, and apps must work with servers of different ages. License: Apache-2.0.

**Limits of this example:** There is one API with a rising number, not separate versions. A client reads the number and has to handle each older server itself. Some old forms, such as the realm_uri field, have a note about removal but no date. The project's documentation says that it has no usage data from servers that others run. It follows its own mobile app closely, but does not hold back changes for the terminal app.

**Code and documents:**
- The project's rule. An incompatible change is off by default, and the old form should later be removed because it costs work. https://github.com/zulip/zulip/blob/4351355c35c1/docs/processes/api-design.md#L239-L272
- The list of new behaviours that a client can declare. A client that declares none of them gets the old behaviour. https://github.com/zulip/zulip/blob/4351355c35c1/zerver/lib/events.py#L2087-L2102
- When several messages are deleted, a client that declared support gets one event. Other clients get one event for each message. https://github.com/zulip/zulip/blob/4351355c35c1/zerver/tornado/event_queue.py#L1421-L1445
- A stated limit for how long old apps are supported. https://github.com/zulip/zulip/blob/4351355c35c1/docs/overview/release-lifecycle.md#L167-L170
- Tests compare responses with the written API description, with some listed exceptions. This keeps the description true, but does not by itself reject an incompatible change. https://github.com/zulip/zulip/blob/4351355c35c1/zerver/openapi/openapi.py#L452-L502

**What the authors wrote** (the part after the quote is our reading):
- 2020-04-29 (commit): "there's no cost to including them, and a real cost to not doing so" The server now always tells clients its version and API number, because this makes clients simpler to write. https://github.com/zulip/zulip/commit/2c63130195ed
- 2020-06-10 (commit): "This is designed to have no user-facing change unless the client declares bulk_message_deletion in its client_capabilities." One use of the opt-in rule. The conversion for old clients was still in the code in 2026, which shows what such a choice costs. https://github.com/zulip/zulip/commit/cda7b2f5393b
- 2024-12-13 (commit): "is not used by any clients now" A deprecated field was removed because the authors believed that nobody used it. The message does not say how this was checked. https://github.com/zulip/zulip/commit/143ca5065e31
- 2025-01-12 (commit): "This commit restores the `user` object in reaction events to maintain compatibility with mobile clients." One month later part of the removal was undone. We conclude that the belief was wrong for the mobile app. https://github.com/zulip/zulip/commit/e487a5c8c76b
- 2026-03-18 (commit): "As the Zulip mobile app has fully migrated to using the `user_id` field, this commit permanently removes the `user` object from reaction events." The second removal names the client that had to move first. It came more than a year after the first one. https://github.com/zulip/zulip/commit/b14dca0bbf9b

## envoyproxy/envoy
Network proxy whose configuration API is also used by other projects, such as gRPC. License: Apache-2.0.

**Limits of this example:** Envoy decided to keep every field of its current version forever, which is the opposite of the job on this page. It is here because it shows when removal stops being realistic. The text of its warning about deprecated fields still says that the setting will be removed soon, which no longer matches the written policy. The script that compares API files was later switched off, and at the linked commit we found no automated job that starts it. The linked policy also forbids renaming a field, although the binary format would allow it.

**Code and documents:**
- The policy and its reason. So many projects use the API that a new major version is no longer realistic. https://github.com/envoyproxy/envoy/blob/948d65759bc0/api/API_VERSIONING.md#L79-L92
- Changes that look safe but break someone, such as turning a single value into a list or making a check stricter. https://github.com/envoyproxy/envoy/blob/948d65759bc0/api/API_VERSIONING.md#L52-L64
- A script compares the API files with an earlier commit and reports incompatible changes. The file does not show that the script runs for each change. https://github.com/envoyproxy/envoy/blob/948d65759bc0/tools/api_proto_breaking_change_detector/detector_ci.py#L17-L34
- A deprecated field first gives a warning. It can later be refused by default, and an operator can allow it again. https://github.com/envoyproxy/envoy/blob/948d65759bc0/source/common/protobuf/utility.cc#L88-L104

**What the authors wrote** (the part after the quote is our reading):
- 2019-03-12 (issue): "Coupling API field validity and deprecation to Envoy release cycles is an implicit API state that mostly makes sense for Envoy but not for independent clients." Other projects implemented the same API and could not follow Envoy's release dates. The proposal was to use version numbers instead. https://github.com/envoyproxy/envoy/issues/6271
- 2020-04-21 (issue, comment): "not imposing the overhead of a major version bump without compelling justification" This is from the discussion behind the next entry. A participant found the move to a new major version extremely expensive, and the later author of "v3 is forever" agreed to wait until enough old fields have collected. https://github.com/envoyproxy/envoy/issues/10852#issuecomment-617257378
- 2020-04-27 (pull request, merged): "Not mechanically cut a new major version at EOY, instead wait for enough tech debt." The project gave up a fixed yearly date for new major versions. The text gives the new rule and points to a longer discussion for the reasons. https://github.com/envoyproxy/envoy/pull/10958
- 2021-08-20 (pull request, merged): "adds a script that uses `buf` to check for breaking changes on proto files in the api folder" The written rules got an automatic check. The author expected it to be optional at first. It did not stay on, as the next entry shows. https://github.com/envoyproxy/envoy/pull/17793
- 2022-04-08 (issue): "This should be fixed now, and we need to re-enable the validation." The check had been switched off because of a problem with the files it depends on. A robot closed this request after 37 days without activity. https://github.com/envoyproxy/envoy/issues/20746
- 2022-11-18 (pull request, merged): "document the fact that v3 is forever" The title treats this as already decided. The reason is in the changed document, which says the API is too widely used for new versions. https://github.com/envoyproxy/envoy/pull/24081

## Lessons
- Make a change that can break clients opt-in. A client that knows nothing about it then sees no difference (Zulip).
- Plan the removal when you add the new form. Kubernetes stores the removal release and the replacement with the API type, so the server itself can warn and remove.
- Do not trust the belief that nobody uses a field. Zulip removed one, had to restore part of it a month later, and removed it for good after its mobile app had moved.
- Convert old and new forms in both directions and test it with saving, not only with reading (Kubernetes).
- Remove in steps. Warn, then turn off by default with a way back, then delete (Kubernetes).
- Make sure that the automatic check really runs, for example with a test change that must fail. Envoy's check was switched off, and the request to turn it on again was closed without an answer.
- Removal gets harder with every independent user. Envoy planned regular new versions and ended with one version forever. If you want to be able to remove things, set and use the rule early.

## What this does not show
The advice on response headers, on a short switch-off before the date and on not giving the old form to new clients is our own. So are the failure tests. We read the code and did not run it.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/change-a-public-api-without-breaking-clients/
