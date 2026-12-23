# Structure a mobile app: modules, state, offline data and shared code

Decide how to divide a mobile app into parts, where the state of a screen lives, how screens get their data, and how much code Android and iOS share. The app must also survive being closed by the system, and old versions of it stay in use for a long time.

## In short

**Usual way:** The usual app has a screen layer and a data layer, repositories in front of the data, and state that flows in one direction. Google strongly recommends these layers for Android, also in small apps. Many separate modules are for larger apps, and a full offline mode is for apps that must work without a network. For React Native, the official advice is to start with a framework such as Expo.

**Choices:**
- One module with clear layers (screen, logic, data). Fits when: The app is small and one or two people work on it.
- Separate modules by feature, each with a small public part and a private part. Fits when: Several people work at the same time, or two apps share features.
- One direction for data: a screen sends actions, one place changes the state, the screen draws the state. Fits when: Screens have loading, error and edit states, or data arrives while the user is typing.
- Local database as the source for screens, filled by a sync in the background. Fits when: The app must open quickly or work without a network.

**Traps:**
- **Closing the app at any moment does not crash the next start or silently lose accepted input.** Without saved state, the user returns from the camera to an app that has forgotten why it opened the camera.
- **A change made offline reaches the server, or the user learns that it failed.** Without a stored queue, a message deleted in a train comes back the next day.
- **The current server still answers every app version you say you support.** Without a check, a removed field breaks people who have not updated, and a server release cannot update their app.
- **Data and queue entries written by an old app version can be read by the new one.** Without migrations, an update crashes at start on exactly the devices with the most unsent work.

**Try first:** Open an edit screen, start the camera or file picker, kill the app process, then return. Expect: The screen comes back with its input, or a clear message says what was lost.

**Sources:**
- Android Developers, recommendations for Android architecture: "Create repositories even if they contain only a single data source." https://developer.android.com/topic/architecture/recommendations
- Dropbox, a file storage product, 2019: A small mobile team began in 2013 to share logic between both apps in C++. They had to build their own tools, and debugging was hard. When the first C++ developers left, they tried for over a year to hire a replacement without success. They went back to Swift and Kotlin. https://dropbox.tech/mobile/the-not-so-hidden-cost-of-sharing-code-between-ios-and-android
- thunderbird/thunderbird-android: Feature modules with a public and an internal part, a data flow in one direction, and local storage with a queue for server changes. https://github.com/thunderbird/thunderbird-android/blob/fb74f0127de2/docs/engineering/adr/0007-project-structure.md#L149-L157
- immich-app/immich: One shared app, a local SQLite database behind repositories, and a shared core in Rust for some image work. https://github.com/immich-app/immich/blob/ca99c08a4eca/mobile/AGENTS.md#L8-L9
- bitwarden/android: Differently from Immich: an Android app in Kotlin. Shared library modules, one state per screen, and repositories. https://github.com/bitwarden/android/blob/a75141960e84/docs/ARCHITECTURE.md#L116

## Choices
- **One module with clear layers (screen, logic, data).** Fits when: The app is small and one or two people work on it. Costs: Nothing stops one feature from using the inside of another. Splitting later touches many files.
- **Separate modules by feature, each with a small public part and a private part.** Fits when: Several people work at the same time, or two apps share features. Costs: More build files and names to learn. Moving old code takes years, and old and new structure exist side by side.
- **One direction for data: a screen sends actions, one place changes the state, the screen draws the state.** Fits when: Screens have loading, error and edit states, or data arrives while the user is typing. Costs: More code for a simple screen. The state object can become large.
- **Local database as the source for screens, filled by a sync in the background.** Fits when: The app must open quickly or work without a network. Costs: You must handle sync, conflicts, a queue of unsent changes, and changes to the database on devices you cannot reach.
- **Ask the server each time, with a small cache.** Fits when: Data is useless when old, or the user is always online. Costs: Every screen needs a waiting and an error state, and nothing works offline.
- **One shared codebase for Android and iOS, such as Flutter or React Native.** Fits when: Both apps do the same things and one team builds them. Costs: Camera, files and background work still need code for each system, and the app depends on the framework's releases.
- **Native apps, with or without a shared core for difficult logic.** Fits when: The app is deeply tied to the system, or there are people for each platform. Costs: Screens and most fixes are made twice. A shared core adds a second language and build.

## What most teams do
The usual app has a screen layer and a data layer, repositories in front of the data, and state that flows in one direction. Google strongly recommends these layers for Android, also in small apps. Many separate modules are for larger apps, and a full offline mode is for apps that must work without a network. For React Native, the official advice is to start with a framework such as Expo.

**The examples below:** Bitwarden and Thunderbird use the usual parts of repositories and one-way state, but have more modules than a small team needs. Immich adds a shared Rust core for image work, which an ordinary app does not need.
- Android Developers, recommendations for Android architecture (official docs): "Create repositories even if they contain only a single data source." The platform's own advice marks a clear data layer as strongly recommended, and allows packages in place of modules in small apps. https://developer.android.com/topic/architecture/recommendations
- Android Developers, guide to app modularization (official docs): "Going too fine-grained will make the overhead a burden" The official guide says that the number of modules must fit the size of the code. https://developer.android.com/topic/modularization
- React Native documentation, get started (official docs): "if you're building a new app with React Native, we recommend using a framework" The usual start for shared Android and iOS code in React Native is a framework. https://reactnative.dev/docs/environment-setup

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Dropbox, a file storage product, 2019:** A small mobile team began in 2013 to share logic between both apps in C++. They had to build their own tools, and debugging was hard. When the first C++ developers left, they tried for over a year to hire a replacement without success. They went back to Swift and Kotlin. "This overhead ended up being more expensive than just writing the code twice." **For you:** Avoid a shared core in a language that your mobile developers do not want to work in. The article is about a home-made C++ solution. It does not show that Flutter or React Native fail in the same way. https://dropbox.tech/mobile/the-not-so-hidden-cost-of-sharing-code-between-ios-and-android
- **Shopify, a platform for online shops, 2025:** They moved all their apps to one shared codebase over five years and report that features are no longer built twice. They still need people who know Android and iOS well, and they keep background sync and widgets in native code. Debugging is worse, and each framework update takes much work. "100% React Native should be an anti-goal." **For you:** One shared codebase is a good start for a small team that builds the same features on both systems. Plan for some native code and for regular framework updates. https://shopify.engineering/five-years-of-react-native-at-shopify
- **Slack, a team chat product, 2022:** Most code of both apps was in one large part, which made builds slow and ownership unclear. They moved it into feature, service and library modules with rules about who may use whom. Build tools and scripts that create a module were a large part of the work. "we required that each module have a clear owner" **For you:** Modules helped a company with many mobile teams. With a few developers, start with layers in one module, and split when builds or conflicts between people hurt. https://slack.engineering/stabilize-modularize-modernize-scaling-slacks-mobile-codebases-2/

## Patterns in it
- [Modular Monolith](patterns/modular-monolith.md): Divides one app into feature modules with a public and a private part.
- [Unidirectional Data Flow](patterns/unidirectional-data-flow.md): Lets state change in one place only, in answer to actions.
- [Repository](patterns/repository.md): Stands between the logic and the data sources, so that a database or server call can change without changing screens.
- [Offline-First Architecture](patterns/offline-first.md): Shows local data first and syncs in the background.
- [Idempotent Operations](patterns/idempotent-operations.md): Makes a queued change safe to send again after a crash.
- [API Versioning](patterns/api-versioning.md): Keeps old app versions working while the server changes.
- [Feature-First Organization](patterns/feature-first-organization.md): The choice of separate modules by feature, so that people can work on different features at the same time.
- [Model-View-ViewModel](patterns/mvvm.md): Holds the state of a screen outside the drawing code, so that it can be tested and is changed in one place.
- [OpenAPI Contract](patterns/openapi-contract.md): In the Immich example, a build check stops API changes that would break installed apps.

## Related pages
- [Keep an application usable without a connection and send the changes later](work-offline-and-sync-later.md)
- [Let several people edit the same document at the same time](edit-one-document-together.md)
- [Choose an API style: REST, GraphQL, gRPC or messages](choose-an-api-style.md)
- [Change a public API without breaking the programs that use it](change-a-public-api-without-breaking-clients.md)

## How it fits together
Our summary, not evidence.
1. Start with layers inside one module. Create a feature module when a second person or a second app needs a boundary.
2. Give each screen one state object. Results of slow work come back as actions, so they do not change the state directly.
3. Let screens and their logic use a repository. Server and database types stay behind it.
4. Read from the local database. Write a user's offline change and its queue entry in one transaction, then send the queue in order.
5. Sort the data into three groups. Large or valuable data goes to the database, a few small values (an ID, entered text) go to the state that the system saves, and secrets go to the system's protected key storage. When a user logs out, remove the local data and warn about unsent changes.
6. On resume, assume that running work may be frozen or lost. Cancel it and start again in a way that is safe to repeat.
7. Test each server change against the oldest supported app version. Prefer to add optional fields, and publish what the server can do instead of guessing from a version number.
8. Decide early how to tell a user that an app version is too old, because you cannot add this message to versions already installed. Release to a small share of users first, because an installed version cannot be taken back.

## What must stay true
- **Closing the app at any moment does not crash the next start or silently lose accepted input.** Without saved state, the user returns from the camera to an app that has forgotten why it opened the camera.
- **A change made offline reaches the server, or the user learns that it failed.** Without a stored queue, a message deleted in a train comes back the next day.
- **The current server still answers every app version you say you support.** Without a check, a removed field breaks people who have not updated, and a server release cannot update their app.
- **Data and queue entries written by an old app version can be read by the new one.** Without migrations, an update crashes at start on exactly the devices with the most unsent work.

## Tests worth having
- **System closes the app:** Open an edit screen, start the camera or file picker, kill the app process, then return. Expect: The screen comes back with its input, or a clear message says what was lost.
- **Suspended during sync:** Hold a sync request open, suspend the app, then resume it. Expect: A new sync starts, and the old one cannot overwrite its result.
- **Offline queue:** Make three dependent changes offline, kill the app, then go online. Lose the answer to the first request. Expect: The changes are applied once and in order. A permanent error is visible to the user.
- **Update from an old version:** Install the oldest supported version, add data and unsent changes, then install the new version over it. Expect: Data and unsent changes are still there.
- **Version differences:** Run the oldest supported app with the new server. If users host the server, also run the new app with the oldest server. Expect: Both work, or show a clear message.

## thunderbird/thunderbird-android
Thunderbird and K-9 Mail for Android, two email apps from one codebase with a long history. License: Apache-2.0.

**Chose:** Feature modules with a public and an internal part, a data flow in one direction, and local storage with a queue for server changes.

**Limits of this example:** This is the target and the move is not finished. The queue is in the older code, and a comment there says that local changes should be undone and the user told when a queued command fails, which is still to do. The rule for repositories has the status Proposed. In the task for the module split, the automatic check was still open when the task was closed.

**Code and documents:**
- The authors list the costs of modules as well as the benefits. https://github.com/thunderbird/thunderbird-android/blob/fb74f0127de2/docs/engineering/adr/0007-project-structure.md#L149-L157
- Other areas may use only the public part of a module. https://github.com/thunderbird/thunderbird-android/blob/fb74f0127de2/docs/engineering/adr/0009-api-internal-split.md#L25-L33
- Data access spread through the code made a change of database hard. This is a main reason given for the proposed repositories. https://github.com/thunderbird/thunderbird-android/blob/fb74f0127de2/docs/engineering/adr/0010-adopt-project-wide-repository-pattern.md#L8-L14
- Queued commands run in order. A temporary error stops the queue. A permanent or unexpected one removes the command and only writes a log entry. https://github.com/thunderbird/thunderbird-android/blob/fb74f0127de2/legacy/core/src/main/java/com/fsck/k9/controller/MessagingController.kt#L754-L806
- New code still reads and writes the old stored format of queued commands. https://github.com/thunderbird/thunderbird-android/blob/fb74f0127de2/legacy/core/src/main/java/com/fsck/k9/controller/LegacyFolderIdJsonAdapter.kt#L9-L15

**What the authors wrote** (the part after the quote is our reading):
- 2025-12-04 (issue): "doesn't reflect our initial intention to split between code that is used and shared accross features" The first names of the two parts were unclear, so people disagreed about what belongs in the public part. The rules were written down later. https://github.com/thunderbird/thunderbird-android/issues/10197
- 2026-07-26 (commit): "If Android killed the app process while the camera was in the foreground" The address of the photo was only in memory, so the app crashed on return. It is now saved, and a message appears if it cannot be restored. https://github.com/thunderbird/thunderbird-android/commit/1832315e7b5d

## immich-app/immich
Immich, a photo server that people host themselves, with one Flutter app for Android and iOS. License: AGPL-3.0-only.

**Chose:** One shared app, a local SQLite database behind repositories, and a shared core in Rust for some image work.

**Limits of this example:** The app is divided mainly by layer, not by feature, and its notes call several older folders legacy. The version check in the login form compares only the first number of the version and gives only a warning. People who host the server decide when to update it, so new apps also meet old servers, which many products do not have.

**Code and documents:**
- The direction of dependencies for new code, and which folders are old. https://github.com/immich-app/immich/blob/ca99c08a4eca/mobile/AGENTS.md#L8-L9
- A change to the server API is compared with the main branch, and a breaking change fails. https://github.com/immich-app/immich/blob/ca99c08a4eca/.github/workflows/check-openapi.yml#L30-L36
- A newly required answer field needs a default in the app, because older servers do not send it. https://github.com/immich-app/immich/blob/ca99c08a4eca/mobile/test/openapi_patches_coverage.dart#L52-L58
- The app confirms a batch only after handling it. Our reading is that a crash in between makes the server send it again. https://github.com/immich-app/immich/blob/ca99c08a4eca/mobile/lib/domain/services/sync_stream.service.dart#L178-L187

**What the authors wrote** (the part after the quote is our reading):
- 2024-09-22 (pull request, merged): "we need to move to repositories for a smooth transition" The team wanted another database on the device. It first added a check that stops new files from using the old one directly. https://github.com/immich-app/immich/pull/12840
- 2026-07-13 (pull request, merged): "its task stays referenced but frozen" After a suspension the app thought that a sync was still running and never started a new one. It now cancels old work on resume. https://github.com/immich-app/immich/pull/29870
- 2026-09-09 (pull request, merged): "one thumbhash decoder in rust replaces the java copy on android, the swift copy on ios" Even a shared Flutter app had copies of the same logic for each system. The text also says that bad input crashed the old Swift copy. https://github.com/immich-app/immich/pull/31367
- 2026-10-06 (pull request, merged): "Rather than clients incorrectly relying on server's semver to opt-in to new features" The version number was a poor sign of what a server can do, so the server now publishes a separate feature level. https://github.com/immich-app/immich/pull/32178

## bitwarden/android
Bitwarden's password manager and authenticator apps for Android. License: GPL-3.0.

**Chose:** Differently from Immich: an Android app in Kotlin. Shared library modules, one state per screen, and repositories.

**Limits of this example:** Modules are divided by layer and by app, not by feature. The guide says to save screen state, but the code for vault items no longer writes it. The public commits give no reason. Our interpretation is that a vault item holds secrets, so do not copy the guide without asking what is in the state.

**Code and documents:**
- Results of slow work must come back as an action, so all state changes happen in one function, one after another. https://github.com/bitwarden/android/blob/a75141960e84/docs/ARCHITECTURE.md#L116
- The base class puts the rule into code with one queue of actions. https://github.com/bitwarden/android/blob/a75141960e84/ui/src/main/kotlin/com/bitwarden/ui/platform/base/BaseViewModel.kt#L53-L69
- The general advice to save state for the case that the system closes the app. https://github.com/bitwarden/android/blob/a75141960e84/docs/ARCHITECTURE.md#L129
- The vault item screen is an exception to that advice. https://github.com/bitwarden/android/blob/a75141960e84/app/src/main/kotlin/com/x8bit/bitwarden/ui/vault/feature/item/VaultItemViewModel.kt#L111-L117
- One feature is turned on only when the server is new enough. https://github.com/bitwarden/android/blob/a75141960e84/app/src/main/kotlin/com/x8bit/bitwarden/data/platform/manager/FeatureFlagManagerImpl.kt#L50-L54

**What the authors wrote** (the part after the quote is our reading):
- 2023-12-12 (commit): "Stop persisting view-item state to SavedStateHandle" Saving was removed from this screen on purpose. The message does not say why. https://github.com/bitwarden/android/commit/4e686fcc2eca
- 2025-05-12 (pull request, merged): "fixes a crash caused when an older server version that does not support the" A field missing from an older server crashed the newest app. Fields from a server need a safe default. https://github.com/bitwarden/android/pull/5174

## Lessons
- Put a repository in front of the data before you need to change the database. Immich did this first, and a Thunderbird record proposes the same, both to replace local storage.
- Treat being closed and being frozen as two problems. Thunderbird lost a value from memory, while Immich kept a task that never ended.
- Decide what to save for each screen. Saving everything is wrong when the state holds secrets or is large.
- Check version differences automatically. Immich tests API changes in two ways, and Bitwarden shows the crash that such a check should find.
- A shared codebase does not remove all code for each system. Compare the real list of system features before you choose.
- Do not split a small app into many modules in advance. Thunderbird's own decision record names the costs.

## What this does not show
We read the code and did not run it. No project here measured whether modules, one-way data flow or shared code made work faster or reduced errors. All three are mature open-source apps, so they say little about a first version. The steps about staged releases, protected key storage and logout are our advice. We have no example of a React Native app or of a forced update.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/structure-a-mobile-app/
