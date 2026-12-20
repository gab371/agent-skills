---
title: Security
description: What <project name> protects, its trust boundaries, the controls at each, secrets and the supply chain.
---

<!-- template
path: docs/security/index.md
type: explanation
tier: core
readers: security reviewers, architects, developers touching authentication, input handling or secrets
sources: authentication and authorisation middleware, CORS and header configuration, input validation, secret loading, dependency scanning in CI, public routes
done when:
  - Every boundary on the diagram has its controls listed, each with the code or configuration that implements it
  - Every endpoint reachable without authentication is listed with why
  - Secret rotation and leak response are stated, or TO CONFIRM with the owner
  - Open risks live in risks.md and are linked, not listed here
-->

# Security

<!-- For: a security reviewer. Answers: how is this system secured, and where do I check each claim? One paragraph; link threat-model.md and privacy.md. -->

## What we protect

<!-- For: a reviewer. Answers: which assets matter and why? Data, credentials, availability, reputation, the users' trust. -->

## Trust boundaries

<!-- For: a reviewer. Answers: where does trust change? Diagram of callers, the system, upstreams and secret stores, with the boundaries drawn. -->

```mermaid
flowchart LR
  caller["<Caller>"] -- "<boundary>" --> system["<Project name>"]
  system -- "<boundary>" --> upstream["<Upstream>"]
```

## Controls per boundary

<!-- For: a reviewer. Answers: what protects each boundary, and where is it implemented? Authentication, authorisation, input validation, transport, headers, rate limits, isolation. -->

| Boundary   | Control   | Implemented in     | Verified by        |
| ---------- | --------- | ------------------ | ------------------ |
| <boundary> | <control> | `<file or config>` | <test, scan, none> |

## Secrets

<!-- For: an operator and a reviewer. Answers: where do secrets live, who can read them, how are they rotated, what happens on a leak? Never a value. -->

| Secret   | Stored in      | Read by   | Rotation    | On leak    |
| -------- | -------------- | --------- | ----------- | ---------- |
| `<NAME>` | <secret store> | <service> | <frequency> | <procedure> |

## Dependencies and supply chain

<!-- For: a reviewer. Answers: how are third-party packages, images and actions trusted and kept up to date? Registries, pinning, scanning, upgrade bot, licence checks. -->

## Public surface

<!-- For: a reviewer. Answers: what can anyone reach without credentials, and why is that acceptable? Health checks, public assets, discovery endpoints. "None:" when everything is authenticated. -->

## Open risks

See [Risks and technical debt](../risks.md).
