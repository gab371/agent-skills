---
title: Cross-cutting concepts
description: The rules every part of <project name> follows, and where each is implemented.
---

<!-- template
path: docs/architecture/cross-cutting.md
type: explanation
tier: core
readers: developers writing new code, reviewers
sources: shared modules, middleware, base classes, configuration and logging setup, ADRs
done when:
  - Every concept below has a section, with the rule and a link to the code, or "None:" with a reason
  - A rule decided in an ADR links the ADR instead of restating it
  - A concept described in detail elsewhere links there; this page states the rule only
-->

# Cross-cutting concepts

<!-- For: a developer about to write new code. Answers: which conventions must my code follow? arc42 section 8. One section per concept: the rule in one or two sentences, where it is implemented, how it is checked. -->

## Configuration and feature flags

<!-- For: a developer adding a setting. Answers: where does configuration come from, when is it validated, how are flags changed and how fast do they apply? Link reference/configuration.md. -->

## Errors and fallbacks

<!-- For: a developer handling a failure. Answers: how are errors classified, reported to the caller and logged? What does the user get when something fails? -->

## Caching and consistency

<!-- For: a developer adding a cache. Answers: what is cached, for how long, how is it invalidated, and what staleness is acceptable? -->

## Logging, tracing and correlation

<!-- For: an operator following a request. Answers: how is a request followed across logs and systems? Correlation id, log format, what is never logged. Link reference/events.md. -->

## Authentication and authorisation

<!-- For: a developer adding an entry point. Answers: what is the rule for every entry point? Link security/index.md and architecture/flows.md. -->

## Validation

<!-- For: a developer adding an input. Answers: where are inputs and outputs validated, and with what? -->

## Timeouts, retries and concurrency

<!-- For: a developer calling an upstream. Answers: what timeouts and retry policies apply to outbound calls, and how is concurrency limited? -->

## Localisation and time

<!-- For: a developer adding user-facing text or dates. Answers: how are languages, markets, currencies, time zones and dates handled? "None: single language, UTC only" when it applies. -->

## Scheduled work and runtime flags

<!-- For: an operator, a developer. Answers: what runs on a schedule inside the process, and what must every runtime be started with? Scheduled jobs (cron annotations, timers, cache evictions) with their schedule, and mandatory runtime flags (JVM options, Node flags). "None:" when there are none. -->

## Dependencies between modules

<!-- For: a developer adding a module. Answers: how are modules wired together (dependency injection, factories) and what must not import what? Link containers.md. -->
