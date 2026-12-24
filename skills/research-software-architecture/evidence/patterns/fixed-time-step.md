# Fixed Time Step

Move a game or simulation forward in equal, numbered steps, and draw as often as the screen allows, so that results do not depend on the picture rate.

Also called: Fixed Timestep, Fixed Update Loop, Accumulator Loop

## Seen in these pages
- [Choose how to organise the code of a game](../structure-a-game.md): Runs movement, physics and rules in equal steps, apart from drawing, with a limit on late steps.
- [Animate a web page without slowing it down](../animate-a-web-page-without-slowing-it.md): Only for drawings that calculate each state from the one before, such as particles. They then look the same at 60 and 120 pictures in a second.
- [Keep players in sync in a multiplayer game](../keep-players-in-sync.md): Gives every action and state message a step number that means the same on all machines.

## In a real project: bevyengine/bevy
Bevy, a game engine written in Rust.

- What it does: Rules can run in a separate schedule with equal steps, 64 in a second by default. The time that one picture can add is limited.
- Limits: Smooth drawing between two steps is shown in an example that a game must copy or replace by a library. Rules placed in the normal schedule still depend on the picture rate.
- The time of the picture is added to a store, and whole steps run while enough is left. https://github.com/bevyengine/bevy/blob/0d12e9b0c9fe/crates/bevy_time/src/fixed.rs#L243-L258
- Why the time for one picture is limited. The game becomes slow for a moment, but does not freeze. https://github.com/bevyengine/bevy/blob/0d12e9b0c9fe/crates/bevy_time/src/virt.rs#L56-L66
- The picture is drawn between the previous and the current step. https://github.com/bevyengine/bevy/blob/0d12e9b0c9fe/examples/movement/physics_in_fixed_timestep.rs#L398-L409
- 2023-06-26 (pull request, merged): "the game will enter a death spiral where rendering each frame takes longer and longer" The first version had no limit. It was added because slow steps, or a computer waking from sleep, could freeze the game. https://github.com/bevyengine/bevy/pull/8964

## In a real project: veloren/veloren
Veloren, an online role-playing game in a world made of blocks. The GitHub copy mirrors GitLab.

- What it does: No fully fixed step. The shared rules get a step length that follows the measured time, with an upper limit.
- Limits: The result can depend a little on the rate. The game does not need equal results on all machines, because it sends states and not only actions.
- Only very long steps are cut, so that physics events are not skipped. https://github.com/veloren/veloren/blob/7534cf6630c8/common/state/src/state.rs#L873-L881
- The server aims at a steady 30 steps in a second. The length that it passes on is adjusted by measured time. https://github.com/veloren/veloren/blob/7534cf6630c8/server-cli/src/main.rs#L299-L299

## Problem
A simple loop does one update for each picture. On a faster screen everything then runs faster. Multiplying each movement by the time since the last picture repairs the speed, but not the result: the size of each step still changes.

## How it works
Choose one step length, for example 1/60 of a second, and always calculate with it. Keep a store of real time that has not been used yet. For each picture, add the time that passed, then run whole steps while enough time is stored. Limit how many steps one picture may run and drop the rest, so that a slow moment does not grow into a permanent stop. What remains in the store is less than one step. Use it to draw between the previous and the current state, so that motion looks smooth. Collect input between steps and hand it to the next step once.

## Fits when
- Physics, movement, damage over time or other rules must not depend on the picture rate
- You need replays, tests of long runs, lockstep or rollback
- An animation calculates each state from the one before, such as particles or springs

## Leave it out when
- The engine has it already: Godot's physics process, Unity's FixedUpdate and Bevy's FixedUpdate. Use it, and do not write a second loop
- The picture is a direct function of time, such as a CSS animation or a sine wave. Calculate it from the clock
- Things change only when a player acts, as in a card game
- The hardware sets the rate, as with a sound card that asks for blocks of samples

## Costs
- Two states must be kept for smooth drawing, and jumps such as teleporting need special care
- The step rate is hard to change later, because it changes the feel and the results of the rules
- Under long overload the game runs slower than real time

## Often used together in the pages
[Seeded Randomness](seeded-randomness.md), [Command](command.md), [Finite State Machine](finite-state-machine.md), [Observer](observer.md), [Metrics Collection](metrics-collection.md), [Throttle](throttle.md)
