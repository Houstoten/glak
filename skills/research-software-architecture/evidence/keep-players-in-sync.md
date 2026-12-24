# Keep players in sync in a multiplayer game

Let several players share one game over the internet, so that it reacts quickly, all see the same result, cheating is limited, and a player can join late, lose the connection and come back.

## In short

**Usual way:** The guides describe one usual way for action games, which is a server that decides, clients that send actions and predict their own movement. Lockstep is described for strategy games with many units, and rollback for fighting games. Networking parts of engines give the connection and the copying of objects, but the checks against cheating remain your work. We found no survey that counts these methods, so "usual" is our reading of the guides.

**Simpler option:** Turn-based or asynchronous play. The server keeps the game and a turn number. A move is an ordinary request with that number; the server checks the rules and refuses an old number. Players fetch the state again or get a push message. This needs no prediction and no game server for each match. For live play, first use the networking part of your engine with one authoritative server and a small delay. Add prediction only for the player's own movement. In a cooperative game where nobody gains by cheating, each client can decide its own movement instead, with simple checks on the server.

**Too much when:** Players take turns, or one move in some seconds is enough. All players sit at one device. In a trusted local network you still need networking, but usually no prediction.

**Traps:**
- **A changed client cannot give itself items, health or a win.** One player sends a wrong position or a finished result, and the others see it as real.
- **Everybody in a match has the same result for the same step.** command. If results are sent instead of actions, two clients decide the same fight in different ways.
- **The player's own movement reacts at once, and errors are corrected.** Each key press waits for the way to the server and back.
- **A late player reaches the same state as the others.** A door opened during loading stays closed for the new player.

**Try first:** Play with 100 ms delay, 30 ms variation and 2 percent loss, then with 250 ms and 5 percent. Expect: The first is playable. The second is worse, but the state is right, and the correction count is recorded.

**Sources:**
- Unity documentation, Netcode for GameObjects, dealing with latency: "Your server must have logic to validate player actions coming from clients." https://docs.unity3d.com/Packages/com.unity.netcode.gameobjects@2.4/manual/learn/dealing-with-latency.html
- Two programmers of Age of Empires at Ensemble Studios, 2001: Sending the state of every unit was too much for a modem. They sent only the players' commands, and each computer ran the same game. Every difference between two computers stopped the match, and such errors were hard to find. https://www.gamedeveloper.com/programming/1500-archers-on-a-28-8-network-programming-in-age-of-empires-and-beyond
- ddnet/ddnet: An authoritative server. Clients predict, and the server sends differences between states. https://github.com/ddnet/ddnet/blob/5f4f3ef403df/src/engine/server/server.cpp#L1107-L1135
- OpenTTD/OpenTTD: Lockstep with a server. Every machine runs all rules, and only actions are sent. https://github.com/OpenTTD/OpenTTD/blob/37961cadbc2a/docs/desync.md#L25-L45
- libretro/RetroArch: Rollback. It guesses late inputs, and goes back and replays when the guess was wrong. Lockstep is used where states are too large. https://github.com/libretro/RetroArch/blob/5f41e66cbe0d/network/netplay/README#L5-L20

## Fits when
- Two or more players act at the same time in one match or world.
- Players use normal home or mobile connections, with delay and lost messages.
- A wrong or unfair result matters, for example in ranked play or in a world that is kept.

## Too much when
- Players take turns, or one move in some seconds is enough.
- All players sit at one device. In a trusted local network you still need networking, but usually no prediction.
- Only scores or ghosts of earlier runs are shared.

## Simpler option
Turn-based or asynchronous play. The server keeps the game and a turn number. A move is an ordinary request with that number; the server checks the rules and refuses an old number. Players fetch the state again or get a push message. This needs no prediction and no game server for each match. For live play, first use the networking part of your engine with one authoritative server and a small delay. Add prediction only for the player's own movement. In a cooperative game where nobody gains by cheating, each client can decide its own movement instead, with simple checks on the server.

## What most teams do
The guides describe one usual way for action games, which is a server that decides, clients that send actions and predict their own movement. Lockstep is described for strategy games with many units, and rollback for fighting games. Networking parts of engines give the connection and the copying of objects, but the checks against cheating remain your work. We found no survey that counts these methods, so "usual" is our reading of the guides.

**The examples below:** DDNet follows the usual way. OpenTTD and RetroArch use lockstep and rollback because of their kind of game. Unciv shows how far plain file exchange goes for turns. Veloren trusts the client's position by default, which the guides advise against for competitive play.
- Unity documentation, Netcode for GameObjects, dealing with latency (official docs): "Your server must have logic to validate player actions coming from clients." The page compares server and client authority. It accepts client authority with simple checks for many cooperative games, and says that play against each other usually needs server authority. https://docs.unity3d.com/Packages/com.unity.netcode.gameobjects@2.4/manual/learn/dealing-with-latency.html
- Godot documentation, high-level multiplayer (official docs): "It can make your application vulnerable if done wrong and may lead to cheats or exploits." The engine offers ready networking and warns that it does not make a game safe by itself. https://docs.godotengine.org/en/stable/tutorials/networking/high_level_multiplayer.html
- What every programmer needs to know about game networking, by Glenn Fiedler (guide): "it is technically possible to support late join, this is not common due to the difficulty" A history from lockstep to client and server with prediction, and why strategy games still use lockstep. https://gafferongames.com/post/what_every_programmer_needs_to_know_about_game_networking/
- GGPO, rollback networking (guide): "Rollback networking is designed to be integrated into a fully deterministic peer-to-peer engine." The makers of a well-known rollback library say what a game must do, which is to save, load and compute a step without drawing it. https://www.ggpo.net/

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Two programmers of Age of Empires at Ensemble Studios, 2001:** Sending the state of every unit was too much for a modem. They sent only the players' commands, and each computer ran the same game. Every difference between two computers stopped the match, and such errors were hard to find. "would limit us to 250 moving units in the game at the most" **For you:** Lockstep makes many units possible on a slow line. Plan checksums and records of differences from the first day. https://www.gamedeveloper.com/programming/1500-archers-on-a-28-8-network-programming-in-age-of-empires-and-beyond
- **Wube Software, the makers of Factorio, 2019:** In an event with more than 200 players, a mistake in the code that hides delay made a recovering client send about 400 actions in one step. The server had to send them to everybody, its upload was full, and more players fell behind and did the same. Finding and repairing it took weeks. "every few minutes a bunch of them got dropped" **For you:** Test recovery with many players and bad connections. Limit what one client can send after a pause, because one recovery can cause the next failure. https://factorio.com/blog/post/fff-302
- **Riot Games, the makers of the shooter VALORANT, 2020:** The player who comes around a corner sees the other one first, because of delay. The team reduced each source of delay, with fast server steps, servers near players and short buffers, and kept the decision on the server. "a server must never trust a client's view of the world" **For you:** Prediction hides delay but does not remove it. Write down where each millisecond goes, and decide which player gets the disadvantage. https://technology.riotgames.com/news/peeking-valorants-netcode
- **Riot Games, the makers of the shooter VALORANT, 2020:** One server step took 50 ms at first. The goal was more than three matches on one processor core at 128 steps in a second, so each step had about 2.3 ms. They reached it by measuring each part of the game, and by testing on full machines with real settings. "Utilizing 1 full core per game would make it prohibitively expensive to host our game servers at scale" **For you:** Cost for each player comes from step time and matches on one core. Measure with a full machine, because one match alone gives a number that is too good. https://technology.riotgames.com/news/valorants-128-tick-servers

## Patterns in it
- [Command](patterns/command.md): The client sends what the player wants to do, with a step number. It does not send results such as "I hit" or "I have 100 gold".
- [Input Validation](patterns/input-validation.md): The server checks each action against the rules, the player's rights, sizes and rate.
- [Snapshot Then Subscribe](patterns/snapshot-then-subscribe.md): Gives a late or returning player one full state and then every change after it, with no gap.
- [Heartbeat and Lease](patterns/heartbeat-lease.md): Notices a lost player within a known time and keeps the place in the match for a limited time.
- [Semantic Versioning](patterns/semantic-versioning.md): Compares the protocol and content versions before a player joins. For lockstep and rollback the whole rules code must match.
- [Client-Side Prediction and Reconciliation](patterns/client-side-prediction.md) (optional): Shows the player's own action at once and corrects it when the server answers. Leave it out in slow games.
- [Throttle](patterns/throttle.md) (optional): Sends far or unimportant objects less often. Needed when there are many objects or players.
- [Checkpointing](patterns/checkpointing.md) (optional): Keeps recent states, so that rollback can go back a few steps, and a crashed match can continue.
- [Single-Use Token](patterns/single-use-token.md) (optional): The matchmaker gives each player a short ticket for one match, and the game server checks it. Needed when matchmaking and game servers are separate.
- [Optimistic Concurrency Control](patterns/optimistic-concurrency-control.md) (optional): For turn-based play, refuses a move that was made on an older turn.
- [Metrics Collection](patterns/metrics-collection.md): Records delay, corrections, lost messages, state differences, step time and bytes for each player.
- [Authoritative Server](patterns/authoritative-server.md): Checks each action, moves the one valid state forward, and sends it to the players.
- [Fixed Time Step](patterns/fixed-time-step.md): Gives every action and state message a step number that means the same on all machines.
- [Seeded Randomness](patterns/seeded-randomness.md): Gives all machines the same random events in lockstep and rollback, with a separate stream for effects.
- [Deterministic Lockstep](patterns/deterministic-lockstep.md): Is the way that page names for thousands of units: all run the same rules and only actions are sent.
- [Interest Management](patterns/interest-management.md): Sends each client only the state that this player may know, and stops traffic from growing with the whole world.
- [Matchmaking](patterns/matchmaking.md): Forms the group, chooses a region near all players, reserves a server and gives out the short tickets.
- [Rollback Netcode](patterns/rollback-netcode.md): Is the way that page names for two to four players with exact timing: guess late inputs and repeat the steps when the guess was wrong.
- [Snapshot Interpolation](patterns/snapshot-interpolation.md): Shows other players slightly in the past, between two known states.

## Related pages
- [Animate a web page without slowing it down](animate-a-web-page-without-slowing-it.md)
- [Choose how to organise the code of a game](structure-a-game.md)
- [Import a large file from a user in the background and report the bad rows](import-a-large-file-from-a-user.md)
- [Build a dataset for training or fine-tuning a model, and know when it is good enough](build-a-dataset-for-training-a-model.md)

## How it fits together
Our summary, not evidence.
1. Choose by the game. Turns: ordinary requests. Shooter or action game: authoritative server with prediction. Thousands of units: lockstep, where all run the same rules and only actions are sent. Two to four players with exact timing, such as fighting games: rollback. The server or peers guess late inputs and replay when wrong.
2. Run the rules in fixed, numbered steps and without graphics, as in structure-a-game. Every action and state message carries a step number.
3. Before joining, compare versions of protocol, rules and content. Refuse with a message that says what to update.
4. Let a matchmaking service form the group, choose a region near all players, reserve a server and give out short tickets. For small friend groups an invite code and a player as host can be enough. Plan a relay for homes where a direct connection fails.
5. Clients send actions. For authoritative play, the server checks them, moves the game forward and sends each client the state that this player may know.
6. Send differences from the last state that the client confirmed, and a full state when no such state is left. A good start is 10 to 30 state messages in a second; test lower and higher numbers with your game. Send important events, such as the end of a match, so that they surely arrive. Send frequent state without repeating lost messages (UDP, or WebRTC in a browser). Over TCP or WebSocket one lost message delays all later ones, which only slower games accept.
7. The client applies its own action at once and keeps it. When a server state arrives, it takes that state and repeats the actions that the server has not seen. Small differences are smoothed, large ones are shown at once.
8. Show other players slightly in the past, between two known states. If shots must feel fair, let the server check them against where targets were at that time, with a limit.
9. For lockstep or rollback, first prove that the rules give exactly the same result on every target device. The built-in physics of an engine often does not; Godot's documentation says so for its own. Compare a checksum of the state at intervals. On a difference, record both states, and load the state of the host or stop the match. Never continue silently.
10. On a lost connection, keep the player's place for a set time. The player returns with a secret, gets a full state, then the changes. End the match by a clear rule if the player does not return.
11. Test every feature with delay, varying delay and loss, for example 100 ms and 2 percent. Local play hides these problems.
12. Measure processor time, memory and bytes for one match under real load, then calculate the cost for each player. Include empty reserve servers.

## What must stay true
- **A changed client cannot give itself items, health or a win.** One player sends a wrong position or a finished result, and the others see it as real.
- **Everybody in a match has the same result for the same step.** command. If results are sent instead of actions, two clients decide the same fight in different ways.
- **The player's own movement reacts at once, and errors are corrected.** Each key press waits for the way to the server and back.
- **A late player reaches the same state as the others.** A door opened during loading stays closed for the new player.
- **Players with different rules never play together unnoticed.** One changed number in an update makes lockstep worlds move apart after minutes.
- **One bad connection does not stop the whole match or free its place for ever.** All wait for a player who has left, or a player who returns after ten seconds finds the place gone.
- **More players do not make each connection grow without limit.** throttle. Each new player is sent to all others, so total traffic grows much faster than the number of players.

## Tests worth having
- **Bad network:** Play with 100 ms delay, 30 ms variation and 2 percent loss, then with 250 ms and 5 percent. Expect: The first is playable. The second is worse, but the state is right, and the correction count is recorded.
- **False client:** Send an impossible position, an action of another player, a huge message and 1,000 actions in a second. Expect: The server refuses each, records it, and other players notice nothing.
- **Late join:** Join during a fight while objects appear and disappear. Expect: The new player's state equals the server's at the same step.
- **Lost connection:** Cut one player's network for five seconds, and then for longer than the limit. Expect: The first time the player returns to the same place. The second time the match follows the written rule.
- **Different versions:** Join with an older client, and with the same client but a changed content file. Expect: A clear refusal before the match starts.
- **State difference:** In a lockstep or rollback test, change one value on one machine. Expect: The next checksum finds it, both states are saved, and the game recovers or stops with a message.
- **Full server:** Run robot players until the step time reaches its limit, and hold this load for an hour. Expect: You know the number of matches for one machine. New matches go elsewhere before the limit.

## ddnet/ddnet
DDNet, a fast cooperative platform game on servers, based on Teeworlds. License: zlib-style licence for the code; other licences for some data.

**Chose:** An authoritative server. Clients predict, and the server sends differences between states.

**Limits of this example:** Prediction copies part of the server's rules, so both must be kept equal by hand. The game runs 50 steps in a second, which suits precise movement and costs more than slow games need.

**Code and documents:**
- The server looks for a state that the client confirmed and sends only the difference. https://github.com/ddnet/ddnet/blob/5f4f3ef403df/src/engine/server/server.cpp#L1107-L1135
- A client that has lost messages gets fewer states until it confirms one. https://github.com/ddnet/ddnet/blob/5f4f3ef403df/src/engine/server/server.cpp#L1063-L1072
- The client starts from the server's world and runs its own steps ahead from there. https://github.com/ddnet/ddnet/blob/5f4f3ef403df/src/game/client/gameclient.cpp#L2614-L2689

**What the authors wrote** (the part after the quote is our reading):
- 2026-11-28 (pull request, merged): "Fix inconsistency between server and predicted explosions" The same rule was written in two places, and the two differed. Players can see such a difference as a sudden correction. https://github.com/ddnet/ddnet/pull/13164
- 2026-05-30 (pull request, merged): "the client cannot acknowledged a snapshot from a future tick" Even a confirmation is input from outside. The server now refuses an impossible number. https://github.com/ddnet/ddnet/pull/11564
- 2026-10-28 (issue): "it prevents the player from reconnecting to reclaim a temout-protected tee" A user reports that a limit on connections from one address stops players from taking back their kept place. The issue was closed as a duplicate, which does not show a repair. Test limits together with reconnecting. https://github.com/ddnet/ddnet/issues/13062

## OpenTTD/OpenTTD
OpenTTD, a transport simulation game with large maps and long multiplayer games. License: GPL-2.0.

**Chose:** Lockstep with a server. Every machine runs all rules, and only actions are sent.

**Limits of this example:** Every client knows the whole map, so hidden information cannot be protected. Actions wait for the server, which is fine for building but not for shooting.

**Code and documents:**
- A new player gets a saved game first, and after that only actions. https://github.com/OpenTTD/OpenTTD/blob/37961cadbc2a/docs/desync.md#L25-L45
- The client compares its random state with the server's and stops with an error if they differ. https://github.com/OpenTTD/OpenTTD/blob/37961cadbc2a/src/network/network_client.cpp#L231-L247
- The server compares versions before a player joins. https://github.com/OpenTTD/OpenTTD/blob/37961cadbc2a/src/network/network_server.cpp#L914-L918
- The server limits the queue of actions, checks who may do what, and removes a client that acts for another player. https://github.com/OpenTTD/OpenTTD/blob/37961cadbc2a/src/network/network_server.cpp#L1107-L1153

**What the authors wrote** (the part after the quote is our reading):
- 2026-09-20 (pull request, merged): "The client's test mode run of the command changes the random data for the execute mode run, causing a desync." In lockstep, a check that should change nothing used the shared random numbers. The worlds moved apart. https://github.com/OpenTTD/OpenTTD/pull/16021
- 2021-07-10 (pull request, merged): "people have a lot of trouble setting up portforwarding in such a way the master-server can see the server" Many players could not set up their home router for the old server list. This change replaced the list with a coordinator. Help with connecting two players directly was named as later work. https://github.com/OpenTTD/OpenTTD/pull/9411

## libretro/RetroArch
RetroArch, a program that runs emulators of old game machines, with online play. License: GPL-3.0.

**Chose:** Rollback. It guesses late inputs, and goes back and replays when the guess was wrong. Lockstep is used where states are too large.

**Limits of this example:** It knows nothing about the rules of the games, so it must save the whole machine. A new game can save only its own state, which is far smaller.

**Code and documents:**
- The document explains the method and what it needs from the emulated machine. https://github.com/libretro/RetroArch/blob/5f41e66cbe0d/network/netplay/README#L5-L20
- Right guesses are skipped. Only a wrong guess leads to a replay. https://github.com/libretro/RetroArch/blob/5f41e66cbe0d/network/netplay/netplay_frontend.c#L4616-L4636
- When checksums differ, the client asks for the host's full state. https://github.com/libretro/RetroArch/blob/5f41e66cbe0d/network/netplay/netplay_frontend.c#L3903-L3935

**What the authors wrote** (the part after the quote is our reading):
- 2026-10-27 (commit): "Rollback keeps a savestate for every buffered frame" States of tens of megabytes cannot be saved for each frame. For these machines lockstep was added. https://github.com/libretro/RetroArch/commit/5361e1bc8f77
- 2026-10-27 (commit): "turns away older clients with the out-of-date message rather than" A clear refusal is better than a match in which the players' states move apart. https://github.com/libretro/RetroArch/commit/a0d408f0cebd
- 2026-09-26 (pull request, merged): "A malicious host could send a small" A small message could announce a state of several gigabytes. Clients must also check what a host sends. https://github.com/libretro/RetroArch/pull/19614

## yairm210/Unciv
Unciv, a turn-based strategy game for phones and computers. License: MPL-2.0.

**Chose:** Asynchronous turns. The client plays its turn and uploads the whole saved game.

**Limits of this example:** The server stores the game as a file and does not read it. It does not check rules or turn numbers in the code that we read, so a changed client can cheat. Send moves and check them if fairness matters.

**Code and documents:**
- The whole method is to upload and download the saved game. https://github.com/yairm210/Unciv/blob/d7168be161c2/docs/Other/Multiplayer.md#L3-L3
- Even here the order matters. The small file that says "your turn" must come after the full game. https://github.com/yairm210/Unciv/blob/d7168be161c2/core/src/com/unciv/logic/multiplayer/storage/MultiplayerServer.kt#L132-L145
- The server checks the size, and a password if this is switched on and the user has set one. It writes a temporary file and then replaces the old game. It does not check whose turn it is. https://github.com/yairm210/Unciv/blob/d7168be161c2/server/src/com/unciv/app/server/UncivServer.kt#L327-L372

**What the authors wrote** (the part after the quote is our reading):
- 2024-05-29 (issue): "alter the online save, thus undermining fairness" A user reports cheating by changing the saved game. The issue was closed because nobody worked on it, not because it was solved. https://github.com/yairm210/Unciv/issues/11665
- 2023-02-25 (pull request, merged): "UncivServer does not validate the game access correctly as it doesn't decode the save file" The author listed this as not solved, and it was still open when the change was merged. A server that does not read the game cannot know whose turn it is. https://github.com/yairm210/Unciv/pull/8716

## veloren/veloren
Veloren, an online role-playing game with one large shared world for each server. License: GPL-3.0.

**Chose:** A server for the world, but it normally accepts the client's own position. Far objects are sent less often.

**Limits of this example:** Trusting the client's position makes movement smooth and cheating easier. A competitive game should not do this. The server can force the stricter way for listed players, and a player can choose it.

**Code and documents:**
- Near objects are sent in each step, and the farthest only in one of 32 steps. https://github.com/veloren/veloren/blob/7534cf6630c8/server/src/sys/entity_sync.rs#L276-L297
- The server takes position and speed from the client, unless stricter physics is on. https://github.com/veloren/veloren/blob/7534cf6630c8/server/src/sys/msg/in_game.rs#L141-L161

**What the authors wrote** (the part after the quote is our reading):
- 2021-04-15 (commit): "Minimal implementation of server-authoritative physics." The strict way was added later, as an option beside the old one. https://github.com/veloren/veloren/commit/41d624461bbd
- 2024-11-17 (commit): "Fix player physics updates not being sent when forced to server authoritative physics" More than three years later, the strict way still had an error for players on whom the server forces it. Two modes mean two sets of tests. https://github.com/veloren/veloren/commit/dc34b39f8e83

## Lessons
- The kind of game decides the method. These five projects use four methods, and none of them is best for all.
- An authoritative server limits false results. It does not stop a program that aims for the player or shows hidden objects that the client already knows.
- Lockstep saves traffic with many units, but every hidden difference counts. Random numbers, the order of lists and decimal numbers are usual causes.
- Rollback is only cheap if the state is small and many steps can be computed within one picture (RetroArch).
- Keep one copy of the movement rules for server and prediction if you can. DDNet still repairs differences between two copies.
- Late join, reconnecting and repair after a state difference can share one path, "load a full state, then follow".
- Messages from the server or host are also input from outside (RetroArch).
- Simple turn-based play still needs the right order of uploads, access checks and a turn number. Unciv shows the first, and what is open without the others.

## What this does not show
Matchmaking, the choice of a region, hosting and the cost calculation are mostly our own advice; no example shows them. The 10 to 30 state messages in a second, and the delay and loss values in the tests, are starting points and not measured limits. Fast shooters can need more: Riot reports 128 server steps in a second for VALORANT. We read the code and did not run it, so we did not measure traffic, delay or how well cheating is stopped.

Links checked on 2026-12-24. No person has reviewed this page yet.

Online: https://glak.dev/architectures/keep-players-in-sync/
