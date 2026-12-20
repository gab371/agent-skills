---
name: living-docs
description: >-
  Keep a project's documentation true to its code, and create or audit it against a complete, versioned template (product, use cases, onboarding, architecture, reference, security, quality, operations). Use for ANY change to code or configuration (update the affected docs or state "No documentation impact: <reason>", and state the technical debt impact), when asked to write documentation from scratch, to check what documentation is missing or stale, or when /living-docs is invoked (init, update, audit).
argument-hint: 'init | update [<ref>|<path>] | audit'
metadata:
  author: Gabriel Bénétoux
  version: '1.1.0'
---

# Living docs

Documentation lives in `docs/` as Markdown, next to the code, and changes in
the same pull request as the code it describes. This skill does three things:
it keeps docs true as the code changes (the rule below), writes them from the
code (`init`), and says what is missing, wrong or stale (`audit`).

## The rule (mandatory)

Before finishing any task that changes code or configuration, do exactly one of:

1. **Update the affected docs** in the same change, using the code-to-doc map
   (`rules/code-to-doc-map.md`), and list them in the summary and in the pull
   request description under `## Documentation` as `Updated: <files>`.
2. **State why nothing changes**, in the summary and in the pull request
   description under `## Documentation`: `No documentation impact: <reason>`.

Skipping this step silently is not allowed. "I forgot" is not a reason.

### Counts as no documentation impact

- Refactors with no behaviour, contract or configuration change
- Test-only changes
- Internal renames not visible in public interfaces, schemas, events, env vars or docs
- Dependency bumps with no config or behaviour change
- Formatting, lint fixes, comments

Anything visible to a user, a client system, an operator, a reviewer of the
architecture, or a developer setting up the repository **has** a
documentation impact.

### When the target doc does not exist yet

Do not create a new page on the fly to satisfy the rule. Say in the summary
which page is missing and update whatever existing doc covers the topic
(README, `docs/index.md`, an ADR). Creating missing pages is `init` work,
done on purpose, not as a side effect of a feature.

## Technical debt

If the project keeps a debt register (`docs/quality/technical-debt.md`), then
before finishing any task that changes code or configuration:

1. **Read the register** for open items in the area you changed.
2. **Record new debt.** A shortcut, a workaround, a deferred follow-up, a known
   limitation left in place, or a new `TODO`/`FIXME`/`HACK` gets an item with
   the next free id (`TD-014`). A `TODO` carries its id: `TODO(TD-014): ...`.
3. **Close paid-off debt.** If the change fixes an item, set its status to
   `resolved in #<PR>` and move it to "Paid off". Never reuse an id.
4. **State it** in the pull request description under `## Documentation`:
   `Technical debt: added TD-xxx | resolved TD-xxx | none`.

Recording debt is mandatory; paying it off is not: whether a change also fixes
open debt is decided in its plan. Do not fix unrelated debt silently. Without
a register, skip this section.

## Modes

When invoked as `/living-docs <mode>`, read the procedure for that mode and
follow it exactly.

| Typed                         | Procedure                                                                                  |
| ----------------------------- | ------------------------------------------------------------------------------------------ |
| `/living-docs init`           | [`procedures/init.md`](procedures/init.md): detect, propose the plan, **wait for confirmation**, then write |
| `/living-docs update`         | [`procedures/update.md`](procedures/update.md), on the changes since the merge-base with the base branch |
| `/living-docs update <ref>`   | `procedures/update.md`, on the changes since `<ref>`                                       |
| `/living-docs update <path>`  | `procedures/update.md`, limited to files under `<path>`                                    |
| `/living-docs audit`          | [`procedures/audit.md`](procedures/audit.md): report only, write nothing                   |
| `/living-docs` alone or other | Explain the three modes in two lines and ask which one to run                              |

Every mode finishes with the report its procedure describes, including a
ready-to-paste `## Documentation` section for the pull request. If the
repository has its own documentation rules (`docs/docs-guide.md`, a
`project-docs` skill, an `AGENTS.md` section), follow them too; they win where
they are stricter.

## The template

The template is built on arc42 (the sections a system description needs),
C4 (diagrams by zoom level), Diátaxis (tutorial, how-to, reference,
explanation), Markdown architecture decision records, Keep a Changelog, and
site reliability practice for runbooks and post-mortems.

## Principles

1. **Written from the code, never invented.** Every fact comes from the
   repository or from a person. Anything else is a `TO CONFIRM` marker.
2. **Every core page exists.** A topic that does not apply says `None:` and
   why, so a missing page and an irrelevant one look different.
3. **One fact, one page.** `tree.md` says which page owns which fact; other
   pages link to it.
4. **Today and target are separate**, and unagreed targets are _proposed_.
5. **Generated where the code is the source**, with a banner and a command.
6. **One Diátaxis type per page.**
7. **Docs change with the code**, through a code-to-doc map the procedures
   maintain.

## Reference files

- [`tree.md`](tree.md): every page, its type and tier, which page owns which
  fact, and how the template is versioned.
- [`modules.md`](modules.md): modules, their detection signals, and the check
  that core pages make sense for every project shape.
- [`templates/`](templates): one template per page, at the same path as the
  page (`repo-root/` for files at the repository root). Each template has a
  header (path, type, tier, readers, sources, done when) and a guidance
  comment per section naming its reader and the question it answers.
- [`rules/writing.md`](rules/writing.md): how pages are written.
- [`rules/code-to-doc-map.md`](rules/code-to-doc-map.md): the map format and
  how it is filled and used.
- [`CHANGELOG.md`](CHANGELOG.md): template versions and what changed.

## Safety rules

- Read configuration schemas and example files for names, types and
  defaults. Never open real env or credential files, never copy a value.
- Never write a secret, token, personal email, personal phone number or real
  user data into a page. Use placeholders.
- Never invent an owner, contact, URL, SLO, retention, legal basis or target.
- Never delete or move an existing page without the user's agreement.
- Never commit, push, open pull requests or create tickets as part of a
  procedure; report and let the user decide.

## Project-specific rules

A repository keeps what only applies to it (its code-to-doc map, its site's
conventions, its stricter rules) in `docs/docs-guide.md` or in its own
`project-docs` skill. This skill does not depend on it: without it, the
generic template and rules apply.
