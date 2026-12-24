# Adopt a language, framework or library, or write it yourself

Decide whether to add an outside dependency, which one, and how you will get rid of it if it was the wrong choice.

## In short

**Usual way:** Most teams use a well-known framework, take its built-in features first, and add a popular, maintained library for the rest. A study found that the choice is often made without a fixed process. Trials with written decisions are less common. They are worth the time when the choice is hard to undo, such as a language, a database layer or a stored format.

**Choices:**
- Use what the language, platform or current framework already provides. Fits when: The built-in feature covers your real cases on every version you support.
- Adopt one library or framework and make it the standard. Fits when: The problem is common and hard to get right, several people maintain the project, its licence fits how you ship, and your team can debug it.
- Try it behind a boundary first. Fits when: The gain is uncertain, or the choice is hard to undo, such as a language, a web framework, a database layer or anything that defines a stored format.
- Write the small part you need. Fits when: You need a narrow piece, you already work around the library in many places, and the behaviour is documented well enough to test.

**Traps:**
- **There is one recorded choice for each common need.** Without a decision record, each team adds its own date or HTTP library. All of them must be learned, updated and shipped.
- **Every trial has an owner and an end date.** Without them, the experimental path stays half finished, and every change must still work with it.
- **Data that you must keep can be read without the library.** If only the library can read the stored format, removing it becomes a data migration as well as a code change.

**Try first:** In the trial, build the most difficult real feature, then make the library fail with a timeout, invalid input and a missing service. Expect: You can see the cause in your logs, and the failure does not need a change inside the library.

**Sources:**
- Selecting Third-Party Libraries: The Practitioners' Perspective: "the selection of third-party libraries is still conducted in an ad-hoc manner" https://arxiv.org/abs/2005.12574
- ClassDojo, a school communication app, 2023: ClassDojo had written its own library for loading server data, because nothing similar existed then. Four years later it moved to React Query. The team kept its own functions on the outside and changed only the inside, behind a feature switch. So it did not have to check all 365 uses. https://engineering.classdojo.com/2023/09/11/adopting-react-query/
- backstage/backstage: One standard library per need, and later the platform's own HTTP client in place of a library. https://github.com/backstage/backstage/blob/c0844327254f/docs/architecture-decisions/adr010-luxon-date-library.md#L9-L36
- thunderbird/thunderbird-android: A new main language, introduced file by file, and a test library that fits it. https://github.com/thunderbird/thunderbird-android/blob/fb74f0127de2/docs/engineering/adr/0001-switch-from-java-to-kotlin.md#L18-L34
- mastodon/mastodon: Its own small integration in place of a library that it had to change from outside. https://github.com/mastodon/mastodon/blob/b48468a34593/lib/vite_ruby/sri_extensions.rb#L21-L28

## Choices
- **Use what the language, platform or current framework already provides.** Fits when: The built-in feature covers your real cases on every version you support. Costs: It may do less. Old platform versions and test tools may not support it yet.
- **Adopt one library or framework and make it the standard.** Fits when: The problem is common and hard to get right, several people maintain the project, its licence fits how you ship, and your team can debug it. Costs: You follow its releases, bugs and changes of direction. The more files import it, the more it costs to leave.
- **Try it behind a boundary first.** Fits when: The gain is uncertain, or the choice is hard to undo, such as a language, a web framework, a database layer or anything that defines a stored format. Costs: Two implementations to test and maintain. Without an end date, the trial becomes permanent.
- **Write the small part you need.** Fits when: You need a narrow piece, you already work around the library in many places, and the behaviour is documented well enough to test. Costs: You own bugs, security fixes and new versions. Do not choose this for encryption, password handling, or parsing complex untrusted input.
- **Fork it or copy it into your repository.** Fits when: You depend on it now, it no longer gets fixes, and you need time to move away. Costs: You maintain code that you did not write. Treat it as a bridge with an owner, not as the end.

## What most teams do
Most teams use a well-known framework, take its built-in features first, and add a popular, maintained library for the rest. A study found that the choice is often made without a fixed process. Trials with written decisions are less common. They are worth the time when the choice is hard to undo, such as a language, a database layer or a stored format.

**The examples below:** Backstage choosing one standard library per need is close to the usual way. Mastodon writing its own integration, and curl's four-year trial of a second engine, answer needs that few teams have.
- Selecting Third-Party Libraries: The Practitioners' Perspective (study): "the selection of third-party libraries is still conducted in an ad-hoc manner" A 2020 study with 16 interviews and a survey of 115 developers; it describes what teams do, not what they should do. https://arxiv.org/abs/2005.12574
- OpenSSF Concise Guide for Evaluating Open Source Software (guide): "Evaluate whether the dependency can be avoided by utilizing existing components." The first check in this shared industry guide is whether you need the new dependency at all. https://best.openssf.org/Concise-Guide-for-Evaluating-Open-Source-Software.html

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **ClassDojo, a school communication app, 2023:** ClassDojo had written its own library for loading server data, because nothing similar existed then. Four years later it moved to React Query. The team kept its own functions on the outside and changed only the inside, behind a feature switch. So it did not have to check all 365 uses. "What ended up being a small downgrade in flexibility was a huge upgrade in overall cost." **For you:** Look again at home-made libraries every few years. If your code calls the library through a few functions of your own, you can run old and new side by side and go back quickly. https://engineering.classdojo.com/2023/09/11/adopting-react-query/
- **Dan McKinley, about his work at Etsy, an online marketplace, 2015:** Etsy built activity feeds with the tools it already ran, although this was probably more work than with a new database such as Redis. For several years nobody had to change the feature. For full text search the old tools were not practical, so Etsy did add Solr. "activity feeds scaled up 20x while nobody was watching it at all" **For you:** First write down how you would solve the problem with what you already run. Add something new when that answer is really not practical. https://mcfunley.com/choose-boring-technology
- **GitHub, a code hosting service, 2018:** GitHub added jQuery in 2007, when browsers differed a lot. Later browsers could do the same work alone. Removing the library took years. A check in the build stopped new uses, and old uses were marked and replaced step by step. "technical debt grows around dependenices that once provided value, but whose value dropped over time" **For you:** A good choice can lose its value later. Write down why you took the library, and when the reason is gone, stop new uses first. https://github.blog/2018-09-06-removing-jquery-from-github-frontend/

## Patterns in it
- [Adapter](patterns/adapter.md): Puts your own small interface in front of the library, so that fewer files know about it. Use it where leaving would be expensive, not around every package.
- [Branch by Abstraction](patterns/branch-by-abstraction.md): Lets the old and the new choice exist side by side during a trial or a removal.
- [Architecture Fitness Function](patterns/architecture-fitness-function.md): An automatic check that stops new code from importing the library you are leaving, or from importing the chosen one outside its place.
- [Architecture Decision Records](patterns/architecture-decision-records.md): Records which library is the standard for a need and why, so that teams do not each add their own.

## Related pages
- [Choose a ready-made model, adapt an open one, or train your own](choose-a-model-or-train-your-own.md)
- [Add tests to code that nobody understands before changing it](add-tests-to-code-nobody-understands.md)
- [Add types, a linter or strict checks to an old codebase step by step](add-types-or-strict-checks-gradually.md)
- [Change a public API without breaking the programs that use it](change-a-public-api-without-breaking-clients.md)

## How it fits together
Our summary, not evidence.
1. Write down the problem, the cases you must support, and what happens if you do nothing.
2. List two or three options. Always include the built-in feature and writing the small part yourself.
3. Check the exact package name and its publisher on the project's own site. Harmful packages use similar names, and a suggested name may not exist.
4. Check each option for recent releases and fixes, number of active maintainers, open security problems, licence (also of the packages it brings in), supported versions, and size.
5. Build the hardest real case with the best option, not the example from its tutorial. Include errors, tests, deployment and debugging.
6. Estimate the cost of leaving. Count the files that would import it, and list the data, public interfaces and plugins that would depend on it.
7. Record the decision, the rejected options, the known costs, and what would make you decide again.
8. If you adopt it, name the old libraries it replaces and plan their removal. Add a check against new uses of the old ones.
9. If a trial has an unfinished list and nobody to finish it at the agreed date, remove it.

## What must stay true
- **There is one recorded choice for each common need.** Without a decision record, each team adds its own date or HTTP library. All of them must be learned, updated and shipped.
- **Every trial has an owner and an end date.** Without them, the experimental path stays half finished, and every change must still work with it.
- **Data that you must keep can be read without the library.** If only the library can read the stored format, removing it becomes a data migration as well as a code change.

## Tests worth having
- **Hardest case first:** In the trial, build the most difficult real feature, then make the library fail with a timeout, invalid input and a missing service. Expect: You can see the cause in your logs, and the failure does not need a change inside the library.
- **Removal rehearsal:** On a branch, replace the library in one real place and count what else had to change. Expect: The number of affected files is close to the estimate in the decision record.
- **All supported platforms:** Run the tests on the oldest and newest runtime versions that you support, including any proxy or special network setup. Expect: Results are the same, or the difference is written down.

## backstage/backstage
Backstage, a TypeScript framework for internal developer portals. It keeps numbered architecture decision records. License: Apache-2.0.

**Chose:** One standard library per need, and later the platform's own HTTP client in place of a library.

**Limits of this example:** The records give reasons but no measurements, and the date library record does not list the rejected options; those are in the linked issue. The move from node-fetch to the built-in client was not smooth, and one integration had to go back for a time.

**Code and documents:**
- The record names the need, the problem with the old library (size, changeable objects, end of development) and the result of having one standard. https://github.com/backstage/backstage/blob/c0844327254f/docs/architecture-decisions/adr010-luxon-date-library.md#L9-L36
- A later record replaces an earlier one, because the minimum Node.js version now includes a stable HTTP client. https://github.com/backstage/backstage/blob/c0844327254f/docs/architecture-decisions/adr014-use-fetch.md#L9-L15
- Old decisions stay readable, so people can see what changed. https://github.com/backstage/backstage/blob/c0844327254f/docs/architecture-decisions/index.md#L12-L13

**What the authors wrote** (the part after the quote is our reading):
- 2020-11-23 (issue): "Not picking a standardized library that supports the common use cases will likely cause multiple libraries to be used over time." The issue compares three date libraries by features and size before the record was written. It also names the risk of not deciding. https://github.com/backstage/backstage/issues/3401
- 2024-12-23 (pull request, merged): "since it was a bit more work to try to get it to use undici short term" Three weeks after most uses of node-fetch were removed, the GitLab integration went back to it temporarily. A standard needs room for an exception. https://github.com/backstage/backstage/pull/28283
- 2026-12-07 (pull request, merged): "No behavior change: signing is still limited to RSA keys with SHA-256 signatures" This pull request replaced an LGPL-licensed package with an MIT-licensed one behind a small internal function. The licence is the only difference it names. It does not explain the licence policy. https://github.com/backstage/backstage/pull/37382

## thunderbird/thunderbird-android
Thunderbird for Android and K-9 Mail, two email applications built from one codebase. License: Apache-2.0.

**Chose:** A new main language, introduced file by file, and a test library that fits it.

**Limits of this example:** The two records do not compare other options or report measured results. The repository still contains Java, so the language change is not complete.

**Code and documents:**
- New code uses Kotlin and old code is converted gradually. The record lists the costs as well as the gains. https://github.com/thunderbird/thunderbird-android/blob/fb74f0127de2/docs/engineering/adr/0001-switch-from-java-to-kotlin.md#L18-L34
- A similar interface made the change easier. All old tests were converted, so two libraries did not remain. https://github.com/thunderbird/thunderbird-android/blob/fb74f0127de2/docs/engineering/adr/0003-switch-test-assertions-from-truth-to-assertk.md#L18-L39
- The steps for one file. Tests come first, then the automatic conversion, then cleaning up. https://github.com/thunderbird/thunderbird-android/blob/fb74f0127de2/docs/contributing/java-to-kotlin-conversion-guide.md#L17-L26

**What the authors wrote** (the part after the quote is our reading):
- 2023-10-05 (pull request, merged): "provide historical context for everyone participating in the project" The authors wanted later contributors to find the reasons. https://github.com/thunderbird/thunderbird-android/pull/7221

## mastodon/mastodon
Mastodon, a social network server built with Ruby on Rails and a browser client built with the Vite tool. License: AGPL-3.0.

**Chose:** Its own small integration in place of a library that it had to change from outside.

**Limits of this example:** This is recent, and we found no report of the later upkeep cost. The Ruby part was replaced in one large pull request, after the Vite settings had been moved. Vite itself stayed. Only the code that connects it to Rails was replaced.

**Code and documents:**
- Before the change, Mastodon replaced methods inside the library while it was running. Such code can break with any library update. https://github.com/mastodon/mastodon/blob/b48468a34593/lib/vite_ruby/sri_extensions.rb#L21-L28
- The replacement covers two modes that Mastodon needs, the development server and prebuilt files. https://github.com/mastodon/mastodon/blob/aa681189f3ef/lib/vite/tagger.rb#L4-L16

**What the authors wrote** (the part after the quote is our reading):
- 2026-08-03 (pull request, merged): "is a good gem that does its job as expected, but in the case of Mastodon we had some issues that forced us to monkey patch it" The library was not bad. It did not fit two needs of Mastodon, so the authors had to change it from outside. ("Monkey patch" means to change another package's code at run time.) https://github.com/mastodon/mastodon/pull/40004
- 2026-08-03 (pull request, merged): "The new proxy integration is very straightforward since we don't need to support other frameworks" Their own version could be smaller because it serves one application. The pull request also adds tests. https://github.com/mastodon/mastodon/pull/40004

## curl/curl
curl, a widely used tool and C library for network transfers. The example is an optional HTTP engine based on hyper, a library written in Rust. License: curl (MIT style).

**Chose:** A trial that was ended and removed after four years.

**Limits of this example:** curl is a library with very broad compatibility needs, so its bar is higher than that of most applications. The result says little about hyper in other projects.

**Code and documents:**
- The written reasons for removal. Tests stayed disabled, few people knew both languages and HTTP well, few users asked for it, and every change cost double. https://github.com/curl/curl/blob/7b12c36ca972/docs/DEPRECATE.md#L32-L54
- Users were asked to object before the removal. https://github.com/curl/curl/blob/7b12c36ca972/docs/DEPRECATE.md#L9-L13

**What the authors wrote** (the part after the quote is our reading):
- 2020-12-18 (commit): "As the first (optional) HTTP backend alternative instead of native" The trial was a build option, so the normal engine stayed in place and the trial could be removed. https://github.com/curl/curl/commit/c263e583c286
- 2024-10-03 (commit): "not a single soul has yet spoken up in" After the end was announced, nobody defended the feature and it broke faster, so the date was moved forward. https://github.com/curl/curl/commit/7b12c36ca972
- 2024-12-21 (commit): "hyper: drop support" The code, build detection, documentation, special test rules and test jobs were all removed together. https://github.com/curl/curl/commit/fc3e1cbc508f

## Lessons
- Prefer what you already have when it covers your real cases, and check again when your platform gets a new version. Backstage replaced a library choice when Node.js gained the feature.
- Judge the cost of leaving before you adopt. curl could end its trial because the old engine was still there.
- Count your workarounds. When you change a library's internals to make it fit, compare that with writing the small part you use, as Mastodon did.
- Check that people on your team can fix problems in it. curl needed people who knew C, Rust and HTTP, and did not find enough of them.
- Finish the replacement. Thunderbird converted all old tests, so no one has to know two test libraries.
- Check the licence before you ship, including the packages that come with the library. Ask a lawyer when the result matters, because this page is not legal advice.
- A replacement library can also stop. For what to do then, see upgrade-a-framework-or-replace-a-dependency.

## What this does not show
No example compares the total cost of adopting with the cost of writing it, and none measures team speed before and after. We found no case here of a whole web framework being chosen, only a language, libraries and one engine. Download counts and stars were not used as reasons. The checks for security problems and maintainers in the steps above are our advice and are not shown by these projects.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/adopt-a-framework-or-library/
