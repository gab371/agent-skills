---
title: Model behaviour
description: How the behaviour of language models using <project name> is checked, measured and watched in production.
---

<!-- template
path: docs/quality/model-behaviour.md
type: explanation
tier: module ai
readers: developers changing prompts or tool descriptions, evaluators, product owner, safety reviewers
sources: evaluation datasets and scripts, manual test prompts, guardrail tests, production signals in logs
done when:
  - Every failure mode listed has a check, or a row in risks.md
  - Evaluations say what they measure, on which models, and when they run
  - Manual checks have a written procedure and a place where results are recorded
-->

# Model behaviour

<!-- For: someone about to change what a model sees. Answers: how will I know whether models still behave? Link reference/model-contract.md. -->

## What can go wrong

<!-- For: a safety reviewer. Answers: which model failures matter here? Wrong tool, no tool, invented arguments, leaked personal data, prompt injection through tool results, off-brand or unsafe answers. -->

| Failure   | Impact   | Check                |
| --------- | -------- | -------------------- |

## Evaluations

<!-- For: an evaluator. Answers: what dataset, metrics, models and thresholds? When do they run (pull request, nightly, before release)? "None:" with a risks.md row when there are none. -->

## Manual checks

<!-- For: a tester. Answers: what do I run by hand, and where do I record results? Prompts, hosts, expected outcome. -->

## Signals from production

<!-- For: an operator, a product owner. Answers: what in production tells us behaviour changed? Events, dashboards, thresholds. -->
