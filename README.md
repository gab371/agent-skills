# agent-skills

Personal, vendor-neutral agent skills (Claude Code, Cursor, and others reading `SKILL.md`).

| Skill | What it does |
|---|---|
| `create-plan` / `implem-plan` | Categorized plans in `.plans/`, then step-by-step implementation |
| `pr-fix-plan` | Triage a PR's review comments into a fix plan |
| `code-review` / `ci-code-review` / `publish-review` | Multi-agent review, CI variant, publish on the PR |
| `ticket-review-done` | Comment and reassign the ticket (Git issue or Jira) after a review |
| `open-pr` / `git-standards` / `worktree` | Git workflow |
| `bug-hunt` | Find or reproduce bugs |
| `testing-strategy` | What to test at which level |
| `living-docs` | Keep documentation true to the code |
| `update-libraries` / `update-dependencies` | npm / Maven updates |
| `zod-v4` | Zod v4 patterns |

Tickets are a Git issue (`123`) or a Jira key (`ABC-123`), always optional.

Install: copy or symlink the folders of `skills/` into `~/.claude/skills/` (or `.claude/skills/` of a project).
