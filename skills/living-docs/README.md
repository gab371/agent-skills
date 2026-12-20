# Living docs skill

A documentation template any repository can follow, and the `/living-docs` skill
that applies it. Built from arc42, C4, Diátaxis, Markdown ADRs, Keep a
Changelog and SRE runbook practice; nothing in it is specific to one
project.

## What it does

| Command                       | Result                                                                                                       |
| ----------------------------- | ------------------------------------------------------------------------------------------------------------ |
| `/living-docs init`                  | Detects what the project is (modules), shows the pages it will write and **waits for your go**, then writes them from the code, marking every unknown `TO CONFIRM` |
| `/living-docs update [<ref>\|<path>]` | Updates the pages that follow the changed code (code-to-doc map), ends with a ready-to-paste `## Documentation` section for the pull request |
| `/living-docs audit`                 | Reports what is missing, wrong or stale against the template. Writes nothing else                            |

It never reads real env or credential files, never writes secrets or
personal data, and never commits, pushes or opens pull requests.

## Install

```bash
npx skills add <catalog> --skill living-docs
```

The skill is self-contained: the template, the procedures and the rules are all
in its folder. Invoke it with `/living-docs init | update | audit`.

## First run

1. `/living-docs audit` if the repository already has docs: read the report.
2. `/living-docs init`: check the detected modules and the page list, answer the
   questions you can, confirm.
3. Review the pull request like code. Each `TO CONFIRM` names who to ask.
4. From then on, run `/living-docs update` before opening each pull request.

## Upgrade the template

The template is versioned (semantic versioning, policy in
[`tree.md`](tree.md#template-versioning), history in
[`CHANGELOG.md`](CHANGELOG.md)). Each project records the version it follows
in `docs/docs-guide.md`.

1. Replace this folder with the new version (or re-run the installer).
2. Run `/living-docs audit`: it lists what changed since the project's version and
   what the project now misses.
3. Fix with `/living-docs init` (it completes existing pages, never rewrites them),
   then set the new version in `docs/docs-guide.md`.

A major version renames, moves or removes a core page or a mandatory section
and needs that migration. Minor and patch versions only add or reword.

## Tested with

| Agent       | Tested                                                        | Notes                                     |
| ----------- | ------------------------------------------------------------- | ----------------------------------------- |
| Cursor      | November 2026: `audit` and `init` on a TypeScript monorepo, `init` on a Java service, `audit` on a Next.js frontend | Skills and commands through symlinks |
| Claude Code | Not run yet                                                   | Same files through `.claude/` symlinks    |

## Where things live

| What                                        | File                                           |
| ------------------------------------------- | ---------------------------------------------- |
| Principles, procedures index, safety rules  | [`SKILL.md`](SKILL.md)                         |
| Every page, its tier, which page owns which fact | [`tree.md`](tree.md)                      |
| Modules and how they are detected           | [`modules.md`](modules.md)                     |
| `init`, `update`, `audit`                   | [`procedures/`](procedures)                    |
| One template per page                       | [`templates/`](templates) (`repo-root/` for root files) |
| Writing rules, code-to-doc map format       | [`rules/`](rules)                              |

## Repository-specific rules

Keep what only applies to one repository (its code-to-doc map, its site's
sidebar, stricter rules) in `docs/docs-guide.md` or in a separate skill in that
repository, named `project-docs`. This skill follows it when it exists and it
wins where it is stricter.
