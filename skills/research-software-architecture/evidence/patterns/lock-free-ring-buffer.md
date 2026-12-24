# Lock-Free Ring Buffer

Pass data from exactly one thread to exactly one other through a fixed block of memory, so that neither side ever waits for a lock.

Also called: SPSC Queue, Single-Producer Single-Consumer Ring Buffer, Wait-Free FIFO

## In a real project: jackaudio/jack2
JACK, a system that connects audio programs on one computer with little delay. Many music programs use its ring buffer.

- What it does: One block of bytes with a write and a read position. Fences, which are commands that fix the order in memory, stand between the copy and the change of the position.
- Limits: The positions are plain numbers with separate fences, because this is older C code. In new C or C++ code, atomic counters with release and acquire say the same more clearly.
- The writer copies first. Only then may the reader see the new position. This is pair A. https://github.com/jackaudio/jack2/blob/17959465a722/common/ringbuffer.c#L318-L320
- The reader does the same, so that the writer does not reuse the bytes too early. This is pair B. https://github.com/jackaudio/jack2/blob/17959465a722/common/ringbuffer.c#L235-L237
- 2023-01-28 (commit): "is impossible to reproduce on x86 due to its strong memory ordering" The buffer had been in use for many years. The missing order showed only on ARM processors, where the reader could see the position before the data. https://github.com/jackaudio/jack2/commit/75516ffe6d38
- 2021-01-26 (issue): "It happens almost deterministically for 1000000 iterations, but the exact timing is random." A user proved the mistake on a Raspberry Pi with two threads and a very long loop. A short test would have passed. https://github.com/jackaudio/jack2/issues/715

## In a real project: mozilla/cubeb
cubeb, the sound library of Firefox. It plays and records on many systems.

- What it does: A C++ ring with two atomic positions, for one writing and one reading thread. In debug builds it checks that each side is always called by the same thread.
- Limits: One slot stays empty to tell "full" from "empty". The thread check is off in release builds.
- The writer loads its own position relaxed and the other one with acquire, copies, and then stores with release. https://github.com/mozilla/cubeb/blob/a68c2574424a/src/cubeb_ringbuffer.h#L113-L136
- The rule "one thread on each side" is tested, not only written in a comment. https://github.com/mozilla/cubeb/blob/a68c2574424a/src/cubeb_ringbuffer.h#L308-L317
- 2017-03-17 (commit): "This avoid generating unnecessary barriers beyond those that are needed" The strongest order was replaced to save time. This change made the reader's own store relaxed, so pair B was missing. https://github.com/mozilla/cubeb/commit/10dc7863f041
- 2022-06-22 (commit): "rearrange the cross-thread load to be the second load" Five years later, "fix threading errors" put release and acquire back for the read position. Even experienced authors miss the second pair. https://github.com/mozilla/cubeb/commit/744d638ba702

## Problem
Some threads must never wait. An audio thread has a few milliseconds for each block, and a missed one is heard as a click. A normal queue uses a lock. If a slow thread holds it while the system pauses that thread, the audio thread waits too, although it is more important. Taking the lock away without care is worse.

## How it works
Allocate a fixed block of slots once. Keep two counters. Only the writer changes "written", and only the reader changes "read". Written minus read is what can be read; the size minus that is what can be written. The rest is the order in memory, because compilers and processors may move loads and stores. Two pairs are needed. (A) The writer copies the data and then stores its counter with "release". The reader loads that counter with "acquire" and then copies. If the reader sees the new number, it also sees the data. (B) The reader copies the data out and then stores its counter with "release".

## Fits when
- One side is a real-time thread, such as an audio callback, and there is exactly one thread on each side
- A steady flow of small, simple values passes between two threads, such as samples, notes or control changes

## Leave it out when
- Your framework or standard library has one that is tested, such as AbstractFifo in JUCE. Use it
- Both threads may wait a little. A queue with a lock is easier to write and to prove right
- There are several writers or readers. Use one ring for each pair, or a queue that is made for this
- Only the newest value matters, such as a volume. One atomic number is enough

## Costs
- Mistakes are rare, depend on the processor and are hard to repeat. Reading the code and normal tests do not find them all
- Data is copied in and out, and the size is fixed
- It does not wake the other side. A reader that wants to sleep needs another signal

## Instead of it
- [Actor Model](actor-model.md): Structure concurrent systems as isolated lightweight actors that communicate exclusively through asynchronous message passing, eliminating shared mutable state.

## Special form of
- [Bounded Queue](bounded-queue.md): It is a queue with a fixed size, limited to one writer and one reader so that no lock is needed.
