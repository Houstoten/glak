# Let other people extend your product without breaking it

Load extra features written by other teams or customers, give them a stable way to use your product, and keep the product running when one of them is incompatible, tampered with, slow or crashing.

## In short

**Usual way:** Most products never need plugins; webhooks and an API are enough. Where plugins exist, the common form is simple. They are packages that run inside the main program and are called through named hooks, as in WordPress and many Python tools, and the administrator trusts what is installed. Separate processes and package signatures are for products that load code from many unknown authors, or that must survive a plugin crash.

**Simpler option:** Offer an HTTP API and webhooks, so that extensions run on their authors' servers. If code must live inside the product, start with a few named interfaces, implementations compiled into the build, and a setting that turns each one on. For authors you trust, plugins inside the main program with named hooks are the usual way, as in WordPress or Python tools. They are simple and fast, but a faulty one can stop the product, and a hostile one can read everything.

**Too much when:** All extensions are written and released by your own team. Use ordinary modules in one codebase. Customers only need to react to events. Webhooks and an API are enough.

**Traps:**
- **A crash in a plugin does not end the core product.** One faulty plugin closes the whole application, and users lose their work.
- **A plugin never starts on a host version that it does not support.** After an upgrade, users see random errors from missing functions instead of "needs a newer version".
- **A changed or unapproved package is refused before its code runs.** An attacker who can replace one plugin file gets the plugin's access, and nobody sees a warning.
- **A crashed plugin either comes back or is clearly shown as failed.** The feature silently disappears until someone restarts the product, or endless restarts fill the logs.

**Try first:** Make a plugin exit in the middle of a call from the core. Expect: The caller gets a transport error, the core keeps running, and the plugin restarts.

**Sources:**
- WordPress Plugin Handbook, hooks: "They make up the foundation for how plugins and themes interact with WordPress Core" https://developer.wordpress.org/plugins/hooks/
- David Teller, a developer who worked on Firefox at Mozilla, 2020: Firefox add-ons could use almost any internal part of the browser. Every internal change could break add-ons, so work on speed and security became slower for years. Mozilla finally replaced the system with a small, fixed interface, and some users were still hurt years later. https://yoric.github.io/post/why-did-mozilla-remove-xul-addons/
- microsoft/vscode: Extensions run in a separate process. If it reports an exit but is still alive a second later, it is killed. https://github.com/microsoft/vscode/blob/9cb567748fa4/src/vs/platform/extensions/electron-main/extensionHostStarter.ts#L72-L103
- mattermost/mattermost: The version check runs before the plugin process is started. https://github.com/mattermost/mattermost/blob/0d64fc2f7d99/server/public/plugin/environment.go#L427-L453
- grafana/grafana: Validation comes before initialization, and one bad plugin is recorded and skipped while the others load. https://github.com/grafana/grafana/blob/c1dd62687c58/pkg/plugins/manager/loader/loader.go#L85-L106

## Fits when
- People outside your team need to add features on their own release schedule.
- The set of integrations is open-ended and you cannot build them all.
- You are ready to keep a public interface stable for years.

## Too much when
- All extensions are written and released by your own team. Use ordinary modules in one codebase.
- Customers only need to react to events. Webhooks and an API are enough.
- The variation is a small known set of choices. Use configuration.

## Simpler option
Offer an HTTP API and webhooks, so that extensions run on their authors' servers. If code must live inside the product, start with a few named interfaces, implementations compiled into the build, and a setting that turns each one on. For authors you trust, plugins inside the main program with named hooks are the usual way, as in WordPress or Python tools. They are simple and fast, but a faulty one can stop the product, and a hostile one can read everything.

## What most teams do
Most products never need plugins; webhooks and an API are enough. Where plugins exist, the common form is simple. They are packages that run inside the main program and are called through named hooks, as in WordPress and many Python tools, and the administrator trusts what is installed. Separate processes and package signatures are for products that load code from many unknown authors, or that must survive a plugin crash.

**The examples below:** All three examples are special. VS Code, Mattermost and Grafana run plugins from outside authors for very many users, so they pay for separate processes and restart handling that an ordinary product does not need.
- WordPress Plugin Handbook, hooks (official docs): "They make up the foundation for how plugins and themes interact with WordPress Core" A very widely used plugin system is built on callback functions at named points. https://developer.wordpress.org/plugins/hooks/
- Python Packaging User Guide, creating and discovering plugins (guide): "your application or library may want to automatically discover all of the plugins available" The standard Python guide finds installed packages and imports them into the same program; it describes no separate process. https://packaging.python.org/en/latest/guides/creating-and-discovering-plugins/

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **David Teller, a developer who worked on Firefox at Mozilla, 2020:** Firefox add-ons could use almost any internal part of the browser. Every internal change could break add-ons, so work on speed and security became slower for years. Mozilla finally replaced the system with a small, fixed interface, and some users were still hurt years later. "If there was an XPCOM component used by add-ons, it simply could not be changed in incompatible ways." **For you:** Everything a plugin can reach becomes a promise. Start with a few named functions and add more on request, because taking access away later costs users. https://yoric.github.io/post/why-did-mozilla-remove-xul-addons/
- **Figma, a design tool in the browser, 2019:** Soon after they opened plugins to everybody, others found holes in the library that kept plugin code in a closed area. Figma stopped new plugins and updates, fixed the holes, checked the published plugins and found no abuse. They then moved to a separate JavaScript engine. "We were able to activate our backup plan very quickly thanks to a swappable architecture." **For you:** If strangers write plugins, expect the closed area to fail once. Keep a switch that stops new versions, and hide the technology behind your own interface so that you can replace it. https://www.figma.com/blog/an-update-on-plugin-security/

## Patterns in it
- [Plugin Architecture](patterns/plugin-architecture.md): Defines named extension points and a manifest for each plugin. The core calls plugins only through these points.
- [Process Isolation](patterns/process-isolation.md) (optional): Runs plugin code in another process and talks to it by messages, so that a crash stays outside the core. Limit its memory and CPU too, because the machine is still shared. Needed when you do not know or cannot trust the authors of the plugins.
- [API Versioning](patterns/api-versioning.md): Lets a plugin state which host versions it supports. The host checks this before starting any plugin code.
- [Process Supervision](patterns/process-supervision.md) (optional): Notices that a plugin process died, cleans it up, and restarts it with a delay and a limit. Needed only when plugins run in their own process.
- [Code Signing](patterns/code-signing.md) (optional): Proves who published the package and that no file changed. Needed when plugins come from outside your own build. Leave it out for plugins of your own team.
- [Finite State Machine](patterns/finite-state-machine.md) (optional): Tracks starting, running, failed and stopped for each plugin. Calls are routed only to running plugins. A simple on and off setting is enough for plugins inside the main program.
- [Health Check](patterns/health-check.md) (optional): Finds plugins whose process is alive but no longer answers.
- [Timeout](patterns/timeout.md): Limits how long the core waits for one plugin call, so that a stuck plugin does not hold the core's own work.
- [Lazy Activation](patterns/lazy-activation.md) (optional): Starts a plugin only when an event that it declared happens, so that unused plugins cost little.
- [Fail Open or Fail Closed](patterns/fail-open-or-closed.md) (optional): Decides for each hook what a missing answer means. Make it required if any hook allows or denies an action; such a hook must deny.
- [Semantic Versioning](patterns/semantic-versioning.md): Tells plugin authors which versions of the product their plugin fits.

## Related pages
- [Run background work in a desktop app](run-a-background-process-in-a-desktop-app.md)
- [Let an AI agent run commands and change files without losing control](let-an-ai-agent-use-tools-safely.md)
- [Know when an item that passes through several services is finished](know-when-an-item-is-finished-across-services.md)
- [Give an AI agent your knowledge or tools](give-an-ai-agent-knowledge-and-tools.md)

## How it fits together
Our summary, not evidence.
1. Find plugin packages and read their manifests without running any plugin code.
2. Check the signature, the hash of every file, and that no unlisted file is present.
3. Check that the plugin supports this host version. Record a clear error and skip it if not.
4. At startup, or when it is first needed, make sure the files are still the checked ones. Then start the plugin in its own process and agree on the protocol version. Give it its own access key with only the rights it needs, not the core's.
5. Mark it "starting", call its activation function, and mark it "running" only after that succeeds.
6. Route calls only to running plugins, with a time limit. Report a transport failure separately from a normal answer, and do not repeat the call blindly, because the plugin may already have acted.
7. If the process dies or stops answering, kill what is left, wait, and restart it.
8. After several failures in a short period, stop restarting, mark it failed, and show the reason to an administrator.
9. On disable or upgrade, stop new calls, let the plugin clean up for a limited time, then end its process and cancel its access key.

## What must stay true
- **A crash in a plugin does not end the core product.** One faulty plugin closes the whole application, and users lose their work.
- **A plugin never starts on a host version that it does not support.** After an upgrade, users see random errors from missing functions instead of "needs a newer version".
- **A changed or unapproved package is refused before its code runs.** An attacker who can replace one plugin file gets the plugin's access, and nobody sees a warning.
- **A crashed plugin either comes back or is clearly shown as failed.** The feature silently disappears until someone restarts the product, or endless restarts fill the logs.
- **A plugin that hangs does not stop the core's own work.** timeout. One stuck hook holds every request that waits for it, and users see the whole product freeze.
- **No call reaches a plugin that has not finished starting.** During startup, users see "not found" errors for a plugin that is installed and healthy.
- **The core can change its internals without breaking plugins.** Plugins depend on private code, so each release breaks some customers.

## Tests worth having
- **Crash during a call:** Make a plugin exit in the middle of a call from the core. Expect: The caller gets a transport error, the core keeps running, and the plugin restarts.
- **Crash loop:** Install a plugin that exits one second after each start. Expect: Restarts slow down or stop at the limit, and the administrator sees "failed" with the reason.
- **Half-started plugin:** Let the process start, then fail the protocol version check. Expect: The process is killed. No orphan process remains, and a later attempt is still possible.
- **One changed file:** Edit one byte of a signed plugin. Then restore it and add an extra file instead. Expect: Both packages are refused before any plugin code runs.
- **Plugin that hangs:** Make a hook sleep forever while other users work. Expect: The call ends at its time limit and other plugins still answer.
- **Permission hook during a crash:** Kill the plugin while it decides whether an action is allowed. Expect: The action is denied. It is not treated as "no objection".
- **Start that never ends:** Install a plugin whose activation function never returns. Expect: Other plugins and the core start normally. After a time limit this plugin is marked failed.
- **Calls during startup:** Delay activation by ten seconds and call the plugin. Expect: The caller gets a "starting, try again" answer and succeeds later.

## microsoft/vscode
Desktop and web code editor from Microsoft, written in TypeScript. Most of its language support comes from extensions. License: MIT.

**Limits of this example:** Extensions share an extension host process instead of having one each, so a crash in one stops the others in that host. After repeated crashes the editor offers to search for the faulty extension by switching extensions off in groups. The process separation protects stability and is not a security sandbox. Built-in extensions and extensions without code skip the version check. We did not examine its package signature checks.

**Code and documents:**
- Extensions run in a separate process. If it reports an exit but is still alive a second later, it is killed. https://github.com/microsoft/vscode/blob/9cb567748fa4/src/vs/platform/extensions/electron-main/extensionHostStarter.ts#L72-L103
- The required editor version in the manifest is checked, and a mismatch gives a clear message. https://github.com/microsoft/vscode/blob/9cb567748fa4/src/vs/platform/extensions/common/extensionValidator.ts#L333-L379
- Only extensions that declared the event are started. https://github.com/microsoft/vscode/blob/9cb567748fa4/src/vs/workbench/api/common/extHostExtensionActivator.ts#L217-L244
- An error during activation is caught and saved as a failed state, so other extensions continue. https://github.com/microsoft/vscode/blob/9cb567748fa4/src/vs/workbench/api/common/extHostExtensionActivator.ts#L422-L453
- A crashed local host is restarted automatically. At the third crash within five minutes it stops and asks the user what to do. https://github.com/microsoft/vscode/blob/9cb567748fa4/src/vs/workbench/services/extensions/electron-browser/nativeExtensionService.ts#L185-L229

**What the authors wrote** (the part after the quote is our reading):
- 2018-04-06 (commit): "Propagate extension activation errors in the `activate()` calls" The linked issue reported that a failed extension still looked active. After the fix, a call to activate() returns the error. A maintainer said there that isActive still only means that starting was tried. https://github.com/microsoft/vscode/commit/8e5a374372b8
- 2022-01-28 (commit): "Restart the local extension host automatically after a crash" Recovery became automatic. The authors give no reason; the user no longer has to act after a single crash. https://github.com/microsoft/vscode/commit/9f4c4062ee02
- 2022-03-09 (commit): "Improve activation logic around handling dependencies" The linked issue was about one extension that disturbed another. A maintainer reproduced it with an extension whose activation never finishes. We read this as a warning that one hanging start must not hold up other plugins. https://github.com/microsoft/vscode/commit/5c2080274290
- 2022-03-21 (pull request, merged): "Detect remote extension host crashes and automatically restart" The linked issue says that a remote crash was shown as a connection error. A dead plugin host and a lost network need different handling. https://github.com/microsoft/vscode/pull/145569

## mattermost/mattermost
Self-hosted team chat server, written in Go and TypeScript. Its server plugins are separate programs. License: AGPL-3.0-only.

**Limits of this example:** The linked files are in server/public, which has the Apache-2.0 licence. A plugin without a minimum server version is started with no version check. The internal state says "running" before activation ends, and calls are held back because the plugin is not connected yet. Failed health checks, 30 seconds apart, cause a restart with no growing delay. If that restart itself fails, the plugin is marked failed and, by our reading, not tried again. The checksum in the start code is calculated from the same file just before launch, so it does not prove who made it; package signatures are checked elsewhere, and a setting decides whether they are required. We found no time limit for a single hook call in the RPC client. Ordinary hooks return empty values when the plugin crashes, so the caller must choose the newer variant to notice.

**Code and documents:**
- The version check runs before the plugin process is started. https://github.com/mattermost/mattermost/blob/0d64fc2f7d99/server/public/plugin/environment.go#L427-L453
- The plugin is connected for hooks only after activation succeeds. A failed activation shuts the process down. https://github.com/mattermost/mattermost/blob/0d64fc2f7d99/server/public/plugin/environment.go#L348-L380
- An unhealthy plugin is restarted, or stopped and marked failed after repeated failures. https://github.com/mattermost/mattermost/blob/0d64fc2f7d99/server/public/plugin/health_check.go#L53-L80
- A hook goes only to active plugins that implement it. https://github.com/mattermost/mattermost/blob/0d64fc2f7d99/server/public/plugin/environment.go#L724-L743

**What the authors wrote** (the part after the quote is our reading):
- 2018-01-15 (commit): "Plugin sandboxing for linux/amd64" The first design also tried to restrict what a plugin process could do, on one platform only. https://github.com/mattermost/mattermost/commit/f5c8a71698d0
- 2018-03-06 (issue, comment): "it's definitely related to sandboxing. We have another customer with the same issue" The restrictions stopped a plugin that came with the product from starting on a common Linux setup. A sandbox must be tested on every system that customers use. https://github.com/mattermost/mattermost/issues/8399#issuecomment-370835813
- 2018-06-25 (commit): "Moving plugins to use hashicorp go-plugin." The project replaced its own process and RPC code with a shared library. The same change deletes the sandbox code; the message does not say why. https://github.com/mattermost/mattermost/commit/1e5c432e1029
- 2019-02-28 (issue): "Need to determine when to restart and when not to." Restarting was easy to ask for. The open question was the limit, which became three failures within an hour. https://github.com/mattermost/mattermost/issues/10386
- 2026-05-05 (pull request, merged): "Callers can't distinguish "approved" from "transport broke."" An empty answer from a crashed plugin looked like consent. The change adds a variant of each hook that also returns the transport error. Existing calls were not changed, so each guard still has to use it. https://github.com/mattermost/mattermost/pull/36414
- 2026-10-23 (pull request, merged): "a slow listener could stall activation of every other plugin" The pull request first added "plugin started" events. The author gave them up before the merge, because events can be lost or arrive in the wrong order. Callers now read an honest "starting" status and can ask again. https://github.com/mattermost/mattermost/pull/39387

## grafana/grafana
Dashboard and monitoring platform, written in Go and TypeScript. Data sources and panels are plugins. License: AGPL-3.0-only.

**Limits of this example:** Administrators can allow named unsigned plugins, and development mode allows all of them. Core plugins skip the signature requirement. Files are checked when plugins are loaded; we saw no second check in the restart code. The restart delay grows only while starting fails. A plugin that starts well and then crashes is restarted about every second, with no limit.

**Code and documents:**
- Validation comes before initialization, and one bad plugin is recorded and skipped while the others load. https://github.com/grafana/grafana/blob/c1dd62687c58/pkg/plugins/manager/loader/loader.go#L85-L106
- Every listed file must match its hash, and unlisted files also make the plugin invalid. https://github.com/grafana/grafana/blob/c1dd62687c58/pkg/plugins/manager/signature/manifest.go#L201-L247
- The protocol version is checked after launch, and a failed start kills the process. https://github.com/grafana/grafana/blob/c1dd62687c58/pkg/plugins/backendplugin/grpcplugin/grpc_plugin.go#L78-L133
- An exited plugin is started again, with a growing delay while starts fail. https://github.com/grafana/grafana/blob/c1dd62687c58/pkg/plugins/manager/process/process.go#L71-L104

**What the authors wrote** (the part after the quote is our reading):
- 2020-04-14 (commit): "Plugins: verify manifest signature" The first version checked a signed list of files. The authors give no reason in the message. https://github.com/grafana/grafana/commit/aaab636bf458
- 2020-05-12 (pull request, merged): "comparing string representations of checksum bytes to hex encodings, which doesn't quite work" The file check was wrong for about a month after it was added. Signature code needs tests with both good and changed files. https://github.com/grafana/grafana/pull/24573
- 2021-09-07 (pull request, merged): "In all cases, we will still serve the static file." The authors call it a step towards serving only signed files. We read the logging as a way to see the effect before refusing anything. https://github.com/grafana/grafana/pull/38938
- 2024-04-11 (pull request, merged): "making it generic to any plugin-loading error" Users could see signature errors but no other load error. The reason for every refusal should reach the user. https://github.com/grafana/grafana/pull/85939
- 2026-10-16 (pull request, merged): "respawned and logged as failing every second" Depending on where a start failed, the plugin was never retried or was retried constantly. Clean-up and delay were both missing. https://github.com/grafana/grafana/pull/135134

## Lessons
- A separate process protects the core, not the other plugins that share it. Choose one process per plugin or accept shared crashes (VS Code, Mattermost).
- Isolation for stability is not a security sandbox. Mattermost built one, had trouble with it on some systems and later removed it, so treat installing a plugin as trusting its code.
- Restarting needs a delay, a limit and a visible failed state. All three projects added or changed their restart handling later.
- A crashed plugin must not look like a plugin that said yes (Mattermost).
- Check the package before running it, and test the check with changed and extra files (Grafana).
- Report "starting" honestly. It is simpler than sending events about plugin start (Mattermost).

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/extend-a-product-with-plugins/
