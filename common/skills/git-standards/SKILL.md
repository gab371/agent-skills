---
name: git-standards
description: Git workflow and conventions. Use when creating branches, commits, merge requests or pull requests, or reviewing Git workflow. Triggers on git operations, branch naming, commit messages, MR/PR descriptions, PR creation.
metadata:
  author: Gabriel Bénétoux
  version: '1.0.0'
---

# Git Standards

Git workflow, commit conventions, and security best practices for all projects.

## When to Apply

Reference these guidelines when:

- Creating new branches
- Writing commit messages
- Creating merge requests
- Updating a branch with its base or resolving PR conflicts
- Reviewing Git workflow
- Setting up versioning and tags
- Creating pull requests on GitHub

## Branch Naming Convention

```
{type}/{TICKET}-{short-description}
```

`{TICKET}` is the Git issue number (`123`) or the Jira key (`ABC-123`) of the work. Without a ticket, drop it: `{type}/{short-description}`.

| Type | Usage |
| ---- | ----- |
| `feat/` | New features |
| `fix/` | Bug fixes |
| `hotfix/` | Urgent production fixes |
| `chore/` | Maintenance, dependencies, config |
| `refactor/` | Code refactoring |
| `docs/` | Documentation only |
| `test/` | Tests only |

**Examples:**
- `feat/123-composer-migration`
- `fix/ABC-456-login-error`
- `hotfix/789-ssl-certificate`

## Commit Message Format

```
{type}({TICKET}): {description}

[TICKET_URL]
```

| Type | Usage |
| ---- | ----- |
| `feat` | New feature |
| `fix` | Bug fix |
| `hotfix` | Urgent production fix |
| `chore` | Maintenance |
| `refactor` | Code refactoring |
| `docs` | Documentation |
| `test` | Tests |
| `style` | Formatting, no code change |
| `perf` | Performance improvement |

**Examples:**
- `feat(123): Migrate plugins to composer`
- `fix(ABC-456): Fix login validation error`

## Merge Request Workflow

- Always use Merge Requests (no direct push to main/master)
- Each MR is linked to its ticket (Git issue or Jira) when the work has one
- GitLab: first push command to create the MR automatically:
  ```bash
  git push -u origin $(git branch --show-current) -o merge_request.create
  ```

### Updating a branch with its base

Always prefer rebase. Merging the base into a feature branch is the exception,
allowed only between two review rounds, or on a branch shared with another dev.

Force-push is allowed **only before the first review is requested (so, before
opening the PR), or after the PR is approved**. During review, a force-push
breaks the reviewers' "changes since last review" view and hides which commit
answers which comment. Normally you should not have to update the branch
between two rounds.

| Moment | How to update the branch |
| ------ | ------------------------ |
| Before opening the PR, or after approval | `git rebase origin/<base>`, then `git push --force-with-lease` |
| Between two review rounds | Only if you must (conflicts, a fix you need from the base): `git merge origin/<base>` and a normal `git push` |
| Shared branch (another dev pushes to it) | `git merge origin/<base>` and a normal `git push`; never rebase or force-push |

```bash
git fetch origin <base>
git rebase origin/<base>
# resolve conflicts, then: git add <files> && git rebase --continue
git push --force-with-lease
```

- During a rebase the conflict sides are swapped: `HEAD` (top half) is the
  base branch, the bottom half is your commit being replayed.
- Use `--force-with-lease`, never plain `--force`.
- Add review fixes as new commits; do not amend or squash them until the PR is
  approved.

### MR Description Template

```markdown
## Why do you want to make those changes?

{Explain the purpose and goals of the changes}

## How did you make them?

{List the changes made}

## How to check them?

{Explain how to test/verify the changes}
```

### Creating the pull request (GitHub)

On a GitHub remote the GitLab push option above does not create anything. Push the branch, then open the PR against the repository's default branch (or the base the project uses) with `gh`:

```bash
git push -u origin $(git branch --show-current)
gh pr create --base <base> --title "{type}({TICKET}): {description}" --body-file <description.md>
```

- The title follows the commit message format.
- The body follows the MR description template above.
- Share the PR link with the user once it is created.

## Security Rules

- **NEVER** commit secrets, tokens, or credentials
- Always use environment variables for sensitive data
- Files to gitignore:
  - `.env.local`
  - `.env.*.local`
  - `credentials.json`
  - `*.pem`, `*.key`
- Run security scans (Semgrep, etc.) before merge

## Versioning

- Use semantic versioning: `vX.Y.Z`
  - **X** (Major): Breaking changes
  - **Y** (Minor): New features, backward compatible
  - **Z** (Patch): Bug fixes
- Bump version before creating release tags
- Keep `CHANGELOG.md` up to date

## CHANGELOG Format

Follow [Keep a Changelog](https://keepachangelog.com/) format:

```markdown
# Changelog

All notable changes to this project will be documented in this file.

## [Unreleased]

## [1.1.0] - 2026-02-27

### Added
- New feature X

### Changed
- Updated feature Y

### Fixed
- Bug fix Z

### Removed
- Deprecated feature W

### Security
- Security fix A

## [1.0.0] - 2026-01-15

### Added
- Initial release
```

### Change Types

| Type | Description |
| ---- | ----------- |
| `Added` | New features |
| `Changed` | Changes in existing functionality |
| `Deprecated` | Soon-to-be removed features |
| `Removed` | Removed features |
| `Fixed` | Bug fixes |
| `Security` | Security vulnerabilities |

### Guidelines

- Keep an `[Unreleased]` section at the top for upcoming changes
- Date format: `YYYY-MM-DD`
- List most recent version first
- Link versions to Git tags/compare URLs when possible

## Tag Format

```
v{MAJOR}.{MINOR}.{PATCH}
```

**Examples:**
- `v1.0.0` - Initial release
- `v1.1.0` - New feature added
- `v1.1.1` - Bug fix
