# Entity Component System

Describe each object as an id with separate pieces of data, and put behaviour in systems that run over all objects that have the needed data.

Also called: ECS

## Seen in these pages
- [Choose how to organise the code of a game](../structure-a-game.md): Is one of the choices on that page: for thousands of similar objects, or many rules that combine freely.

## In a real project: bevyengine/bevy
Bevy, a game engine written in Rust.

- What it does: All game logic uses an ECS. Systems are plain functions that name the data they need, so the engine can run several at the same time.
- Limits: This is an engine, so its ECS is far larger than one game would write. A game that uses it accepts this style for everything, also for menus.
- Two small rules. One lowers the hit points of all enemies, the other removes those with none. Neither belongs to an enemy class. https://github.com/bevyengine/bevy/blob/0d12e9b0c9fe/tests/how_to_test_systems.rs#L22-L39
- The test needs no window. It runs only two systems, and it states their order. https://github.com/bevyengine/bevy/blob/0d12e9b0c9fe/tests/how_to_test_systems.rs#L50-L79
- There are two ways to store a component. The usual one is fast to loop over, the other is fast to add and remove. https://github.com/bevyengine/bevy/blob/0d12e9b0c9fe/crates/bevy_ecs/src/component/mod.rs#L764-L770
- 2021-02-26 (pull request, closed without a merge on GitHub): "Tables: fast cache friendly iteration, slower add/removes" The ECS was rewritten so that each component can choose its storage. One layout was not good for all uses. The project's own merge tool took it in, so GitHub shows it as closed. https://github.com/bevyengine/bevy/pull/1525

## In a real project: godotengine/godot-website
The website of the Godot game engine. This article explains a design decision of the engine.

- What it does: No ECS as the base. Godot uses a tree of nodes with their own behaviour, and packed data only inside parts such as physics and drawing.
- Limits: The article is from 2021 and gives reasons, not measurements. It also says that some games with very many objects gain from an ECS.
- The main reason. Few games have so many active objects that the memory layout of game rules matters. https://github.com/godotengine/godot-website/blob/72467e878390/collections/_article/why-isnt-godot-ecs-based-game-engine.md#L129-L129
- The author sees the need as an exception and prefers simpler ways to gain speed. https://github.com/godotengine/godot-website/blob/72467e878390/collections/_article/why-isnt-godot-ecs-based-game-engine.md#L177-L177

## Problem
A game or simulation has many kinds of objects that share abilities in different mixes: some move, some burn, some can be selected. With one class for each kind, shared behaviour climbs into large base classes, and a new mix needs new code. If each object also updates itself, the program jumps between objects all over memory.

## How it works
Split the program into three parts. An entity is only an id. A component is plain data, such as Position or Health, that belongs to one entity. A system is a function that asks the world for all entities with certain components and updates them. What an object can do follows from which components it has, so abilities are added and removed as data. Systems run in one written order. Changes to the structure, such as creating or deleting entities, are collected and applied at a fixed point. Many libraries keep equal components together in memory, which makes long loops fast.

## Fits when
- Measurements show that updating thousands of similar objects takes too much of each step
- Many rules must combine freely on the same objects, and the class tree already gets in the way
- The chosen engine is built around ECS, so its tools and libraries expect it

## Leave it out when
- The engine's scenes, nodes or objects with components are fast enough, which holds for most games with hundreds of objects
- The game is mostly turns, cards, menus or story; one plain state changed by commands is simpler
- The slow part is drawing or physics that the engine already does in its own optimised code
- Only one crowd is slow, such as bullets; move that crowd into arrays and leave the rest

## Costs
- The order of systems is part of the rules, and a wrong order gives errors that are hard to see
- Single events, story scripts and menus often need more code than with ordinary objects
- Debugging starts from data and systems, which is new for people used to objects
- Glue code is needed if the engine keeps its own objects beside the ECS

## Instead of it
- [Component-Based Architecture](component-based-architecture.md): That entry describes user interfaces, but most game engines use the same idea: a component holds data and its own behaviour. This is easier to follow for single objects. In an ECS the behaviour is outside, in systems.

## Often used together in the pages
[Layered Architecture](layered-architecture.md), [Plugin Architecture](plugin-architecture.md), [Expand-Contract Migration](expand-contract-migration.md), [Command](command.md), [Finite State Machine](finite-state-machine.md), [Fixed Time Step](fixed-time-step.md)
