---
title: Architecture decision records
description: Index of the architecture decisions of <project name>, when to write one, and the template.
---

<!-- template
path: docs/adr/index.md
type: reference + how-to
tier: core
readers: architects, reviewers, anyone asking "why is it built this way?"
sources: existing ADRs; at init, only decisions visible in the code (see the init procedure)
done when:
  - Every ADR file is in the index with its status
  - "When to write one" gives concrete triggers
  - The template matches adr-template.md
-->

# Architecture decision records

<!-- For: anyone. Answers: what is an ADR here and is it ever rewritten? One paragraph: one decision per record, never rewritten once accepted, superseded by a new one. -->

## Index

<!-- For: a reviewer. Answers: which decisions exist and which still hold? Mark retroactive ADRs (written after the fact from the code) in the status. -->

| ADR                       | Decision           | Status   |
| ------------------------- | ------------------ | -------- |
| [0001](0001-<slug>.md)    | <decision>         | Accepted |

## When to write one

<!-- For: a developer about to make a structural change. Answers: does my change need an ADR? Triggers: new runtime, package or upstream system, change to a public contract, security or privacy mechanism, convention every module must follow, anything costly to reverse. Smaller choices go in the pull request description. -->

## How

<!-- For: the author. Answers: what are the steps? Copy the template to NNNN-slug.md with the next free number, open it with the change (or before, if it needs agreement), add an index row, supersede instead of editing. -->

## Template

<!-- Inline the content of adr-template.md here, inside a fenced markdown block. -->
