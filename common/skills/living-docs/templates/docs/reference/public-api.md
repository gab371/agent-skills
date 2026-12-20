---
title: Public API
description: The exported surface of <project name>, its stability levels and usage examples.
---

<!-- template
path: docs/reference/public-api.md
type: reference
tier: module library
readers: consumer developers, maintainers reviewing an export change
sources: package entry points and exports maps, index files, generated API docs (typedoc, javadoc, sphinx), examples folder
done when:
  - Every exported symbol is listed, or the generated API docs are linked as the source of truth
  - Each export has a stability level
  - Every public entry point has a runnable example
  - Peer dependencies and supported runtimes are stated
-->

# Public API

<!-- For: a consumer developer. Answers: what can I import and rely on? Install command, the generated API docs link if any, link compatibility.md. -->

## Install and requirements

<!-- For: a consumer. Answers: what do I need for it to work? Package name, registry, runtime versions, peer dependencies with ranges. -->

| Requirement | Supported range |
| ----------- | --------------- |

## Exports

<!-- For: a consumer. Answers: what is public and how stable is it? Stability: stable, experimental, deprecated (with replacement). Internal exports are not listed: say how they are marked. -->

| Export     | Kind                  | Stability | Since   |
| ---------- | --------------------- | --------- | ------- |
| `<symbol>` | function, class, type | Stable    | <x.y.z> |

## Examples

<!-- For: a consumer starting out. Answers: how do I use it for the common cases? Minimal runnable snippets, or links to the examples folder. -->
