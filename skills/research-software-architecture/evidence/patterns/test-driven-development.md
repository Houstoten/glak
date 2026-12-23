# Test-Driven Development

Write one small failing test for the next piece of behaviour, make it pass with simple code, then clean up, and repeat until the list of cases is empty.

Also called: TDD, Red-Green-Refactor, Test-First Programming, Write the Test First, Failing Test First

## Seen in these pages
- [Choose a mix of unit, integration and end-to-end tests, and keep it stable and fast](../choose-a-mix-of-tests.md): Supplies one rule of that page, that a new test has been seen to fail for the reason it was written.

## In a real project: rust-lang/rust-clippy
Clippy, the official tool that finds common mistakes in Rust code.

- What it does: For a new check, contributors first write example code that must give a warning and code that must not. The test fails, and then they write the check until the output is right.
- Limits: A code checker fits this well, because input and result are plain text. We read the guide, and cannot see whether each contributor follows the order. The final message text is saved from the program and must be read by a person.
- The rule and the reason. The cases show when the check should warn, and keep the first version small. https://github.com/rust-lang/rust-clippy/blob/a1af8474b5fd/book/src/development/writing_tests.md#L3-L17
- The expected failure before the code exists, and running the same test again while the code grows. https://github.com/rust-lang/rust-clippy/blob/a1af8474b5fd/book/src/development/writing_tests.md#L71-L111

## Problem
Code is written first and tested later, or never. Tests that come later often repeat what the code does, and nobody has seen them fail, so a test may pass for the wrong reason. Code that was not used by a test early is often hard to call from one. It is also unclear when the work is done.

## How it works
First write a short list of cases, including errors and limits. Take one, write a real test for it, and run it to see it fail for the expected reason. Then change the code until this test and all earlier ones pass. With green tests, improve names and structure without adding behaviour. Add new cases to the list when you think of them, and continue with the next. Writing the test first makes you decide how the code is called before you decide how it works inside. The most common use is a bug: a test that shows the bug, then the fix. Many teams use the full cycle only for logic, and that is fine.

## Fits when
- Rules, calculations, parsers and other logic with clear inputs and results
- Fixing a bug that can be reproduced

## Leave it out when
- You do not know yet what you want; write a quick trial, throw it away, and then start with tests
- The result must be judged by eye, such as layout or animation
- Old code that cannot be called from a test yet. First record what it does now, then change it

## Costs
- Tests of inner details must be rewritten when the design changes
- Needs tests that run in seconds
- Does not show missing requirements. The list has only the cases that somebody thought of

## Often used together in the pages
[Dependency Injection](dependency-injection.md), [Architecture Fitness Function](architecture-fitness-function.md), [Consumer-Driven Contract Testing](consumer-driven-contract-testing.md), [End-to-End Testing](end-to-end-testing.md), [Integration Testing](integration-testing.md), [Visual Regression Testing](visual-regression-testing.md)
