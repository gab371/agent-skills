---
title: Threat model
description: STRIDE threats per trust boundary of <project name>, what mitigates each and what is left.
---

<!-- template
path: docs/security/threat-model.md
type: reference
tier: module deployed
readers: security reviewers, architects
sources: trust boundaries from security/index.md, controls in the code, past incidents and findings the user shares
done when:
  - Every boundary of security/index.md has a STRIDE table
  - Each threat has a mitigation with a reference, or a residual risk linked to risks.md
  - "How to update this page" says when the model is revisited
-->

# Threat model

<!-- For: a security reviewer. Answers: what could go wrong at each boundary, and are we covered? -->

## Scope and assumptions

<!-- For: a reviewer. Answers: what is in and out of scope, and what do we take for granted? For example the platform's network controls. -->

## <Boundary>

<!-- For: a reviewer. Answers: which STRIDE threats apply here? Spoofing, Tampering, Repudiation, Information disclosure, Denial of service, Elevation of privilege. -->

| Threat   | STRIDE | Mitigation            | Residual risk       |
| -------- | ------ | --------------------- | ------------------- |
| <threat> | S      | <control, reference>  | None / [R-NN](../risks.md) |

## How to update this page

<!-- For: a developer and a reviewer. Answers: when must this page change? New boundary, new upstream, new authentication path, after a security incident or finding, and a periodic review. -->
