---
name: zod-v4
description:
  Zod v4 API patterns. Use when writing or reviewing schemas — prevents
  deprecated v3 patterns that smaller LLMs generate by default (z.string().uuid(),
  z.enum([]), z.infer on schemas, z.input, coerce patterns).
globs:
  - "**/*.schema.ts"
  - "**/*.schemas.ts"
  - "**/schemas/**/*.ts"
metadata:
  version: "1.0.0"
---

# Zod v4 Patterns

This project uses **Zod v4** (^4.x). Many online examples and LLM training data
use Zod v3 patterns that are either deprecated or removed. Follow these rules to
avoid runtime errors and deprecation warnings.

If `package.json` still pins Zod 3.x (e.g. `3.25.x`), do not mix APIs in new code:
write v4-compatible code only where it also compiles on the installed version, and
record the upgrade in `docs/architecture-debt.md` instead of upgrading as a side effect.

## Rules

| Priority | Rule | Impact | File |
| -------- | ---- | ------ | ---- |
| 1 | Use the standalone string formats | HIGH | [`rules/standalone-formats.md`](rules/standalone-formats.md) |
| 2 | Infer types from schemas | MEDIUM | [`rules/schema-inference.md`](rules/schema-inference.md) |
| 3 | Handle parse errors | MEDIUM | [`rules/error-handling.md`](rules/error-handling.md) |

The v3 → v4 API table is in [`rules/migration-table.md`](rules/migration-table.md): check it before writing any
schema. These files are generated from the agent-skills catalog (`shared/rules/zod-*.md`): edit them there.
