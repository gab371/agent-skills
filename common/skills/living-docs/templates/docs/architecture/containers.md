---
title: Containers
description: C4 level 2. The deployable and runnable units of <project name>, how they talk and how they scale.
---

<!-- template
path: docs/architecture/containers.md
type: explanation
tier: core
readers: architects, developers, operators
sources: build outputs, Dockerfiles, workspace or module layout, package manifests, network calls between units
done when:
  - Every build artefact appears, and every unit on the diagram maps to code
  - Allowed dependencies between packages are stated, and whether a tool enforces them
  - For a library: the containers are the published packages and their consumers
-->

# Containers

<!-- For: anyone going one level below the context. Answers: what are the moving parts? Link context.md up and components.md down. -->

```mermaid
flowchart LR
  client["<Client>"] --> unitA["<Unit A>"]
  unitA --> unitB["<Unit B>"]
```

## What ships

<!-- For: an operator, a release author. Answers: what artefacts are produced, where are they built and stored? Image, bundle, package; registry; tag scheme. -->

| Artefact | Built by | Stored in | Version |
| -------- | -------- | --------- | ------- |

## Packages and modules

<!-- For: a developer. Answers: what is each package responsible for, and what may it depend on? Say whether the rule is enforced (lint rule, build tool) or only a convention. -->

| Package | Responsibility | May depend on | Enforced by |
| ------- | -------------- | ------------- | ----------- |

## Protocols

<!-- For: an architect. Answers: how do the units talk to each other and to the outside? Protocol, format, synchronous or not, authentication. -->

## Scaling

<!-- For: an operator, an architect. Answers: can it scale out, and what stops it? Stateful or stateless, shared resources, limits. "None: a library, scaling is the consumer's concern." for libraries. -->
