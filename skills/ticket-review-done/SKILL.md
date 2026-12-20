---
name: ticket-review-done
description: After a PR review has been published on the PR, update the linked ticket (Git issue or Jira) - add a "review done" comment with a clickable link to the review, then reassign the ticket to the PR author without changing its status. With the `approve` option, first approve the PR and comment "Approved" instead. Use when the user says "comment the ticket", "update the ticket", "review done on the ticket", "approve and update the ticket", or types /ticket-review-done.
argument-hint: "<pr-number> [ticket] [approve]"
disable-model-invocation: true
metadata:
  author: Gabriel Bénétoux
  version: "1.0.0"
---

# Ticket: review done

Run only after the review is published on the PR. Outward-facing: only run when the user asked.

## Options

- `approve` (only when the user asked for it in this invocation): approve the PR first, then comment "Approved" instead of "review done". Steps below say where it differs. Never approve on your own initiative.

## Inputs

- PR number (argument). Ticket: argument, else parsed from the PR title/branch or description (e.g. `chore/ABC-123-update` → Jira `ABC-123`; `fix/123-login` or `Closes #123` → Git issue `123`). No ticket found: ask, or stop if the user has none.
- Tracker: a key like `ABC-123` → **Jira**; a number or `#123` → **Git issue** on the PR's repository (GitHub `gh`, GitLab `glab`, by the remote host).
- Review URL: the `html_url` returned by the publish step. If not in the conversation, take the latest review by the user: `gh api repos/<owner>/<repo>/pulls/<N>/reviews --jq '.[-1].html_url'` (add `--hostname <host>` for GitHub Enterprise).

## 0. Approve (only with `approve`)

`gh pr review <N> --approve --body "Approved"` (run it in the repo). Then take the URL of that approval review with the `gh api` command above; it is the Review URL for step 1. No AI attribution.

## 1. Comment

The link MUST be a Markdown link, never a bare URL:

```
review done [PR <N> review](<review_url>)
```

With `approve`, the body is `Approved [PR <N> review](<approval_review_url>)` instead. Never add AI attribution.

- **Git issue**: `gh issue comment <issue> --body "<body>"` (GitLab: `glab issue note <issue> -m "<body>"`).
- **Jira**: the Jira comment tool of the connected Atlassian MCP server (e.g. `jira_add_comment`), body in Markdown. If no Jira tool is connected, say so and give the comment text to paste.

## 2. Reassign

Developer = PR author: `gh pr view <N> --json author -q .author.login`.

- **Git issue**: `gh issue edit <issue> --add-assignee <login>` (GitLab: `glab issue update <issue> --assignee <login>`). Never close the issue or change its labels.
- **Jira**: match the Jira user by display name from the ticket's changelog (previous assignees) or the MCP user-search tool with the issue key. Several matches → take the one that appears in the ticket's assignee history or comments; if still ambiguous, ask. Then assign with the MCP assign tool. Never transition the status.

## 3. Report

One line: (PR approved,) comment added, new assignee, status unchanged.
