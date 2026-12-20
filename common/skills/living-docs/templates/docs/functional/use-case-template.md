---
title: <Use case, as a verb phrase>
description: How <project name> handles <use case>: actors, rules, flow and errors.
---

<!-- template
path: docs/functional/<domain>/<use-case-slug>.md
type: reference + explanation
tier: module use-cases (one page per use case)
readers: product owners, analysts, QA, developers changing the flow, support answering "why did this happen?"
sources: the handler and service code of the flow, validation rules, error mapping, tests named after the scenario, the specification the user links
done when:
  - Every business rule the code enforces for this flow is in the rules table, with where it is enforced
  - Every error a caller can get from this flow is in the errors table
  - The sequence diagram matches the calls the code makes, including upstreams
  - Technical detail shared by several use cases is linked (reference/api.md, integrations.md), not repeated
-->

# <Use case, as a verb phrase>

<!-- For: anyone. Answers: what does this use case achieve, for whom? Two sentences. -->

## Actors and trigger

<!-- For: a product owner, QA. Answers: who starts it, how, and what must be true beforehand? Actor, trigger (endpoint, screen, event, schedule), preconditions. -->

## Main flow

<!-- For: a developer, QA. Answers: what happens, step by step, across systems? Sequence diagram then numbered steps naming the code. -->

```mermaid
sequenceDiagram
  actor A as <Actor>
  participant S as <Project name>
  participant U as <Upstream>
  A->>S: <request>
  S->>U: <call>
  U-->>S: <response>
  S-->>A: <result>
```

## Business rules

<!-- For: a product owner, an analyst, support. Answers: which rules decide the outcome, and where are they enforced? -->

| Rule        | Enforced in      | Covered by test |
| ----------- | ---------------- | --------------- |
| <rule>      | `<file or system>` | `<TestClass#method>` or None |

## Alternative and error flows

<!-- For: QA, support. Answers: what else can happen, and what does the caller get? -->

| Situation   | What the caller gets | Code or status | Logged as |
| ----------- | -------------------- | -------------- | --------- |

## Data and events

<!-- For: an analyst, a privacy reviewer. Answers: what data does this flow read or write, and which events does it emit? Link architecture/data.md, reference/events.md and security/privacy.md for personal data. -->

## Related

<!-- For: a developer. Answers: where are the endpoints, integrations and decisions behind this flow? Links only. -->
