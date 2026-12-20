---
title: Test strategy
description: The test layers of <project name>, what each catches, what a change must come with, and the gates.
---

<!-- template
path: docs/quality/test-strategy.md
type: explanation
tier: core
readers: developers, reviewers, QA, tech lead
sources: test folders and naming, test runner configuration, coverage thresholds, CI jobs, quality gates (Sonar or equivalent), manual test procedures
done when:
  - Every test layer found in the repository is described with where it lives and how it runs
  - The numbers (counts, coverage) say when and how they were measured
  - Each gate says where it is enforced; nothing claims a gate that does not exist
  - Gaps are in risks.md and linked
-->

# Test strategy

<!-- For: a developer and a reviewer. Answers: how is quality checked here, and what is expected from my change? -->

## In numbers

<!-- For: a tech lead. Answers: how much is tested today? Counts and coverage per package with the date and command used. When the tests cannot be run while writing, give the command and a TO CONFIRM for the numbers rather than counting by reading. -->

| Package   | Tests | Line coverage | Measured on |
| --------- | ----- | ------------- | ----------- |

## Layers

<!-- For: a developer. Answers: which kinds of tests exist, what does each catch, where do they live, how do they run? Unit, integration, contract, end to end, visual, performance, manual. -->

| Layer | Catches | Lives in | Runs with | Runs in |
| ----- | ------- | -------- | --------- | ------- |

## What a change must come with

<!-- For: an author and a reviewer. Answers: which tests does my kind of change need? Table per kind of change: new endpoint, bug fix, UI change, config change. -->

| Change    | Must come with |
| --------- | -------------- |

## Gates

<!-- For: a reviewer, a release author. Answers: what blocks a merge or a release, and where is it enforced? Include quality gates (SonarQube or similar), coverage thresholds (JaCoCo, Istanbul) and dependency or image scans. -->

| Gate   | Threshold | Enforced in | Blocks          |
| ------ | --------- | ----------- | --------------- |

## Test data and environments

<!-- For: a developer, QA. Answers: where does test data come from, which mocks or sandboxes exist, and what must never be used (production data)? -->

## Gaps

See [Risks and technical debt](../risks.md).
