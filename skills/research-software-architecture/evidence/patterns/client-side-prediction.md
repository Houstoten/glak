# Client-Side Prediction and Reconciliation

Show the player's own actions at once by running the shared rules locally, then correct the guess from each server state by repeating the inputs the server has not seen.

Also called: Client Prediction, Input Prediction, Prediction and Server Reconciliation, Rewind and Replay

## Seen in these pages
- [Keep players in sync in a multiplayer game](../keep-players-in-sync.md): Shows the player's own action at once and corrects it when the server answers. Leave it out in slow games.

## In a real project: ddnet/ddnet
DDNet, a fast cooperative platform game that is played on servers. It is based on Teeworlds.

- What it does: The client copies the server's world and runs all steps up to the present with its stored inputs.
- Limits: The rules exist twice, once for the server and once for prediction. Differences between them are still being repaired.
- For each step from the server's to the present one, the client applies its input and runs the rules. https://github.com/ddnet/ddnet/blob/c3e2af0f4c56/src/game/client/gameclient.cpp#L2643-L2689
- Sounds and effects start only when a step is calculated for the first time, not when it is repeated. https://github.com/ddnet/ddnet/blob/c3e2af0f4c56/src/game/client/gameclient.cpp#L2717-L2726
- 2019-04-11 (pull request, merged): "It doesn't fix the duplication of server code" The author made prediction cleaner and larger, and named the second copy of the rules as a problem that stays. https://github.com/ddnet/ddnet/pull/1620
- 2026-08-01 (commit): "predicted the local tee walking through doors the server treats as solid" The client left out doors in its usual settings. Things that stop the own player belong to the shared rules. https://github.com/ddnet/ddnet/commit/ac566d06f5dc

## In a real project: foxssake/netfox
netfox, open source add-ons for multiplayer games made with the Godot engine.

- What it does: The add-on keeps inputs and states for a number of steps. When a state from the server arrives, the client goes back to it and runs the steps up to the present again.
- Limits: The server goes back as well when an input arrives late, so it also repeats work. A game must keep its rules in one special function that can run several times for the same step.
- The steps between the old state and the present are run again, but never more than a fixed number. https://github.com/foxssake/netfox/blob/339830e360bb/addons/netfox/rollback/network-rollback.gd#L408-L422
- The authors describe who decides about what, and the way of inputs and states. https://github.com/foxssake/netfox/blob/339830e360bb/addons/netfox/rollback/network-rollback.gd#L491-L500
- 2024-02-03 (pull request, merged): "which lead to excessive rollback and potential perf drops" An effect in the example game made the program repeat all steps since the effect began, in each step. The time for repeating must be measured. https://github.com/foxssake/netfox/pull/198
- 2026-10-09 (pull request, merged): "Rollback still treats the old and new ticks as one continuous history" After a pause of the program there are steps that were never calculated. The client must begin again after the gap and not repeat across it. https://github.com/foxssake/netfox/pull/662

## Problem
When a server decides the result, a key press is seen only after the way to the server and back. Movement then feels heavy. The simple cure is to move at once and take over the server's position when it arrives. But that position is old: it does not contain the last inputs.

## How it works
Give each input a rising number, use it at once with the same movement rules as the server, send it, and keep it in a list. Each server state names the last input that it contains. The client takes that state as the truth, removes the confirmed inputs from the list, and runs the remaining ones again on top. If both sides agree, nothing visible changes. If not, the client is right again at once, and only the drawing moves smoothly to the new place. It differs from optimistic-ui-updates in what happens with the answer.

## Fits when
- The player steers something directly, a server decides, and the delay can be felt
- The rules for the player's own movement are small enough to run several times in one picture

## Leave it out when
- The game is slow or turn-based. A sound or a small animation at once, and the result later, is enough
- The action is one change to stored data, such as a like or a new comment. Use optimistic-ui-updates
- A wrong guess is hard to take back, such as a death, a purchase or a found item. Wait for the server
- The thing belongs to another player and turns suddenly. Show it a little in the past with snapshot-interpolation

## Costs
- The movement rules must run on both sides and stay equal, or players see small jumps all the time
- Other players, knocks and doors cannot be known in advance, so corrections remain
- Several steps are calculated again for each server state

## Instead of it
- [Rollback Netcode](rollback-netcode.md): There, no server decides. The whole world goes back when a guess about another player was wrong.
- [Optimistic UI Updates](optimistic-ui-updates.md): That is for one change to stored data, which its own answer confirms or takes back. Prediction repeats all later inputs on top of an old state, many times in a second.
- [Deterministic Lockstep](deterministic-lockstep.md): Keep several machines equal by sending only the players' actions.
- [Snapshot Interpolation](snapshot-interpolation.md): Draw remote things a short, fixed time in the past, between two received states, so that motion is smooth although states arrive rarely, unevenly or not at all.

## Needs
- [Authoritative Server](authoritative-server.md): Somebody must send the right state. Without it, a wrong guess is never corrected.
- [Fixed Time Step](fixed-time-step.md): Repeated steps give the same result only if each has the same length on both sides.

## Often used together in the pages
[Authoritative Server](authoritative-server.md), [Heartbeat and Lease](heartbeat-lease.md), [Checkpointing](checkpointing.md), [Optimistic Concurrency Control](optimistic-concurrency-control.md), [Command](command.md), [Fixed Time Step](fixed-time-step.md)
