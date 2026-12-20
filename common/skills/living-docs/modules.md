# Modules and how they are detected

Core pages are always written. Modules add pages for what a project actually
is. `init` detects modules from the signals below, shows the result with the
evidence (file paths) and waits for the user to confirm or change it. The
confirmed list is recorded in `docs/docs-guide.md`.

A signal is evidence, not proof: a `Dockerfile` used only for local tooling
does not make a project `deployed`. Show the evidence and let the user decide.
Two frequent false signals:

- Route handlers that only serve the project's own pages (a frontend's
  backend-for-frontend) make `api.md` useful, but not `compatibility.md`:
  propose `api` with that page only, unless other systems call the routes.
- Coding-agent tooling (`.cursor/`, `AGENTS.md`, `CLAUDE.md`, skills, agent
  definitions) is not the `ai` module. `ai` means the product itself calls
  or serves a model.
- A deployable application that also publishes its build to a registry
  (Maven `distributionManagement`, a release plugin, a Spring Boot or other
  executable artifact) is not `library`: `library` means other code imports it.
- Lists of markets, countries or currencies are not `i18n`: `i18n` means
  user-facing text is translated.
- Free-text logging alone does not make `events`; named or structured events,
  metrics or analytics do. Without them, logs are described in
  `cross-cutting.md` (Logging).

| Module         | Adds                                                                                                                  | Signals                                                                                                                                                                                                               |
| -------------- | --------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `deployed`     | `architecture/deployment.md`, `operations/environments.md`, `runbook.md`, `observability.md`, `incidents.md`, `security/threat-model.md` | A pipeline that deploys (deploy stages in CI or CD files, Harness, Jenkins, Argo, Spinnaker), Helm charts, Kubernetes, ECS task definitions or Terraform files, shared CI templates with deploy jobs (GitLab `include:`), per-environment configuration, a `Dockerfile` referenced by a deploy stage, health endpoints |
| `api`          | `reference/api.md`, `reference/compatibility.md`                                                                      | HTTP, gRPC or GraphQL server frameworks (Express, Fastify, NestJS, Spring Web, FastAPI, Gin), route or controller declarations, `openapi.*`, `swagger.*`, `*.proto`, GraphQL schemas, MCP or other protocol servers, request collections (Postman, Bruno, `.http`) |
| `integrations` | `reference/integrations.md`                                                                                           | HTTP clients or generated SDKs calling other systems (axios, fetch wrappers, Feign, WebClient, RestTemplate, gRPC stubs), upstream URLs in configuration, mocks or stubs of upstreams (WireMock, Microcks, MSW, Prism)                       |
| `ui`           | `reference/ui.md`, `quality/accessibility.md`, `quality/compatibility-matrix.md`                                       | React, Vue, Angular, Svelte or server-rendered templates, a browser bundler (Vite, webpack, Next.js), a design system dependency, Storybook, `browserslist`                                                           |
| `data`         | `architecture/data.md` in full, backup and restore in `runbook.md`                                                    | Database drivers or ORMs (JPA, Prisma, TypeORM, SQLAlchemy, Mongoose), a migrations folder (Flyway, Liquibase, Alembic), queue or stream clients (Kafka, SQS, RabbitMQ), object storage clients, a persistent cache       |
| `events`       | `reference/events.md`                                                                                                 | A structured logger with named events, metric registrations (Prometheus, Micrometer, OpenTelemetry, APM agents), analytics or tag-manager calls, published messages or domain events                                   |
| `library`      | `reference/public-api.md`, `reference/compatibility.md`, `quality/compatibility-matrix.md`, `guides/migrating-to-v<N>.md` per major | A package published to a registry (`publishConfig`, `distributionManagement`, release scripts that publish), an `exports` map or public entry points, a monorepo of packages, generated API docs (typedoc, javadoc), an examples folder |
| `ai`           | `reference/model-contract.md`, `quality/model-behaviour.md`, `quality/compatibility-matrix.md`                         | LLM SDKs (OpenAI, Anthropic, Bedrock, Vertex, LangChain), the MCP SDK, prompt files, tool or function definitions, evaluation datasets                                                                               |
| `i18n`         | Translations section in `development-workflow.md`, localisation section in `cross-cutting.md` filled in                | i18n libraries (i18next, react-intl, FormatJS, gettext, Spring MessageSource), locale or translation folders, lists of locales, markets or currencies                                                                |
| `use-cases`    | `functional/index.md`, one `functional/<domain>/<use-case>.md` per business use case                                  | Business rules spread over handlers or services (bookings, payments, eligibility, pricing), controllers named after business actions, tests named after business scenarios, functional specifications the user links, a business audience (product owners, support) for the docs |
| `site`         | Sidebar or navigation wiring, link checking in CI, `docs-guide.md` "Building and previewing" filled in                 | Starlight or Astro, Docusaurus, MkDocs, VitePress, Antora, Sphinx, a docs build job in CI                                                                                                                           |

## Shapes, for a quick sanity check

| Shape                        | Usual modules                                      |
| ---------------------------- | -------------------------------------------------- |
| Backend service or API       | `deployed`, `api`, `integrations`, `events`, often `data` and `use-cases` |
| Web frontend                 | `deployed`, `ui`, `integrations`, `events`, often `i18n` |
| Published library or SDK     | `library`, sometimes `ui` (component library)      |
| AI app or agent server       | `deployed`, `api`, `ai`, `integrations`, `events`  |
| Batch job or worker          | `deployed`, `integrations`, `events`, often `data` |
| Infrastructure-only repository | `deployed`                                       |

## Core pages under each shape

No core page is meaningless for any shape; some answer `None:` with a reason.
This table is the check behind that claim.

| Core page                    | Service                  | Frontend                     | Library                                          |
| ---------------------------- | ------------------------ | ---------------------------- | ------------------------------------------------ |
| `overview/product.md`        | Consumers and their need | Users and journeys           | Consuming teams and their need                   |
| `getting-started/local-setup.md` | Run it locally       | Run it locally               | Build, test and link it into a consumer          |
| `architecture/context.md`    | Callers and upstreams    | Users, backends, CDN         | Consumers and the libraries it builds on         |
| `architecture/containers.md` | Deployable units         | App, edge, backends          | Published packages                               |
| `architecture/flows.md`      | Request paths            | User journeys, rendering     | Main call paths of the public API                |
| `architecture/data.md`       | Stores, caches           | Browser storage, cookies     | `None: holds no data` or caches it keeps         |
| `reference/configuration.md` | Env vars, flags          | Build-time and runtime config | Options the consumer passes                     |
| `security/index.md`          | Boundaries, secrets      | XSS, CSP, tokens in browser  | Supply chain, unsafe inputs it accepts           |
| `security/privacy.md`        | Data inventory           | Cookies, consent, analytics  | `None: processes no personal data` with how it is kept so |
| `quality/quality-requirements.md` | Latency, availability | Web vitals, browser support | Bundle size, runtime cost, supported runtimes   |
| `operations/release.md`      | Deploy and roll back     | Deploy and roll back         | Publish, deprecate, no unpublish                 |
