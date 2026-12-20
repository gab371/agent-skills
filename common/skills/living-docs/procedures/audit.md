# `/living-docs audit`: what is missing, wrong or stale

Goal: a report a team can act on. The audit writes nothing except the report,
and only where the user asks (default: print it in the conversation).

## 1. Establish the baseline

- Template version and modules from `docs/docs-guide.md`. If there is no
  guide, detect modules (`modules.md`) and say the project has never been
  initialised with this template.
- Template pages from `tree.md` for those modules, and the project's path
  mapping if `docs-guide.md` declares one.
- If the project follows an older template version, list what changed since
  (from this skill's `CHANGELOG.md`).

## 2. Run the checks

Errors are things that are wrong. Warnings are things that need a person.
Skip dependency and build folders (`node_modules`, `dist`, `build`, `target`,
the site's output folder) everywhere, including inside `docs/`; report their
presence in `docs/` under A02 instead of auditing their files. For AsciiDoc
projects (Format in `docs-guide.md`), read front-matter as the document
header and headings as `==`.

- **Mandatory sections:** every `##` section of a page's template is
  mandatory, except those whose guide starts with "Module <name> only" (when
  the module is off) or "Optional". Match by meaning, not only by the exact
  heading.
- **One finding per root cause:** when A01 reports a page missing, do not
  also report the checks that need that page (A03, A08, A09, A12, A13 on it);
  list them once under "Checks not run".
- **Point-in-time pages** (ADRs, studies, post-mortems, changelog entries)
  are exempt from A13 and W01: they describe what was true then.
- **No map yet:** when the project has no code-to-doc map, build the default
  one in memory (`rules/code-to-doc-map.md`, "How `init` fills it") for A12
  and W01, and say so in the report.

| ID   | Check                       | Error when                                                                                 | How                                                                                       |
| ---- | --------------------------- | ------------------------------------------------------------------------------------------ | ----------------------------------------------------------------------------------------- |
| A01  | Tree                        | A core page or an enabled module's page is missing                                        | Compare files with `tree.md`                                                              |
| A02  | Placement                   | A page under `docs/` is outside the tree's folders                                        | List files under `docs/`                                                                  |
| A03  | Sections                    | A mandatory section of the page's template is missing (a `None:` section counts as present) | Compare headings with the template                                                        |
| A04  | Front-matter                | `title` or `description` missing, or the H1 differs from `title` (ignoring inline code backticks). Root files (`README.md`, `CONTRIBUTING.md`…) are exempt; extra keys are allowed when `docs-guide.md` declares them (for example ADR `status`, `date`, `deciders`) | Parse each page under `docs/`; skip headings inside fenced code blocks |
| A05  | Leftover template           | A `<!-- template` or `<!-- For:` comment remains                                          | Search                                                                                    |
| A06  | Index                       | A page is not linked from `docs/index.md` or from its folder's index (`adr/index.md`, `functional/index.md`, the generated pages table of `docs-guide.md`), or from the site navigation when `site` is on | Compare links with files                       |
| A07  | Links                       | A relative link or anchor is broken                                                       | The site's link checker if any, else resolve each link                                    |
| A08  | Ownership                   | `CODEOWNERS` and `overview/ownership.md` disagree, or either is missing                   | Compare areas and owners                                                                  |
| A09  | Glossary                    | A domain term or acronym used on several pages is not in the glossary                     | Collect candidates (capitalised acronyms, backticked terms), drop common technical words (HTTP, JSON, URL, API, CI), HTTP verbs, `TODO`/`TBD`, people's names and codes, then read what is left; report the terms, not the raw candidates |
| A10  | Single owner per fact       | A fact owned by one page (`tree.md`) is maintained as a table on another, or on two pages when the owner page does not exist yet | Look for the same names (settings, routes, events) listed on two pages      |
| A11  | Generated pages             | A generated page differs from a fresh run of its generator, or has no banner              | Run the drift check listed in `docs-guide.md`                                             |
| A12  | Map                         | The code-to-doc map lists a page that does not exist, or a top-level source folder no row matches | Compare the map with the tree and the source folders                               |
| A13  | Facts against code          | A setting, route, event, tool or export in the code is absent from its owner page, or the page lists one the code no longer has; or a version written in a page (runtime, framework, package) differs from the version files | Compare names in the code with the owner page; compare versions in pages with `.nvmrc`, `.tool-versions`, `.sdkmanrc`, `pom.xml` (`java.version`, parent), wrapper properties, manifests |
| A14  | Secrets and personal data   | A page contains something that looks like a token, key, password, personal email or phone number, or a captured live payload (real identifiers, real responses) | Pattern search; report the location, never the value                 |
| A16  | Claims about tooling        | A page says a hook, CI step, script or check does something its configuration does not do (for example "the pre-commit hook formats the code") | Compare statements in README, CONTRIBUTING and `development-workflow.md` with hook configs, CI workflows and package scripts |
| A15  | Writing rules               | Raw HTML, numbered headings, absolute links to the docs site, styled Mermaid              | Search outside fenced and inline code; a line break inside a Mermaid label is not raw HTML; an identifier that code or tickets refer to (`VAS 1.4`) is not a numbered heading, but it should move into the heading text as a label |
| W01  | Freshness                   | Warning: code mapped to a page changed after the page's last commit                       | `git log -1` on the page and on the mapped globs; list the commits since                  |
| W02  | Unknowns                    | Warning: `TO CONFIRM` markers (blockquote or in a table cell), counted per page and per person to ask | Search for `TO CONFIRM`                                                   |
| W03  | Gaps outside the register   | Warning: a gap, risk or open question with no `risks.md` row                              | Search headings and sentences: "known gaps", "gaps", "risks", "open risks", "open questions", "not enforced", "follow-up", "TODO" |
| W04  | Language                    | Warning: a page in another language than the declared one, without a language suffix     | Read                                                                                      |
| W05  | README size                 | Warning: README longer than about 150 lines, or holding reference tables                  | Count, read                                                                               |
| W06  | Changelog                   | Warning: releases newer than the last CHANGELOG entry, or changelogs per internal component instead of per published unit | Compare release tags (semver tags or tags with release notes; build tags created on every merge do not count) with the file; list `CHANGELOG*` files |
| W07  | Agent-only rules            | Warning: coding or workflow rules, or facts (local hostnames, test accounts setup), that exist only in agent files (`.cursor/rules`, `AGENTS.md`, `CLAUDE.md`, skills) and are not stated or linked in a page | List agent files, compare with the pages |
| W08  | Docs checked on pull requests | Warning: no CI job builds or link-checks the docs on pull requests (only after merge, or never), or the job only runs when a tool decides the docs project is affected and a change to `docs/` alone does not trigger it | Read the CI workflows and the trigger rules |
| W09  | Canonical location          | Warning: the README or a page points to a wiki as the canonical technical documentation   | Search for wiki links presented as "the documentation"                                    |
| W10  | Package READMEs             | Warning: a package README in a monorepo repeats content owned by a `docs/` page           | Compare package READMEs with owner pages                                                  |
| W11  | Decisions not applied       | Warning: an accepted ADR whose decision the code does not follow (yet), with no follow-up or `risks.md` row | Read each accepted ADR's decision, check the code                                 |
| W12  | Empty files                 | Warning: an empty or placeholder README, CHANGELOG or page                                | Files under a few lines or holding only a title                                           |

## 3. Report

```markdown
# Documentation audit — <project> — <date>

Template <version> · Modules: <list> · <N> errors · <M> warnings · <K> TO CONFIRM

## Detected modules

| Module | Evidence | On or off |
| ------ | -------- | --------- |

## Checks not run

| Check | Why |
| ----- | --- |

## Errors

| Check | Where | What | Proposed fix |
| ----- | ----- | ---- | ------------ |

## Warnings

| Check | Where | What | Proposed fix |
| ----- | ----- | ---- | ------------ |

## TO CONFIRM by person to ask

| Ask | Page | Question |
| --- | ---- | -------- |

## What is good

<Pages or practices worth keeping as the reference, so a fix does not break them.>
```

Order errors by impact on a reader: missing core pages, then facts that
contradict the code, then everything else. Propose a fix for each line; the
fix is applied only by `init` or `update`, or by the user.
