# Process Isolation

Run code that may crash, hang or leak in its own operating system process and talk to it only by messages, so that its failure becomes an error in the core instead of the end of the core.

Also called: Out-of-Process Execution, Multi-Process Architecture, Subprocess Plugins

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
