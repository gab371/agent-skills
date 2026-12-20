---
name: create-plan
description: Create a new categorized implementation plan (feat, tech, refacto, study, chore, etc.) and add it to .plans/TODO.md. Run it with /create-plan.
argument-hint: "<plan description> (optional category first: feat | tech | refacto | study | chore | fix | pr)"
disable-model-invocation: true
metadata:
  author: Gabriel Bénétoux
  version: "1.0.0"
---
# create-plan

Usage: `/create-plan`

When the user types `/create-plan` followed by a description (or requests to create a plan), you MUST execute the following workflow:

> The `.plans/` folder and its index `.plans/TODO.md` are created by the first `/create-plan`. A fresh clone without them is normal: create them, do not treat their absence as an error.
> `.plans/` is local working material: never commit it (if the project's `.gitignore` does not ignore it, tell the user).

### 1. Plan Categorization (Auto-detected by LLM)
Analyze the user prompt and automatically determine the most appropriate category/tag:
- `feat` : New feature, user-facing behavior, new tool or widget, etc.
- `tech` : Technical architecture, infrastructure, AI pipeline, network/API integration, optimization, etc.
- `refacto` : Code restructuring or modular reorganization without changing functional behavior.
- `study` : Exploratory analysis, benchmark, feasibility POC, library/model research.
- `chore` : Maintenance task, configuration, dev tooling scripts, CI/CD, cross-cutting documentation.
- `fix` : Defect correction or bug resolution (bug tickets: Git issue or Jira).
- `pr` : Fixes that come from review comments on a pull request (made by `/pr-fix-plan`).

*(If the user explicitly specified a tag in the request, respect it. Otherwise, choose the most relevant one autonomously).*

### 2. Determine Identifier & Numbering
- Open `.plans/TODO.md`.
- For the selected category, identify the highest existing 2-digit number (e.g. if `[feat 01]` exists, the new plan is `feat 02`). If none exists for that category, start at `01` (e.g. `feat 01`, `tech 01`).
- Create a clean slug for the folder name (e.g., `01_dialogue_system`).

### 3. Check the Technical Debt Register (only if the project has one)
- Look for a technical debt register (`docs/quality/technical-debt.md`). If it does not exist, skip this step and omit the "Technical Debt" section from `plan.md`.
- Otherwise, list the open `TD-xxx` items whose **Area** the plan will touch (same files, folders or package).
- Decide with the user, for each listed item, whether the plan pays it off or leaves it open. Do not decide silently: paying off debt changes the scope.
- Items the plan pays off become explicit Implementation Steps (with the `TD-xxx` id in the step title).

### 3b. Resolve the Skills
Resolve which skills apply from the routing configuration files, never from a hard-coded skill name:

1. Read the default `skill-routing.json` found next to the installed skills that ship it, then `.agents/skill-routing.json` of the repository if it exists (the repository's entries come first and replace a default entry with the same key; `"disabled": true` removes one). Take the entry whose `extensions` / `detect` match the files the plan will touch. Its `table` and every `extra` entry are the routing tables to apply.
2. Locate each skill by name (available-skills list, then `.agents/skills/<name>/`, `~/.cursor/skills/<name>/`, `~/.agents/skills/<name>/`). A missing skill is reported with its install command (`npx skills add ... --skill <name>`); never invent its rules.
3. Read each table's Agent Routing Table. A category is triggered when a path glob matches a file the plan will touch, or a content pattern appears in what the plan will add or change. Rules of triggered categories apply; an `extra` table's rule wins over the main table on the same line.
4. Keep the triggered skills and their rule files for the `plan.md` "Skills & rules" section.

### 4. Create Implementation Plan & Resources
- Create the target folder under `.plans/<type>/<XX_slug>/` (e.g., `.plans/feat/01_dialogue_system/`).
- Create the resources directory under `.plans/<type>/<XX_slug>/resources/`.
- Create `.plans/<type>/<XX_slug>/plan.md` with the following structure:
  - **Title & Tag**: `# [<type> XX] Plan Name`
  - **Objective**: Clear description of what the plan delivers.
  - **Open Questions / Technical Choices**: Assumptions, dependencies, architecture choices. For backend work, state which layer each change lives in (domain, port, adapter, composition root) (per the project's architecture conventions).
  - **Skills & rules**: the triggered skills and rule files from step 3b, one line each, with the files that triggered them. `None triggered` when there is none.
  - **Technical Debt** (only if step 3 applied): The open items found in step 3: the ones paid off by this plan, and the ones left open (with why). Also any debt the plan knowingly creates, to be added to the register when it lands. Write `None in this area` when there is none.
  - **Implementation Steps**: Ordered, detailed list of the technical steps to carry out. Each step must be shippable and testable on its own.
  - **Acceptance & Validation Criteria**: Clear conditions to validate each step (tests, lint, coverage, manual check), including that the step's diff complies with the rules listed in **Skills & rules**.
- Add relevant initial resource files in `.plans/<type>/<XX_slug>/resources/` (e.g. Mermaid diagrams, data schemas, pseudo-code, example scripts).

### 5. Update `.plans/TODO.md`
- Open `.plans/TODO.md` (create it if missing).
- In the corresponding category section (e.g., `## Features (feat)`, `## Technical (tech)`, etc.), insert the plan:
  ```markdown
  - [ ] **[<type> XX] Plan name** -> [📖 View the Implementation Plan](<type>/XX_slug/plan.md)
    - [ ] **Step 1: ...**
    - [ ] **Step 2: ...**
  ```

### 6. Report to User
- Inform the user of the chosen category (`<type>`), the identifier (`[<type> XX]`), the plan path (`.plans/<type>/XX_slug/plan.md`), the update in `.plans/TODO.md`, and (if a debt register exists) the technical debt items the plan pays off or leaves open.
- Remind the user that implementation can be launched with `/implem-plan <type> XX` or `/implem-plan <type> XX step 1`.
