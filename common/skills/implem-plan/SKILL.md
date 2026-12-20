---
name: implem-plan
description: Start the partial or full implementation of a categorized plan (e.g. /implem-plan feat 01). Run it with /implem-plan.
argument-hint: "<type> <XX> [step <M>] (e.g. feat 01, pr 08 step 2)"
disable-model-invocation: true
metadata:
  author: Gabriel Bénétoux
  version: "1.0.0"
---
# implem-plan

Usage: `/implem-plan`

When the user types `/implem-plan <type> <XX>` (e.g. `/implem-plan feat 01`, `/implem-plan tech 05`) or specifies a step like `/implem-plan <type> <XX> step #<M>` (or `step <M>`), you MUST execute the following workflow:

### 1. Identify Target
- Open `.plans/TODO.md`. It is created by `/create-plan`; if it does not exist, no plan has been created yet: tell the user to run `/create-plan` first.
- Find the plan matching `[<type> <XX>]` (e.g., `[feat 01]`, `[tech 05]`). If a step `#M` is specified, locate that specific step under this plan.
- Open and read the corresponding Implementation Plan file located in `.plans/<type>/.../plan.md` (linked in `.plans/TODO.md`).

### 2. Pre-requisite Check (Crucial)
- If the user requests to implement `step #M` (where M > 1):
  - Check the status of previous steps (e.g., `step #(M-1)`).
  - If a previous step is NOT marked as finished (`[x]`):
    - Determine if the previous step is a mandatory prerequisite. (Assume sequential steps are mandatory dependencies unless explicitly stated otherwise in the plan or TODO).
    - **If Mandatory:** You MUST REJECT the execution. Warn the user that the previous step is not finished and must be completed first.
    - **If Not Mandatory:** Warn the user that the previous step is not finished, and ASK for explicit confirmation before proceeding. DO NOT proceed without their approval.

### 3. Implementation
#### Skill routing

Resolve which skills apply from the routing configuration files, never from a hard-coded skill name:

1. Read the default `skill-routing.json` found next to the installed skills that ship it, then `.agents/skill-routing.json` of the repository if it exists (the repository's entries come first and replace a default entry with the same key; `"disabled": true` removes one). Take the entry whose `extensions` / `detect` match the files the step touches. Its `table` and every `extra` entry are the routing tables to apply.
2. Locate each skill by name (available-skills list, then `.agents/skills/<name>/`, `~/.cursor/skills/<name>/`, `~/.agents/skills/<name>/`). A missing skill is reported with its install command (`npx skills add ... --skill <name>`); never invent its rules.
3. Read each table's Agent Routing Table. A category is triggered when a path glob matches a file the step touches, or a content pattern appears in what the step adds or changes. Rules of triggered categories apply; an `extra` table's rule wins over the main table on the same line.
4. Load the rule files of the triggered categories (those already listed in the plan's "Skills & rules" section, plus any the step's files newly trigger) **before writing code**.
5. After coding, check the step's diff against those rules and fix every violation before reporting. Also check who else uses what the step changed (other callers of a class, other consumers of a configuration key, its scope) and that every new branch and exception path has a test that runs it.

- **Prefer a git worktree** to implement a plan: if the current checkout is dirty or not on the plan's branch, create a dedicated worktree and branch for the plan (`git worktree add -b <branch> ../<repo>-worktrees/<branch-slug> origin/<default-branch>`) and work there. NEVER `git stash` to free the working tree. Remove the worktree (`git worktree remove`) once the branch is merged.
- Implement the requested step(s) strictly according to the Implementation Plan and the project's code conventions (the project's `AGENTS.md` and any installed architecture, naming or testing skill).
- Every step ships with its tests; run lint and the relevant tests before reporting.
- If the user requested the full plan (`/implem-plan <type> <XX>`) without specifying a step:
  - Implement all unfinished steps sequentially.
  - Apply the Pre-requisite Check before starting each new step.

### 4. Verification and Completion
- **CRITICAL RULE:** If the user tells you "it's done" or "it's implemented" (e.g. "c'est bon c'est implémenté") and asks to mark a step as complete, you MUST ALWAYS VERIFY if it is actually true.
- Review the codebase, read the modified files, check for completeness against the step's objectives, and ensure no tasks or edge cases are missing.
- If the project has a technical debt register (`docs/quality/technical-debt.md`), check it : items the step pays off are moved to "Paid off", and any shortcut, workaround, deferred follow-up or new `TODO` introduced by the step has an item (`TODO(TD-xxx)` in the code). A step whose debt is not recorded is NOT finished. Without a register, skip this check.
- **If NOT 100% finished:** Refuse to update the status to finished. Tell the user exactly what is missing, incomplete, or incorrect.
- **If 100% finished:** Update `.plans/TODO.md` by checking the step's box (`- [x]`). Once all steps of a plan are completed (`[x]`), check the main plan's checkbox as well.
