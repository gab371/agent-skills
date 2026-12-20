<!-- template
path: README.md
type: tutorial + links
tier: core
readers: anyone opening the repository for the first time
sources: package manifests, scripts, top-level folders, existing README
done when:
  - A new developer reaches a running project from this page alone, or knows which page to open next
  - Under about 150 lines; anything longer has moved to docs/
  - No configuration table, endpoint list or runbook content (they live in docs/ and are linked)
-->

# <Project name>

<!-- For: anyone landing here. Answers: what is this and is it the repository I am looking for? Two sentences: what it does, for whom. No history, no marketing. -->

## Status

<!-- For: a team deciding whether to depend on it. Answers: can I rely on it today? Lifecycle (prototype, live, maintenance, deprecated), where it runs or is published, link to CHANGELOG.md. -->

## Quickstart

<!-- For: a developer with access already granted. Answers: what is the shortest path to a running project? At most five commands with their expected output. Prerequisites and access requests live in docs/getting-started/local-setup.md: link it. -->

```bash
<install command>
<run command>
<check command>   # expected: <output>
```

## Repository layout

<!-- For: a developer about to change something. Answers: where does what live? Top-level folders, one line each. Deeper structure lives in docs/architecture/components.md. -->

| Folder     | What it holds |
| ---------- | ------------- |
| `<folder>` | <one line>    |

## Scripts

<!-- For: a developer working daily. Answers: which commands do I run, and what do they gate? Only commands a human runs; CI-only commands are in the development workflow page. -->

| Command     | What it does |
| ----------- | ------------ |
| `<command>` | <one line>   |

## Documentation

<!-- For: everyone. Answers: where is the rest? Link docs/index.md, the docs site if any, and say docs change in the same pull request as the code. -->

Everything else is in [the documentation](docs/index.md).

## Ownership

<!-- For: someone with a question or a problem. Answers: who do I ask? Team name and team channel only, link docs/overview/ownership.md. No personal contact details. -->
