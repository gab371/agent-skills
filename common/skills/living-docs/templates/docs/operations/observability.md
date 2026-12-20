---
title: Observability
description: The service levels of <project name>, its dashboards, alerts, and how to reach logs and traces.
---

<!-- template
path: docs/operations/observability.md
type: reference
tier: module deployed
readers: operators, on-call, product owner, platform team
sources: APM and logging configuration, dashboard definitions in the repository, alert rules, service level documents the user shares
done when:
  - Each SLO has its SLI, target and where it is computed, or is marked proposed
  - Each dashboard says which question it answers
  - Each alert has a threshold, a receiver and a runbook entry; "None: no alerts" is a row in risks.md
-->

# Observability

<!-- For: an operator. Answers: how do we know it works, and who is told when it does not? Link reference/events.md for the event fields. -->

## Service levels

<!-- For: a product owner, an operator. Answers: what level of service do we promise, and how is it measured? -->

| SLI   | SLO                 | Window | Computed in |
| ----- | ------------------- | ------ | ----------- |
| <SLI> | <target or proposed> | <30 days> | <tool>   |

## Dashboards

<!-- For: an operator, a product owner. Answers: where do I look, for which question, and how does a dashboard or saved query kept in the repository reach the platform (by hand, by pipeline)? Ready-to-paste queries go to a guide (guides/<platform>-queries.md) linked from here. -->

| Dashboard | Answers    | Link   |
| --------- | ---------- | ------ |

## Alerts

<!-- For: on-call. Answers: what pages whom, and what do I do? -->

| Alert  | Condition | Receiver | Runbook entry                       |
| ------ | --------- | -------- | ----------------------------------- |
| <name> | <rule>    | <team>   | [<symptom>](runbook.md#<symptom>)   |

## Logs and traces

<!-- For: a developer, an operator. Answers: how do I get access and find one request? Tool, index, access request, correlation, retention (link security/privacy.md). -->
