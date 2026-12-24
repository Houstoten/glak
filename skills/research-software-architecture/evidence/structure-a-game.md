# Choose how to organise the code of a game

Decide how to arrange game objects, rules, content, saves and drawing, and whether to use a ready engine, so that the game stays easy to change and its rules can be tested without a screen.

## In short

**Usual way:** Most teams use a ready engine and its own way of building objects from parts, which are scenes and nodes in Godot, and objects with components in Unity and Unreal. In the 2026 survey of the Game Developers Conference, Unreal and Unity were the most named main engines. Rules that touch physics run in the engine's fixed step. That most teams add a full entity component system only for special needs is our judgement; the sources do not count this.

**Choices:**
- A ready engine, with its scenes and nodes or objects with components. Start here. Fits when: Most games. You need an editor, physics, sound, input and builds for several platforms, and you have some hundreds of active objects, as most games do. More is often possible; measure it.
- Objects built from small parts that are listed in data files. Fits when: Many unit or item types differ only in numbers and abilities, designers change them often, or players should be able to make mods.
- An entity component system (ECS): objects are ids, data is in components, and rules are systems that run over all matching objects. Fits when: Measurements show that thousands of objects of the same kind are updated in each step, or many rules must combine freely on the same objects.
- One plain game state that is changed by commands, with drawing on the side. Fits when: Board, card, puzzle, strategy and simulation games, where exact rules, replays, saves or multiplayer matter more than physics.

**Traps:**
- **The same actions give the same result at 30 and at 144 pictures in a second.** a fixed step. A jump is higher on a fast computer, and a fast bullet passes through a wall on a slow one.
- **A slow moment does not become a permanent stop.** a limit on late steps. Each step takes longer than the time it covers, so more steps wait in each turn.
- **Drawing does not change the rules' state.** A game without a window, or with a hidden object, gives another result.
- **A save of an older release either loads correctly or is refused, and the file stays unchanged.** A missing field becomes zero, and the next automatic save destroys the good file.

**Try first:** Run the same recorded actions with drawing limited to 30, 60 and 144 pictures in a second. Expect: Jump height, damage and finish time are the same, or within a limit that you wrote down.

**Sources:**
- Game Developers Conference, 2026 State of the Game Industry: "42% of developers reported that it is their primary engine for game development, ahead of the next-most-popular engine, Unity, at 30%." https://gdconf.com/article/gdc-2026-state-of-the-game-industry-reveals-impact-of-layoffs-generative-ai-and-more/
- The small team behind the game Architect of Ruin, 2025: They began in December 2023 with Bevy, a young engine built around an entity component system. After about a year, engine updates, slow trials of new rules and open questions about mods led them to change. They first tested three core features in Unity with a time limit, then rewrote the game in about six weeks. https://deadmoney.gg/news/articles/migrating-away-from-rust
- godotengine/godot-demo-projects: Scenes and nodes in a ready engine. A script sits on each scene, and signals connect them. https://github.com/godotengine/godot-demo-projects/blob/64e8cd6dd149/2d/platformer/player/player.gd#L27-L48
- OpenRA/OpenRA: Its own engine. Units are actors made of small parts called traits, and the parts are listed in YAML files. https://github.com/OpenRA/OpenRA/blob/858393b16c95/mods/ra/rules/infantry.yaml#L1-L23
- veloren/veloren: An entity component system with its own engine code. The server runs without graphics. https://github.com/veloren/veloren/blob/7534cf6630c8/common/state/src/state.rs#L873-L881

## Choices
- **A ready engine, with its scenes and nodes or objects with components. Start here.** Fits when: Most games. You need an editor, physics, sound, input and builds for several platforms, and you have some hundreds of active objects, as most games do. More is often possible; measure it. Costs: You follow the engine's way of working, its licence and its upgrades. Rules spread through scene scripts are hard to test, so keep the larger rules in plain code.
- **Objects built from small parts that are listed in data files.** Fits when: Many unit or item types differ only in numbers and abilities, designers change them often, or players should be able to make mods. Costs: You need a loader, checks with clear messages, and a rule for the order in which parts start. Mistakes move from the compiler into data files.
- **An entity component system (ECS): objects are ids, data is in components, and rules are systems that run over all matching objects.** Fits when: Measurements show that thousands of objects of the same kind are updated in each step, or many rules must combine freely on the same objects. Costs: The order of systems, and events between them, must be planned. One-off story or interface logic gets longer. An engine built around ECS makes this choice for the whole game.
- **One plain game state that is changed by commands, with drawing on the side.** Fits when: Board, card, puzzle, strategy and simulation games, where exact rules, replays, saves or multiplayer matter more than physics. Costs: You connect the state to pictures and animation yourself. It can also live inside a ready engine.
- **Your own engine on top of small libraries.** Fits when: The game needs something that engines do badly, or the engine is part of what you want to make, and somebody will maintain it for years. Costs: You own the window, sound, input, tools, builds and every new platform. This work continues after the release.

## What most teams do
Most teams use a ready engine and its own way of building objects from parts, which are scenes and nodes in Godot, and objects with components in Unity and Unreal. In the 2026 survey of the Game Developers Conference, Unreal and Unity were the most named main engines. Rules that touch physics run in the engine's fixed step. That most teams add a full entity component system only for special needs is our judgement; the sources do not count this.

**The examples below:** OpenRA, Veloren and OpenTTD have their own engines and are developed by volunteers over many years. That is unusual for a new game. Take their ideas on data files, saves and tests, and not the decision to write an engine.
- Game Developers Conference, 2026 State of the Game Industry (survey): "42% of developers reported that it is their primary engine for game development, ahead of the next-most-popular engine, Unity, at 30%." The first engine is Unreal. The people who answer this survey are not an exact picture of all developers, and small studios answer differently. https://gdconf.com/article/gdc-2026-state-of-the-game-industry-reveals-impact-of-layoffs-generative-ai-and-more/
- Godot, why the engine is not based on an entity component system (decision record): "Godot does composition at a higher level than in a traditional ECS." The engine's authors explain in 2021 why nodes fit most games and when many similar objects need another way. https://godotengine.org/article/why-isnt-godot-ecs-based-game-engine/
- Godot documentation, scene organization (official docs): "If at all possible, you should design scenes to have no dependencies." A scene should work alone, and get what it needs from its parent. https://docs.godotengine.org/en/stable/tutorials/best_practices/scene_organization.html
- Fix Your Timestep, by Glenn Fiedler (guide): "the renderer produces time and the simulation consumes it in discrete dt sized steps" The widely cited explanation of fixed steps with free drawing. It is from 2004, and the method is still used. https://gafferongames.com/post/fix_your_timestep/

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **The small team behind the game Architect of Ruin, 2025:** They began in December 2023 with Bevy, a young engine built around an entity component system. After about a year, engine updates, slow trials of new rules and open questions about mods led them to change. They first tested three core features in Unity with a time limit, then rewrote the game in about six weeks. "As the project grew in size, the burden of update migration also grew." **For you:** They liked working with the entity component system, but also write that the new code is much shorter, mostly because its extra code is gone. The language was part of the problem too. Judge an engine by upgrades, speed of trying ideas, new team members and mods. Test the hardest parts for a short, fixed time before you move. https://deadmoney.gg/news/articles/migrating-away-from-rust
- **LogLog Games, a studio of two people that released several games, 2024:** After about three years and more than 100,000 lines of game code, they planned to stop using Rust for games. They write that an entity component system was often used to get around the language, and not because the game needed it. The authors call the text a personal opinion. "ECS is a tool, a very specific tool that solves very specific problems, and that does not come for free." **For you:** Ask which problem the system solves in your game. Being able to try an idea quickly was worth more to them than a clean general structure. https://loglog.games/blog/leaving-rust-gamedev/
- **Noel Berry, a developer who worked on Celeste, 2025:** He builds small two-dimensional games with C# and small libraries, and writes his own level tools when a game needs them. He knows from experience which few parts he needs. "I do not need 90% of the features these engines provide" **For you:** Working without an engine can be right for small games and people with experience. It is a choice about tools that you maintain, not a way to save work at the start. https://www.noelberry.ca/posts/making_games_in_2025/
- **Wube Software, the makers of Factorio, 2021:** Releases failed because of simple interface errors that nobody had tested. The team added tests that move and click a virtual mouse, and these also run without graphics. They cover each found bug with a test before they repair it. "we made a release, and it just crashed on something stupid simple in a GUI" **For you:** Make the game able to run without a screen. Then the interface and the rules can be checked in each build. https://factorio.com/blog/post/fff-366

## Patterns in it
- [Component-Based Architecture](patterns/component-based-architecture.md): Builds a game object from small parts, such as health, movement and weapon, instead of a deep tree of classes. The catalogue entry describes user interfaces; the idea of small parts is the same.
- [Observer](patterns/observer.md): Lets a part report that something happened, such as "coin collected", without knowing who listens. Godot calls this a signal.
- [Finite State Machine](patterns/finite-state-machine.md): Keeps the allowed states of a character or of the whole game clear, such as menu, playing and paused.
- [Command](patterns/command.md): Describes a player's action as data. The same action can come from a key, a computer player, a test, a replay or the network. Leave it out in a small action game.
- [Layered Architecture](patterns/layered-architecture.md): Keeps the rules below drawing, sound and input. Drawing reads the state and never changes it.
- [Plugin Architecture](patterns/plugin-architecture.md): Gives mods fixed places to add content or rules. Needed only if you support mods.
- [Expand-Contract Migration](patterns/expand-contract-migration.md): Changes the save format in small steps, so that saves of players still load.
- [Integration Testing](patterns/integration-testing.md): Runs real rules for many steps without a window, and compares the result.
- [Entity Component System](patterns/entity-component-system.md): Is one of the choices on that page: for thousands of similar objects, or many rules that combine freely.
- [Fixed Time Step](patterns/fixed-time-step.md): Runs movement, physics and rules in equal steps, apart from drawing, with a limit on late steps.
- [Seeded Randomness](patterns/seeded-randomness.md): Lets a test without a window run many steps with random events and compare the end with a stored result.

## Related pages
- [Animate a web page without slowing it down](animate-a-web-page-without-slowing-it.md)
- [Keep players in sync in a multiplayer game](keep-players-in-sync.md)
- [Split a huge file, class or function](split-a-huge-file-or-function.md)
- [Let other people extend your product without breaking it](extend-a-product-with-plugins.md)

## How it fits together
Our summary, not evidence.
1. Choose the engine with a trial of a few days. Build your hardest feature in two candidates. Compare the time for a change, export to your target platforms, licence terms, and how often upgrades break projects.
2. Then build one small playable part, with one level, one enemy and one save. Do not start with a general framework.
3. Make each object a scene or prefab that works alone. A parent may call its children. A child reports upwards with a signal or event, and does not search for things elsewhere in the game.
4. Run movement, physics and rules in fixed steps, for example 60 in a second. Draw as often as the screen allows, and draw between the last two steps so that motion looks smooth. Limit how many late steps are caught up at once.
5. Collect input when it arrives and use it in the next step. A single key press must not be lost or used twice.
6. Move numbers and lists, such as damage, prices and waves, into data files once people change them often. Check all files at start and in the build, and name the file and line in the error.
7. Save only what cannot be computed again. Write a format version from the first public build. Write to a new file, then replace the old one, and keep a backup.
8. When the format changes, raise the version and add one step that converts the older form. Keep old save files as tests. Refuse a file from a newer version with a clear message.
9. Put rules that matter into plain functions or into a world that runs without a window. Give it a fixed seed and a list of actions, run many steps, and check the result.
10. Measure before you change the structure for speed. Move only the crowded part, such as bullets or a crowd, to arrays or to an ECS.
11. Offer mods in steps: data first, scripts later. Treat a downloaded script as a foreign program. Limit files, network, time and memory, and state which game version a mod needs.

## What must stay true
- **The same actions give the same result at 30 and at 144 pictures in a second.** a fixed step. A jump is higher on a fast computer, and a fast bullet passes through a wall on a slow one.
- **A slow moment does not become a permanent stop.** a limit on late steps. Each step takes longer than the time it covers, so more steps wait in each turn.
- **Drawing does not change the rules' state.** A game without a window, or with a hidden object, gives another result.
- **A save of an older release either loads correctly or is refused, and the file stays unchanged.** A missing field becomes zero, and the next automatic save destroys the good file.
- **A mistake in a data file is found before a player meets it.** A wrong name in one unit appears only when somebody builds that unit.
- **Parts start in a known order.** component-based-architecture with declared dependencies. A new part changes the order, and an old one reads a value that is not ready.

## Tests worth having
- **Different picture rates:** Run the same recorded actions with drawing limited to 30, 60 and 144 pictures in a second. Expect: Jump height, damage and finish time are the same, or within a limit that you wrote down.
- **Long pause:** Stop the program for ten seconds in the middle of play, then let it continue. Expect: It returns to normal speed soon. Nothing falls through the floor.
- **Old saves:** Load one kept save from every public version, play for a minute, save and load again. Expect: Position, items and progress are right. There are no silent default values.
- **Newer save:** Open a save from the next version in the current one. Expect: A clear message, and the file is not overwritten.
- **Interrupted save:** Kill the program while it writes a save. Expect: The previous save still loads.
- **Broken content:** Put a wrong name and a negative price into a data file. Expect: The build fails and names the file and the entry.
- **No screen:** Run 30,000 steps in the build without a window or sound, with a fixed seed. Expect: The run ends, and the final state equals the stored result.

## godotengine/godot-demo-projects
The official example games of the Godot engine. License: MIT.

**Chose:** Scenes and nodes in a ready engine. A script sits on each scene, and signals connect them.

**Limits of this example:** These are small teaching projects, not finished games. The save example has no format version and writes straight to the final file.

**Code and documents:**
- The player's movement runs in the engine's physics step, not once for each picture. https://github.com/godotengine/godot-demo-projects/blob/64e8cd6dd149/2d/platformer/player/player.gd#L27-L48
- The gun is a child node of the player with its own script. https://github.com/godotengine/godot-demo-projects/blob/64e8cd6dd149/2d/platformer/player/player.tscn#L188-L220
- The coin only reports that it was collected. It does not change the score itself. https://github.com/godotengine/godot-demo-projects/blob/64e8cd6dd149/2d/platformer/level/coin.gd#L9-L11
- The save is a short, chosen list of values, not a copy of the whole scene. https://github.com/godotengine/godot-demo-projects/blob/64e8cd6dd149/loading/serialization/save_load_json.gd#L15-L35

**What the authors wrote** (the part after the quote is our reading):
- 2023-02-28 (pull request, merged): "Files have been reorganized. Instead of `assets` and `src` folders, there is `level`, `player`, `enemy`, and `gui`." The authors moved from folders by file type to folders by game part, so that a scene, its script and its pictures are together. https://github.com/godotengine/godot-demo-projects/pull/851
- 2024-11-22 (pull request, merged): "lower input lag, more stable simulation" The author gives these as gains of more physics steps in a second. More steps also cost more computing time. https://github.com/godotengine/godot-demo-projects/pull/1069
- 2025-04-14 (pull request, merged): "This makes uses of the new built-in 2D physics interpolation added in 4.3." Drawing between two physics steps came from the engine. The project did not have to write it. https://github.com/godotengine/godot-demo-projects/pull/1070

## OpenRA/OpenRA
OpenRA, a rebuilt engine for classic real-time strategy games, with several games on top. License: GPL-3.0.

**Chose:** Its own engine. Units are actors made of small parts called traits, and the parts are listed in YAML files.

**Limits of this example:** The team maintains a whole engine because it recreates specific old games. Loading a save plays all orders again, so it takes time and depends on the same rules.

**Code and documents:**
- A unit is data. It takes a shared base and sets price, health and speed. https://github.com/OpenRA/OpenRA/blob/858393b16c95/mods/ra/rules/infantry.yaml#L1-L23
- The loader builds each kind of unit from the traits in the file. https://github.com/OpenRA/OpenRA/blob/858393b16c95/OpenRA.Game/GameRules/ActorInfo.cs#L20-L45
- The rules run at their own rate, with a limit on how much lost time is caught up. https://github.com/OpenRA/OpenRA/blob/858393b16c95/OpenRA.Game/Game.cs#L842-L856
- The start order of the parts has its own test, without any graphics. https://github.com/OpenRA/OpenRA/blob/858393b16c95/OpenRA.Test/OpenRA.Game/ActorInfoTest.cs#L38-L55

**What the authors wrote** (the part after the quote is our reading):
- 2019-04-20 (pull request, merged): "This PR implements game saving and loading using order resimulation." A save keeps the players' orders instead of all objects. The author names real serialization as a possible later step. https://github.com/OpenRA/OpenRA/pull/16411
- 2025-11-24 (pull request, merged): "We have 2 yaml errors and noone noticed again." Content in data files needs an automatic check whose failure people see. https://github.com/OpenRA/OpenRA/pull/22022
- 2022-04-18 (commit): "This allows traits to control initialization order for optional dependencies." When objects are built from free parts, the order of starting them becomes a rule that must be written down. https://github.com/OpenRA/OpenRA/commit/2583a7af316d

## veloren/veloren
Veloren, an online role-playing game in a world made of blocks, written in Rust. The GitHub copy mirrors GitLab. License: GPL-3.0.

**Chose:** An entity component system with its own engine code. The server runs without graphics.

**Limits of this example:** A large shared world with many creatures needs this more than a small game. Characters are kept in a database, which a single-player game rarely needs. The client moves its world once for each picture, with a step of varying length, and not in fixed steps.

**Code and documents:**
- One step runs all systems. The length of a step can vary up to a limit, so that physics events are not skipped. https://github.com/veloren/veloren/blob/7534cf6630c8/common/state/src/state.rs#L873-L881
- A test creates a small world with one system only, and no window. https://github.com/veloren/veloren/blob/7534cf6630c8/common/systems/tests/character_state.rs#L30-L49
- Changes to stored characters are numbered steps inside the program. https://github.com/veloren/veloren/blob/7534cf6630c8/server/src/persistence/mod.rs#L46-L52

**What the authors wrote** (the part after the quote is our reading):
- 2020-07-20 (commit): "Fix corrupted character inventories by adding protection." Some stored inventories were damaged. The author's aim was that people could at least log in with old characters. https://github.com/veloren/veloren/commit/c891721f9206
- 2022-06-04 (commit): "move the character_state test to the systems crate (where the infrastructure is complete)" The test of a rule was moved next to the systems that it needs. https://github.com/veloren/veloren/commit/881cdd62c716
- 2024-02-10 (commit): "Use wasmtime to execute wasm components as veloren plugins" Mods run as WebAssembly modules inside a runtime, not as normal native code. https://github.com/veloren/veloren/commit/bf950e31537a

## OpenTTD/OpenTTD
OpenTTD, a transport simulation game that has loaded saves of its old versions for many years. License: GPL-2.0.

**Chose:** No engine and no ECS. One game state is changed only in one loop, and players act through commands.

**Limits of this example:** The state is mostly global data in a very old code base. A new project would pass the state to functions, which makes small tests easier.

**Code and documents:**
- The rule is written at the one function that moves the game forward. https://github.com/OpenTTD/OpenTTD/blob/37961cadbc2a/src/openttd.cpp#L1192-L1200
- The test runs the real game for 30,000 steps with empty drivers for picture, sound and music. https://github.com/OpenTTD/OpenTTD/blob/37961cadbc2a/cmake/scripts/Regression.cmake#L37-L50
- A save from a newer version is refused with its own message. https://github.com/OpenTTD/OpenTTD/blob/37961cadbc2a/src/saveload/saveload.cpp#L3167-L3169
- After loading, old saves are repaired step by step, depending on their version. https://github.com/OpenTTD/OpenTTD/blob/37961cadbc2a/src/saveload/afterload.cpp#L579-L581

**What the authors wrote** (the part after the quote is our reading):
- 2021-07-02 (pull request, merged): "This tightly-coupled information has made many mistakes in the past." The meaning of the bytes was only in the code for each version. Newer saves describe their own fields. https://github.com/OpenTTD/OpenTTD/pull/9322
- 2021-03-08 (pull request, merged): "This allows drawing to happen while the GameLoop is doing an" Painting can now run beside a game step. Most other work for the picture still waits for the game state, and the author calls the change mainly a base for later work. https://github.com/OpenTTD/OpenTTD/pull/8741

## Lessons
- The four projects organise objects in four ways. Three of them run game steps at their own rate, apart from drawing; Veloren's client does not. Fix the step first; the choice of objects is less important.
- An ECS is one tool for many similar objects. Veloren uses it for a large world; Godot's authors decided against it for the general case.
- Content in data files is only safe with an automatic check that people notice (OpenRA).
- Write a version into the save before the first player has one. OpenTTD still repairs very old saves because it did.
- There are two ways to save. Storing the state loads fast and needs conversion. Storing the actions is small, but it needs the same rules and takes time to replay (OpenRA).
- A game that can run without a window gives you tests and a server from the same code (OpenTTD, Veloren).
- Engine features such as smooth drawing between steps save work, but engine upgrades cost time in return (Godot demos).

## What this does not show
We did not measure speed or how long each way takes to build. No example is a finished commercial game made with Unity or Unreal, because their code is usually closed. The advice on interrupted saves, limits for mods and trial periods is our judgement and is not proved by the examples.

Links checked on 2026-12-24. No person has reviewed this page yet.

Online: https://glak.dev/architectures/structure-a-game/
