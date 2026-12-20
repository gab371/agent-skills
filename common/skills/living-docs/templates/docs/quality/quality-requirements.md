---
title: Quality requirements
description: What <project name> guarantees beyond its features, today and as targets.
---

<!-- template
path: docs/quality/quality-requirements.md
type: reference
tier: core
readers: product owner, architects, operators, platform team
sources: timeouts, limits and probes in code and configuration, measured values from dashboards the user points to; targets only from the owner
done when:
  - Every requirement has a Today column grounded in code, configuration or a measurement
  - Targets nobody agreed are marked "proposed"
  - The two or three quality goals of overview/product.md each have a scenario
  - For a library: performance, size, supported runtimes and compatibility replace availability
-->

# Quality requirements

<!-- For: a product owner and an architect. Answers: what does it guarantee, and what should it? Say that "proposed" targets are not agreed. arc42 section 10. -->

## Availability and resilience

<!-- For: an operator, a product owner. Answers: how available is it, and what happens when a dependency fails? -->

| Requirement   | Today            | Target                |
| ------------- | ---------------- | --------------------- |
| <requirement> | <what code does> | <target or proposed>  |

## Performance

<!-- For: an operator, a consumer. Answers: how fast is it, and how fast should it be? Latency percentiles, throughput, start-up time; for libraries, bundle size and runtime cost. -->

## Capacity and limits

<!-- For: an operator, a consumer. Answers: what limits apply and where are they set? Request sizes, rate limits, cache sizes, quotas. -->

| Limit   | Value   | Where it is set |
| ------- | ------- | --------------- |

## Start and stop

<!-- For: an operator. Answers: how long does it take to be ready, and how does it shut down? -->

## Observability

<!-- For: an operator. Answers: what must be traceable and measurable? Link operations/observability.md. -->

## Compatibility

<!-- For: a consumer. Answers: which runtimes, clients, browsers or hosts are supported? Link compatibility-matrix.md when it exists. -->

## Maintainability

<!-- For: a tech lead. Answers: what keeps it changeable? Checks on every change, enforced boundaries, documentation rule, what is not enforced yet. -->

## Quality scenarios

<!-- For: an architect. Answers: how do we test the top quality goals concretely? One scenario per top goal: stimulus, environment, response, measure. -->

| Goal   | Stimulus       | Response       | Measure    |
| ------ | -------------- | -------------- | ---------- |
