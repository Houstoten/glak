# Run background work in a desktop app

Let a desktop app on macOS, Windows or Linux work while its window is closed, without wasting memory, battery or processor time.

## In short

**Usual way:** In our judgement, most teams keep one app with a tray or menu bar icon and use the start-at-login and single-instance functions of their framework. They add a child process for heavy or crashing work. A system service is less common, and is for work without a logged-in user or with special rights. You need more when idle memory stays high, a native library closes the app, or work must continue after logout.

**Simpler option:** Keep one app process with a tray or menu bar icon. Do slow work on a worker thread, wait for events instead of asking on a timer, load heavy parts on first use, and free them after some idle minutes. Closing the window may hide it, but Quit ends everything. Add a second process only for a reason you can name: it crashes, its memory must really go back, it needs other rights, or it must run when no user is logged in.

**Too much when:** The work is needed only while the window is open. Use a worker thread and stop it with the window. A short task runs once a day. Let the system's scheduler start it.

**Traps:**
- **The user can see that the app is running and can stop it completely.** A closed window looks like a closed app, while a leftover process keeps the microphone or the battery busy.
- **An idle app does almost nothing and holds no large model.** One use in the morning costs memory until the evening.
- **Memory stays flat when work arrives faster than it is finished.** Late frames fill the memory until the system kills the app.
- **At most one instance owns the files, the shortcut and the device.** a lock taken at the start. Two instances react to one key press.

**Try first:** Start the app twice at once. Then quit while the background part is busy, then list all processes. Repeat after killing only the main process. Expect: Only one instance runs, and none of its processes is left after the time limit.

**Sources:**
- Electron documentation, process model: "untrusted services, CPU intensive tasks or crash prone components" https://www.electronjs.org/docs/latest/tutorial/process-model
- Ioannis Ilias Farmakis, independent developer of TickerNotch, a Mac menu bar app, 2026: The app runs all day and used about half of one core. Three guesses were wrong. Counters in the app showed needless rebuilding, and a test showed that it drew 40 headlines to show about three. With both fixes, processor use fell from 30.0 to 10.4 percent of one core on his Mac and settings. https://setapp.com/tech-talks/reduce-notch-app-cpu-usage
- cjpais/Handy: The model runs in a child process that lives exactly as long as the model is loaded. https://github.com/cjpais/Handy/blob/cbde284ecdd9/src-tauri/src/engine_supervisor/mod.rs#L1-L18
- mullvad/mullvadvpn-app: Windows is told to restart the failed service with growing delays. https://github.com/mullvad/mullvadvpn-app/blob/d039dc6a1ecd/mullvad-daemon/src/system_service.rs#L317-L343
- microsoft/PowerToys: A second start opens the window of the first one and exits. https://github.com/microsoft/PowerToys/blob/10bd9ffa7bd1/src/runner/main.cpp#L538-L544

## Fits when
- The app must react while its window is closed, for example to a shortcut, a sync or a recording.
- A large model, a driver or a native library makes the app heavy or lets it crash.

## Too much when
- The work is needed only while the window is open. Use a worker thread and stop it with the window.
- A short task runs once a day. Let the system's scheduler start it.

## Simpler option
Keep one app process with a tray or menu bar icon. Do slow work on a worker thread, wait for events instead of asking on a timer, load heavy parts on first use, and free them after some idle minutes. Closing the window may hide it, but Quit ends everything. Add a second process only for a reason you can name: it crashes, its memory must really go back, it needs other rights, or it must run when no user is logged in.

## What most teams do
In our judgement, most teams keep one app with a tray or menu bar icon and use the start-at-login and single-instance functions of their framework. They add a child process for heavy or crashing work. A system service is less common, and is for work without a logged-in user or with special rights. You need more when idle memory stays high, a native library closes the app, or work must continue after logout.

**The examples below:** Handy is closest to the usual way, one tray app, with a child process only for its model. Mullvad needs a service that always runs because it protects the network. PowerToys is a collection of tools, so its many processes are special.
- Electron documentation, process model (official docs): "untrusted services, CPU intensive tasks or crash prone components" A widely used desktop framework names these as uses for a separate child process. https://www.electronjs.org/docs/latest/tutorial/process-model
- Apple, Creating Launch Daemons and Agents (official docs): "Although launchd supports non-launch-on-demand daemons, this use is not recommended." Apple prefers a start on demand over a process that always runs. The guide is in Apple's archive, so check newer interfaces too. https://developer.apple.com/library/archive/documentation/MacOSX/Conceptual/BPSystemStartup/Chapters/CreatingLaunchdJobs.html
- Microsoft, improve power consumption by minimizing background work (official docs): "There should be few, if any, reasons to wake the CPU or utilize system resources while in the background." Microsoft expects a hidden app to be almost idle, and describes how to measure it. https://learn.microsoft.com/en-us/windows/apps/performance/power

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Ioannis Ilias Farmakis, independent developer of TickerNotch, a Mac menu bar app, 2026:** The app runs all day and used about half of one core. Three guesses were wrong. Counters in the app showed needless rebuilding, and a test showed that it drew 40 headlines to show about three. With both fixes, processor use fell from 30.0 to 10.4 percent of one core on his Mac and settings. "Cutting the rate to a quarter removed only a quarter of the cost, so the update rate was not the main cause." **For you:** Count what the app does before you change it, and compare old and new builds in the same session. The author sells something here: The article is on the site of Setapp, a shop for Mac apps, and is about the author's own paid app. https://setapp.com/tech-talks/reduce-notch-app-cpu-usage
- **Corey Gallon, a user of the speech-to-text app Handy who sent the fix, 2026:** The system killed the app when memory ran out. He measured each process and found the growth in the web view of a window that was switched off. The app now sends it nothing while it is off. He then used the fixed version for almost six days to check it. "there's a hidden WebKit subprocess that is still alive, still listening and still leaking" **For you:** Turning a feature off must also stop its events. Test a background app for days, because a short test does not show slow growth. https://gallon.me/95-gb-in-36-hours-how-i-fixed-handys-memory-leak-without-knowing-rust
- **Tod Beardsley of Rapid7, a security company, about the Zoom app for Mac, 2019:** Zoom used a small web server in the background on each Mac. Web pages could reach it and start a call, and it stayed after the app was removed. Zoom then dropped the server and added a full uninstall. Apple also removed it from Macs. "uninstalling the Zoom client leaves behind the localhost web server" **For you:** Do not use an open local port as the channel to your app, and make sure that removing the app removes every background part. This is an outside view, not a report by Zoom. https://www.rapid7.com/blog/post/2019/07/10/zoom-video-snooping-what-you-need-to-know/

Not found: We searched for a company that moved background work back from a separate process into one app, and for battery measurements before and after. We found neither.

## Patterns in it
- [Lazy Activation](patterns/lazy-activation.md): Starts or loads the heavy part on first use. An idle limit stops it again.
- [Graceful Shutdown](patterns/graceful-shutdown.md): Stops new work, saves what is needed, and ends every child process within a time limit.
- [Bounded Queue](patterns/bounded-queue.md): Limits waiting work. For frames, keep only the newest.
- [Throttle](patterns/throttle.md) (optional): Limits how often progress, sound levels or pictures go to the window.
- [Process Isolation](patterns/process-isolation.md) (optional): Puts crashing or heavy code in a child process. Its exit returns its memory to the system.
- [Process Supervision](patterns/process-supervision.md) (optional): Restarts a dead part with a delay and a limit. Needed as soon as there is a second process.
- [Timeout](patterns/timeout.md) (optional): Finds a second process that is alive but no longer answers.

## Related pages
- [Let other people extend your product without breaking it](extend-a-product-with-plugins.md)
- [Trace a request across services](trace-a-request-across-services.md)
- [Animate a web page without slowing it down](animate-a-web-page-without-slowing-it.md)
- [Run models on your own or rented GPUs](run-models-on-your-own-gpus.md)

## How it fits together
Our summary, not evidence.
1. Measure first, on a normal laptop on battery: memory and processor time of all processes of the app together, with the window open, hidden, after one use, and after an hour idle.
2. Choose the smallest form. A thread for ordinary work; a child process for code that crashes or holds much memory; a login item or user agent for work of the logged-in user; a system service only for work without a user or with special rights.
3. Let the system start it. For a separate part, prefer a start on demand: launchd on macOS, a service trigger on Windows, a systemd socket on Linux. Start at login only if the user agreed. Show an icon with the state, Pause and Quit. If the user turned the item off in the system settings, explain it and do not turn it on again.
4. Allow one instance per user. Take a lock before opening files or shortcuts. A second start passes its request to the first and exits. A child made from the same program file must be recognised before this check.
5. Connect window and background part through a private channel: pipes to a child, or a named pipe or Unix socket with access limited to this user. Avoid an open port on localhost. A privileged service checks every request itself.
6. On each connection, compare versions, send the full state, then send changes. An open connection does not prove that the work makes progress, so also show the time of the last finished work.
7. Load the model or library on first use and show that it is loading. Free it after an idle time that the user can change. Never count time during active work as idle.
8. Sort work by what may be lost. Frames and sound levels: one place, and the newest replaces the old. User actions and recordings: keep them in a limited queue, and say so when it is full. Count what you drop.
9. When nobody can see it, send nothing to the window and stop its animations and timers.
10. Before sleep, stop or save work and close connections. After waking, connect again, read the state fresh, and run one catch-up instead of every missed timer.
11. If the child dies, first save or fail the work it had. Restart after a growing delay and stop after a few failures, with a message. Repeat a task only if doing it twice does no harm.
12. On Quit and before an update, end all parts with a time limit, then force them. A child also exits by itself when its parent is gone. After an update, never let an old part talk to a new one. Installation and signing are outside this page.
13. Measure again the same way, for hours and across sleep, and before releases.

## What must stay true
- **The user can see that the app is running and can stop it completely.** A closed window looks like a closed app, while a leftover process keeps the microphone or the battery busy.
- **An idle app does almost nothing and holds no large model.** One use in the morning costs memory until the evening.
- **Memory stays flat when work arrives faster than it is finished.** Late frames fill the memory until the system kills the app.
- **At most one instance owns the files, the shortcut and the device.** a lock taken at the start. Two instances react to one key press.
- **A crash of the heavy part does not close the window or lose the user's input.** A graphics driver fault ends the whole app during a recording.

## Tests worth having
- **Quit during work, start twice:** Start the app twice at once. Then quit while the background part is busy, then list all processes. Repeat after killing only the main process. Expect: Only one instance runs, and none of its processes is left after the time limit.
- **Idle for an hour:** Use the heavy feature once, hide the window, wait past the idle limit, then measure all processes. Expect: Memory is back near the first measurement and processor time hardly grows.
- **Too many frames:** Make processing ten times slower than the input for ten minutes. Expect: Memory is flat, the shown result is recent, and the counter of dropped frames rises.
- **Kill and hang:** Kill the child during a task. Then freeze it. Then make it exit at each start. Expect: The app recovers twice, the input is still there, and the third case ends with a clear message.
- **Sleep:** Sleep during a task for an hour, close the lid, change the network, then wake. Expect: Work continues or fails clearly, without a burst of missed jobs. Processor use is low with the lid closed.
- **Update while running:** Replace the program files while the old version runs, then use the heavy feature. Expect: The app asks for a restart or restarts.

## cjpais/Handy
Speech-to-text app for macOS, Windows and Linux, built with Tauri. It waits in the tray and runs a model on the computer. License: MIT.

**Limits of this example:** An issue about 92 percent of one core with the laptop lid closed was closed as stale, without a confirmed fix. We read the code and did not run it. The worker process is new (October 2026).

**Code and documents:**
- The model runs in a child process that lives exactly as long as the model is loaded. https://github.com/cjpais/Handy/blob/cbde284ecdd9/src-tauri/src/engine_supervisor/mod.rs#L1-L18
- Sound levels are not sent to a disabled window, and otherwise at most about 30 times a second. Levels in between are dropped. https://github.com/cjpais/Handy/blob/cbde284ecdd9/src-tauri/src/overlay.rs#L824-L849
- On macOS and Linux, no new worker starts after the program file was replaced. https://github.com/cjpais/Handy/blob/cbde284ecdd9/src-tauri/src/engine_supervisor/supervisor.rs#L1422-L1440

**What the authors wrote** (the part after the quote is our reading):
- 2026-03-17 (pull request, merged): "reducing idle memory from ~1.1 GB to ~80 MB" The model used to stay loaded by default. The author measured one model on macOS, and the new default unloads after five minutes. https://github.com/cjpais/Handy/pull/1051
- 2026-10-07 (pull request, merged): "this allows it to crash on its own and we can at least tolerate the failure and fall back to CPU" The reason for the second process was crashes, not speed. https://github.com/cjpais/Handy/pull/2208
- 2026-11-11 (pull request, merged): "so the supervisor kept the worker and every later run failed until Handy restarted" A living process was not a working one. After a lost graphics device it only returned errors, so such errors now also replace the worker. https://github.com/cjpais/Handy/pull/2485
- 2026-06-24 (pull request, merged): "The hidden overlay's WebKit subprocess still receives every event and leaks memory on each one." The author reported growth to 9.5 GB in about 36 hours. He measured each process separately. https://github.com/cjpais/Handy/pull/1447

## mullvad/mullvadvpn-app
VPN app. A system service written in Rust holds the connection; an Electron window controls it. License: GPL-3.0.

**Limits of this example:** The service always runs to protect the network. In the code we read, the queue of events for each connected window has no limit. By default the Unix socket is open to all local users; a setting limits it to a group.

**Code and documents:**
- Windows is told to restart the failed service with growing delays. https://github.com/mullvad/mullvadvpn-app/blob/d039dc6a1ecd/mullvad-daemon/src/system_service.rs#L317-L343
- The window disconnects before sleep and connects again after it. https://github.com/mullvad/mullvadvpn-app/blob/d039dc6a1ecd/desktop/packages/mullvad-vpn/src/main/index.ts#L523-L543

**What the authors wrote** (the part after the quote is our reading):
- 2023-02-01 (pull request, merged): "the GUI displays a message and a button that opens the login items panel" On macOS a user can refuse the background item. The window has to explain this. https://github.com/mullvad/mullvadvpn-app/pull/4319
- 2024-04-02 (pull request, merged): "informing the disconnect-listener that the disconnect was planned" A planned disconnect before sleep looked like a failure and showed a false warning. https://github.com/mullvad/mullvadvpn-app/pull/6048

## microsoft/PowerToys
Set of small Windows tools from Microsoft. One program in the tray starts and stops the others. License: MIT.

**Limits of this example:** Several enabled tools keep their own process waiting, so memory grows with the number of enabled tools. We saw no restart after a crash in the start code of FancyZones, and found no written reason for its own process.

**Code and documents:**
- A second start opens the window of the first one and exits. https://github.com/microsoft/PowerToys/blob/10bd9ffa7bd1/src/runner/main.cpp#L538-L544
- The tool watches its parent process and exits when the parent is gone. https://github.com/microsoft/PowerToys/blob/10bd9ffa7bd1/src/modules/fancyzones/FancyZones/main.cpp#L62-L80

**What the authors wrote** (the part after the quote is our reading):
- 2021-06-23 (pull request, merged): "Start and terminate separate FZ process from the runner." The window-layout tool moved out of the main program. https://github.com/microsoft/PowerToys/pull/11818
- 2023-11-06 (pull request, merged): "Instantiate the window when Peek is invoked for the first time" A window created early and never shown used processor time. The author saw none after this change. https://github.com/microsoft/PowerToys/pull/29665

## Lessons
- Hidden is not idle. In Handy and PowerToys, windows that nobody saw cost memory or processor time.
- A second process is worth it for crashes, memory or rights. It adds restarts, versions, sleep and shutdown as new work.
- Do not count on the system to save energy for you. Apple's App Nap guide says: "Don't rely on App Nap to get your app to fully idle."
- For live camera pictures, dropping late frames is normal. Apple's capture guide describes it as the default of its video output.

## What this does not show
['The order of steps, the catch-up after sleep and the failure tests are our advice.', 'We found no project that published battery measurements before and after.', 'We show no project code for camera frames or start on demand. That advice comes from system documentation.', 'For code by other authors, see extend-a-product-with-plugins.']

Links checked on 2026-12-24. No person has reviewed this page yet.

Online: https://glak.dev/architectures/run-a-background-process-in-a-desktop-app/
