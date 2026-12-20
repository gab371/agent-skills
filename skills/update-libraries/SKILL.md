---
name: update-libraries
description: Update npm dependencies to their latest compatible versions, resolve conflicts selectively, fix breaking API changes and open a PR/MR. Run it with /update-libraries.
disable-model-invocation: true
metadata:
  author: Gabriel Bénétoux
  version: "1.0.0"
---
# update-libraries

Usage: `/update-libraries`

### 0. Environment

- `nvm use` (reads `.nvmrc`). Abort if the required Node version is not installed.
- Work on a branch `chore/{TICKET}-update-libraries` (drop `{TICKET}-` when the work has no ticket).

### 1. Update versions

- `npx -y npm-check-updates -u` (add `--target minor` if the user asks for non-breaking updates only).
- For each major bump, read the package's release notes / migration guide before accepting it.
- Keep packages that must share one version aligned (e.g. all packages of one framework scope such as `@nestjs/*` or `@nx/*`, or one library used by several workspace packages).

### 2. Install

- `npm install`.
- On ERESOLVE / peer conflicts: for each conflicting package only, try progressively older versions
  (`npm view <pkg> versions --json`): previous minor, then previous major, until compatible; otherwise keep
  the original version. Keep every other successful update. Never use `--force` or `--legacy-peer-deps`
  to hide a conflict.

### 3. Verify

- `npm run lint`, `npm test`, `npm run build` (and `npm run types:check` when present).

### 4. Fix breaking changes

- Read the failing output, find the changed API (changelog/migration guide), update the code.
- Respect the project's conventions (`AGENTS.md`) when rewriting code.
- If a fix needs significant refactoring, roll that single package back and report it.

### 5. Report and MR

Summary: packages updated (from → to), packages rolled back (versions tried, reason), code changes,
test results. Then run `/open-pr` with:

- **Why**: keep dependencies current / security fixes / required features.
- **How**: version table, rollbacks, code changes.
- **How to check**: `npm ci && npm run lint && npm test && npm run build`.
