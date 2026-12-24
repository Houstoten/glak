# Rollback Netcode

Let each player's own action count at once. Guess the late actions of the others, and when a guess was wrong, return to a saved state and calculate the steps again.

Also called: Rollback Networking, Predict and Rollback

## Seen in these pages
- [Keep players in sync in a multiplayer game](../keep-players-in-sync.md): Is the way that page names for two to four players with exact timing: guess late inputs and repeat the steps when the guess was wrong.

## In a real project: ikemen-engine/Ikemen-GO
Ikemen GO, an engine for fighting games.

- What it does: Rollback with a version of the GGPO library. The library decides when to save, load and calculate again, and the engine supplies these functions.
- Limits: The match state is large and was not built for this, so the code that copies it is long and errors in it were still found a year after the feature was added. Online play in this way connects two machines.
- The function that calculates an old step again. It takes the inputs from the library and not from the keyboard. https://github.com/ikemen-engine/Ikemen-GO/blob/f0e4b7f98c71/src/rollback.go#L718-L750
- Sound and drawing are outside the step, so a correction does not repeat them. https://github.com/ikemen-engine/Ikemen-GO/blob/f0e4b7f98c71/src/rollback.go#L90-L97
- The same code can test going back and repeating on one machine, without a network. https://github.com/ikemen-engine/Ikemen-GO/blob/f0e4b7f98c71/src/rollback.go#L162-L167
- 2026-11-25 (commit): "only advanced when a frame was shown, so each rollback moved it back by the replayed frames" A counter was part of the saved state, but it was moved forward outside the step. Everything in the state must change inside the step. https://github.com/ikemen-engine/Ikemen-GO/commit/1ed0924c4cf3
- 2026-09-15 (commit): "so a later save could overwrite an older frame and cause a desync" To save memory, saved states were used again while an old reference still pointed to them. Two steps then shared one state. https://github.com/ikemen-engine/Ikemen-GO/commit/e6b2e9cf8015

## In a real project: libretro/RetroArch
RetroArch, a program that runs emulators of old game machines, with online play.

- What it does: Rollback in general, and lockstep for machines whose state is too large or cannot be restored exactly.
- Limits: It must save the whole emulated machine, because it knows nothing about the game. A new game can save far less.
- Steps with a right guess are skipped. The first wrong guess is where the repeat begins. https://github.com/libretro/RetroArch/blob/e5730d61b620/network/netplay/netplay_frontend.c#L4616-L4631
- Rollback needs memory for many states, lockstep for one. https://github.com/libretro/RetroArch/blob/e5730d61b620/network/netplay/netplay_frontend.c#L7993-L8006
- 2026-10-27 (commit): "needs states that restore deterministically enough to rewind on" The author gives two reasons against rollback for some machines, the size of the state and states that cannot be restored well enough. https://github.com/libretro/RetroArch/commit/5361e1bc8f77

## Problem
In a fighting game a player reacts within a few pictures. Lockstep waits for the other player's action or delays all actions, and this delay changes with the network, so practised timing no longer works. If each side simply continues with what it knows, the two games soon show different fights.

## How it works
Every machine runs the same deterministic rules in numbered steps, and only actions are sent. A machine does not wait. For a step without the other player's action it uses a guess, usually that the last action continues, because buttons are held for many steps. It saves the state before each step. When the real action arrives and equals the guess, nothing happens. If it differs, the machine loads the state from before that step and calculates all steps up to now again with the real action, within one picture. The player may see a small jump. The number of guessed steps is limited.

## Fits when
- Few players, often two to four, act at the same time, and exact timing decides the game
- The rule state is small, and several steps can be calculated within one picture
- The rules are deterministic, or an emulator can save and load the whole machine

## Leave it out when
- The state is large or one step is slow, as with thousands of units. Use lockstep
- Hidden information or strong protection against cheating matters; let a server own the state
- A small delay does not disturb play; lockstep with a delay is much simpler
- The engine's physics is not deterministic, or its state cannot be saved completely

## Costs
- The full rule state must be saved, loaded and recalculated many times faster than real time
- Sounds, effects and results shown for a guessed step may be wrong and must be corrected or delayed
- All demands of deterministic rules apply, and each machine knows the full state
- More players mean more guesses and more corrections

## Instead of it
- [Client-Side Prediction and Reconciliation](client-side-prediction.md): A server owns the state and corrects the client. It suits more players and hidden information, but needs a server that calculates the game.
- [Deterministic Lockstep](deterministic-lockstep.md): It waits for all actions or delays them. This is simpler and works with a large state, but each action reacts later.
- [Authoritative Server](authoritative-server.md): Let one server run the rules of a shared live session.
- [Snapshot Interpolation](snapshot-interpolation.md): Draw remote things a short, fixed time in the past, between two received states, so that motion is smooth although states arrive rarely, unevenly or not at all.

## Needs
- [Fixed Time Step](fixed-time-step.md): Going back and repeating is only possible in equal, numbered steps.
- [Checkpointing](checkpointing.md): A saved state for each guessed step is the point to return to.

## Often used together in the pages
[Authoritative Server](authoritative-server.md), [Heartbeat and Lease](heartbeat-lease.md), [Checkpointing](checkpointing.md), [Optimistic Concurrency Control](optimistic-concurrency-control.md), [Command](command.md), [Fixed Time Step](fixed-time-step.md)
