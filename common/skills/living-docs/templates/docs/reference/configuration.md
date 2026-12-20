---
title: Configuration
description: Every setting, secret and feature flag <project name> reads, with type, default and source.
---

<!-- template
path: docs/reference/configuration.md (or reference/generated/configuration.md when generated)
type: reference
tier: core
readers: developers, operators, reviewers checking a deployment
sources: the configuration schema (zod, pydantic, Spring properties, env parsing), example env files, secret-store parameter files, flag definitions; names and defaults only, never values from real env files
done when:
  - Every setting the code reads is listed, and nothing it does not read
  - Secrets are marked as such and their value never appears
  - Settings required together are grouped
  - If the table can be generated from the schema, it is generated and this page says so with the command
  - For a library: its options; "None: no configuration" if it truly has none
-->

# Configuration

<!-- For: anyone setting up an environment. Answers: what can be configured and where does each value come from? One paragraph: when configuration is read and validated, what happens on an invalid value. Link operations/environments.md for per-environment sources. If generated: "Generated from <source>. Do not edit: run `<command>`." -->

## Settings

<!-- For: an operator. Answers: what does each setting do, and must I set it? When configuration is layered (base file, profile or environment files, external overrides, as with Spring profiles), add one column per profile or a short "Where each layer comes from" paragraph before the table. -->

| Name     | Type   | Allowed values | Default | Required | Source                    | Secret |
| -------- | ------ | -------------- | ------- | -------- | ------------------------- | ------ |
| `<NAME>` | <type> | <values>       | <value> | Yes / No | Env / secret store / file | Yes / No |

## Settings required together

<!-- For: an operator. Answers: which settings only work as a group? "None:" when there is no such group. -->

## Feature flags

<!-- For: a product owner, an operator. Answers: what can be switched on or off, how fast does it apply, and when does the flag go away? Release flags have a removal condition; permanent switches say "permanent". "None: no feature flags" when there are none. -->

| Flag     | Default | Applies          | What it changes | Owner  | Remove when              |
| -------- | ------- | ---------------- | --------------- | ------ | ------------------------ |
| `<flag>` | Off     | Live / restart   | <one line>      | <role> | <condition> or permanent |
