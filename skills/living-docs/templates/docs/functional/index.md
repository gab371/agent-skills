---
title: Use cases
description: Every business use case <project name> supports, who triggers it and where its rules are described.
---

<!-- template
path: docs/functional/index.md
type: reference
tier: module use-cases
readers: product owners, business analysts, QA, developers new to the domain, support
sources: controllers or handlers grouped by business capability, existing functional specifications the user links, tests named after business scenarios
done when:
  - Every use case the system supports has a row and a page (or a row saying why it has no page)
  - Use cases are grouped by business domain, not by code module
  - Each row links the entry points (endpoints, screens, jobs) that implement it
-->

# Use cases

<!-- For: a product owner or analyst. Answers: what can the system do, in business terms? One paragraph: what a use case page contains and how to add one (copy an existing use case page; the shape comes from the use-case template of the living-docs skill). -->

```mermaid
flowchart LR
  actor(["<Actor>"]) --> uc1(["<Use case>"])
  actor --> uc2(["<Use case>"])
```

## <Business domain>

<!-- For: QA, support. Answers: which use cases exist in this domain, who triggers them, and through what? -->

| Use case                   | Actor   | Entry point              | Status            |
| -------------------------- | ------- | ------------------------ | ----------------- |
| [<Use case>](<slug>.md)    | <actor> | `<endpoint, screen, job>` | Live / planned / retired |
