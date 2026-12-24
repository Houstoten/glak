# Matchmaking

Collect players who want to play in a queue, form groups that fit in skill, connection and version, and accept a less exact fit the longer somebody waits.

Also called: Player Matching, Skill-Based Matchmaking, Matchmaking Queue

## Seen in these pages
- [Keep players in sync in a multiplayer game](../keep-players-in-sync.md): Forms the group, chooses a region near all players, reserves a server and gives out the short tickets.

## In a real project: FAForever/server
The lobby server of Forged Alliance Forever, a community that keeps an older strategy game playable online.

- What it does: Players wait for a common round. The expected fairness of a match must be good enough for both sides, and each failed round lowers the demand up to a limit.
- Limits: The queue is in the memory of one process, so waiting players are lost when it restarts. New and very strong players need their own numbers.
- The demand starts from a match against an equal player, and falls as the search gets wider. https://github.com/FAForever/server/blob/6512c091b305/server/matchmaker/search.py#L185-L194
- The match must be good enough for both, not only for the one who has waited longer. https://github.com/FAForever/server/blob/6512c091b305/server/matchmaker/search.py#L234-L237
- Somebody can leave during the search, so each match is checked again before it counts. https://github.com/FAForever/server/blob/6512c091b305/server/matchmaker/matchmaker_queue.py#L193-L199
- 2020-02-06 (commit): "Searches calculate their search_expansion based on the number of failed attempts." The search now gets wider with each failed round and not with each second. Time without a round gives nobody a chance to match. https://github.com/FAForever/server/commit/2ce2bf727e89
- 2025-02-22 (issue): "people who otherwise generally don't have connection issues to register matchmaker violations" Players who do not come to a match are blocked for a time. Attacks on the network hit innocent players too, so this became a setting. https://github.com/FAForever/server/issues/1051

## In a real project: lichess-org/lila
The server of Lichess, a free website for chess.

- What it does: Waiting players are paired in waves. All possible pairs get a score from the rating difference, minus a bonus for missed waves, and the best set of pairs is chosen.
- Limits: Chess needs two players and no team. Comparing all pairs costs more time than taking neighbours, and there is a simple way as a fallback.
- Blocked players and unwanted ratings forbid a pair. The waiting bonus is the smaller one of both players. https://github.com/lichess-org/lila/blob/f3f61203e784/modules/pool/src/main/MatchMaking.scala#L66-L83
- The simple way sorts by rating and pairs neighbours. https://github.com/lichess-org/lila/blob/f3f61203e784/modules/pool/src/main/MatchMaking.scala#L22-L27
- 2018-12-26 (commit): "optimize pool pairing quality over speed" The author's reason is the large number of players. With many people waiting, a site can ask for a closer fit. https://github.com/lichess-org/lila/commit/8b6938f73263
- 2025-06-15 (commit): "make sure a player can't get paired to themselve on another device" One person can wait on two devices. The pairing must compare the account and not only the connection. https://github.com/lichess-org/lila/commit/6c4c2896805a

## Problem
People want a game now, against others of about the same strength, with a short delay. These wishes work against each other. Taking the first who come gives quick and unfair matches. Waiting for equal players can take for ever at night or for very strong players.

## How it works
Each player or party puts one ticket into a queue. A ticket holds the facts for the choice: a rating from the server, the measured delay to each region, mode, version and the time of joining. At a short interval, one owner of the queue looks at all tickets. Hard rules, such as version and the highest delay, always hold. The accepted difference in rating begins small and grows with waiting time, up to a limit. It must be acceptable for both sides, so that a long wait of one person does not give a bad match to a new one. In one step, the owner removes the chosen tickets and records the match.

## Fits when
- Strangers play short matches, and enough of them search at the same time
- The fit matters, for skill, delay, language or role, also outside games, for example for practice partners

## Leave it out when
- Friends play together. An invite code is enough
- Only a few people search at the same time. Show a list of open games, or agree on fixed hours, or offer computer players
- The world is one lasting place. Players choose a server or are sent to one
- Your platform offers it, such as Amazon GameLift FlexMatch, PlayFab or Nakama. Write only the rules

## Costs
- With few players it mostly makes people wait
- Parties, teams with roles and players who do not come make it much harder than one against one
- People look for ways to use it, such as losing on purpose or new accounts

## Needs
- [Heartbeat and Lease](heartbeat-lease.md): A player who has closed the program must leave the queue, or each match with this player fails.

## Often used together in the pages
[Authoritative Server](authoritative-server.md), [Heartbeat and Lease](heartbeat-lease.md), [Checkpointing](checkpointing.md), [Optimistic Concurrency Control](optimistic-concurrency-control.md), [Command](command.md), [Fixed Time Step](fixed-time-step.md)
