---
title: Keep a code-to-doc map so every change finds its pages
impact: HIGH
impactDescription: /living-docs update and pull request authors know which pages a change affects
tags: docs, living-docs, pull-request, map
---

## Keep a code-to-doc map so every change finds its pages

The code-to-doc map is a table in `docs/docs-guide.md` (or the file it points
to) that says which pages follow which code paths. `/living-docs init` writes it,
`/living-docs update` reads it and extends it, `/living-docs audit` checks it.

### Format

```markdown
| When this changes                    | Update                                                    |
| ------------------------------------ | --------------------------------------------------------- |
| `src/routes/**`                      | `docs/reference/api.md`, `docs/architecture/flows.md`     |
| `src/config/**`, `.env.example`      | `docs/reference/configuration.md`                         |
| `.github/workflows/**`, `Dockerfile` | `docs/operations/environments.md`, `docs/operations/release.md` |
```

- **Left column:** globs relative to the repository root. Several globs in one
  row when they always move together.
- **Right column:** existing pages only. A page that does not exist yet is not
  in the map; it is a gap for `/living-docs audit` to report.
- One change can match several rows; all of them apply.
- Order rows from the most specific path to the most general.

### How `init` fills it

1. One row per top-level source folder of each container (from
   `architecture/components.md`), mapped to the components page and to the
   reference page that documents what the folder exposes.
2. One row per configuration source (schema, example env file, secret-store
   parameter file) to `reference/configuration.md`.
3. One row for CI and deployment files to `operations/environments.md` and
   `operations/release.md`.
4. One row for dependency manifests to `security/index.md` (supply chain) when
   the project pins or scans dependencies.
5. One row per generated page to the generator's source.
6. A catch-all row for structural changes:
   `` New package, upstream system or public contract `` to
   `architecture/containers.md`, `architecture/context.md` and a new ADR.

### How `update` uses it

For every changed file, find every matching row and update the pages listed.
A changed file that no row matches is reported: propose a new row, or say why
the path has no documentation impact.

**Incorrect (map lists pages that do not exist, or says nothing about a path):**

```markdown
| Endpoint added or changed | `docs/reference/endpoints.md` _(planned)_ |
```

**Correct:**

```markdown
| `src/routes/**` | `docs/reference/api.md`, `docs/reference/generated/openapi.md` |
```
