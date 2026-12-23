# Architecture Fitness Function

Turn an architecture decision into an automatic check that fails when a change breaks it, so that the decision stays true without relying on reviewers.

Also called: Bundle Size Budget, Architecture Test, Architectural Fitness Function, Automated Architecture Check

## Problem
The diagram says that billing and orders are separate modules. A year later somebody tries to move billing into its own service and finds many places where orders imports billing's database classes. No single change looked wrong. Each one was small, was reviewed, and passed all tests, because tests check behaviour and not structure.

## How it works
Write the decision as something that can be measured, with a clear pass or fail, and run it where a broken result stops the change. For structure this is usually a test that reads the imports of the code and compares them with the allowed directions. The same idea works for other qualities: a limit for the bundle size, a response time under fixed load, a scan for forbidden licences, or a check in production that every service still answers when one zone is switched off. Fast checks run on every change, slow ones on a schedule. In an existing code base the rule fails many times on the first day.

## Fits when
- The same architecture rule is explained in reviews again and again
- A modular monolith or a monorepo has boundaries that the compiler does not enforce
- Many people or coding agents change the code and cannot all know the decisions

## Leave it out when
- The language can enforce the rule itself, for example with private modules or Go's internal folders; use that
- The decision is still an experiment; wait until the team would really refuse a change because of it
- Nobody can say which number or fact would show a violation; discuss it in a review instead
- The code will be thrown away soon

## Costs
- Each check needs an owner who can change or remove it when the decision changes
- Import analysis does not see connections by reflection, by a shared table or over the network
