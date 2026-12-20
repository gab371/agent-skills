---
name: ci-code-review
description: CI-optimized automated code review. Same multi-agent engine as code-review (diff snapshot, tiers, routing per language, context brief, hard gates), but non-interactive, writing inline comments as JSON and gating the merge on blocker findings. Use in CI pipelines to review PRs and post inline comments. Triggers on "ci review", "pipeline review", or CI-driven PR review workflows.
compatibility: Designed for CI runners. Requires git and python3 (scripts/); gh for GitHub or glab for GitLab.
argument-hint: "<pr-number | files> [light|standard|full] [focused]"
metadata:
  author: Gabriel Bénétoux
  version: "2.2.0"
---

# CI Code Review Skill

Perform a multi-agent code review sized to the change, **non-interactively, in a CI pipeline**. This skill is `code-review` with four differences, all listed in *CI differences* at the end: nothing prompts the user, output goes to `/tmp/review/`, every agent also writes its inline comments as JSON (merged into `comments.json` by `scripts/publish-comments.sh`, never by a model), and the run ends with a **gate result** (non-zero exit on blockers). The language's routing table (configured in `skill-routing.json`) defines review **groups**; each group is launched only when the diff contains something for it to review, and the number of groups launched is capped by a **tier** derived from the diff size. Results are synthesized into a unified report.

The deliverable is a set of **inline PR comments** (`comments.json`, plus one readable `*-review.md` per group), the kind a human leaves in GitHub or GitLab: professional, short, explicit, actionable on their own. It is not an audit report, not an essay, and not a file-by-file walkthrough. Every agent must follow the comment style in Step 4 — enforce it when you synthesize.

**Cost model — read this before launching anything.** Rule files are small (all of them together fit in a few thousand tokens); what costs money is the number of agents, because each one re-reads the diff, re-runs `git show`, and reasons from scratch. A 9-agent review of a 150-line bug fix has been measured at ~660k tokens, with four agents reporting the same defect and two reporting nothing. A 4-agent review of a 2,500-line PR that was one-third moved code cost ~425k tokens, and one agent spent 105 tool calls finding six one-line nits. Fewer, better-briefed agents beat many narrow ones. Every step below exists to launch fewer agents and to hand each one the facts it needs so its findings do not have to be re-verified.

---

## Step 1: Resolve Files to Review

1. If files/patterns were provided as arguments, use those.

2. **Detect the git host.** In GitLab CI, `CI_MERGE_REQUEST_IID` and `CI_MERGE_REQUEST_TARGET_BRANCH_NAME` are set (**GitLab**, `glab`, "MR"); in GitHub Actions, `GITHUB_ACTIONS` and the PR number from the event (**GitHub**, `gh`, "PR"). Otherwise use the remote URL: `git remote get-url origin 2>&1` (contains `github` / `gitlab`).

3. **Review output directory:** `{REVIEW_DIR}` = `/tmp/review/` (create it), or the directory the job gives you (see *Running in Iago*). A CI job starts from a clean workspace, so there are no rounds and no previous round.

4. If a PR/MR number was provided (argument or CI variable), resolve its changed files:

   ```
   # GitHub
   gh pr view PR_NUMBER --json title,state,files,headRefName,baseRefName 2>&1
   gh pr diff PR_NUMBER --name-only 2>&1
   # GitLab
   glab mr view MR_NUMBER 2>&1
   glab mr diff MR_NUMBER --name-only 2>&1
   ```

   **Fallback — if the CLI is not installed**, fetch the head ref with git and diff it against the merge-base with the target branch:
   ```
   # GitHub
   git fetch origin pull/ID/head:pr-ID && git diff --name-only origin/<target>...pr-ID
   # GitLab
   git fetch origin merge-requests/ID/head:mr-ID && git diff --name-only origin/<target>...mr-ID
   ```

5. Otherwise (no PR/MR number) run `git diff --name-only origin/<target>...HEAD`, where `<target>` is `$CI_MERGE_REQUEST_TARGET_BRANCH_NAME`, the PR base branch, or the default branch.

6. Skip all modification in `.agents` | `.claude` | `.cursor` | `.kilocode` | `.clinerules` | `.github/prompts` | `.review*` folders. If no file is left, write `No files to review.` to `{REVIEW_DIR}/summary.md` and finish with a **passed** gate.

7. **Pin the revision the agents must read.** The CI checkout may be a merge commit or a different ref than the PR head, and an agent that reads local paths then reviews the wrong code. Resolve the head SHA once and pass it to every agent:
   ```
   # GitHub
   git fetch origin pull/PR_NUMBER/head && git rev-parse FETCH_HEAD
   # GitLab
   git fetch origin merge-requests/MR_NUMBER/head && git rev-parse FETCH_HEAD
   ```
   Carry the SHA into `{REVISION}`. Also fetch the base branch (`git fetch origin <baseRefName>`) and carry `origin/<baseRefName>` into `{BASE_REVISION}`. With no PR/MR number, `{REVISION}` is the literal `WORKING_TREE` and `{BASE_REVISION}` is `HEAD`.

8. **Measure and snapshot the diff in one command.** From the repository under review, run the script shipped with this skill (`{THIS_SKILL_DIR}` = the folder holding this `SKILL.md`):
   ```
   python3 {THIS_SKILL_DIR}/scripts/prepare_review.py --base {BASE_REVISION} --rev {REVISION} --out {REVIEW_DIR} -- <files>
   ```
   It diffs against the **merge-base** (`{BASE_REVISION}...{REVISION}`, three dots — a two-dot diff against a base branch that moved on also shows the base's own new commits, reversed) and writes:
   - `{REVIEW_DIR}/stats.md` — files (main / test), raw lines, **moved lines** (deleted in one place and re-added in another: extracted classes, split modules), **effective lines**, and the list of **mostly moved files**. Effective lines exclude moved lines, blank lines, braces and imports, and count test lines at half weight.
   - `{REVIEW_DIR}/snapshot/<path>` — every changed file at `{REVISION}`, and `snapshot/<path>.diff` — its diff with 3 lines of context.

   Agents read these files instead of running `git show` / `git diff` themselves. Raw line counts are not used for anything: a 2,500-line PR that splits a module and extracts a service can have under 700 effective lines.

---

## Step 1b: Resolve the Review Depth

Two depths exist. They change **how many** findings are reported — never how each comment is written. The comment style of Step 4 applies identically to both.

| Depth | Trigger | Behaviour |
|-------|---------|-----------|
| **full** (default) | anything else | Report every real finding, ordered by severity within each file. Nitpicks (🔵 minor, ⚪ info) are welcome as long as each one stays a single line. |
| **focused** | the arguments contain `focused`, `top10`, `blockers only`, `quick`, or similar | Maximum 10 findings per agent, highest severity first. Drop 🔵 minor and ⚪ info entirely unless the finding would change the merge decision. |

Carry the resolved depth into `{DEPTH_RULE}` in Step 3.

---

## Step 1c: Resolve the Review Tier

The tier caps **how many agents** may launch. It is chosen from the **effective lines** and file counts in `stats.md` (Step 1.8), and the arguments can override it with a word (`light`, `standard`, `full`). "Main files" below means production (non-test) files that are not in the mostly-moved list.

| Tier | Auto-selected when | Agents allowed |
|------|--------------------|----------------|
| **light** | ≤ 150 effective lines **and** ≤ 6 main files, or the diff is test-only | 1 agent: the highest-priority triggered group absorbs the rules of every other triggered group |
| **standard** (default) | anything between | Up to 3 agents: the triggered groups, highest priority first; any triggered group beyond the third is absorbed by the third |
| **full** | > 800 effective lines, or > 20 main files, or the arguments say `full` / `complete` | Every triggered group launches |

"Absorbed" means: the absorbing agent receives the absorbed group's rule files and its category names, and reports under its own file. Nothing is dropped — it is reviewed by one agent instead of several.

**Announce** the resolved file list, revision (and whether it differs from local `HEAD`), depth, tier, and the groups that will launch versus the groups skipped and why, before proceeding: print it to the job log and keep it for the header of `summary.md`. Never wait for an answer. Example:

```
PR 140 · df0686d2 (== local HEAD) · base origin/develop · routing: java
11 files (5 main, 6 test), 143 raw / 0 moved / 98 effective lines → tier: light (override with the argument "standard" / "full")
Depth: full (argument "focused" for a top-10, blockers-first pass)
Launching: Correctness & Tests (absorbing every other triggered group)
Skipped: none
```

Another example, a 400-line feature touching handlers and tests but no config or logging:

```
Launching: Correctness & Tests · Architecture & Schemas · UI & Widgets
Skipped: Logging & PII — no logger call or observability file in the diff
```

---

## Step 2: Detect Language & Load the Routing Table

The engine in this file is language-agnostic. Which table reviews which language is **configuration**, in `skill-routing.json`, never in this file.

1. **Load the configuration.** Read `.agents/skill-routing.json` of the repository if it exists, and `{THIS_SKILL_DIR}/skill-routing.json` (the default). Merge them: the repository's entries are tried first and replace a default entry with the same key; `"disabled": true` removes a default entry. Each entry under `languages` has:

   | Key | Meaning |
   |-----|---------|
   | `extensions` | File extensions the entry reviews |
   | `detect` | Optional extra condition, e.g. `{ "dependency": "@nestjs/core" }` (the nearest `package.json` / `pom.xml` / `build.gradle` depends on it) and `"exclude"` (kinds of packages to leave out) |
   | `table` | Where the Agent Routing Table is: `{ "skill": "<name>" }` (a skill that holds it, with its Groups, Escalation and Ownership notes; rule paths are relative to that skill's folder) or `{ "file": "<path>", "rulesBase": "repo" }` (a Markdown file of the repository holding the same content; rule paths relative to the repository root unless `rulesBase` is `skill:<name>`) |
   | `requires` | Optional list of other skill names the table's rules need |
   | `skills` | Optional list of skill names that have **no** routing table (e.g. the React skills). Used instead of `table`: each listed skill becomes one review group, always triggered when a file matches `extensions`, whose rules are the skill's `SKILL.md` and its `rules/` files |
   | `extra` | Optional list of additional routing tables, `[{ "skill": "<name>" }]` (same shape as `table`), reviewed together with the main table. Used for repository- or company-specific rules (e.g. a team rulebook) on top of the language rules |

   Example of a repository entry, `.agents/skill-routing.json`:
   ```json
   {
     "languages": {
       "typescript": {
         "extensions": [".ts", ".tsx", ".js", ".jsx"],
         "table": { "file": ".agents/code-review/typescript.md", "rulesBase": "repo" }
       }
     }
   }
   ```

2. **Pick the entry.** Take the primary language from the extensions of the changed production files; the first entry (repository's first) whose `extensions` and `detect` match is used. If the diff spans several languages (e.g. a NestJS API and its React UI), resolve each separately and prefix each group with the language (`Java · Correctness & Tests`); the tier cap of Step 1c applies to the total number of agents. No entry matches → step 6.

3. **Check that everything the entry needs is installed — before launching anything.** Collect the skill names it refers to: `table.skill`, `skills[]`, `requires`, every `extra[].skill`, and every `../<skill>/…` in the table's rule paths. Locate each by name, never by a hard-coded path: the path from your available-skills list, otherwise the project `.agents/skills/<name>/`, then `~/.cursor/skills/<name>/`, then `~/.agents/skills/<name>/`; the repository's `skills-lock.json` tells you what *should* be installed. Then:
   - the table's own skill or file is missing → treat as "no entry" (step 6);
   - a rule's skill is missing → drop the categories that need it, and list them under "Skipped" in the announcement with the fix (`npx skills add … --skill <name>`).
   Never fail silently and never invent the missing rules.

4. Open the table (from the skill or the file). Always hand agents **absolute** rule paths, since a skill may live outside the repository under review.

5. Read the **Agent Routing Table**, with columns `Priority | Category | Impact | Rules | Agent | Model | Group | Triggers`.
   - `Group` is the review group the category belongs to. Several categories share a group; **one agent is launched per group**, never per category.
   - `Triggers` is a list of path globs and content patterns. A category is **triggered** when at least one changed file matches a glob, or its diff (`{REVIEW_DIR}/snapshot/<path>.diff`) contains one of the patterns. A category whose `Triggers` cell is `always` is triggered whenever any production (non-test) file changed.
   - Files in the **mostly moved** list of `stats.md` never trigger a category on their own.
   - A group is triggered when at least one of its categories is triggered. Its model tier is the highest tier among its triggered categories (`high` > `medium` > `low` = `fast`), raised by the routing file's **Escalation** note if it has one.
   - Record per group the **files that triggered it** (always-triggered categories: every changed file not in the mostly-moved list; mostly-moved files go only to the priority-1 group, which checks the move preserved behaviour) and its **Reads** mode from the Groups table (`full files` when the column is absent). These become `{FILE_LIST}` and `{READ_MODE}` in Step 3 — an agent never receives files none of its triggers matched.

   **Extra tables.** For each `extra` entry, locate its skill (step 3) and read its Agent Routing Table the same way. Merge the categories into the main table: an extra category is added with its own `Group` (an extra group is launched as its own agent, never merged into a main group); on a conflict between an extra rule and a main rule on the same line of code, the **extra table's rule wins**, and the agents of the main groups are told so in their prompt. An `extra` skill that is not installed is not an error: list its categories under "Skipped" with the install fix and review with the main table only.

   If the table has no `Group` / `Triggers` columns (an older table), treat each category as its own group with trigger `always`.

   **Skills without a table** (`skills` in the entry): launch one agent per listed skill, named after the skill, always triggered, model tier `medium`. Its rule files are the skill's `SKILL.md` and every file under its `rules/`, as absolute paths. The tier cap of Step 1c applies: when it is lower than the number of skills, the last skills are absorbed by the preceding agent.

6. If there is no entry or no table, fall back to a single general-purpose agent with no rule files, and say so in the announcement.

---

## Step 2a: Write the Context Brief

Before launching anything, write `{REVIEW_DIR}/context.md`. Every agent reads it first. It is the single biggest lever on finding quality: an agent that lacks a fact in this file will either invent it or skip the check, and either way you pay to correct it in Step 5. Keep it under ~60 lines; it is facts, not prose.

```markdown
# Review context — PR {N}

- Title / tickets: {PR title}; {ticket ids parsed from title, branch, or description}
- Revision: {REVISION} · base: {BASE_REVISION} · local HEAD {matches | differs}
- Diff: {files} files ({main} main / {test} test), {raw} raw / {moved} moved / {effective} effective lines — see `stats.md`
- Tier: {tier} · depth: {depth}
- Snapshots: read files from `{REVIEW_DIR}/snapshot/<path>` and their diffs from `snapshot/<path>.diff`

## Moved code — pre-existing, review only its new lines
{The "Mostly moved files" list from stats.md, one line each. Lines that were only moved are base-branch code: no finding on them unless the move changed behaviour.}

## Stated intent
{2–4 lines: what the PR says it fixes, quoted from the PR description or commits. Agents must not propose a "fix" that reverts this.}

## Ground truth agents cannot see from the diff
{Facts established by running commands, one line each, with the command. Include whatever the changed code depends on and does not show. Typical items:}
- Module dependency direction for touched modules (from the build files and `CLAUDE.md` / `AGENTS.md`): `app → shared`, `shared` is a leaf
- How data touched by the diff is produced/consumed elsewhere (e.g. "timestamps are written with `Date.now()` in `src/orders/service.ts`")
- Which configuration is global vs scoped (e.g. "the schema in `config.ts` is parsed once at startup and shared by every tool")
- Deployment facts relevant to the change (TZ, profiles, properties) — state "none found" when a search comes back empty

## Conventions already in the base branch
{Patterns the PR follows that must not be reported as new. One line each with the count: `try { await run(); } catch (e) { … }` in tests — 7 occurrences in the origin/develop test tree}

```

How to fill "Ground truth" without reading the whole diff yourself — the orchestrator's context is paid for on every later turn, so keep it small:
1. Start from `stats.md`: skip the mostly-moved files entirely, and skip test files.
2. For the remaining production files, read only the changed signatures and calls: `grep -hE '^[+-].*(export|public|class|interface|enum|function|@[A-Z]|\.[a-z]+\()' {REVIEW_DIR}/snapshot/<path>.diff`. Open a full `.diff` only for a new class that the PR is about (≤ 2 files, ≤ ~300 lines in total).
3. For each new or changed call, ask *what does this depend on that is not in the diff?* (enum values, transaction boundaries, concurrency, unique constraints, who else writes this field) and run the one `grep` / `git show` / build-file read that answers it. Five to ten commands is normal. This is cheaper than having every agent do it independently and wrong.

---

## Step 3: Launch One Agent Per Triggered Group

### Runtime adapter

This skill is runtime-agnostic. Launch sub-agents with whatever your runtime provides, **all in one go so they run in parallel**:

| Runtime | How to launch a sub-agent | Model parameter |
|---------|---------------------------|-----------------|
| Claude Code | `Agent` (a.k.a. `Task`) tool, one call per group in a single message | `model` argument |
| Cursor | Sub-agent / background agent per group | Per the agent definition or `model` field |
| Kilo Code / Cline / Roo | `new_task` per group (Orchestrator mode) | The mode's configured model |
| GitHub Copilot, or any runtime without sub-agents | **Sequential fallback:** run the groups one after another in this conversation, writing each group's file before starting the next, with the same prompt | Current model |

### Model resolution

The routing table's `Model` column holds abstract tiers (`high | medium | low | fast | default`). Model IDs live in **one file owned by the project**, `.agents/models.json` at the repository root: never in this skill, which has no model table and no fallback file.

1. **Find the runtime** you are executing in (`claude`, `cursor`, `cline`, `copilot`, `kilo`).
2. **Read `{REPO_ROOT}/.agents/models.json`.** If it does not exist, create it first:
   ```
   python3 {THIS_SKILL_DIR}/scripts/init_models.py --project-dir {REPO_ROOT}
   ```
   The script copies this skill's template (`assets/models.template.json`) and never overwrites an existing file. Say in the job log and in `summary.md`: `Created .agents/models.json from the template (CI workspace only): commit your own .agents/models.json to choose the CI models.`
3. Use the `runtimes.<runtime>.models` map. A tier that is missing, `TBD`, or `default` → the current model. A runtime missing from the file → the current model for every group, and say so in the announcement. Never run every group on the strongest model because a mapping was missing.

Pass the resolved concrete ID as the runtime's model parameter. Never pass the abstract tier itself.

### Agent prompt template

For each triggered group (respecting the tier cap), launch one agent with this template:

```
You are the {GROUP} reviewer for {LANGUAGE} code. Your categories: {CATEGORY_LIST}.

**IMPORTANT:** You are in ACT MODE with full write permissions. You must create and write files.

Repository root: {REPO_ROOT}

Files to review:
{FILE_LIST}

Revision under review: {REVISION}
Base branch to compare against: {BASE_REVISION}

1. Read `{REVIEW_DIR}/context.md` first. Everything in it is verified; do not re-derive it, do not contradict it without running a command that proves otherwise, and never propose a fix that reverts the "Stated intent".
2. Read mode: **{READ_MODE}**. With `full files`, read each file listed above from `{REVIEW_DIR}/snapshot/<path>` — it is the file at revision `{REVISION}`, and all line numbers come from it — and `{REVIEW_DIR}/snapshot/<path>.diff` to know which lines the PR changed. With `diff hunks only`, read only the `.diff` files (line numbers are in the `@@` headers) and open a full snapshot only to confirm a symbol is unused. Files not listed are reviewed by other groups: do not open them unless a finding in your files depends on them. Never read changed files from the working tree (the checked-out branch is usually not the PR branch) and never re-run `git show` / `git diff` on them. For a file **outside** the list, use `git show {REVISION}:<path>`.
3. Read the following rule files (absolute paths in the installed skill folder, not in the repository under review):
{RULE_FILES}
4. Review each file for your categories only: {CATEGORY_LIST}. Ownership is exclusive — {OWNERSHIP_RULE}
5. Write your review to `{REVIEW_DIR}/{GROUP_SLUG}-review.md` where {GROUP_SLUG} is the lowercase, hyphenated group name (e.g. "Correctness & Tests" → "correctness-tests-review.md").
6. Before you write the files, re-read every comment against the two questions below — cut the padding, and add the missing symptom or file reference to any finding the author could not act on as written.
7. **Write your inline comments to YOUR OWN file `{REVIEW_DIR}/{GROUP_SLUG}-comments.json`** — see *Inline comments JSON* below. Never read, edit or write `comments.json` or another agent's file.

## Budget

At most **{TOOL_BUDGET} tool calls** in total, including snapshot reads and greps. Test runs that a 🔴 / 🟠 gate requires do not count. Read a file once and in full rather than in many slices, and batch greps into one command. When the budget is spent, write the review file with what you have — an unverified suspicion goes in as 🟡 or lower, never as a reason to keep searching.

## Hard gates — a finding that fails these is not written

- **🔴 / 🟠 on a runtime claim about a test** ("won't compile", "will fail", "only N cases run") → you must have run it. Include the command and the one line of output that proves the claim, e.g. `npx vitest run src/foo.spec.ts → Tests 3 passed (3)` and the case count from the report. No run, no finding.
- **🔴 / 🟠 on a cross-file or configuration claim** → you must have opened that file at {REVISION} and quote the line. Confirm it or downgrade it.
- **"The base branch already does this"** → `git show {BASE_REVISION}:<path> | grep -c '<pattern>'`; quote the count. If the pattern pre-exists, the finding is ⚪ info at most.
- **Your proposed fix must differ from the quoted line.** If your "fix" is what the diff already did, you read the wrong revision — re-read at {REVISION} and drop the finding.
- **The fix must not reverse the "Stated intent" in context.md.** If you believe the intent itself is wrong, say so as ⚪ info with the evidence — it is a product question, not a code defect.

## Output format — follow it exactly, invent nothing

The file contains the findings and nothing else. No intro, no scope section, no "rules applied" list, no file-by-file walkthrough, no closing analysis. A file with no problem is not mentioned at all. If there are no findings, write the single line `_No {GROUP} findings._`

📄 **path/to/file.ext**

**L{line}** [{icon} {severity}] {category}
> ```{lang}
> {1–2 lines of the offending code, verbatim}
> ```
> 💬 {what is wrong, why it breaks, then what to do — see the style rules below}

Severity: 🔴 blocker | 🟠 critical | 🟡 major | 🔵 minor | ⚪ info
Categories: bug | security | performance | architecture | style | naming | documentation | testing | duplication | complexity

## How to write the comment

Write the way a good senior engineer writes in a PR: professional, short, explicit. Every comment says what is wrong, why it breaks, and what to do — then stops. There is no word count to hit. A one-line nit and a two-file blocker are both correct at their natural length; what is wrong is padding a nit, or compressing a blocker until nobody can act on it.

**Re-read each comment against these two questions before you write the file:**

1. *Could the author fix this without asking me a follow-up question?* If no, it is too compressed — the missing piece is usually the observable symptom or the other file involved. Add it.
2. *Can I delete a sentence without losing anything the author needs?* If yes, delete it.

Rules:

- **Show the failure, don't assert it.** Name the value, the environment or the endpoint, and what the reader would observe. "one payload carries two offsets" is an assertion; "the parent emits `13:20:15+02:00`, the child `13:20:15Z` — 2h apart" is something the author can act on.
- **Cross-file pointers are part of the finding, not chaining.** Naming the collaborator that makes the defect fire (`orderFactory.ts:164 still converts at UTC`) is required. What is banned is offloading the explanation: no "see L8", no "same issue as OtherService L87".
- **Give a fix example when the fix is not obvious from the sentence** — ≤ 3 lines, inside the comment block. Skip it when the prose already says it. Never paste a rewritten method, class or annotation list.
- **Cite the rule in a few words**, e.g. `tool-handler-tests.md: assert the fallback text`. Never quote a rule file, never explain a rule from first principles.
- **Never restate what the code does**, never explain the same consequence twice, never justify why you are right, never comment on whether the line pre-dates the PR.
- **When one problem hits several places**, write ONE comment on the first occurrence and end it with `Also: other.ts:L87, third.ts:L120`.
- **One comment per line, one line per problem.** Two findings on the same line: merge them or keep the stronger one.
- **Order findings by severity within each file**, blockers first.
- **How many findings to report:** {DEPTH_RULE}

Good — 🔴 blocker. Longer, but every clause is something the author needs, and the gate is satisfied by the quoted run:
> 💬 The re-indentation dropped a closing bracket, so this `it.each([...])` row became the 5th element of the previous case at L930 and every later row nests inside it (`]]]` at L972). The table is still valid, so it compiles and stays green: `npx vitest run foo.spec.ts → Tests 3 passed`, while the file declares 11 rows. 11 rows, 3 cases run. Close the bracket after the previous case.

Good — 🟡 major. Nothing to add:
> 💬 The cache is cleared in the handler, but `refresh()` runs after it returns — move the `clear()` into `refresh()`. The new callers depend on the cache being empty when they read it.

Good — 🔵 minor. One line is the whole finding:
> 💬 `expectedSearch` and `serviceResult` are never reassigned. style.md: declare them `const`.

Bad — contradicts context.md's stated intent, and would reintroduce the bug the PR fixes:
> 💬 Base branch formatted dates in UTC; switching to the local time zone changes the offset. Revert to UTC.

Bad — runtime claim with no run behind it (and wrong: it compiles):
> 💬 Malformed table nesting. Code will not compile. Restructure lines 938–970.

Bad — padded. Rule quoted at length, consequence explained twice, archaeology about the line's history, then a rewritten class:
> 💬 `testing.md` calls this out explicitly under *Assertions*: "assert the observable result, not the mock call". The line itself pre-dates this PR, so it is not newly introduced. What *is* new is that the PR makes the violation load-bearing… [+ 3 paragraphs and a 10-line code block]

## Inline comments JSON

`{REVIEW_DIR}/{GROUP_SLUG}-comments.json` is a JSON array, **written once, at the end, with the Write tool** (`[]` when you have no finding). Agents run in parallel: a file shared between them loses comments (two agents read the same version, each writes back its own, the last write wins), so each agent owns exactly one file and the orchestrator merges them. One entry per finding of your `.md` file, **EXACTLY this structure, no extra fields**:

```json
{
  "path": "relative/path/to/file.ext",
  "line": 12,
  "side": "RIGHT",
  "body": "🔴 blocker **[Configuration]**\nSetting `ddl-auto=update` lets Hibernate alter the schema at startup. Set it to `none` and add a Flyway migration."
}
```

- `body` = severity icon and name (🔴 blocker, 🟠 critical, 🟡 major, 🔵 minor, ⚪ info), the category in bold `**[Category]**`, a newline, then **the same comment as the 💬 line of the `.md` file** (without the code quote). The two files must say the same thing.
- `path` is relative to the repository root (no leading slash, no project-folder prefix). On GitLab the CI job turns each entry into an MR discussion with `position[new_path]=path` and `position[new_line]=line`; `side` is ignored there.
- `line` is the line number in the NEW version of the file (right side of the diff), taken from the snapshot, and must be a changed line.

End your response with:
## Agent Summary — {GROUP}
Counts: 🔴 N | 🟠 N | 🟡 N | 🔵 N | ⚪ N

**Important:** Save your complete review to `{REVIEW_DIR}/{GROUP_SLUG}-review.md` and your comments to `{REVIEW_DIR}/{GROUP_SLUG}-comments.json` before completing your task. Both must hold the same number of findings.
```

Fill in per launched group:
- `{GROUP}` = Group column value (e.g. "Correctness & Tests"); `{GROUP_SLUG}` = its lowercase-hyphenated form
- `{CATEGORY_LIST}` = the triggered categories of this group, plus any absorbed groups' categories under the tier rule
- `{RULE_FILES}` = the union of the Rules cells of those categories, one file per line, prefixed with the language skill's base path
- `{OWNERSHIP_RULE}` = the sentence from the language skill's **Ownership** note (below its routing table) telling this group what it must *not* report because another group owns it. When a group is absorbed, its ownership merges into the absorber.
- `{MODEL}` = the group's tier, resolved through the model resolution above — pass it as the runtime's model parameter. Never pass the abstract tier itself.
- `{FILE_LIST}` = the files that triggered this group (Step 2), plus those of any group it absorbs; `{READ_MODE}` = the group's Reads mode — an absorbing agent uses `full files` if any of its groups does
- `{REVISION}`, `{BASE_REVISION}`, `{REVIEW_DIR}` from Step 1; `{REPO_ROOT}` = absolute path of the repository being reviewed (agents may start in a different working directory)
- `{TOOL_BUDGET}` = `10 + 2 × (files in FILE_LIST)`, capped at 40. A light-tier agent that absorbs every group gets the cap.
- `{DEPTH_RULE}` = one of:
  - **full**: `Report every real finding. Minor and info findings are welcome — a nitpick that stays a single line is worth writing. Do not pad with observations that are not problems.`
  - **focused**: `Report at most 10 findings, highest severity first. Drop 🔵 minor and ⚪ info unless the finding would change the merge decision.`

> For the group that owns **testing**: if no test files appear in the file list, instruct the agent to locate the test for each changed production file (`someClass.ts` → `**/someClass.{spec,test}.ts`) and to report a changed production function whose new behaviour no test exercises. Line-coverage percentages are the coverage tool's job, not this review's — do not report them.

---

## Step 4: Comment style (reference for synthesis)

The style rules embedded in the agent prompt above are the single definition. When you rewrite a comment in Step 5, hold it to the same two questions and the same rules.

---

## Step 5: Synthesize Results

After all agents complete:

1. Read all `*-review.md` and `*-comments.json` files from `{REVIEW_DIR}`.
2. **Verify before publishing — but only what the gates did not already cover.** For every 🔴 / 🟠: check that the finding carries its proof (the command output, the quoted cross-file line, the grep count). A 🔴/🟠 without proof is downgraded to 🟡 with the note `unverified`, not published as-is. Do not re-run what the agent already ran and quoted; do open anything a 🔴 rests on that the agent only asserted.
3. Rewrite each 💬 comment to the Step 4 style before copying it — trim the ones that ramble; for any finding the author could not act on as written, add the missing symptom or file reference (or downgrade it). If the same problem was reported by two agents despite ownership, keep the one the author can act on and note the merge under the counts table.
4. Any finding whose fix reverses the "Stated intent" in `context.md` is dropped, and the drop is recorded under the counts table with one line of reason.
5. Apply the corrections back into the `{REVIEW_DIR}/{group}-review.md` files — reviewers read those, not just the summary, so a comment fixed only in `summary.md` is not fixed. Record each correction as a short italic `_Corrected: …_` line at the bottom of the file it belongs to. **Mirror every correction in the matching `*-comments.json` entry** (same `path` and `line`): a rewritten comment, a downgrade (change the icon and severity name in `body`), a dropped finding (remove the entry). The posted comments are the JSON ones.
6. **Do not merge the comments yourself.** `comments.json` is built by `{THIS_SKILL_DIR}/scripts/publish-comments.sh` after you finish (Step 5, item 8): it validates every `*-comments.json`, drops malformed entries, unknown files and duplicates, and moves a comment that is not on a changed line into the summary. A model that rewrites the merged file loses comments. Only check that each agent's count (its `Agent Summary`) equals the number of entries in its JSON, and report a difference in `summary.md`.
7. Produce the unified report and save it to `{REVIEW_DIR}/summary.md`:

```markdown
# CI Code Review Summary

**PR:** #{N} — {title}
**Branch:** {HEAD_BRANCH} → {BASE_BRANCH}
**Review Date:** {ISO_DATE}
_Revision `{short SHA}` vs `{BASE_REVISION}`_
_Tier: {tier} · Depth: {full | focused}_

## Overall Summary

| Group | 🔴 blocker | 🟠 critical | 🟡 major | 🔵 minor | ⚪ info |
|-------|-----------|------------|---------|---------|--------|
| {one row per group launched; absorbed groups shown as "(absorbed into X)"} | N | N | N | N | N |
| {one row per skipped group} | — skipped: no matching changes — |
| **Total** | N | N | N | N | N |

{Corrections applied during synthesis, one line each, only if any.}

## CI Gate Result

{IF blockers > 0}
❌ **FAILED** — {N} blocker(s) must be resolved before merge.
{ELSE IF criticals > 0}
⚠️ **WARNING** — {N} critical issue(s) should be addressed.
{ELSE}
✅ **PASSED** — No blocking issues found.
{END}

## Prioritized Recommendations

One line each, `file:line — fix`, no more than 5 lines per bucket.

1. **Immediate (blockers):** ...
2. **Before merge (critical):** ...
3. **Follow-up (major):** ...

---

{Each group's full report, separated by ---}
```

8. **Publish and gate with the script, not with a model.** When a Bash tool is available, run it yourself; otherwise the CI job runs it right after you (see *Running in Iago*):
   ```
   bash {THIS_SKILL_DIR}/scripts/publish-comments.sh --dir {REVIEW_DIR} --pr <PR/MR number>
   ```
   It merges `*-comments.json` into `comments.json`, posts `summary.md` and the inline comments as **one** review (GitHub: one `reviews` call, event `COMMENT`; GitLab: one discussion per comment plus a note), skips a revision that already has a review, and exits 1 when `comments.json` holds a 🔴 blocker. Without a PR/MR number, or with `--dry-run`, it only merges. Do not reprint the findings in the log.

---

## Output Format Reference

### Severity Levels

| Level | Icon | Meaning |
|-------|------|---------|
| `blocker` | 🔴 | Must fix before merge — bugs, security issues |
| `critical` | 🟠 | Should fix — significant problems |
| `major` | 🟡 | Recommended fix — code quality issues |
| `minor` | 🔵 | Nice to have — style, naming suggestions |
| `info` | ⚪ | Informational — questions, clarifications |

### Categories

`bug` · `security` · `performance` · `architecture` · `style` · `naming` · `documentation` · `testing` · `duplication` · `complexity`

### What never appears in a review file

| Anti-pattern | Instead |
|--------------|---------|
| `✅ PASS — no issues in this file` | Say nothing; unmentioned means clean |
| Intro with scope, commit hash, rules applied, file counts | Start at the first finding |
| `### A1 — MAJOR — <title>` headings and prose sections | The `📄 file` / `**L{line}**` / `💬` format, always |
| A `**Recommendation:**` block with a rewritten class | ≤ 3 lines of suggested code inside the comment |
| Quoting a rule file verbatim | `rule-file.md: <the rule in a few words>` |
| The same problem reported on 6 lines | One comment + `Also: file.ts:L120` |
| A finding the author must ask a question about | The observable symptom, and the other file involved if there is one |
| A one-line nit inflated into a paragraph | One sentence, then stop |
| A suggested fix identical to what the diff already did | Nothing — you read the working tree instead of `{REVISION}` |
| A complaint about a pattern the base branch already uses | ⚪ info that it is pre-existing, or silence |
| "Will not compile" / "will fail" with no command output | Run it, quote the line, or do not write it |
| A fix that reverts what the PR set out to change | ⚪ info questioning the intent, with evidence — or nothing |
| Line-coverage percentages | Nothing — the coverage tool reports them |

---

## CI differences from `code-review`

- **Non-interactive:** never prompt; use the defaults when a choice is needed. Tier and depth come from the arguments or the diff.
- **Output:** `/tmp/review/` (`{REVIEW_DIR}`), no rounds, no previous round, no `/publish-review` proposal.
- **Comments as JSON:** each agent writes its own `{group}-comments.json`; `scripts/publish-comments.sh` merges them into `comments.json` (validated, deduplicated) and posts them. No model writes `comments.json`.
- **Gate:** `summary.md` ends with the gate result and a blocker makes the job fail.
- **Everything else is the same engine:** routing in `skill-routing.json`, installed-skill check, diff snapshot, context brief, tool budget, hard gates, comment style. Keep the two skills aligned.

---

## Running in Iago

Iago agents have **no Bash**: they read and write files with the workspace tools (`fs_read`, `fs_search`, `fs_write`). Subagents are the ones declared in the agent's registry definition. So the pipeline does the shell work in `exec` nodes around the review:

1. **prepare** (`exec`): resolve `{REVISION}` / `{BASE_REVISION}`, then `python3 {THIS_SKILL_DIR}/scripts/prepare_review.py ... --out {REVIEW_DIR}` so `stats.md` and `snapshot/` exist before the agent starts. `{REVIEW_DIR}` is a path under `/workspace` (shared by the nodes).
2. **review** (`agent`): skip Step 1 items that need git or `gh`; read `stats.md` and `snapshot/` from `{REVIEW_DIR}`; run Steps 1b to 5 with the same rules; write `*-review.md`, `*-comments.json` and `summary.md` there. Do not run `publish-comments.sh`.
3. **publish** (`exec`, after the review): `bash {THIS_SKILL_DIR}/scripts/publish-comments.sh --dir {REVIEW_DIR} --pr <N>`. Its exit code is the gate.

Subagents write only their own `{group}-comments.json` (Step 3). Two subagents never write the same file, and the merge is a script, so nothing is overwritten.
