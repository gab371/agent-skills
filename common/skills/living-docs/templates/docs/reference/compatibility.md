---
title: Compatibility and deprecation
description: What consumers can rely on, what counts as a breaking change, how versions work and how things are retired.
---

<!-- template
path: docs/reference/compatibility.md
type: reference
tier: module api or library
readers: consumers, developers changing a contract, release authors
sources: versioning in manifests and tags, existing deprecation markers in code, CHANGELOG, consumer list from the user
done when:
  - The contract is listed exhaustively (paths, schemas, names, events, exported symbols, model-facing descriptions)
  - "Breaking" has concrete examples for this project's contract
  - Deprecation has a notice period and a way to measure remaining usage, or TO CONFIRM
-->

# Compatibility and deprecation

<!-- For: a consumer deciding whether an upgrade or a change is safe. Answers: what promises does this project make? -->

## The contract

<!-- For: a developer about to change something. Answers: what do consumers rely on? Everything a consumer could break on. -->

## What counts as breaking

<!-- For: a developer and a reviewer. Answers: is my change breaking? Two lists with examples from this project: breaking (removing a field, renaming an operation, tightening validation) and not breaking (adding an optional field). -->

## Versioning

<!-- For: a consumer. Answers: how do I know which version I use, and what does a version number promise? Scheme, where the version is visible (header, path, package version, endpoint). -->

## Deprecation

<!-- For: a consumer and a release author. Answers: how much notice do I get, and how will I know? Notice period, how it is announced (CHANGELOG Deprecated section, headers, logs), how usage is measured before removal, who approves the removal. Each major version links its migration guide (guides/migrating-to-v<N>.md). -->

## Supported consumers and versions

<!-- For: a consumer. Answers: is my client or version still supported? Table of consumers or versions and their support end date. -->

| Consumer or version | Supported until | Notes |
| ------------------- | --------------- | ----- |
