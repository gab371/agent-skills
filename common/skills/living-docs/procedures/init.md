# `/living-docs init`: write the documentation from the code

Goal: a complete set of pages following `tree.md`, filled from the repository,
with every unknown marked `TO CONFIRM`. Nothing is written before the user has
confirmed the plan.

## 1. Read the repository

Read, do not write. Collect evidence with file paths.

- Manifests and lockfiles, version files, workspace or module layout.
- Source tree: entry points, top-level folders of each package.
- Configuration: schemas, example env files, secret-store parameter files,
  feature flag definitions. **Names, types and defaults only. Never open a
  real env file (`.env`, `*.local`, credentials files) or copy a value.**
- CI and CD files, Dockerfiles, deployment manifests.
- Outbound clients, servers and routes, loggers and event names, UI
  frameworks, data stores, LLM or MCP SDKs.
- Existing docs: README, `docs/`, wiki exports, ADRs, CHANGELOG, CODEOWNERS,
  pull request template, docs site configuration, package READMEs, agent
  rules (`.cursor/rules`, `AGENTS.md`, `CLAUDE.md`, skills), Storybook stories,
  request collections and mocks.
- Git: tags (for CHANGELOG history), first commit dates of structural changes
  (for retroactive ADRs). Without git history, dates and deciders become
  TO CONFIRM and checks W01 and W06 are listed as not run.

## 2. Existing docs: audit first

If `docs/` or a README longer than a quickstart exists, run
[`audit.md`](audit.md) first. From then on:

- Existing pages are kept. A page that maps to a template page is completed
  (missing sections added), never rewritten.
- A page outside the tree is listed with a proposed destination; it is moved
  only if the user agrees.
- Facts duplicated across pages are listed with the owner page from `tree.md`.

## 3. Propose the plan and wait

Show the user, in one message:

1. **Detected modules** with their evidence (see `modules.md`).
2. **Language** of the docs (default: the language of the existing docs, else
   English).
3. **The page list**: core pages plus enabled modules' pages, marking for each
   `new`, `complete existing <path>` or `keep as is`.
4. **Generators found** (scripts or tests that produce docs) and the pages
   they own, with the output paths they hard-code: when the plan moves a
   page a generator writes, the generator's path changes too (project code,
   listed in the report for the user).
5. **Questions only a person can answer**, grouped by page: team and channels,
   owners per area, upstream contacts, success metrics, SLOs, retention and
   legal basis, incident process, vulnerability reporting channel, owners of
   shared pipeline templates the CI includes, which system fills the data
   stores the project only reads, how local credentials are distributed when
   the README says "ask the team", whether a missing health endpoint is
   accepted, and for
   `use-cases` the list of business use cases and any functional
   specification to read. Say that unanswered questions become `TO CONFIRM`
   markers.

Wait for an explicit confirmation. Apply the user's changes to modules,
language or pages, then continue.

## 4. Write the pages

For each page, in this order (later pages link to earlier ones): overview,
architecture, reference, functional, security, quality, operations, getting-started,
`risks.md`, `docs-guide.md`, `docs/index.md`, then the root files.

- Start from the template at the same path in `templates/`.
- Fill each section from the evidence. Cite the source file in the sentence
  (writing rule 3).
- What the evidence does not answer and the user did not answer:
  `> **TO CONFIRM:** <what> (ask: <role>).`
- A section that does not apply: `None: <reason>`.
- Remove every `<!-- template ... -->` and `<!-- For: ... -->` comment.
- Every gap, missing control or "not enforced" rule found while writing goes
  to `risks.md` with an ID, and the page links the row.
- Retroactive ADRs: only for structural choices the code makes visible (a
  monorepo tool, a framework, a config strategy, an auth mechanism). Status
  `Accepted (retroactive, <commit>)`. Do not invent the options weighed: if
  unknown, write `TO CONFIRM` in "Options considered".
- `CHANGELOG.md`: backfill only from tags and release notes that exist; else
  start at `[Unreleased]` and say history starts there. Existing entries are
  kept under their version; only their headings are brought to the format.
- Root files that exist (README, CONTRIBUTING, pull request template) are
  completed, not replaced. A long README is slimmed only with the user's
  agreement, by moving sections to their owner pages and leaving links. A
  statement the code contradicts is corrected and listed in the report.
- Sections whose guide starts with "Module <name> only" are deleted when the
  module is off.

## 5. Wire everything

- `docs/docs-guide.md`: the Template table (version from `CHANGELOG.md` of
  this skill, modules, language), generated pages, the code-to-doc map
  (`rules/code-to-doc-map.md`).
- `docs/index.md`: every page, once.
- Docs site (`site` module): add new pages to the navigation in the site
  configuration (for example `astro.config.mjs`, `mkdocs.yml`, an Antora
  `nav.adoc`), which is an expected edit outside `docs/`; check the link
  checker covers them.
- Generated pages: run the existing generators once the pages are in place,
  so the map and the generated pages table point to files that exist.
- The repository's own documentation rules (a `project-docs` skill, an
  `AGENTS.md` section): when they hold a code-to-doc map, update the paths to the new pages or replace it
  with a pointer to `docs-guide.md`; ask which.
- `CODEOWNERS` from `overview/ownership.md`, only with owners the user gave.
- Pull request template: add the Documentation section if missing.

## 6. Verify

- Build the docs site, or run its link check, if there is one.
- Run the project's formatter on the written files; when the project has
  none, say so in the report and leave the files as written.
- Run [`audit.md`](audit.md) on the result: no errors left except
  `TO CONFIRM` warnings.

## 7. Report

- Pages written, completed and left as is.
- `TO CONFIRM` count per page, with the questions grouped by person to ask.
- Rows added to `risks.md`.
- What was not done and why (for example a generator that should exist).
- A ready-to-paste pull request `## Documentation` section.

Do not commit, push, open pull requests or create tickets unless the user
asks for it separately.
