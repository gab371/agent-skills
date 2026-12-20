---
title: Integrations
description: How <project name> calls each external system: endpoints, authentication, timeouts, retries, error handling and test doubles.
---

<!-- template
path: docs/reference/integrations.md (or one page per system under reference/integrations/ when there are many)
type: reference
tier: module integrations
readers: developers changing a client, operators debugging an upstream failure, the upstream team
sources: HTTP and SDK clients, their configuration (URLs, timeouts, retries), authentication flows, error mapping, mocks, stubs, recorded fixtures and request collections
done when:
  - Every external system of architecture/context.md has a section
  - Timeouts, retries and circuit breaking come from the code, with the setting that controls them
  - Each upstream error is mapped to what the caller of this system sees
  - Test doubles (mocks, sandboxes) are named, with how to use them locally
-->

# Integrations

<!-- For: a developer or operator dealing with an upstream. Answers: how exactly do we talk to each external system? One paragraph; architecture/context.md has the overview and overview/ownership.md has the contacts. -->

## At a glance

<!-- For: an operator. Answers: what do we call, how hard do we wait, and what happens when it fails? -->

| System   | Operations used | Auth     | Timeout | Retries | On failure          |
| -------- | --------------- | -------- | ------- | ------- | ------------------- |
| <system> | <operations>    | <scheme> | <value> | <policy> | <fallback or error> |

## <System>

<!-- For: a developer changing this client. Answers: which operations, how authenticated, how failures are handled, how to test without the real system? -->

- **Client code:** `<path>`
- **Base URL per environment:** see [Configuration](configuration.md)
- **Authentication:** <scheme, where credentials come from>
- **Operations used:** <list, linking the upstream's docs>
- **Timeouts and retries:** <values and the settings that control them>
- **Error mapping:** <upstream error, what we return or log>
- **Test doubles:** <mocks, sandbox environment, recorded fixtures, request collection>
- **Contract or version followed:** <upstream API version, how changes are announced>
