# The documentation tree (template 1.0.0)

<!-- Keep the version in this heading equal to metadata.version in SKILL.md. -->

The canonical list of pages. `init` writes the core pages and the pages of the
enabled modules; `audit` compares a repository against this list. Each page
has a template in `templates/` at the same path (`repo-root/` for files at the
repository root).

## Pages

| Path                                      | Type                    | Tier                       | Template                                  |
| ----------------------------------------- | ----------------------- | -------------------------- | ----------------------------------------- |
| `README.md`                               | Tutorial + links        | core                       | `repo-root/README.md`                     |
| `CONTRIBUTING.md`                         | How-to                  | core                       | `repo-root/CONTRIBUTING.md`               |
| `CHANGELOG.md`                            | Reference               | core                       | `repo-root/CHANGELOG.md`                  |
| `SECURITY.md`                             | How-to                  | core                       | `repo-root/SECURITY.md`                   |
| `CODEOWNERS` (code host location)         | Reference               | core                       | `repo-root/CODEOWNERS`                    |
| Pull request template (code host location) | Reference              | core                       | `repo-root/pull-request-template.md`      |
| `docs/index.md`                           | Reference               | core                       | `docs/index.md`                           |
| `docs/docs-guide.md`                      | Explanation + how-to    | core                       | `docs/docs-guide.md`                      |
| `docs/risks.md`                           | Reference               | core                       | `docs/risks.md`                           |
| `docs/architecture-debt.md`               | Reference               | kept when present          | none: owned by architecture review skills |
| `docs/overview/product.md`                | Explanation             | core                       | `docs/overview/product.md`                |
| `docs/overview/glossary.md`               | Reference               | core                       | `docs/overview/glossary.md`               |
| `docs/overview/ownership.md`              | Reference               | core                       | `docs/overview/ownership.md`              |
| `docs/functional/index.md`                | Reference               | `use-cases`                | `docs/functional/index.md`                |
| `docs/functional/<domain>/<use-case>.md`  | Reference + explanation | `use-cases` (one per use case) | `docs/functional/use-case-template.md` |
| `docs/getting-started/local-setup.md`     | Tutorial                | core                       | `docs/getting-started/local-setup.md`     |
| `docs/getting-started/development-workflow.md` | How-to             | core                       | `docs/getting-started/development-workflow.md` |
| `docs/getting-started/troubleshooting.md` | How-to                  | core                       | `docs/getting-started/troubleshooting.md` |
| `docs/architecture/context.md`            | Explanation             | core                       | `docs/architecture/context.md`            |
| `docs/architecture/containers.md`         | Explanation             | core                       | `docs/architecture/containers.md`         |
| `docs/architecture/components.md`         | Explanation             | core                       | `docs/architecture/components.md`         |
| `docs/architecture/flows.md`              | Explanation             | core                       | `docs/architecture/flows.md`              |
| `docs/architecture/cross-cutting.md`      | Explanation             | core                       | `docs/architecture/cross-cutting.md`      |
| `docs/architecture/data.md`               | Reference + explanation | core (full with `data`)    | `docs/architecture/data.md`               |
| `docs/architecture/deployment.md`         | Explanation             | `deployed`                 | `docs/architecture/deployment.md`         |
| `docs/adr/index.md`                       | Reference + how-to      | core                       | `docs/adr/index.md`                       |
| `docs/adr/NNNN-slug.md`                   | Explanation             | core (one per decision)    | `docs/adr/adr-template.md`                |
| `docs/reference/configuration.md`         | Reference               | core                       | `docs/reference/configuration.md`         |
| `docs/reference/api.md`                   | Reference               | `api`                      | `docs/reference/api.md`                   |
| `docs/reference/compatibility.md`         | Reference               | `api` or `library`         | `docs/reference/compatibility.md`         |
| `docs/reference/integrations.md`          | Reference               | `integrations`             | `docs/reference/integrations.md`          |
| `docs/reference/events.md`                | Reference               | `events`                   | `docs/reference/events.md`                |
| `docs/reference/ui.md`                    | Reference               | `ui`                       | `docs/reference/ui.md`                    |
| `docs/reference/public-api.md`            | Reference               | `library`                  | `docs/reference/public-api.md`            |
| `docs/reference/model-contract.md`        | Reference               | `ai`                       | `docs/reference/model-contract.md`        |
| `docs/reference/generated/*.md`           | Reference               | any (one per generator)    | none: produced by the project's generator |
| `docs/security/index.md`                  | Explanation             | core                       | `docs/security/index.md`                  |
| `docs/security/privacy.md`                | Reference               | core                       | `docs/security/privacy.md`                |
| `docs/security/threat-model.md`           | Reference               | `deployed`                 | `docs/security/threat-model.md`           |
| `docs/quality/test-strategy.md`           | Explanation             | core                       | `docs/quality/test-strategy.md`           |
| `docs/quality/quality-requirements.md`    | Reference               | core                       | `docs/quality/quality-requirements.md`    |
| `docs/quality/accessibility.md`           | Reference               | `ui`                       | `docs/quality/accessibility.md`           |
| `docs/quality/model-behaviour.md`         | Explanation             | `ai`                       | `docs/quality/model-behaviour.md`         |
| `docs/quality/compatibility-matrix.md`    | Reference               | `ui`, `ai` or `library`    | `docs/quality/compatibility-matrix.md`    |
| `docs/operations/release.md`              | How-to                  | core                       | `docs/operations/release.md`              |
| `docs/operations/environments.md`         | Reference               | `deployed`                 | `docs/operations/environments.md`         |
| `docs/operations/runbook.md`              | How-to                  | `deployed`                 | `docs/operations/runbook.md`              |
| `docs/operations/observability.md`        | Reference               | `deployed`                 | `docs/operations/observability.md`        |
| `docs/operations/incidents.md`            | How-to                  | `deployed`                 | `docs/operations/incidents.md`            |
| `docs/guides/<task>.md`                   | How-to                  | any (one per repeated task) | `docs/guides/guide-template.md`          |
| `docs/guides/migrating-to-v<N>.md`        | How-to                  | `library` (one per major)  | `docs/guides/migration-guide.md`          |
| `docs/studies/<YYYY-MM-DD>-<slug>.md`     | Explanation (point-in-time) | any (one per study)    | `docs/studies/study-template.md`          |

Rules on the tree:

- Every page under `docs/` lives in one of these folders. A page that fits
  none is a sign the tree is missing something: raise it as a template change
  rather than adding a root-level page.
- A section folder with one page keeps the folder, so the tree is the same
  from project to project.
- A project may add pages inside a folder (for example one page per tool under
  `reference/`). They follow the same template shape as their folder's page
  and are linked from it and from `docs/index.md`.
- Projects that already have a docs layout may keep their paths: `docs-guide.md`
  then maps each template page to the project path, and `audit` follows that
  mapping. The same goes for the format (Markdown by default, AsciiDoc for
  Antora sites) and the ADR file naming (numbered or dated).
- In a monorepo, a package README says what the package is, how to install
  it, and links to its pages under `docs/`. It does not repeat them.
- One `CHANGELOG.md` per published package, or one for the repository when
  nothing is published separately. Never one per internal component.
- `docs/` holds documentation only: no dependencies, test fixtures or personal
  notes. A generated site's build output stays out of it.
- Rules written for coding agents (`.cursor/rules`, `AGENTS.md`, skills) are
  not documentation for humans: `development-workflow.md` states or links the
  ones a contributor must follow.

## Which page owns which fact

One fact, one page (writing rule 6). When a fact appears elsewhere, it is a
link to this owner.

| Fact                                                     | Owner page                         |
| -------------------------------------------------------- | ---------------------------------- |
| Settings, secrets names, feature flags                   | `reference/configuration.md`       |
| Endpoints, operations, error codes                       | `reference/api.md`                 |
| What counts as breaking, deprecation, supported versions | `reference/compatibility.md`       |
| Upstream endpoints, timeouts, retries, error mapping     | `reference/integrations.md` (`cross-cutting.md` states the policy and links it) |
| CORS, host checks, public surface of each route          | `security/index.md` (`reference/api.md` links it) |
| Contract versions and support ends                       | `reference/compatibility.md` (`quality/compatibility-matrix.md` owns which clients are tested) |
| Contribution checklist                                   | `getting-started/development-workflow.md` (`CONTRIBUTING.md` is short and links it) |
| Log events, metrics, analytics events and fields         | `reference/events.md`              |
| Tool names, descriptions and schemas seen by a model     | `reference/model-contract.md`      |
| Exported symbols of a library                            | `reference/public-api.md`          |
| Teams, owners, contacts, escalation                      | `overview/ownership.md`            |
| Terms and acronyms                                       | `overview/glossary.md`             |
| Scope, non-goals, constraints, success metrics           | `overview/product.md`              |
| Business rules and error flows of one use case           | `functional/<domain>/<use-case>.md` |
| Coding standards a contributor must follow               | `getting-started/development-workflow.md` |
| What to change when upgrading a major version            | `guides/migrating-to-v<N>.md`      |
| Environments, URLs, pipeline stages                      | `operations/environments.md`       |
| Release steps, rollback                                  | `operations/release.md`            |
| SLOs, dashboards, alerts                                 | `operations/observability.md`      |
| Symptoms and fixes in production                         | `operations/runbook.md`            |
| Symptoms and fixes for developers                        | `getting-started/troubleshooting.md` |
| Data stores, owners, lifecycle                           | `architecture/data.md`             |
| Personal data, legal basis, retention (logs included)    | `security/privacy.md` (`events.md` and `observability.md` link it) |
| Controls, secrets handling, public surface               | `security/index.md`                |
| Limits, latency, availability (today and target)         | `quality/quality-requirements.md`  |
| Open risks, gaps and technical debt                      | `risks.md` (code-level architecture debt may stay in an existing `architecture-debt.md`, linked from it) |
| Why a structural choice was made                         | `adr/NNNN-*.md`                    |
| Template version, modules, code-to-doc map, generators   | `docs-guide.md`                    |

## Template versioning

The template follows semantic versioning (see `CHANGELOG.md` of this skill):

- **Major:** a core page is renamed, moved or removed, or a mandatory section
  is removed or renamed. Projects need a migration.
- **Minor:** a page, module or section is added, or a rule is added. `audit`
  reports the new items as missing.
- **Patch:** wording, examples, guidance comments.

Each project records the version it follows in `docs/docs-guide.md`; `audit`
reports what changed since that version.
