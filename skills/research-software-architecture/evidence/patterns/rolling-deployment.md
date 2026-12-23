# Rolling Deployment

Replace running instances a few at a time, waiting for each new one to be ready, so that enough instances always serve traffic.

Also called: Rolling Update, Rolling Restart

## Problem
Stopping all instances to install a new version causes an outage. A second full environment avoids that but doubles the capacity needed. Replacing instances in place is cheap, but if old ones stop before new ones can serve, capacity drops, and if the new version is broken, the rollout can replace every healthy instance with a broken one.

## How it works
Set two limits: how many instances may be missing and how many extra may run. Start new instances within the second limit, wait until they are ready and have stayed ready for a while, then drain and stop the same number of old ones. Repeat until all are replaced. If new instances do not become ready, the rollout stops by itself and the old ones keep serving. Rolling back is the same process with the old version. During the whole rollout, and again during a rollback, both versions serve users and share databases, queues, caches and sessions.

## Fits when
- Several interchangeable instances run behind a load balancer or read from a queue
- Consecutive versions can run together
- Routine releases where readiness and basic alarms are enough evidence

## Leave it out when
- Only one instance may run at a time; stop it first and accept a short gap, or use leader-election
- One host with one process and no room for a second address; use socket-handoff
- Going back must take seconds; use blue-green-deployment or a feature-toggle
- A bad version is costly and starts normally; use canary-deployment

## Costs
- Two versions run together for minutes or hours, on every release
- Going back takes as long as going forward and does not undo data changes
- Each user may meet both versions in turn
- Errors that readiness does not see reach the whole fleet
