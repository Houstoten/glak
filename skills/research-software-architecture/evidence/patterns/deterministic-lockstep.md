# Deterministic Lockstep

Keep several machines equal by sending only the players' actions. Every machine runs the same rules on the same actions in the same numbered step.

Also called: Lockstep Simulation, Lockstep Networking

## Seen in these pages
- [Keep players in sync in a multiplayer game](../keep-players-in-sync.md): Is the way that page names for thousands of units: all run the same rules and only actions are sent.

## In a real project: OpenRA/OpenRA
OpenRA, a rebuilt engine for classic real-time strategy games.

- What it does: Players' orders are sent to all, and every machine calculates the whole game. A checksum of the state is compared in each network step.
- Limits: The checksum covers only values that the authors marked. When a difference is found, the match cannot reliably continue.
- Every player sends a message for every network step, also an empty one. A wrong step number stops the program at once. https://github.com/OpenRA/OpenRA/blob/858393b16c95/OpenRA.Game/Network/OrderManager.cs#L236-L245
- The checksum includes units, marked values and the shared random generator. https://github.com/OpenRA/OpenRA/blob/858393b16c95/OpenRA.Game/World.cs#L482-L512
- A debug setting compares the checksum before and after local code, such as menus, and reports a forbidden change. https://github.com/OpenRA/OpenRA/blob/858393b16c95/OpenRA.Game/Sync.cs#L172-L204
- 2026-01-16 (pull request, merged): "This logic must not alter the world state, or the host will desync" Computer players run on one machine only. They influenced the order of a list, equal distances were then decided differently, and the worlds moved apart. The repair adds a rule for ties. https://github.com/OpenRA/OpenRA/pull/22301
- 2021-08-24 (pull request, merged): "applied to the game state on some mutually agreed frame/tick" The author explains why orders take effect later, and moves this delay to the server so that it can follow the network in future. https://github.com/OpenRA/OpenRA/pull/19632

## In a real project: OpenTTD/OpenTTD
OpenTTD, a transport simulation game with large maps.

- What it does: Lockstep with a server. The server decides in which step a command is executed, and sends it to all.
- Limits: The regular checksum is only the state of the random generator, so a difference can stay unseen for a long time.
- Every command gets a step number from the server. https://github.com/OpenTTD/OpenTTD/blob/37961cadbc2a/docs/desync.md#L64-L69
- The authors' list of usual causes, such as missing values in the save, old caches and undefined order. https://github.com/OpenTTD/OpenTTD/blob/37961cadbc2a/docs/desync.md#L114-L137
- 2021-01-18 (pull request, merged): "Vehicle motion counter is NewGRF-accessible, but not stored in saves." One counter was missing in the saved game. A player who joined later started with another value. https://github.com/OpenTTD/OpenTTD/pull/8591

## Problem
A strategy game can have thousands of moving units. Sending the state of each unit to each player many times a second needs too much traffic, and it grows with every unit. The players themselves do little: they give a few orders in a second. The same holds for a replay, where storing all states would need far more space than storing the orders.

## How it works
Start all machines from the same state, with the same rules, content and random seed. Number the steps. Each player sends the actions for a step a little in the future, and also a message that says "no action". A machine calculates a step only when it has the actions of every player for it, and applies them in one fixed order. The delay before an action takes effect hides the time on the network. If something is still missing, the game waits. The rules must be deterministic: equal input gives exactly equal output, down to the last bit.

## Fits when
- Many units or a large world, few players, and a small delay on orders is acceptable, as in strategy games
- The rules are your own code and can be made deterministic on all target devices
- Small replays or exact repeats of long runs matter

## Leave it out when
- Players must feel each key press at once, as in shooters or fighting games. Use prediction or rollback
- Rules depend on an engine's physics that does not promise equal results on different machines
- Hidden information must be protected from changed clients; let a server send only what each player may know
- Many players join, leave or have weak connections in one shared world

## Costs
- One uninitialised value, different sort order or decimal result can separate the worlds, often minutes before anyone sees it
- Every machine knows the full state, so a changed client can show hidden units
- A late player needs a full state, and all players need exactly the same version
- The slowest computer or connection sets the speed

## Instead of it
- [Rollback Netcode](rollback-netcode.md): It does not wait for late actions but guesses and corrects. This feels faster and needs a small state.
- [Client-Side Prediction and Reconciliation](client-side-prediction.md): A server owns the state, and clients only predict their own part. The rules need not be equal to the last bit, but traffic grows with the number of objects.
- [Authoritative Server](authoritative-server.md): Let one server run the rules of a shared live session.
- [Snapshot Interpolation](snapshot-interpolation.md): Draw remote things a short, fixed time in the past, between two received states, so that motion is smooth although states arrive rarely, unevenly or not at all.
- [Interest Management](interest-management.md): On the server, decide again and again which objects each client needs and may know, and send only those, with a clear message when an object appears or vanishes.

## Needs
- [Fixed Time Step](fixed-time-step.md): An action must take effect in the same step everywhere, and all steps must have the same length.
- [Command](command.md): Only actions as data can be sent, ordered and repeated.

## Often used together in the pages
[Authoritative Server](authoritative-server.md), [Heartbeat and Lease](heartbeat-lease.md), [Checkpointing](checkpointing.md), [Optimistic Concurrency Control](optimistic-concurrency-control.md), [Command](command.md), [Fixed Time Step](fixed-time-step.md)
