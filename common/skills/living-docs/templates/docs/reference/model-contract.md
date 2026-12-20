---
title: Model contract
description: Everything a language model sees from <project name>: tools, descriptions, schemas, prompts and resources.
---

<!-- template
path: docs/reference/model-contract.md
type: reference
tier: module ai
readers: developers changing a tool or prompt, evaluators, reviewers, safety and privacy reviewers
sources: tool registrations, tool descriptions and annotations, input and output schemas, system prompts, resources and templates exposed to models, feature flags that enable tools
done when:
  - Every tool or prompt a model can see is listed, with who calls it (model, UI, both) and what enables it
  - Descriptions are quoted or generated verbatim: they are part of the contract. Long ones go to a generated page; this page links it instead of summarising
  - Each tool states its fallback when it fails or finds nothing
  - Changes are treated as contract changes (link compatibility.md)
-->

# Model contract

<!-- For: a developer about to change what a model sees. Answers: what exactly does the model receive, and what does it rely on? One paragraph: hosts or models targeted, link quality/model-behaviour.md for how behaviour is evaluated. -->

## At a glance

<!-- For: a reviewer. Answers: what can a model call, and when is it available? -->

| Tool or prompt | Called by        | Enabled when | Returns    | Fallback   |
| -------------- | ---------------- | ------------ | ---------- | ---------- |
| `<name>`       | Model / UI / both | <condition> | <one line> | <one line> |

## `<tool or prompt name>`

<!-- For: a developer and an evaluator. Answers: what does the model see and get back? Description verbatim, input schema, output (text and structured), annotations (read-only, destructive, open-world), errors, what is logged. -->

## Prompts and instructions

<!-- For: a reviewer. Answers: which system or server instructions are sent, and when? "None:" when the server sends none. -->

## Guardrails

<!-- For: a safety or privacy reviewer. Answers: what keeps the model from leaking data or acting outside scope? Input limits, personal data rules, refusal behaviour; link security/privacy.md. -->
