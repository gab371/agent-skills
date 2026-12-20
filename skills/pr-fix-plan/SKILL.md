---
name: pr-fix-plan
description: Triage a PR's review comments, plan the pertinent ones, and draft replies for the rest. Run it with /pr-fix-plan.
argument-hint: "<PR number>"
disable-model-invocation: true
metadata:
  author: Gabriel Bénétoux
  version: "1.0.0"
---
# pr-fix-plan

Usage: `/pr-fix-plan <PR number>`

Triage the review comments of PR `$ARGUMENTS`: plan the pertinent ones as a `pr` plan, and draft a reply for every comment. Propose only: no code change, no comment posted on the PR.

### 1. Fetch the PR and every comment

Use `gh` (the GitHub MCP server can be unreliable). Take the host and the repo from the `origin` remote, so it works on github.com and on GitHub Enterprise:

```bash
URL=$(git remote get-url origin)
H=$(echo "$URL" | sed -E 's#^(git@|https?://)([^:/]+)[:/].*#\2#')
R=repos/$(echo "$URL" | sed -E 's#^.*[:/]([^/]+/[^/]+)$#\1#; s#\.git$##')
gh pr view $ARGUMENTS --json title,headRefName,baseRefName,state,url,body
gh api --hostname $H $R/pulls/$ARGUMENTS/comments --paginate --jq '.[] | {id, user: .user.login, path, line, original_line, in_reply_to_id, created_at, body}'
gh api --hostname $H $R/pulls/$ARGUMENTS/reviews --jq '.[] | {id, user: .user.login, state, submitted_at, body}'
gh api --hostname $H $R/issues/$ARGUMENTS/comments --jq '.[] | {user: .user.login, created_at, body}'
```

If `$ARGUMENTS` is empty, use the PR of the current branch (`gh pr view --json number`).

### 2. Skip what is already handled

- Read `.plans/TODO.md` and every `.plans/pr/*pr<N>*` plan and its `resources/review.md`. A comment already covered there is not planned again.
- A comment with a reply (`in_reply_to_id`) from the PR author is answered. Check whether that reply makes an existing plan out of date, and flag it if so.
- `line: null` means the comment is outdated. Check the current code before judging it.

### 3. Judge each remaining comment against the code

Read the code at `path` / `line` on the current branch (not only the diff hunk) and classify:

- **Pertinent**: the defect is real in the current code, or the change is a real improvement. Goes in the plan.
- **Not pertinent**: based on a wrong premise (check it: dependency, type, runtime value), out of scope (→ separate Git issue or Jira ticket), or blocked by a decision. Gets a reasoned reply, no plan step.

Check the reviewer's snippets too: flag one that won't type-check or doesn't do what it claims, as an Open Question in the plan.

### 4. Create the plan (`/create-plan` workflow, category `pr`)

Follow the `/create-plan` workflow with the category forced to `pr`. If `.plans/` or `.plans/TODO.md` do not exist, create them as `/create-plan` does:

- Number after the highest `[pr XX]` in `.plans/TODO.md`. Slug: `XX_pr<N>-review-<topic>`, e.g. `03_pr81-review-round-2`.
- `plan.md` header: one-line summary, then **PR** link and **Ticket** link, Git issue or Jira (key or number from the PR title/branch), omitted when there is none.
- Resolve the skills the fix steps trigger (the `/create-plan` step 3b routing) and list them in the plan's "Skills & rules" section. A fix is checked against them like any new code: a fix that only satisfies the comment text is not finished.
- Group related comments into steps by area (registry, schema, wording, docs…). Each step lists the files, the tests to add, and the reviewer's suggested wording when they gave one.
- Last step: the project's build, test, lint and format commands (see `CLAUDE.md` / `AGENTS.md` / `package.json`), then reply on the PR with `resources/review.md`.
- Add the plan to `## PR fixes (pr)` in `.plans/TODO.md`.

### 5. Draft the replies in `resources/review.md`

One reply per comment, pertinent or not:

- Pertinent: `Done: <what changed>.` (they're posted after implementation).
- Not pertinent: the reason as a fact about the code, then what we do instead (e.g. separate ticket).
- Style: problem → answer, 1–2 sentences, no history, no reassurance, never narrate what you tried.
- List the comments from earlier rounds that still have no reply on the PR.

### 6. Report

If the project uses Prettier, run `npx prettier --write .plans/TODO.md .plans/pr/<XX_slug>`. Then report to the user:

- the plan id, path and its steps (one line each);
- the non-pertinent comments, each with its draft reply, ready to paste;
- the existing plans the replies make out of date;
- `/implem-plan pr XX` to start.
