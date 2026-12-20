---
title: Local setup
description: From a fresh machine to a running <project name> and a first tested change.
---

<!-- template
path: docs/getting-started/local-setup.md
type: tutorial
tier: core
readers: a developer joining the team or contributing for the first time
sources: version files (.nvmrc, .tool-versions, .sdkmanrc, pom.xml java.version, Gradle toolchains, the Maven or Gradle wrapper, go.mod, pyproject.toml, toolchain files), package manifests, registry configuration, env schema and example env file, scripts, health check
done when:
  - Someone new follows it top to bottom without help, and the time it took is written at the top
  - Every step has the command and its expected output
  - Every access request says who grants it and how long it takes
  - No secret value appears; the page says where each secret comes from
-->

# Local setup

<!-- For: a newcomer. Answers: how long will this take and what will I have at the end? "About <N> minutes once access is granted. At the end, <project> runs locally and you have made and tested a small change." Refresh the time when the page changes. -->

## Before you start

<!-- For: a newcomer, on day one. Answers: what must I request or install first? Access first, because it takes time. -->

| Need                     | Version or scope | How to get it                 | Delay   |
| ------------------------ | ---------------- | ----------------------------- | ------- |
| <runtime>                | <version file>   | <version manager command>     | —       |
| <registry or repo access> | <scope>         | <who grants it, request link> | <delay> |

## Get the code and the dependencies

<!-- For: a newcomer. Answers: how do I install, including private registries? Commands, the expected output, and the error you get when registry authentication is missing (link troubleshooting). -->

## Configure

<!-- For: a newcomer. Answers: what is the minimum configuration to run locally, and where do secrets come from? Copy the example file, the few values to change, how to obtain secrets (secret store, generator command), never a value. Link reference/configuration.md for the full list. -->

## Run

<!-- For: a newcomer. Answers: how do I start it and know it works? Start command, the URL or output, the health check and its expected answer. When the project is used through a client (an MCP or AI host, a mobile app, another service), how to connect one locally (tunnel, inspector, test client). -->

## Run without the upstreams

<!-- For: a newcomer without upstream access yet, a tester. Answers: can I run and try it without real upstream systems? Mocks or stubs (MSW, WireMock, Microcks, Prism), seed data, request collections (Postman, Bruno, .http files) and how to load them. "None: every upstream is needed" with the access row above is acceptable. -->

## Make a first change

<!-- For: a newcomer. Answers: how does a change go from edit to green tests? A small, safe change (a label, a log message), the test command, how to see the result. Revert it afterwards. -->

## Next steps

<!-- For: a newcomer. Answers: what do I read next? development-workflow.md, architecture/context.md, overview/glossary.md. -->
