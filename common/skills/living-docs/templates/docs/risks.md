---
title: Risks and technical debt
description: The single register of open risks and technical debt, with impact, mitigation and owner.
---

<!-- template
path: docs/risks.md
type: reference
tier: core
readers: tech lead, product owner, architecture and security reviewers
sources: "known gaps", "open risks" and "follow-up" sections of other pages, ADR follow-ups, tracker items the user points to
done when:
  - Every gap or open risk mentioned on another page has a row here, and that page links to the row
  - Every row has an owner (a role is fine) and a next action or "None"
  - IDs are never reused, closed rows move to the Closed table
-->

# Risks and technical debt

<!-- For: whoever decides what to fix next. Answers: what could hurt us, and what are we doing about it? One paragraph: how rows are added (in the pull request that discovers them), reviewed (cadence, by whom) and closed. -->

## Open

<!-- For: the same readers. Answers: what is open right now, ranked? Impact and likelihood are Low, Medium or High; sort by impact, then likelihood. When nobody named an owner, propose a role and add TO CONFIRM in the cell. R-NN for risks, D-NN for debt. Source links to the page or ADR that raised it. When the project already keeps an architecture debt log (for example docs/architecture-debt.md written by architecture review skills), that file stays the owner of code-level debt items: this table gets one D-NN row per theme that links it, never a copy of each item. -->

| ID   | What         | Impact            | Likelihood        | Mitigation today | Next action          | Owner  | Source        |
| ---- | ------------ | ----------------- | ----------------- | ---------------- | -------------------- | ------ | ------------- |
| R-01 | <one line>   | <who, how badly>  | Low, medium, high | <what exists>    | <ticket> or None     | <role> | <page or ADR> |

## Closed

<!-- For: someone asking "did we not have this problem before?". Answers: what was closed, when and how? -->

| ID  | What | Closed on | How |
| --- | ---- | --------- | --- |
