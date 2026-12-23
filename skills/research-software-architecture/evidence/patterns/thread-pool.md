# Thread Pool

Run many short tasks on a limited set of reused threads fed from a queue, so that the program does work at the same time without creating a thread for each task.

Also called: Worker Threads, Executor, ExecutorService, ThreadPoolExecutor, Goroutine Pool, Worker Pool

## In a real project: home-assistant/core
Home Assistant, a home automation server that runs integrations for many devices.

- What it does: The main program is one event loop. Integrations with blocking code hand it to a shared pool of at most 64 threads, so the loop can continue.
- Limits: 64 is high because these threads mostly wait for devices. All integrations share the pool, so many slow devices at once can still make others wait.
- The size and the reason for it. The threads wait more than they calculate. https://github.com/home-assistant/core/blob/1df285db9e72/homeassistant/runner.py#L35-L43
- At shutdown, waiting tasks are cancelled, and running threads get limited time before they are interrupted. https://github.com/home-assistant/core/blob/1df285db9e72/homeassistant/util/executor.py#L57-L74
- 2020-08-13 (commit): "This lead to a selection of 64 as it was reliable in all cases and did not have a significant memory impact" The size was measured and not guessed. Five real installations used 48 to 71 threads during start-up. A new Python version had made the default pool smaller, and work had to wait. https://github.com/home-assistant/core/commit/a6cec21c435d

## Problem
Starting an operating system thread for every request or file costs time and memory. Under load, thousands of threads compete for a few processor cores and for database connections, and the whole program becomes slow or runs out of memory. Work done on the main thread or in an event loop blocks everything else.

## How it works
Create a pool with a fixed maximum number of threads. Callers submit tasks to a queue and receive a future, which is an object that will hold the result. A free thread takes the next task, runs it and returns for another. The size limits how much runs at once. The queue takes short peaks and needs a limit too. When it is full, the pool rejects the task or makes the caller wait, so overload is visible. Web servers, asynchronous runtimes and libraries already contain pools, so the usual work is to choose sizes and to keep slow work apart.

## Fits when
- Many independent short tasks that wait for input and output, or use the processor in a language with parallel threads
- An asynchronous program must call a library that blocks

## Leave it out when
- The framework already runs requests in a pool or has asynchronous calls; use those and set their limits first
- The language has cheap threads, such as Java virtual threads or goroutines. Start one per task and limit scarce resources with a semaphore
- Heavy calculation in standard Python, where one lock lets only one thread run Python code; use processes
- The work must survive a restart; use task-queues

## Costs
- Slow tasks fill the pool, and unrelated tasks wait behind them
- Tasks that wait for other tasks in the same pool can stop forever
- Shared data between threads needs protection

## Instead of it
- [Event Loop](event-loop.md): Take asynchronous calls alone when all libraries support them. Use a pool next to the loop for the calls that block.
- [Task Queues](task-queues.md): Take a queue outside the process when work must survive a restart or run on other machines.
