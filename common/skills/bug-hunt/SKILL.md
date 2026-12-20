---
name: bug-hunt
description: Bug finder. find - looks for bugs from the code alone, from the docs (wiki such as Confluence or Notion, or the project's docs), or from a feature ticket (Git issue or Jira); repro - tries to reproduce a reported bug (bug ticket or a plain description). Tickets and wikis are never mandatory. Runs on the local stack or on a remote shared environment. Everything it needs lives in .bug-hunt/. Use when asked to "bug hunt", "find bugs", "reproduce this bug", "try to reproduce", or on /bug-hunt.
argument-hint: "[find|repro] [<TICKET>] [code|docs|<free text>] [local|remote] [pr <service> <number>]"
metadata:
  author: Gabriel Bénétoux
  version: "2.0.0"
---

# Bug hunt

```
/bug-hunt [mode] [TICKET] [source or description] [env] [pr <service> <number>]
/bug-hunt find code                          # look for bugs in the code base itself
/bug-hunt find docs                          # look for bugs against the docs (the wiki, or the project's docs)
/bug-hunt find code in the publish service   # scope given as free text
/bug-hunt ABC-123                            # Jira key or Git issue #123: mode from the ticket type, bug -> repro, anything else -> find
/bug-hunt ABC-456 local repro pr api 217
/bug-hunt repro "504 on POST /orders/confirm on staging" remote
```

| Argument | Values | Meaning |
|----------|--------|---------|
| `mode` | `find` (alias `hunt`), `repro` | Find bugs, or reproduce a reported bug. Optional, see "Resolving the mode" |
| `TICKET` | `ABC-123` (Jira) or `123` (Git issue) | Optional. A feature/story ticket (find) or a bug ticket (repro) |
| source / description | `code`, `docs`, or free text | `find`: what to look at. `repro`: the bug description when there is no ticket |
| `env` | `local`, `remote` | Where the tests run. Default `local`. Not needed for a pure code read |
| `pr <service> <number>` | optional, `local` only | Run that service on the PR head instead of the base branch (PR numbers repeat across repos) |

**Tickets (Git issue or Jira) and wikis (Confluence, Notion...) are never mandatory.** Use them when given or when they exist, never ask for them as a prerequisite.

## Resolving the mode

1. The user wrote `find` or `repro`: use it.
2. Else a ticket is given: read it. Jira issue type Bug, or a Git issue labelled `bug` → `repro`; Story / Task / Epic / feature / anything else → `find`.
3. Else (no mode, no ticket): ask the user with the interactive question tool (AskUserQuestion in Claude Code,
   the equivalent question tool in Cursor and others): "find" or "repro". Do not guess from the wording.
4. If the user gave a mode and a ticket whose type does not match, warn and continue with the mode the user gave.

Then resolve what is missing, one question at a time and only for what the mode needs:
- `find` with no ticket and no source: ask which source (code / docs / a feature to test from the docs).
- `repro` with no ticket: ask for the bug description (data, steps, observed, expected) unless the message already has it.
- `env` missing: `local`. If `pr` is given with `remote`, say that the remote environment cannot run a PR head and ask whether to switch to `local`.

## Rules (always)

- **The `remote` environment's database is read-only. Never write to it, directly or through a script.** Only the microservices
  and the normal running of the app use it. Never try to get around this: if a read is blocked, or the only access is
  a write access, stop and tell the user. No init, load or cleanup script ever targets `remote`.
- Never write to the ticket tracker (Git issue, Jira) or the wiki. The report is pasted by a human.
- On `remote`: only the tester flow (register mocks with **fresh** identifiers, send events, read). Never restart
  anything, never reuse test data or old mock ids from a previous run.
- A failure is a **bug** only if a spec, an AC line or a doc line says what should happen, or (source `code`) if a
  failing test or an unambiguous read of the code shows it. Everything else is a **question** or a **suspicion**.
- An unmatched mock (`Request was not matched`) is a **missing mock**, not a bug: add the mock and rerun.
- Never weaken or delete an existing test to make a run pass.
- Quote the command and one line of output for every result you report.
- Secrets come from the `.env` at the root. Never print them. If one is missing, name the variable and stop.

## `.bug-hunt/` (at the root where the skill is launched)

```
.bug-hunt/
  scripts/        run, DB init, mocks, events, read-only DB access. scripts/README.md lists them: read it, use them
  mocks/          global mocks, reusable across tickets
  <KEY or slug>/  scenarios.md, report.md, mocks/ (mocks of this run only)
.env              secrets, at the root (not in .bug-hunt)
```

`<KEY or slug>` is the ticket key or issue number when there is one, else a short slug of the topic (`code-publish-service`,
`docs-cme-avail`, `repro-cme-504`). The root is the current directory: one project, or a workspace of several.

If a run starts an app, mocks or events and `.bug-hunt/scripts/` does not exist: read
[references/environments.md](references/environments.md) (first run: how to generate the scripts, local vs remote).
A pure code read needs none of it.

## Flow

1. **Gather the input**, all optional, use what exists. Ticket (only if one is given, Git issue or Jira): summary, description, AC,
   comments, attachments, linked issues, PRs. Wiki / docs: pages linked from the ticket, else a wiki
   search on the feature name (Confluence, Notion...), plus the docs in the repo (`docs/`, README, ADRs, OpenAPI, living
   docs); keep the page id or file path and section of every rule. Code: the repo(s) concerned, narrowed by the
   scope the user gave. A source that is unreachable or empty is reported and skipped, never a blocker.
2. **`find`**: read [references/find.md](references/find.md) (sources `code`, `docs`, `ticket`, run the scenarios, keep
   the tests).
3. **`repro`**: read [references/repro.md](references/repro.md).
4. **Report**: write `.bug-hunt/<KEY or slug>/report.md` with [references/report-template.md](references/report-template.md)
   and show it. Short, pasteable in the ticket as is.
