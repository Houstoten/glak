# Snapshot Interpolation

Draw remote things a short, fixed time in the past, between two received states, so that motion is smooth although states arrive rarely, unevenly or not at all.

Also called: Entity Interpolation, Buffered Interpolation, Interpolation Buffer

## Seen in these pages
- [Keep players in sync in a multiplayer game](../keep-players-in-sync.md): Shows other players slightly in the past, between two known states.

## In a real project: MirrorNetworking/Mirror
Mirror, an open source networking library for games made with Unity.

- What it does: Received states are sorted by the sender's time and shown with a delay. The clock for drawing runs a little faster or slower to keep this delay.
- Limits: Without a newer state things stand still. If the clock is much too far away, it jumps, which players can see.
- The clock changes its speed only when it is too far from the wanted delay. https://github.com/MirrorNetworking/Mirror/blob/ff17fbdad17d/Assets/Mirror/Core/SnapshotInterpolation/SnapshotInterpolation.cs#L41-L62
- The function looks for the two states around the drawn time. If there is no newer one, it uses the last and guesses nothing. https://github.com/MirrorNetworking/Mirror/blob/ff17fbdad17d/Assets/Mirror/Core/SnapshotInterpolation/SnapshotInterpolation.cs#L277-L308
- 2021-06-19 (pull request, merged): "low fps, clamped while waiting for snapshots" The author recorded pictures of both ways, guessing and standing still. The present code stands still. https://github.com/MirrorNetworking/Mirror/pull/2791
- 2023-06-27 (commit): "now has a bufferLimit to avoid ever growing snapshot buffers on extremely low-fps clients" A slow computer received states faster than it used them. The buffer needs an upper limit. https://github.com/MirrorNetworking/Mirror/commit/37bbd7eb3ddc

## In a real project: ddnet/ddnet
DDNet, a fast cooperative platform game that is played on servers. It is based on Teeworlds.

- What it does: Others are drawn between the last two server states. A setting, which is off at first, predicts them into the present instead.
- Limits: Two ways to draw the same player mean more code, and each player has to know which setting fits the connection.
- The normal place is a mix of the previous and the current server state. Prediction replaces it for the own player and, if wanted, for others. https://github.com/ddnet/ddnet/blob/c3e2af0f4c56/src/game/client/gameclient.cpp#L3774-L3793
- Prediction of others is called antiping, and its first value is 0, which means off. https://github.com/ddnet/ddnet/blob/c3e2af0f4c56/src/engine/shared/config_variables.h#L20-L21
- 2019-04-11 (pull request, merged): "an additional smoothing option that attempts to make antiping less jumpy" Guessing other players hides delay but makes them jump. So it got its own smoothing, and stayed a choice. https://github.com/ddnet/ddnet/pull/1620

## Problem
A server sends the places of moving things perhaps 20 times in a second, and the screen shows 60 or more pictures. If each place is drawn when it arrives, things move in jerks. The network makes it worse: some messages come together, some late, some never.

## How it works
A snapshot is the state of all visible things at one server time. The client keeps the last few, sorted by that time. It draws the moment "server time now, minus a delay". For this moment it normally has one snapshot before and one after, and it mixes the two. The delay is chosen so that the next snapshot is there even if one was lost. If it is not there, the thing stands still or continues for a very short time. The pictures between two snapshots rest on received places, only late; a curve becomes short straight lines.

## Fits when
- Other players or objects move on a client that does not decide about them
- Positions arrive at a regular rate, and a small, steady delay is accepted, also for vehicles on a map or a shared cursor

## Leave it out when
- It is the player's own character. Use client-side-prediction
- The value is a number in a table or a status. Show the newest one
- Things move in long, even paths, such as ships. Short guessing from speed can be enough and shows less delay
- All clients calculate the same world from actions, as in deterministic-lockstep. Then no places are sent

## Costs
- Everything is shown late, by the travel time and the delay together
- A player aims at where the target was. For fair shots the server must take this into account
- The full state costs traffic, so differences, rounding or interest-management are often needed too

## Instead of it
- [Deterministic Lockstep](deterministic-lockstep.md): Every machine calculates all places itself, so none are sent. This needs exactly equal results everywhere.
- [Client-Side Prediction and Reconciliation](client-side-prediction.md): Take prediction for the player's own character, which must react at once. Take interpolation for things that others steer.
- [Rollback Netcode](rollback-netcode.md): Let each player's own action count at once.

## Often used together in the pages
[Authoritative Server](authoritative-server.md), [Heartbeat and Lease](heartbeat-lease.md), [Checkpointing](checkpointing.md), [Optimistic Concurrency Control](optimistic-concurrency-control.md), [Command](command.md), [Fixed Time Step](fixed-time-step.md)
