# CI Code Review Skill

`code-review` for CI pipelines (GitHub Actions, GitLab CI…): the **same engine**, run non-interactively, with the inline
comments written as JSON and a gate on blocker findings. Keep it aligned with `code-review`.

## What is shared with `code-review`

- diff snapshot and effective-line measure (`scripts/prepare_review.py`, moved code excluded), review **tiers**
  (`light` / `standard` / `full`) and depth (`full` / `focused`)
- language routing configured in `skill-routing.json` (default: React; a repository
  adds its own in `.agents/skill-routing.json`, which configures both skills), with the check that the skills a table
  needs are installed and a report of what was skipped when one is not
- context brief (`context.md`), one agent per triggered group, tool budget, hard gates, comment style, synthesis
- model tiers resolved from the project's `.agents/models.json` (created from the skill's template by
  `scripts/init_models.py` when missing; the project owns it)

## What is specific to CI

| | `code-review` | `ci-code-review` |
|---|---|---|
| User interaction | announces, can be overridden | never prompts; tier and depth from the arguments |
| Output directory | `.review/pr-<N>_round-<R>/` | `/tmp/review/` (clean workspace, no rounds) |
| Inline comments | `*-review.md`, published by `/publish-review` | `*-review.md` **and** `{group}-comments.json` per agent, merged into `comments.json` by `publish-comments.sh` |
| End of run | proposes `/publish-review` | gate result in `summary.md`; exit code 1 on 🔴 blockers |

### Why one comments file per agent

Agents run in parallel. A single shared `comments.json` that every agent reads, extends and writes back loses
comments: two agents read the same version and the last write wins. Here each agent writes **only** its own
`{group}-comments.json`, once. `scripts/publish-comments.sh` (bash + jq, no model) is the only writer of `comments.json`:
it validates the structure, the `path` (must be a changed file) and removes exact duplicates, moves a comment that is not
on a changed line into the summary, and reports anything lost in `summary.md`. Synthesis corrections (rewrites,
downgrades, dropped findings) are mirrored in the per-agent JSON, since that is what gets merged and posted.

## Publishing

```
bash scripts/publish-comments.sh --dir /tmp/review --pr <N> [--repo owner/name] [--sha HEAD_SHA] [--hostname host] [--dry-run]
```

Merges, posts `summary.md` + the inline comments as one review (GitHub: one `reviews` call, `COMMENT`; GitLab: one
discussion per comment + a note), skips a revision already reviewed, and exits 1 on a 🔴 blocker. Needs `jq`, and `gh` or
`curl` + `GITLAB_TOKEN`. Iago agents have no Bash: the pipeline runs this script in an `exec` node (see *Running in Iago*
in `SKILL.md`).

## Usage

```bash
claude-code --skill ci-code-review --pr $PR_NUMBER
claude-code --skill ci-code-review -- src/
```

### GitHub Actions

```yaml
- name: AI Code Review
  run: claude-code --skill ci-code-review --pr ${{ github.event.pull_request.number }}
```

### GitLab CI

```yaml
ai-review:
  script:
    - claude-code --skill ci-code-review --pr $CI_MERGE_REQUEST_IID
```

## Output

In `/tmp/review/`: `summary.md` (counts, corrections, gate result, recommendations), `{group}-review.md` (posted as one
PR comment each), `comments.json` (inline comments: `path`, `line`, `side`, `body`; built by `publish-comments.sh`), plus `stats.md`, `context.md` and
`snapshot/`.

Exit code 1 if any 🔴 blocker is detected.

## Severity Levels

| Level | Icon | CI Impact |
|-------|------|-----------|
| blocker | 🔴 | Fails the CI check |
| critical | 🟠 | Warning, recommended to fix before merge |
| major | 🟡 | Suggestion for improvement |
| minor | 🔵 | Style/cosmetic suggestion |
| info | ⚪ | Informational note |
