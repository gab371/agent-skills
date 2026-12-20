---
name: worktree
description: Work in an isolated git worktree instead of stashing or switching branches. Use when you need to start a feature or plan, review or fix another branch, run a hotfix, or do anything that would otherwise require `git stash` or `git checkout` with uncommitted work. Triggers on "worktree", "stash", "work on another branch in parallel", "isolate this work".
metadata:
  author: Gabriel Bénétoux
  version: "1.0.0"
---
# worktree

Prefer a git worktree over `git stash` or `git checkout` when the current working tree is dirty or you need a second branch at the same time. A worktree is a second checkout of the same repository in its own folder: no stash to forget, no conflicts when popping, no lost context.

## Rules

- NEVER `git stash` to free the working tree. Create a worktree instead.
- NEVER switch branch in the main checkout while it has uncommitted work.
- One worktree per branch. A branch cannot be checked out in two worktrees at once.
- Keep worktrees outside the repo folder, next to it: `../<repo>-worktrees/<branch-slug>` (slug = branch name with `/` replaced by `-`).
- Follow the project's branch naming convention if there is one.

## Create

```bash
repo=$(basename "$(git rev-parse --show-toplevel)")
slug=<branch-name-with-slashes-replaced-by-dashes>
git fetch origin
# new branch from the up-to-date default branch
git worktree add -b <branch> "../$repo-worktrees/$slug" origin/<default-branch>
# or an existing branch (local or remote)
git worktree add "../$repo-worktrees/$slug" <branch>
```

Then work from that folder (`cd` into it, or use absolute paths). If the agent supports it, use its worktree tool (e.g. Claude Code `EnterWorktree`) rather than raw commands.

Setup in the new folder: untracked files are not copied. Reinstall dependencies and copy local config that is git-ignored (`.env`, `.agents/*.json`, IDE settings) only if the task needs it.

## Move uncommitted work out of the way

If you already have uncommitted changes that belong to the task, do not stash them:
1. Create the worktree on the branch the work belongs to.
2. Commit the work on the current branch as a WIP commit (`git commit -m "wip: ..."`), or ask the user what to do with it. Never discard it.

## Finish

1. Commit and push from the worktree branch; open the PR/MR.
2. Back in the main checkout, once the branch is merged or abandoned:
```bash
git worktree remove ../<repo>-worktrees/<slug>   # refuses if dirty; do not force without asking
git branch -d <branch>                           # only if merged
git worktree prune
```

List existing ones with `git worktree list`; reuse one before creating another.
