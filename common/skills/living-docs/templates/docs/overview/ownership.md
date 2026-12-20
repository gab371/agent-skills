---
title: Ownership and support
description: Who owns <project name>, who owns each part, who to contact upstream and downstream, and how to escalate.
---

<!-- template
path: docs/overview/ownership.md
type: reference
tier: core
readers: anyone with a question, a problem or an incident; partner teams; auditors
sources: the user (team, channels, rota), CODEOWNERS, upstream systems from architecture/context.md; never guessed
done when:
  - Every external system of architecture/context.md has an owning team and a contact channel, or TO CONFIRM
  - Every area here matches a CODEOWNERS line
  - Only roles, team channels and team mailboxes: no personal phone numbers, no personal addresses
-->

# Ownership and support

<!-- For: anyone. Answers: who do I talk to? One paragraph, then the sections. -->

## Team

<!-- For: anyone. Answers: which team owns it and how do I reach it? -->

| Item                  | Value                           |
| --------------------- | ------------------------------- |
| Team                  | <team name>                     |
| Channel               | <team channel>                  |
| Mailbox               | <team mailbox>                  |
| Tracker               | <board or project key, link>    |
| Support or on-call    | <rota, hours> or None           |

## Owners per area

<!-- For: a reviewer, someone with a code question. Answers: who knows this part? Areas match the code layout and CODEOWNERS. A backup per area avoids single points of knowledge. -->

| Area   | Paths      | Owner          | Backup         |
| ------ | ---------- | -------------- | -------------- |
| <area> | `<paths>`  | <role or team> | <role or team> |

## Upstream and downstream contacts

<!-- For: someone debugging an integration or planning a change. Answers: who owns the systems we call and the systems that call us? One row per system of architecture/context.md. -->

| System   | Direction                  | Owning team | Channel   | Their docs |
| -------- | -------------------------- | ----------- | --------- | ---------- |
| <system> | We call it / It calls us   | <team>      | <channel> | <link>     |

## Escalation

<!-- For: someone facing an incident, a security issue or a data question outside office hours. Answers: who do I call, in which order? One table per kind of problem if they differ. Link operations/incidents.md when the deployed module is on. -->

| Problem          | First            | Then             |
| ---------------- | ---------------- | ---------------- |
| Production issue | <rota or team>   | <role>           |
| Security issue   | <security team>  | <role>           |
| Data or privacy  | <privacy contact> | <role>          |

## Related spaces

<!-- For: someone looking for context outside the repository. Answers: what lives elsewhere and where? Wiki, design files, dashboards, tracker; one line each on what is there. -->
