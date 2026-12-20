---
title: System context
description: C4 level 1. Who uses <project name> and which systems it depends on.
---

<!-- template
path: docs/architecture/context.md
type: explanation
tier: core
readers: architects, reviewers, new team members, partner teams
sources: HTTP clients and SDKs in the code, configuration of upstream URLs, authentication flows, observability exporters
done when:
  - Every outbound call in the code maps to an external system on the diagram
  - Every external system has a row with protocol, owner and what happens when it is down
  - The diagram fits on one screen; detail goes one level down to containers.md
-->

# System context

<!-- For: anyone. Answers: what is this system's place in the world? One sentence: the system as one box, and that the next level down is containers.md. -->

```mermaid
flowchart TB
  user(["<User role>"]) --> system[["<Project name>"]]
  system --> upstream["<Upstream system>"]
```

## Actors

<!-- For: an architect, a product reader. Answers: who or what uses the system, and how? People, other systems, automated clients. -->

| Actor | Uses it to | Through |
| ----- | ---------- | ------- |

## External systems

<!-- For: someone assessing impact or debugging. Answers: what do we depend on, and what breaks when it is down? Owner links to overview/ownership.md. -->

| System | Used for | Protocol | Owner | When it is down |
| ------ | -------- | -------- | ----- | --------------- |

## Boundaries worth knowing

<!-- For: a security or architecture reviewer. Answers: where do trust, network or organisational boundaries sit? Link security/index.md for the controls. -->
