# Choose where frontend state lives, and whether you need a state library

Decide where each piece of data in a web frontend is kept, who may change it, and how it becomes fresh again.

## In short

**Usual way:** The usual start is state inside components, and a query library for data from the server. A small shared store is added only when distant parts need the same value. Surveys show that Redux was long the most used store and that smaller ones such as Zustand are growing fast. You need one large store when many views change the same items at the same time.

**Choices:**
- Inside the component, passed down to its children. Fits when: One part of the page uses it, such as an open menu or the text being typed. Start here.
- In the address bar. Fits when: A person should be able to reload, share or go back to it, such as filters, sorting, page number, open tab or selected item.
- In a cache for server data (a query library). Fits when: The server owns the data and the browser only has a copy. The library handles loading, errors, repeated requests and refreshing.
- In a form library or the form component. Fits when: A person is editing and has not saved yet. The unsaved text is separate from the saved data.

**Traps:**
- **Each value has one owner.** Without unidirectional-data-flow, a list and a detail page keep their own copies. The user renames an item and still sees the old name.
- **A late answer never replaces newer data.** If a response is merged into a value that was read before the request, a slow answer removes what arrived in between.
- **A refused change is taken back, and what the user typed is kept.** With optimistic-ui-updates but no undo, the page shows a success that never happened. If the form was already cleared, the text is lost.
- **After a change, every view of the item becomes fresh.** Without cache-invalidation, the detail page is right and the list is old until a full reload.

**Try first:** Hold back the first response, let a second and newer one finish, then release the first. Expect: The page shows the newer data and nothing is missing.

**Sources:**
- State of React 2025, state management: "Many respondents do not use state management tools at all" https://2025.stateofreact.com/en-US/libraries/state-management/
- Basedash, a startup with a tool to view and edit databases in the browser, 2022: Basedash kept server data in React Query for about a year. The same record could be stored in the results of several requests, so it was easy to forget a copy after an edit. Many bugs came from request keys that did not match. The team moved to one Redux store that keeps each record once, by id. It reports fewer bugs, without numbers. https://www.basedash.com/blog/why-we-had-to-move-away-from-react-query
- getsentry/sentry: A query cache for server data, small stores for a few shared values, and the address bar for some page parameters. The old store library (Reflux) was removed step by step. https://github.com/getsentry/sentry/blob/6a0289f7a595/static/AGENTS.md#L45-L47
- gitlabhq/gitlabhq: Component state first. Then the cache of its GraphQL client (Apollo), or small Pinia stores. New Vuex stores are not allowed. https://github.com/gitlabhq/gitlabhq/blob/d7b9a6176ab4/doc/development/fe_guide/state_management.md#L25-L37
- mastodon/mastodon: One global Redux store for posts, accounts, timelines, open windows and more. It is still in use and is being modernised. https://github.com/mastodon/mastodon/blob/aa681189f3ef/app/javascript/mastodon/reducers/statuses.js#L110-L117

## Choices
- **Inside the component, passed down to its children.** Fits when: One part of the page uses it, such as an open menu or the text being typed. Start here. Costs: If distant parts need the same value, it must be moved up and passed through many components.
- **In the address bar.** Fits when: A person should be able to reload, share or go back to it, such as filters, sorting, page number, open tab or selected item. Costs: Values are text and can be edited by anybody, so they must be checked. Back and Forward must work. Never put secrets here.
- **In a cache for server data (a query library).** Fits when: The server owns the data and the browser only has a copy. The library handles loading, errors, repeated requests and refreshing. Costs: You must name each copy with a key, and decide how old it may be and what makes it old. A wrong key or a forgotten refresh shows old data.
- **In a form library or the form component.** Fits when: A person is editing and has not saved yet. The unsaved text is separate from the saved data. Costs: You must decide what happens when the saved data changes during editing, and how a draft survives an error or a reload.
- **In a small shared store.** Fits when: Distant parts of the page share state that belongs to the browser, such as the current selection in an editor or a queue of messages. Costs: Everything can read it, so it tends to grow. Without rules it becomes a second copy of server data.
- **In one global store with all shared data.** Fits when: Many views show the same items and live updates must change them everywhere, as in a social feed or a chat. Costs: You write loading, errors, refreshing and undoing yourself. Moving away later takes many steps.

## What most teams do
The usual start is state inside components, and a query library for data from the server. A small shared store is added only when distant parts need the same value. Surveys show that Redux was long the most used store and that smaller ones such as Zustand are growing fast. You need one large store when many views change the same items at the same time.

**The examples below:** GitLab's rule to start with component state and Sentry's use of a query cache match the usual way. Mastodon's single Redux store is a special case for new projects, and suits a feed where one post appears in many places.
- State of React 2025, state management (survey): "Many respondents do not use state management tools at all" In 2025, many React developers managed with the built-in functions. TanStack Query was the most frequent extra answer. https://2025.stateofreact.com/en-US/libraries/state-management/
- Redux FAQ, general (official docs): "Not all apps need Redux." The makers of a widely used store say that it is not a default for every application. https://redux.js.org/faq/general
- Redux style guide (official docs): "we recommend using RTK Query as the default approach for data fetching and caching in a Redux app" Even inside Redux, the official advice is a query cache for server data and local state for forms. https://redux.js.org/style-guide/

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Basedash, a startup with a tool to view and edit databases in the browser, 2022:** Basedash kept server data in React Query for about a year. The same record could be stored in the results of several requests, so it was easy to forget a copy after an edit. Many bugs came from request keys that did not match. The team moved to one Redux store that keeps each record once, by id. It reports fewer bugs, without numbers. "You need to know every place where the data could exist in the React Query store." **For you:** A request cache is a good start when screens mostly read. If users edit the same records on many screens and must see the change at once, a store with one copy of each record can be better. https://www.basedash.com/blog/why-we-had-to-move-away-from-react-query
- **Wecasa, a French company for services at home, 2025:** Wecasa kept server data in Redux and wrote the loading and updating code by hand. It now moves one module at a time to React Query, over about a year, during normal work. With the default settings some data was requested twice, and a fresh time of one second solved this. "Most of our ducks are independent and can be migrated one by one" **For you:** You can move server data out of a global store in small parts without stopping other work. Watch the number of requests after each part. The move was not finished when the article was written. https://dev.to/wecasa/letting-the-ducks-fly-how-were-switching-from-redux-to-react-query-559c

## Patterns in it
- [Unidirectional Data Flow](patterns/unidirectional-data-flow.md): Data goes down to components and changes go up as events, so each value has one owner.
- [Redux (Centralized Store)](patterns/redux.md): One global store that is changed only through named actions.
- [Stale-While-Revalidate](patterns/stale-while-revalidate.md): Shows the saved copy at once and gets a fresh one in the background.
- [Cache Invalidation](patterns/cache-invalidation.md): Marks copies as old after a change, so that they are loaded again.
- [Optimistic UI Updates](patterns/optimistic-ui-updates.md): Shows a change before the server confirms it, and takes it back if the server refuses.
- [Component-Based Architecture](patterns/component-based-architecture.md): The first choice on that page keeps state in the component that uses it and passes it down to its children.

## Related pages
- [Structure a mobile app: modules, state, offline data and shared code](structure-a-mobile-app.md)
- [Cache expensive reads without leaving stale data behind after a write](cache-with-safe-invalidation.md)

## How it fits together
Our summary, not evidence.
1. For each value, ask who owns it. The server: use a query cache. The address: read it from there. An unsaved edit: keep it in the form. One component: keep it there.
2. Keep one owner. Calculate other values from it, and do not copy it into a second place.
3. Use a shared store only for what is left. Keep it small, and read single fields so that unrelated changes do not redraw the page.
4. Give each cached copy a key with everything that changes the answer, such as the organisation, filters and page number.
5. After a successful change, use the server's answer to update the cache, then mark all lists that contain the item as old. If the same record appears in many cached answers, check that all copies change together. If that becomes hard work, a store that keeps each record once is the better choice.
6. Use an optimistic change only if it is small, usually succeeds and is easy to undo. Stop running reads of the same data first, or an old answer can replace the change. Otherwise show that it is being saved, and keep the user's text.
7. On logout or a change of account, clear every store and cache, also those saved in the browser and in other open tabs. Ignore answers that arrive for the old account.

## What must stay true
- **Each value has one owner.** Without unidirectional-data-flow, a list and a detail page keep their own copies. The user renames an item and still sees the old name.
- **A late answer never replaces newer data.** If a response is merged into a value that was read before the request, a slow answer removes what arrived in between.
- **A refused change is taken back, and what the user typed is kept.** With optimistic-ui-updates but no undo, the page shows a success that never happened. If the form was already cleared, the text is lost.
- **After a change, every view of the item becomes fresh.** Without cache-invalidation, the detail page is right and the list is old until a full reload.

## Tests worth having
- **Answers in the wrong order:** Hold back the first response, let a second and newer one finish, then release the first. Expect: The page shows the newer data and nothing is missing.
- **The server refuses:** Make the save request fail after an optimistic change, and once more with a validation error. Expect: The old value returns, the error is visible, and typed text is still in the form.
- **Two quick changes:** Change the same item twice before the first answer arrives, and let the first one fail. Expect: The final page matches the server after refreshing.
- **Address bar:** Set filters, open an item, press Back and Forward, reload, and open the address in a new window. Also try a wrong value. Expect: The same view appears each time. A wrong value falls back to a default.
- **Change of account:** Log out and log in as another user in the same tab. Expect: Nothing from the first user appears, not even for a moment.

## getsentry/sentry
Sentry, an error-monitoring platform with a large React frontend. License: FSL-1.1-ALv2.

**Chose:** A query cache for server data, small stores for a few shared values, and the address bar for some page parameters. The old store library (Reflux) was removed step by step.

**Limits of this example:** The move is not complete. Projects are still in a store and in the query cache, so one update must write to both, and a comment admits that they can differ. Most stores were changed one at a time in about two weeks in November 2026. The pull requests we read give no number for speed or fewer bugs. The licence restricts competing use, and each version becomes Apache 2.0 later.

**Code and documents:**
- The rule for server data. Every query must say how long its copy counts as fresh, and keys are not written by hand. https://github.com/getsentry/sentry/blob/6a0289f7a595/static/AGENTS.md#L45-L47
- Most project settings change at once. The short name in the address does not, because other code reacts to it. https://github.com/getsentry/sentry/blob/6a0289f7a595/static/app/utils/project/useUpdateProject.tsx#L56-L65
- The whole cycle. Keep the old value, put it back after an error, and load again at the end. The comment names the remaining risk with parallel changes. https://github.com/getsentry/sentry/blob/6a0289f7a595/static/app/utils/project/useUpdateProject.tsx#L116-L140
- New data is merged inside the store, against the newest state. https://github.com/getsentry/sentry/blob/6a0289f7a595/static/app/stores/projectsStore.tsx#L45-L57

**What the authors wrote** (the part after the quote is our reading):
- 2026-06-24 (pull request, merged): "If an error happens, the old behavior would lose your draft" Comments no longer appear before the server answers. The page waits, then updates the cache. The author also found the old way confusing, because the list updated later. https://github.com/getsentry/sentry/pull/118317
- 2026-07-01 (commit): "even when the save ultimately fails" An optimistic change of a project's short name opened a "project moved" message too early, and hid the real error. https://github.com/getsentry/sentry/commit/b3c35131f8d5
- 2026-10-27 (commit): "so stack trace links elsewhere depended on visiting those pages first" Server data in a hand-filled store was there only if another page had loaded it. A shared query replaced two stores. https://github.com/getsentry/sentry/commit/a2bb12d9b11f
- 2026-11-18 (commit): "Whether it happens depends on which request returns first, which is why it was hard to reproduce." A late answer replaced the full project list with one project. The author says that the bug is older than the move to the new store library, so a new library alone does not fix this. https://github.com/getsentry/sentry/commit/e96b070e7c17
- 2026-12-16 (commit): "so a URL update could overwrite the widget's selection" Filters in the address need care. The code must tell Back and Forward apart from an ordinary change of the address. https://github.com/getsentry/sentry/commit/d5ae0def70a0

## gitlabhq/gitlabhq
GitLab, a large platform for source code and CI with a Vue frontend. License: MIT, except for the parts marked otherwise.

**Chose:** Component state first. Then the cache of its GraphQL client (Apollo), or small Pinia stores. New Vuex stores are not allowed.

**Limits of this example:** These are written rules, and they do not prove that all code follows them. The advice to use one GraphQL client for both server data and local state depends on having a GraphQL API. The document itself calls that way more complex than Pinia for local state. This repository is a mirror, and we found no commit in it that explains the change.

**Code and documents:**
- A library is the second step, for state that distant components share. https://github.com/gitlabhq/gitlabhq/blob/d7b9a6176ab4/doc/development/fe_guide/state_management.md#L25-L37
- Why two global solutions in one app are not recommended, and the rule not to copy data between them. https://github.com/gitlabhq/gitlabhq/blob/d7b9a6176ab4/doc/development/fe_guide/state_management.md#L89-L107
- How to empty an old store. Sort its content into fixed values, changing values, calculated values and API data, and give each a simpler home. https://github.com/gitlabhq/gitlabhq/blob/d7b9a6176ab4/doc/development/fe_guide/migrating_from_vuex.md#L27-L43
- The rule that should keep the new stores from growing like the old ones. https://github.com/gitlabhq/gitlabhq/blob/d7b9a6176ab4/doc/development/fe_guide/pinia.md#L24-L29

## mastodon/mastodon
Mastodon, a social network server with a React web app. License: AGPL-3.0-only.

**Chose:** One global Redux store for posts, accounts, timelines, open windows and more. It is still in use and is being modernised.

**Limits of this example:** The same post appears in many timelines, which suits one shared store, but we found no text by the authors that gives this as the reason. The app writes its own code for loading and undoing. Undoing a "favourite" sets a fixed value and does not restore the earlier one, so quick repeated clicks could leave a wrong value until the post is loaded again. That is our reading of the code. We did not run it.

**Code and documents:**
- The mark changes when the request starts, and changes back if it fails. https://github.com/mastodon/mastodon/blob/aa681189f3ef/app/javascript/mastodon/reducers/statuses.js#L110-L117
- After success, the server's version of the post replaces the local one. https://github.com/mastodon/mastodon/blob/aa681189f3ef/app/javascript/mastodon/actions/interactions.js#L56-L67
- Server data and interface state are in the same store. https://github.com/mastodon/mastodon/blob/aa681189f3ef/app/javascript/mastodon/reducers/index.ts#L45-L83

**What the authors wrote** (the part after the quote is our reading):
- 2024-05-22 (pull request, merged): "This is not mutable once initially loaded, and it does not make sense to store it into Redux" The login token left the store. It never changes there, and the store is easy to copy into a bug report. https://github.com/mastodon/mastodon/pull/30275
- 2024-05-23 (pull request, merged): "writing Redux actions that perform API requests requires a lot of boilerplate and is not easily typed" The project kept Redux and wrote a helper for requests. This is the work that a query library would do. https://github.com/mastodon/mastodon/pull/30270
- 2026-04-28 (pull request, merged): "in favor of loading them from IndexedDB" Custom emoji left the old part of the store for a database in the browser. The author says that two caches still exist for now. https://github.com/mastodon/mastodon/pull/38825

## Lessons
- Sort state before you choose a library. GitLab first sorts an old store into fixed values, changing values, calculated values and API data.
- Do not keep server data in a hand-filled store without a reason. In Sentry, some links worked only after another page had filled the store.
- A new store library does not fix a race. Merge into the newest state, not into a copy that was read before the request.
- Use optimistic changes only where a mistake is cheap. Sentry keeps them for most settings and removed them for comments and for a name that is part of the address.
- Replace a store step by step. Sentry kept the methods of its stores where it could, so that most callers did not change.
- A global store can stay if it works. Mastodon improves its store and removes what does not belong there.

## What this does not show
No example measures speed, bugs or work before and after a change of library. No example tests a form that is open while another person saves the same item, or the clearing of data after logout. The advice for forms and for logout is ours. A small application may need no library at all, but all three examples are large.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/choose-where-frontend-state-lives/
