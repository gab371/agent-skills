---
title: Runtime flows
description: The scenarios that matter at runtime, step by step, with the signals each one emits.
---

<!-- template
path: docs/architecture/flows.md
type: explanation
tier: core
readers: developers debugging, operators, architects
sources: entry points, request handlers, background jobs, start-up code, authentication middleware, log events
done when:
  - Start-up, the main path, the main failure path and authentication each have a diagram (or None: with a reason)
  - Each step names the code that performs it
  - Each flow lists the log events or metrics a reader can use to follow it
-->

# Runtime flows

<!-- For: someone following a request or a job. Answers: what happens, in which order? One section per scenario. Libraries describe the main call paths of their public API instead. -->

## Start-up

<!-- For: an operator, a developer. Answers: what happens before it is ready, and what makes it fail to start? -->

```mermaid
sequenceDiagram
  participant P as Process
  participant C as Config source
  P->>C: Load configuration
  C-->>P: Values
  P->>P: Validate, then listen
```

<!-- For: a developer debugging start-up. Answers: which code runs at each step, and which signal shows it? Steps in prose, the code that performs each, the signals emitted. -->

## <Main scenario>

<!-- For: a developer, an operator. Answers: how does the main request or job go through the system? -->

## <Main failure scenario>

<!-- For: an operator. Answers: what happens when a dependency fails, and what does the user get? -->

## Authentication

<!-- For: a security reviewer. Answers: how is a caller authenticated and authorised, step by step? "None: no authentication, see security/index.md" when none. -->
