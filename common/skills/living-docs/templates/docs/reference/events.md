---
title: Event catalogue
description: Every log event, metric and analytics event <project name> emits, with its fields and where to read it.
---

<!-- template
path: docs/reference/events.md
type: reference
tier: module events
readers: operators, analysts, developers adding an event, privacy reviewers
sources: logger calls and event name constants, metric registrations, analytics or tracking calls, log schema version, sampling configuration
done when:
  - Every event name in the code is in the catalogue, and none that is not
  - Each field has a type and an example with placeholder values
  - What is never logged is stated, and links security/privacy.md
-->

# Event catalogue

<!-- For: someone searching logs or building a dashboard. Answers: what can I find, and where? One paragraph: log platform, index or source, schema version, retention (link security/privacy.md). -->

## Base fields

<!-- For: an analyst. Answers: what is on every event? -->

| Field     | Type   | Example     | Meaning    |
| --------- | ------ | ----------- | ---------- |
| `<field>` | <type> | `<example>` | <one line> |

## Events

<!-- For: an operator or analyst. Answers: when is this emitted and what does it carry? One section per event, ordered by lifecycle (start-up, requests, outbound calls, business events). No numbers in headings. When the code logs free text rather than named events, replace this with one table of log lines grouped by logger or message prefix (level, when, fields), and add a risks.md row if dashboards depend on them. -->

### `<event name>`

- **When:** <trigger>
- **Level:** <level>
- **Sampling:** <rate or none>

| Field     | Type   | Example     | Meaning    |
| --------- | ------ | ----------- | ---------- |

## Metrics

<!-- For: an operator. Answers: which metrics exist and what do they measure? "None:" when only logs exist. -->

## Analytics and tracking

<!-- For: an analyst, a product owner. Answers: which user-facing events are tracked, with which properties, for which report? Link the tracking plan if it lives elsewhere. "None:" when nothing is tracked. -->

## Rules

<!-- For: a developer adding an event. Answers: how do I name and shape a new event, and what must never be in it? Naming, levels, schema version bump, personal data and secrets ban. -->

## Where to read them

<!-- For: an operator. Answers: how do I query them? Link saved searches, dashboards and example queries. -->
