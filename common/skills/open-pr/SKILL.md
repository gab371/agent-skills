---
name: open-pr
description: Push the current branch and open a pull request (GitHub) or merge request (GitLab) against the right base branch, following common git conventions. Works on any host and any base branch (main, develop, ...). Use when asked to "open a PR", "open an MR", "create the pull request", "push and open the PR/MR".
argument-hint: "[base branch] [--yes] (base default: detected; --yes publishes without asking to confirm)"
disable-model-invocation: true
metadata:
  author: Gabriel Bénétoux
  version: "2.1.0"
---

# Open a PR / MR

Push the current branch and open the review request. The branch name, the title and the description template below are the default git conventions; the project's
`AGENTS.md` / `CONTRIBUTING` wins where it differs. PR (GitHub) and MR (GitLab) are the same thing here: use the word of the host.

Publishing is outward-facing: run it only when the user asked for it, and only after they approved the title and the body (step 4).

Arguments, in any order:
- `<base branch>`: the target branch (step 2).
- `--yes` (also `-y`, `yes`, `auto`): the user allows publishing without the confirmation of step 4. It skips only that wait: every check of steps 1 to 3 still applies, and any stop there still stops.

## 1. Detect the host and the CLI

- `git remote get-url origin` gives the host.
  - host with `github` → **GitHub**, CLI `gh`.
  - host with `gitlab` → **GitLab**, CLI `glab`.
  - Anything else: look at which CLI is installed and logged in (`gh auth status`, `glab auth status`). If it is still unclear, ask the user.
- For a self-hosted or enterprise host, pass the host to the CLI (`gh --hostname <host>` for `gh api`, `GH_HOST` / `GITLAB_HOST` otherwise).
- If the CLI is missing or not logged in, stop and say which one. Never fall back to another host or to a raw API call with a token.

## 2. Find the base branch

In this order:
1. The base branch argument the user gave.
2. A base named by the project (`CLAUDE.md`, `AGENTS.md`, `CONTRIBUTING`, a branch-protection note).
3. `develop` if it exists on the remote (`git ls-remote --heads origin develop`), else the default branch of the remote (`git symbolic-ref --short refs/remotes/origin/HEAD`, else `git remote show origin`).

The base is shown in step 4: the user can change it there (with `--yes`, it is only shown in the report).

## 3. Check the branch

- `git status`, `git branch --show-current`, `git log <base>..HEAD --oneline` (fetch the base first).
- Stop and tell the user if the branch is the base branch, has no commit ahead of it, or has uncommitted changes that belong in the request. Ask before committing anything. Never push to the base branch.
- Branch name: `{type}/{TICKET}-{short-description}`, `{TICKET}` being a Git issue number (`123`) or a Jira key (`ABC-123`). If the project does not use tickets in branch names, do not invent one: say it and continue.

## 4. Write the title and the description, then confirm

- Title: `{type}({TICKET}): {description}`, same format as the commit messages of the project. Without a ticket, `{type}: {description}`.
- Body: this template, written from the diff (`git diff <base>...HEAD`) and the commits. Add the link to the Git issue or Jira ticket when there is one, and any section the project's `AGENTS.md` / PR template requires.
  ```markdown
  ## Why do you want to make those changes?
  {purpose, link to the Git issue or Jira ticket}

  ## How did you make them?
  {main changes}

  ## How to check them?
  {how to test or verify}
  ```
- No AI attribution line, whatever the host or the global settings say.
- Save the body to a temporary file outside the repo.
- Without `--yes`: show the host, the base, the title and the body, and wait for an explicit go.
- With `--yes`: go straight to step 5, and show the title and the body in the report. If something is unsure (base guessed with no clear rule, no commit convention to follow, ticket unclear), ask anyway.

## 5. Publish

Check `git rev-parse --abbrev-ref @{u}` first: the upstream must be the branch itself, not the base.

```bash
git push -u origin "$(git branch --show-current)"
```

Then, depending on the host:

```bash
# GitHub
gh pr create --base <base> --title "<title>" --body-file <body file>

# GitLab
glab mr create --target-branch <base> --title "<title>" --description "$(cat <body file>)" --yes
```

If a request already exists for the branch (`gh pr list --head <branch>` / `glab mr list --source-branch <branch>`), do not open a second one: the push has updated it. Tell the user, and only edit its description if they ask. Never replace a description with an empty text: read it back first, and stop if the read failed.

## 6. Report

Give the user the link of the PR / MR, the base branch, and whether it is new or an existing one that was updated. With `--yes`, also give the title and the body that were published.
