---
title: Data
description: What data <project name> holds or copies, where, for how long, and who owns it.
---

<!-- template
path: docs/architecture/data.md
type: reference + explanation
tier: core (full with the data module, short otherwise)
readers: developers, architects, privacy and security reviewers
sources: database schemas and migrations, ORM models, caches, queues, object storage, in-memory stores, files written at runtime
done when:
  - Every store the code writes to is listed, including caches and temporary files
  - Each entry says whether this system is the source of truth or holds a copy
  - Without the data module: the page lists in-memory and cached data and says "None: no persistent store"
-->

# Data

<!-- For: anyone asking "where is this stored?". Answers: what data exists here? One paragraph. Personal data and retention are owned by security/privacy.md: link it, do not restate it. -->

## Stores

<!-- For: a developer or privacy reviewer. Answers: where is data kept, and who owns it? With the data module off and no store at all, this page is one paragraph under Stores and the other sections are deleted. Say for each store whether this system writes it or only reads it, and which system fills it when it only reads. -->

| Data   | Store             | Source of truth   | Owner  | Retention               |
| ------ | ----------------- | ----------------- | ------ | ----------------------- |
| <data> | <database, cache> | This system / <X> | <team> | <duration or link>      |

## Model

<!-- Module data only. For: a developer changing the schema. Answers: how are the owned entities related? ER or class diagram in Mermaid, only for data this system owns. For stores it only reads, describe the shape it relies on and link the owner's documentation. -->

## Lifecycle and migrations

<!-- Module data only. For: a developer writing a migration. Answers: how is data created, changed and deleted, and how do schema changes ship? Migration tool, order relative to deployment, rollback. "None: read-only consumer, <owner system> writes and migrates <store>" when this system never writes. -->

## Caches and copies

<!-- For: a developer debugging stale data. Answers: what is copied from elsewhere, how long it lives and how it is refreshed or invalidated? -->
