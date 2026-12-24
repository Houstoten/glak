# Authoritative Server

Let one server run the rules of a shared live session. Clients send only what they want to do, and show the result that the server sends back.

Also called: Server Authority, Server-Authoritative Simulation

## Seen in these pages
- [Keep players in sync in a multiplayer game](../keep-players-in-sync.md): Checks each action, moves the one valid state forward, and sends it to the players.

## In a real project: ddnet/ddnet
DDNet, a fast cooperative platform game that is played on servers. It is based on Teeworlds.

- What it does: Clients send only their inputs, such as direction, jump and aim. The server uses one input for each player in each step and calculates all places itself.
- Limits: The client has its own copy of the movement rules for prediction, so each change to the rules has to be made in both.
- The server checks the numbers and the size of an input message, and drops it if one is impossible. https://github.com/ddnet/ddnet/blob/c3e2af0f4c56/src/engine/server/server.cpp#L1907-L1941
- In each step at most one input is used for each player, and then the server runs the rules once for all. https://github.com/ddnet/ddnet/blob/c3e2af0f4c56/src/engine/server/server.cpp#L3624-L3632
- 2026-08-16 (commit): "Nothing limited how many inputs a client sends per tick either" The server decided all results, and one client could still make it do too much work. Rules and rate need separate limits. https://github.com/ddnet/ddnet/commit/c4ba80c69b1d

## In a real project: luanti-org/luanti
Luanti, formerly Minetest, a platform for block-building games with its own servers.

- What it does: A middle way. The client reports its own place, and the server checks speed, distance and rights and can put the player back.
- Limits: The server does not calculate the movement itself. A comment in its code says that it should. Each new kind of movement needs a new exception.
- The authors name full calculation on the server as the better way. https://github.com/luanti-org/luanti/blob/15baa4508b1c/src/server/player_sao.cpp#L664-L672
- A player who moved too fast is put back to the last good place. A pool of time allows for delay. https://github.com/luanti-org/luanti/blob/15baa4508b1c/src/server/player_sao.cpp#L744-L757
- The server refuses to open or dig something that is out of reach. https://github.com/luanti-org/luanti/blob/15baa4508b1c/src/network/serverpackethandler.cpp#L848-L861
- 2020-08-27 (pull request, merged): "anticheat being disabled when attached to an entity" The check was switched off for players in a boat, and a changed client used this to fly. The author of that client wrote the repair. https://github.com/luanti-org/luanti/pull/10340
- 2024-08-23 (pull request, merged): "Movement anticheat causes annoyances on high latency where players get position rubber banding while running" Checks after the fact also hit honest players. Some server owners switched all checks off, so each check got its own switch. https://github.com/luanti-org/luanti/pull/15040

## Problem
Several people act in one shared world at the same time, for example in a game. If each program decides its own results and reports them, such as "I am at this place" or "I hit you", two programs can decide the same moment in different ways. Anybody who changes their program can also report a result that never happened.

## How it works
Keep the only valid state on one server, and run the rules there in fixed, numbered steps. A client sends an action, such as "move left" or "attack player 7", with a rising number. The server takes the player's identity from the connection, checks the form, the rate and the rules, and puts the action in a short waiting list. In each step it takes one action for each player, calculates the result and sends the new state. Clients may show guesses, but the server never reads a guess as a fact. This is more than input validation.

## Fits when
- People compete, trade or keep progress, so a false result harms somebody
- Many clients change the same objects at the same time, and one of them must be first

## Leave it out when
- Friends play together and nobody gains by cheating. Let each client decide its own movement, with simple checks on the server
- Players take turns. An ordinary web request that checks the rules and the turn number is enough, without a running session
- Thousands of units move at once and sending their state costs too much. Consider deterministic-lockstep, where only actions are sent
- Your engine already has server authority. Use it, and write only the checks for your own rules

## Costs
- An action has a visible result only after the way to the server and back, unless the client predicts it
- You run, watch and pay for servers, also at quiet hours, and a crash ends the session unless the state is saved
- It does not stop a program that aims for the player, or that shows hidden things the server has already sent

## Instead of it
- [Deterministic Lockstep](deterministic-lockstep.md): Every machine calculates everything and only actions are sent. It saves traffic with many units, but each machine knows all secrets.
- [Rollback Netcode](rollback-netcode.md): Two to four players guess each other's inputs and repeat steps. It reacts faster, but needs exactly equal results on all machines.

## Needs
- [Input Validation](input-validation.md): The server's rules are only safe if a message has the right form, order and rate before they see it.

## Often used together in the pages
[Heartbeat and Lease](heartbeat-lease.md), [Checkpointing](checkpointing.md), [Optimistic Concurrency Control](optimistic-concurrency-control.md), [Command](command.md), [Fixed Time Step](fixed-time-step.md), [Metrics Collection](metrics-collection.md)
