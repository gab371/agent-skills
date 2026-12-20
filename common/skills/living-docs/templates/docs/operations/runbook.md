---
title: Runbook
description: Health signals, post-deployment checks, symptoms with their fixes, restarts and recovery for <project name>.
---

<!-- template
path: docs/operations/runbook.md
type: how-to
tier: module deployed
readers: on-call operators, support, developers on duty
sources: health endpoints, probes, log events, error handling paths, alerts, past incidents the user shares
done when:
  - Every heading under Symptoms is what an operator sees (an alert name, an error, a user complaint)
  - Each symptom has ordered checks, cause, fix and escalation
  - Recovery states RPO and RTO, or "None:" with why (for example stateless, rebuilt from the image)
  - Every alert of observability.md points to a symptom here
-->

# Runbook

<!-- For: an operator under pressure. Answers: is it healthy, and what do I do if it is not? Link observability.md for dashboards and incidents.md for the process. -->

## Health signals

<!-- For: an operator. Answers: what do I look at first? Health endpoint, key dashboard, key log events. -->

| Signal   | Where      | Healthy when |
| -------- | ---------- | ------------ |

## After a deployment

<!-- For: whoever deployed. Answers: how do I confirm the deployment is good? Ordered checks with expected results. -->

## Symptoms

<!-- For: an operator. Answers: I see X, what now? One subsection per symptom. -->

### <What the operator sees>

1. **Check:** <first check and expected result>
2. **Cause:** <likely cause>
3. **Fix:** <action>
4. **Escalate to:** <team, link ownership.md>

## Restarts and shutdown

<!-- For: an operator. Answers: is a restart safe, and what happens to in-flight work? -->

## Backup, restore and disaster recovery

<!-- For: an operator, an auditor. Answers: what can be lost, how fast can we recover, and how? RPO, RTO, backup location and frequency, restore steps, last restore test. Or "None: stateless; recovery is a redeploy (see release.md)". -->
