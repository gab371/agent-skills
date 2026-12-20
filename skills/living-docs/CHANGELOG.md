# Changelog

All notable changes to the documentation template and its procedures. The
format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). The
versioning policy is in [`tree.md`](tree.md#template-versioning): a major
version renames, moves or removes a core page or a mandatory section.

## [Unreleased]

### Changed

- The skill is now `living-docs` (was `project-docs`) and holds the mandatory
  documentation rule, the technical debt rule and the `init`, `update`, `audit`
  modes (`/living-docs <mode>`); the separate `/docs` command is gone. What is
  specific to one repository (code-to-doc map, site conventions) belongs in that
  repository's `docs/docs-guide.md` or `project-docs` skill.

## [1.0.0] - 2026-11-16

### Added

- 50 page templates (44 under `docs/`, 6 at the repository root): core pages
  for every project, and the `deployed`, `api`, `integrations`, `ui`, `data`,
  `events`, `library`, `ai`, `i18n`, `use-cases` and `site` modules.
- Templates for repeated pages: one ADR per decision, one use case per page,
  one how-to guide per task, one migration guide per major version, one study
  per investigation.
- `init`, `update` and `audit` procedures (16 error checks, 12 warnings), and
  the `/living-docs` command.
- Writing rules and the code-to-doc map format.
