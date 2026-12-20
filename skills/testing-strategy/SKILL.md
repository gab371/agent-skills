---
name: testing-strategy
description: Testing strategy for backends — what to test at which level (unit, adapter/integration, API, e2e), fakes vs mocks, naming, fixtures, determinism and coverage gates. Use when writing or reviewing tests, adding a feature, fixing a bug, or configuring coverage.
metadata:
  author: Gabriel Bénétoux
  version: "1.0.0"
---

# Testing Strategy

The project's own conventions (`AGENTS.md`, test config, existing tests) win where they differ.

## The pyramid we want

| Level               | Scope                                                                         | Doubles                                           | Speed    | Share                   |
| ------------------- | ----------------------------------------------------------------------------- | ------------------------------------------------- | -------- | ----------------------- |
| **Unit**            | one use case / model / mapper / pure function                                 | fakes or mocks of its collaborators               | ms       | most tests              |
| **Integration**     | one gateway / repository / publisher against a simulated or containerized dependency | HTTP mock server, Testcontainers, in-memory DB | 100 ms–s | every adapter           |
| **Inbound API**     | controller + validation + error mapping                                       | the business layer replaced by a fake             | 100 ms   | every endpoint          |
| **E2E / smoke**     | deployed app or full context                                                  | real or containerized dependencies                | s        | a few critical journeys |

## Rules

1. **Every change ships with tests.** A bug fix starts with a failing test reproducing it.
2. **Test behavior, not implementation.** Assert on outputs, state of fakes and thrown errors,
   not on private methods or call order (unless the order _is_ the behavior).
3. **Fakes and mocks are both fine.** Use a fake (in-memory implementation of the dependency)
   when it holds state you assert on: it is reusable, readable, and can simulate errors
   (`gateway.failWith(new GatewayError(...))`). Use mocks (Mockito, `vi.fn()`, `jest.fn()`)
   for simple delegation or an interaction with no observable state. Do not mix both for the
   same dependency in one test class.
4. **Fakes are test code.** Keep them under the test tree (`__tests__/doubles/`,
   `src/test/.../fake`), never in production folders.
5. **Cover error paths**: not found, downstream failure, invalid input, empty result, soft
   degradation. Each custom error type has at least one test.
6. **Deterministic**: no real time (inject a clock / freeze time), no random without seed,
   no network in unit tests, no order dependency between tests.
7. **One concept per test**, structured Arrange / Act / Assert (or given / when / then).
8. **Readable fixtures**: builders/generators with sensible defaults; override only what the
   test is about (`TransactionGenerator().status("PENDING").build()`).

## Naming

Follow the project's existing style. Without one:

- JS/TS: `describe("<UnitUnderTest>")` › `describe("<method or scenario>")` ›
  `it("should <expected> when <condition>")`.
- Java: class `<Unit>Test` / `<Unit>IntegrationTest`; method `should<Expected>When<Condition>()`
  or `@DisplayName("should … when …")`.

## Coverage gates

- Enforce thresholds in the build, not only in a dashboard (Sonar, Codecov). The value is the
  project's decision; do not invent one. Without a threshold, propose one from the current
  coverage and let the user decide.
- Exclude only generated code, framework bootstrap and pure configuration. **Never exclude**
  business logic, models or mappers to reach the number.
- Coverage is a floor, not a goal: a test with no assertion is a defect.

## When the codebase has little or no tests yet

- Add tests for the code you change, at the lowest possible level; if the code cannot be unit
  tested because of hard dependencies, extract the dependency behind an interface (boy-scout)
  or write an integration test, and record the debt.
- Do not delete or rewrite existing tests unless they are wrong for the new behavior.
- Do not raise global coverage thresholds as a side effect; propose it in the summary.
