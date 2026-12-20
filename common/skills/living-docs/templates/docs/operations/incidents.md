---
title: Incidents
description: How an incident on <project name> is declared, handled, communicated and learned from.
---

<!-- template
path: docs/operations/incidents.md
type: how-to
tier: module deployed
readers: on-call, team lead, support, stakeholders
sources: the organisation's incident process (ask the user), ownership page, past post-mortems
done when:
  - Severities have concrete examples for this system
  - Roles and channels are named (team channels, not people)
  - The post-mortem template is included and the place where post-mortems are stored is linked
-->

# Incidents

<!-- For: someone who thinks something is broken. Answers: is this an incident, and what do I do now? Link the organisation's process if it exists and keep only what is specific here. -->

## Declaring an incident

<!-- For: anyone. Answers: when and how do I declare one? Criteria, the tool or channel, who to page (link overview/ownership.md). -->

## Severities

<!-- For: on-call. Answers: how bad is it? Examples from this system for each level. -->

| Severity | Example in this system | Response time |
| -------- | ---------------------- | ------------- |

## Roles and communication

<!-- For: the incident lead. Answers: who does what, and who is told what, where? Incident lead, communication, scribe; status updates cadence, stakeholder channels, user-facing messages. -->

## After the incident

<!-- For: the team. Answers: how do we learn from it? Post-mortem within <N> days, blameless, actions with owners tracked in risks.md or the tracker. Where post-mortems are stored. -->

## Post-mortem template

```markdown
# Post-mortem: <title>

- **Date:** YYYY-MM-DD
- **Severity:** <level>
- **Duration:** <start> to <end> (<timezone>)
- **Authors:** <roles>

## Summary

## Impact

## Timeline

## Root cause

## What went well

## What went wrong

## Actions

| Action | Owner | Due | Ticket |
| ------ | ----- | --- | ------ |
```
