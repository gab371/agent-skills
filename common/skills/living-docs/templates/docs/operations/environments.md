---
title: Environments and delivery
description: The environments of <project name>, the pipeline from commit to production and where configuration comes from.
---

<!-- template
path: docs/operations/environments.md
type: reference
tier: module deployed
readers: developers, operators, release authors, testers
sources: CI and CD pipeline definitions, deployment manifests, environment variable files per environment, secret-store paths, version endpoints
done when:
  - Every environment has a purpose, a URL (or TO CONFIRM), who uses it and what data it holds
  - Every pipeline stage maps to a file and says what triggers it and what can stop it
  - A reader can tell which version runs where, and how to find out
-->

# Environments and delivery

<!-- For: anyone shipping or testing. Answers: where does the code run and how does it get there? -->

## Environments

<!-- For: a tester, an operator. Answers: which environments exist, and what is each for? Include short-lived ones (preview per pull request, ephemeral test stacks) with how they are created and destroyed. Use placeholders for internal hosts when the docs are public. -->

| Environment | Purpose | URL      | Used by | Data            | Protected by |
| ----------- | ------- | -------- | ------- | --------------- | ------------ |
| <name>      | <why>   | `<host>` | <who>   | Real / test / none | <auth>   |

## From commit to production

<!-- For: a developer, a release author. Answers: what happens after a merge, stage by stage? Diagram, then a table: stage, file, trigger, checks, approvals. Say which stages run on branches, on tags or by hand (manual jobs), and name shared pipeline templates the pipeline includes with their owner. -->

```mermaid
flowchart LR
  merge[Merge] --> build[Build] --> deployA["<Environment A>"] --> approve{Approval} --> deployB["<Production>"]
```

| Stage   | Defined in | Triggered by | Checks or approvals |
| ------- | ---------- | ------------ | ------------------- |

## Which version runs where

<!-- For: an operator, support. Answers: how do I know what is deployed? Version endpoint, dashboard, deployment records. -->

## Configuration sources

<!-- For: an operator. Answers: where does each environment get its configuration and secrets? Link reference/configuration.md for the settings themselves. -->

| Environment | Configuration from | Secrets from |
| ----------- | ------------------ | ------------ |

## Known gaps

See [Risks and technical debt](../risks.md).
