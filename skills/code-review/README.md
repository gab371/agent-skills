# Code Review Skill

A runtime-agnostic skill for AI agents to perform structured code reviews with GitHub/GitLab style inline comments,
sized to the change under review. One engine, one configuration file listing the routing table of each language.

## Features

- **Runtime-agnostic** — same skill from Claude Code, Cursor, Kilo Code, Cline or Copilot
- **Language-agnostic engine** — `SKILL.md` knows nothing about a language; `skill-routing.json` points to the
  categories, rules, groups and triggers
- **Sized to the diff** — a tier (`light` / `standard` / `full`) chosen from the _effective_ diff size caps how many
  agents launch; moved code is detected and excluded, test lines count half
- **Review groups with triggers** — one agent per group, and a group launches only when the diff contains something
  for it to review
- **Shared context brief** — the orchestrator writes `context.md` once (intent, ground truth, base-branch conventions,
  previous round) and every agent reads it
- **Hard gates on 🔴 / 🟠** — a runtime claim about a test needs the run and its output; a cross-file claim needs the
  quoted line; "base already does this" needs the grep count
- **Round awareness** — a re-review of the same PR classifies the previous round's items as FIXED / STILL OPEN
- **One place for model IDs** — the project's `.agents/models.json`, created from the skill's template on first run

## Requirements

`scripts/prepare_review.py` needs **Python 3.9 or newer** and `git`. It uses the standard library only: no
`pip install`, no virtual environment. Without Python the skill cannot measure the diff and stops at that step.

```bash
python3 --version
```

If it is older than 3.9 or missing, install a newer one with a version manager, the way `nvm use` does for Node.js
(see `.nvmrc`). We recommend [`uv`](https://docs.astral.sh/uv/):

```bash
brew install uv          # macOS
uv python install 3.12
uv run --python 3.12 python3 --version
```

`pyenv` works too (`brew install pyenv`, `pyenv install 3.12`, `pyenv shell 3.12`).

The agent runs `python3` from your `PATH`, so start it from a shell where `python3 --version` shows the version you
selected.

## Usage

```
/code-review                     # uncommitted changes
/code-review 140                 # PR 140, tier chosen from diff size
/code-review 140 full            # every triggered group, regardless of size
/code-review 140 light focused   # one agent, top-10 findings, blockers first
/code-review src/foo.ts          # working tree, given files
```

## Options

Two optional words after the PR number or files. They are independent, and the skill announces what it chose before it
launches any agent, so you can run it again with a different word.

**Tier — how many agents run.** Picked automatically from the _effective_ diff size (moved code, blank lines, lone
brackets and imports excluded, test lines at half weight). Write `light`, `standard` or `full` to force one.

| Tier | Chosen automatically when | Agents |
|------|---------------------------|--------|
| `light` | ≤150 effective lines and ≤6 main files, or a test-only diff | 1: the highest-priority group also takes the other groups' rules |
| `standard` | anything in between | Up to 3: groups beyond the third go to the third agent |
| `full` | >800 effective lines, >20 main files, or you say `full` | Every triggered group gets its own agent |

A bigger tier costs more tokens, because each agent re-reads the diff.

**Depth — how many findings are reported.** By default every real finding is reported, including one-line nitpicks
(🔵 minor, ⚪ info). Write `focused` (also `top10`, `blockers only`, `quick`) for at most 10 findings per agent, highest
severity first, without 🔵 and ⚪ unless they would change the merge decision. Depth never changes how a comment is
written.

## How It Works

1. **Resolves the files and pins the revision** — PR head SHA and base branch, so agents never read the wrong branch
2. **Measures and snapshots the diff** with `scripts/prepare_review.py` into `.review/.../` (`stats.md`,
   `snapshot/<path>` and `snapshot/<path>.diff`). The tier comes from the **effective** lines: `light` (≤150 lines,
   ≤6 main files → 1 agent), `standard` (→ up to 3), `full` (>800 lines, >20 main files, or on request → every group)
3. **Loads the routing table** configured for the language in `skill-routing.json`, checks that the skills it needs are installed, and evaluates each category's triggers against the changed paths and diff text;
   categories roll up into groups
4. **Writes `context.md`** — the facts agents cannot see from the diff
5. **Launches one agent per triggered group** (or runs them one after another where the runtime has no sub-agents),
   each with a tool-call budget
6. **Synthesizes** — verifies that every 🔴/🟠 carries its proof, rewrites comments to the house style, and produces
   `summary.md`

## Where things live

| What | File | Shared across repositories? |
|------|------|-----------------------------|
| Orchestration (tiers, triggers, context brief, gates, synthesis) | `SKILL.md` | yes — keep identical |
| Diff measurement and snapshot | `scripts/prepare_review.py` (generated from `shared/` in the catalog) | yes |
| Model IDs per runtime | the project's `.agents/models.json` (created by `scripts/init_models.py` from `assets/models.template.json` when missing) | **no — owned by the project** |
| Language → routing table (skill or file), required skills | `skill-routing.json` (a repository overrides or extends it with `.agents/skill-routing.json`) | default: React |
| Categories → rules → group → triggers | the table: a language skill's `SKILL.md`, or a file of the repository | **no — owned by the language skill or the repository** |

Concrete model IDs are never written in the skill. Edit the project's `.agents/models.json`: it is outside the skill
folder, so `npx skills update` never overwrites it. The skill's own files (`scripts/`, `assets/`, `skill-routing.json`) are
generated from `shared/` in the agent-skills catalog: change them there, not in an installed copy.

## Adding a language

In the repository, create `.agents/skill-routing.json` with an entry for the language (see `SKILL.md`, Step 2), pointing to
a skill that holds the table or to a file of the repository. The table has an **Agent Routing Table** (`Priority |
Category | Impact | Rules | Agent | Model | Group | Triggers`), a **Groups** table (`Priority | Group | Categories |
Reads | Owns`) and an Ownership note. A table that needs other skills lists them in `requires`: `code-review` checks they
are installed (against `skills-lock.json` and the available skills) and reports what it skipped when one is missing.

## Output

`{REVIEW_DIR}/` (`.review/pr-<PR>_round-<round>/` or `.review/no-pr/`) contains `stats.md`, `snapshot/`, `context.md`,
one `<group>-review.md` per launched group, and `summary.md`. Add `.review/` to the repository's `.gitignore`. Findings
use this format:

```markdown
📄 **src/services/user.ts**

**L23** [🔴 blocker] security
> ```ts
> const query = `SELECT * FROM users WHERE id = ${userId}`;
> ```
> 💬 SQL injection: `userId` comes straight from the request. Use a parameterized query.
```

## Severity Levels

| Level | Icon | Use For |
|-------|------|---------|
| blocker | 🔴 | Must fix - bugs, security |
| critical | 🟠 | Should fix - significant issues |
| major | 🟡 | Recommended - quality improvements |
| minor | 🔵 | Nice to have - style suggestions |
| info | ⚪ | Questions or clarifications |
