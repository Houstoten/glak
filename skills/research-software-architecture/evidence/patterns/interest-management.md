# Interest Management

On the server, decide again and again which objects each client needs and may know, and send only those, with a clear message when an object appears or vanishes.

Also called: Area of Interest, Network Relevancy, Network Visibility, Network Culling

## Seen in these pages
- [Keep players in sync in a multiplayer game](../keep-players-in-sync.md): Sends each client only the state that this player may know, and stops traffic from growing with the whole world.

## In a real project: MirrorNetworking/Mirror
Mirror, an open source networking library for games made with Unity.

- What it does: A part that can be exchanged decides who gets an object. The version with a grid takes the players in the nine cells around it.
- Limits: Cells are half as wide as the range. By our calculation, an object can then vanish at little more than half the range, depending on where both stand in their cells. There is no larger range for leaving.
- For each object, only the players in neighbouring cells are looked up, instead of all players. https://github.com/MirrorNetworking/Mirror/blob/ff17fbdad17d/Assets/Mirror/Components/InterestManagement/SpatialHashing/SpatialHashingInterestManagement.cs#L67-L74
- The lists are calculated again at an interval, not in every picture. https://github.com/MirrorNetworking/Mirror/blob/ff17fbdad17d/Assets/Mirror/Components/InterestManagement/SpatialHashing/SpatialHashingInterestManagement.cs#L111-L119
- 2021-02-17 (pull request, merged): "replaced by one global InterestManagement component on NetworkManager instead" Before, each object had its own check. One shared part made a grid possible, which the author measured as about 30 times faster. https://github.com/MirrorNetworking/Mirror/pull/2581
- 2022-07-11 (commit): "this is why spatial hashing visibility range always seemed a bit lower than with distance interest management" The size of the cells was calculated wrongly, so objects vanished too early. Compare the grid with a simple check of all distances in a test. https://github.com/MirrorNetworking/Mirror/commit/5f4a03109dbe

## In a real project: luanti-org/luanti
Luanti, formerly Minetest, a platform for block-building games with its own servers.

- What it does: The server keeps the list of objects that each client knows. It adds and removes by distance, and games can name the players who may know an object.
- Limits: The same distance is used for adding and removing, so an object at the border can appear and vanish again and again.
- A new object must be near, allowed for this player, and not known yet. https://github.com/luanti-org/luanti/blob/15baa4508b1c/src/server/activeobjectmgr.cpp#L164-L200
- The server's list of removals keeps two cases apart, an object that is gone and one that is only not visible any more. The message to the client carries only the object's number. https://github.com/luanti-org/luanti/blob/15baa4508b1c/src/serverenvironment.cpp#L1285-L1296
- 2023-11-11 (pull request, merged): "managing an opt-in set of observers per-entity" Distance alone was not enough. Games wanted to show an object to some players only, so a list of observers was added to the same check. https://github.com/luanti-org/luanti/pull/13987

## Problem
The simple way to keep clients equal is to send everything to everybody. With twice the players there are about twice the objects and twice the receivers, so the traffic is about four times as large. Most of it is about things far away.

## How it works
Keep for each client a list of the objects that it knows. At a regular interval, calculate the new list on the server from the client's place, the range, and rules such as team, room or line of sight. Compare it with the old list. Send a full state for each object that is new, a removal for each that is gone, and changes only for those that stay. A grid makes the search cheap, because only the cells near the client are checked. A larger range for leaving than for entering stops objects at the border from flickering. It differs from publish-subscribe in who chooses and what is chosen.

## Fits when
- The world is much larger than what one player sees, or many players are connected
- Some information must stay secret, such as enemies behind walls or cards of others

## Leave it out when
- There are few objects and all players see all of them. Sending everything is simpler
- Clients calculate the whole world themselves, as in deterministic-lockstep. They need all actions
- Receivers pick fixed subjects, such as a chat room. Use publish-subscribe with a check of rights
- The engine has it, such as Unreal's relevancy or the components of Mirror. Set the range and add your own secrets

## Costs
- The server spends time and memory for each client
- Objects that vanish and return need care with sounds, animations and references from other objects
- A crowd in one place is still a crowd. Then a limit, an order of importance or a lower rate is needed as well

## Instead of it
- [Publish-Subscribe](publish-subscribe.md): There, receivers choose a topic and get all its messages. Here the server chooses single objects for each client, and changes the choice as things move.
- [Throttle](throttle.md): If all objects may be known and only traffic is the problem, sending far ones less often can be enough.
- [Deterministic Lockstep](deterministic-lockstep.md): Keep several machines equal by sending only the players' actions.

## Needs
- [Authoritative Server](authoritative-server.md): The choice must be made where the player cannot change it.

## Often used together in the pages
[Authoritative Server](authoritative-server.md), [Heartbeat and Lease](heartbeat-lease.md), [Checkpointing](checkpointing.md), [Optimistic Concurrency Control](optimistic-concurrency-control.md), [Command](command.md), [Fixed Time Step](fixed-time-step.md)
