# Seeded Randomness

Take all random choices from generators that start from a recorded number, the seed, so that a run can be repeated exactly while different seeds still give variety.

Also called: Reproducible Randomness, Fixed Seed, Deterministic Random Numbers

## Seen in these pages
- [Choose how to organise the code of a game](../structure-a-game.md): Lets a test without a window run many steps with random events and compare the end with a stored result.
- [Animate a web page without slowing it down](../animate-a-web-page-without-slowing-it.md): Makes a generated drawing equal for the same seed and time, so that picture tests are stable and a strange picture can be repeated.
- [Keep players in sync in a multiplayer game](../keep-players-in-sync.md): Gives all machines the same random events in lockstep and rollback, with a separate stream for effects.
- [Test code that needs a database or an outside service](../test-code-that-needs-a-database-or-service.md): Supplies the random source that is passed into the code, and prints its seed when a test fails.

## In a real project: scikit-learn/scikit-learn
scikit-learn, a Python library for machine learning.

- What it does: Functions accept a seed or a generator. Many of the project's own tests use one fixed seed by default and can run with a hundred different ones.
- Limits: Without a seed, the library uses NumPy's global generator, so results then differ between runs. Only tests that ask for the shared seed are tried with many.
- One helper turns nothing, a number or a ready generator into a generator. https://github.com/scikit-learn/scikit-learn/blob/d7914e80432c/sklearn/utils/validation.py#L1455-L1463
- Tests get the seed from outside. The normal value is 42, and a setting chooses another one, a range or all from 0 to 99. https://github.com/scikit-learn/scikit-learn/blob/d7914e80432c/sklearn/conftest.py#L379-L421
- 2022-03-14 (issue): "hiding a real mathematical problem in our code unknowingly" A single fixed seed made tests stable but could hide errors. Therefore the seed became changeable. https://github.com/scikit-learn/scikit-learn/issues/22827

## In a real project: OpenTTD/OpenTTD
OpenTTD, a transport simulation game that several players can play together.

- What it does: Two random generators, one for the state of the game and one for everything else. All machines must use the first one in the same way.
- Limits: The generators are global variables, so any code can call the wrong one. A new project would pass them to functions.
- The two streams and the rule for their use. https://github.com/OpenTTD/OpenTTD/blob/37961cadbc2a/src/core/random_func.hpp#L42-L43
- The state of both generators can be saved and put back, for example around a trial run. https://github.com/OpenTTD/OpenTTD/blob/37961cadbc2a/src/core/random_func.hpp#L51-L69
- 2019-04-04 (pull request, merged): "Save and restore random seeds when temporarily purchasing vehicle" A trial purchase used numbers of the game's generator, and the players' worlds moved apart. The repair puts the generator back. https://github.com/OpenTTD/OpenTTD/pull/7471

## Problem
Random choices appear in tests, simulations, data samples, generated worlds and picture effects. If they come from the global random function, each run is different. A test fails once and passes on the next try. A player reports a broken level that nobody can build again. A sample cannot be checked later.

## How it works
A pseudo-random generator calculates a sequence that looks random from a start value, the seed. Create the generator yourself and pass it to the code that needs it. Do not call the global function. Choose a new seed for each run, write it down with the result, and accept a given seed as input to repeat a run. Give independent parts their own generator, derived from the main seed and a fixed name, for example "loot" or "item 17". Then an extra draw in one part does not move the others, and parallel work gives the same result in any order.

## Fits when
- Tests or picture comparisons use generated data or random movement
- A simulation, model training, sample or experiment must be repeated or checked by others
- Worlds, levels or effects are generated, and an error in them must be reproducible
- Several machines must calculate the same random events, as in lockstep and rollback

## Leave it out when
- Passwords, tokens, keys, prize draws and anything that somebody gains from predicting. Use the secure generator of the system
- Unique ids, or waiting times that spread out retries. Equal seeds would make all servers choose the same values
- A user must stay in the same group of an experiment; use deterministic bucketing on the user id
- A few written example values test the case better than random ones

## Costs
- The random source must be passed through the code, and one hidden global call breaks the promise
- An update of the language or library can change the sequence for the same seed
- A good result with one lucky seed can be mistaken for a real improvement

## Instead of it
- [Deterministic Bucketing](deterministic-bucketing.md): It calculates one stable choice from an id, for example the group of a user, and needs no sequence and no stored seed.

## Often used together in the pages
[Fixed Time Step](fixed-time-step.md), [Command](command.md), [Finite State Machine](finite-state-machine.md), [Observer](observer.md), [Integration Testing](integration-testing.md), [Metrics Collection](metrics-collection.md)
