# Hysteresis

Start an automatic action at one level and stop it at a clearly different one, so that noise or the action's own effect does not switch it on and off again and again.

Also called: Two-Threshold Switching, Dead Band, Flap Prevention

## Seen in these pages
- [Split data across servers and move it safely](../shard-and-rebalance.md): Starts a rebalance only when the imbalance is clearly above a threshold, so parts do not move back and forth.

## Problem
Automation often compares a number with one threshold: add a server above 70% load, move data above a certain imbalance, mark a host unhealthy after an error. When the value stays near the threshold, small noise crosses it many times. The action itself also changes the value.

## How it works
Remember the current state and use a different limit for each direction. Switch on at the start limit, switch off at the stop limit, and between them change nothing. The gap must be wider than the normal noise plus the change that one action causes. If short spikes are expected, also require the condition to hold for some time before switching. Choose the faster direction by cost: add capacity or protect the system quickly, and remove it slowly. Missing data is neither high nor low, so keep the state.

## Fits when
- An automatic action is costly to do or undo, such as moving data, scaling, failover or changing traffic
- The measured value is noisy, delayed, or changed by the action

## Leave it out when
- Changing state costs nothing and nobody sees it; one threshold is enough
- The limit is a hard safety or legal limit; enforce it each time it is crossed
- The platform has it already, for example the stabilization window and tolerance in the Kubernetes HPA; set those
- Calls only need to be merged or limited in rate; use debounce or throttle

## Costs
- Two limits and perhaps two durations must be tuned, and the right gap can change with system size
- The system can rest anywhere inside the gap, so it is not always at its best point
- It does not correct a bad measurement or a wrong target

## Instead of it
- [Debounce](debounce.md): Many events arrive in a short time and only the last one counts.

## Often used together in the pages
[Durable Execution](durable-execution.md), [Distributed Lock](distributed-lock.md), [Fencing Token](fencing-token.md), [Heartbeat and Lease](heartbeat-lease.md), [Leader Election](leader-election.md), [Change Data Capture (CDC)](change-data-capture.md)
