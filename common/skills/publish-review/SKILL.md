---
name: publish-review
description: Publish a code review result (the files under .review/pr-<N>_round-<R>/) on the PR as one review, with the summary as the global comment and one inline comment per finding. Run it with /publish-review.
argument-hint: "<PR number> [level] [round] (level: blocker|critical|major|minor|info, default info = everything; round default: latest)"
disable-model-invocation: true
metadata:
  author: Gabriel Bénétoux
  version: "1.0.0"
---
# publish-review

Usage: `/publish-review`

When the user types `/publish-review <PR> [level] [round]`, publish the review already produced by the code review (`/code-review`) in `.review/pr-<PR>_round-<R>/` (the highest round unless one is given). Never re-run the review. Publishing is outward-facing: only run this when the user typed the command.

`level` is the lowest severity to publish, that level and everything above it: `blocker` (🔴 only), `critical` (🔴🟠), `major` (🔴🟠🟡), `minor` (🔴🟠🟡🔵), `info` (all, the default). The round is the only numeric argument, so the order of `level` and `round` does not matter. An unknown level: stop and list the valid ones.

### 1. Read the inputs

- `summary.md` and every `*-review.md` in the round directory, and `stats.md` / `context.md` for the revision and tier.
- Resolve the host and repo from `git remote get-url origin`. For GitHub Enterprise, pass `--hostname <host>` to every `gh api` call, otherwise it answers 404.
- The commit to review is the full revision SHA from `context.md`.

### 2. Global comment (review `body`)

In English, exactly this shape, nothing else above the table:

```
_PR <N> — "<PR title>" · round <R> · revision `<short SHA>` vs `<base>`_
_Tier: <tier> · Depth: <full | focused>_

## Review summary

<one or two sentences: merge decision, what held up (e.g. tests run, generator sound), what the findings are about>

| 🔴 | 🟠 | 🟡 | 🔵 | ⚪ |
|---|---|---|---|---|
| N | N | N | N | N |

**Major** (one section per severity present, blockers first)
- `file:line`: problem, then fix, one line each.

Details inline.
```

- The table keeps the counts of every severity. When `level` is not `info`, add one line under it: `Published: <level> and above. N lower findings stay in the local review.`
- The severity sections (**Major**, ...) list only the published levels.
- Previous round, if any: one line per item (FIXED / STILL OPEN).
- The title comes from `gh pr view <N> --json title`; the short SHA is the first 7 characters.
- No AI attribution, no plan or ticket ids from `.plans`.

### 3. Inline comments

- One comment per finding at or above `level` in the review files (findings below it are not published), `path` and `line` taken from the finding, `side: RIGHT`, on the line of the head revision.
- Format: `<icon> **<severity>** · <category>`, blank line, then the problem and the fix. Short, explicit, no story, no reviewer experiment narrated.
- A finding whose line is not in the PR diff (the API rejects it) goes in the comment of the finding it relates to as `Also: path:line`, or in the global comment if it has none.
- Comments are in English even if the chat is in French.

### 4. Publish

- Build the JSON in `/tmp/review<N>.json`: `commit_id`, `event: "COMMENT"`, `body`, `comments[]`.
- `gh api [--hostname <host>] repos/<owner>/<repo>/pulls/<N>/reviews --method POST --input /tmp/review<N>.json --jq '.html_url,.state'`
- Use `COMMENT` only. Never `APPROVE` or `REQUEST_CHANGES` unless the user asks.
- Report the review URL, the level used and the number of inline comments. If the call fails, show the error and stop; do not retry with a different event.
