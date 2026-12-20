---
title: Development workflow
description: How a change goes from a branch to production or a release, and what each step checks.
---

<!-- template
path: docs/getting-started/development-workflow.md
type: how-to
tier: core
readers: every developer; reviewers; an agent configured to follow the team's conventions
sources: branch protection, commit and branch conventions (agent rules, commit hooks), CI workflows, pull request template, dependency bot configuration
done when:
  - A developer can branch, commit, open a pull request and get it merged without asking anyone
  - Every check CI runs is listed with the local command that reproduces it
  - Rules that exist only as agent instructions are written here for humans too
-->

# Development workflow

<!-- For: a developer. Answers: what is the path of a change? One diagram from branch to release or deployment, then the sections. -->

```mermaid
flowchart LR
  branch[Branch] --> pr[Pull request] --> checks[CI checks] --> review[Review] --> merge[Merge] --> release[Deploy or release]
```

## Branches and commits

<!-- For: a developer. Answers: how do I name a branch and write a commit? Base branch, naming pattern, commit format, ticket references, rebase or merge policy. Examples. -->

## Coding standards

<!-- For: a developer and a reviewer. Answers: which code rules are enforced, and which are review conventions? Linters and formatters with their config file, then the conventions a linter cannot check (naming, folder layout, error handling). When the rules live in agent files (.cursor/rules, AGENTS.md, skills), link them here and summarise the ones every contributor must follow. -->

## Pull requests

<!-- For: an author and a reviewer. Answers: what makes a pull request ready, and what does the reviewer check? Size, template, reviewers (CODEOWNERS), approvals required, how review comments are resolved. -->

## Checks

<!-- For: an author whose CI is red. Answers: what does CI run and how do I run the same locally? Table: check, local command, where it runs, blocking or not. -->

| Check   | Local command | Runs in | Blocks merge |
| ------- | ------------- | ------- | ------------ |
| <check> | `<command>`   | <CI>    | Yes / No     |

## Documentation in the pull request

<!-- For: an author. Answers: what do I do about docs? The rule: update the pages of the code-to-doc map, or write "No documentation impact: <reason>". Link docs-guide.md. -->

## Dependencies

<!-- For: a developer adding or upgrading a dependency. Answers: how are dependencies added, and how do upgrades arrive? Rules for adding, the upgrade bot and its schedule, what is pinned and why, how security fixes arrive. -->

## Releasing

<!-- For: a developer whose change is merged. Answers: when and how does it reach users? Link operations/release.md. -->

## Translations

<!-- Module i18n only; delete otherwise. For: a developer adding user-facing text. Answers: how is a string added, translated, reviewed and shipped? Source language, files, who translates, review step, fallback when a translation is missing. -->
