# Process Isolation

Run code that may crash, hang or leak in its own operating system process and talk to it only by messages, so that its failure becomes an error in the core instead of the end of the core.

Also called: Out-of-Process Execution, Multi-Process Architecture, Subprocess Plugins

## Seen in these pages
- [Convert uploaded videos and deliver them](../convert-and-deliver-video.md): Runs the video program apart from the web server, with limits for time, memory, disk and network, because uploaded files can be hostile.
- [Let other people extend your product without breaking it](../extend-a-product-with-plugins.md): Runs plugin code in another process and talks to it by messages, so that a crash stays outside the core. Limit its memory and CPU too, because the machine is still shared. Needed when you do not know or cannot trust the authors of the plugins.
- [Let an AI agent run commands and change files without losing control](../let-an-ai-agent-use-tools-safely.md): Runs each command in its own process. For this job the process also needs operating system limits on the files and network it can reach.
- [Keep hidden instructions in outside text from causing harm or leaking data](../limit-prompt-injection-and-data-leaks.md): Runs code from the model in a closed environment without keys and with a short list of allowed addresses.
- [Run background work in a desktop app](../run-a-background-process-in-a-desktop-app.md): Puts crashing or heavy code in a child process. Its exit returns its memory to the system.

## Problem
Code in the same process shares everything. A crash in a native library, an exit call, a memory leak or an endless loop in one plugin, parser or converter stops all other work, and an exception handler catches only some of these. The code can also read every secret in memory and change global state.

## How it works
Start the risky code as a separate process. Send it requests over a pipe or local socket, with a size limit and a deadline for each call. Treat "no answer" as its own result, different from every answer that the worker can give. The worker may have acted before it died, so repeat a call only if that is safe. Give the worker a minimal environment, only the open files it needs, and limits on memory, CPU, processes and output, because the machine is still shared. Check its replies like any other outside input. End its whole process tree, not only the first process.

## Fits when
- Plugins or extensions written by other people
- Native libraries that parse complex or hostile files, such as images, video, fonts and documents
- Work that can use unlimited memory or time and must be killable

## Leave it out when
- The code is your own, in a memory-safe language, and fails with ordinary exceptions; call it directly
- The calls are small and very frequent; batch them or keep them in process
- The code is hostile; use a real sandbox, container or virtual machine, and add this pattern's call rules
- The part needs its own deployment or scaling; make it a service

## Costs
- Calls are slower than function calls, and objects cannot be shared
- Partial failure appears inside what used to be one program
- Worker processes, pipes and temporary files must be cleaned up on every path

## Instead of it
- [Plugin Architecture](plugin-architecture.md): The extensions are trusted and need speed or deep access.
- [Event Loop](event-loop.md): Continuously monitor an event queue and dispatch each incoming event to its registered handler on a single thread, enabling high-concurrency non-blocking I/O without thread-per-connection overhead.

## Often used together in the pages
[Timeout](timeout.md), [Fail Open or Fail Closed](fail-open-or-closed.md), [Input Validation](input-validation.md), [Process Supervision](process-supervision.md), [Lazy Activation](lazy-activation.md), [Guardrails](guardrails.md)
