---
title: Compatibility matrix
description: The hosts, clients, browsers or runtimes <project name> supports, how they differ and the release check on each.
---

<!-- template
path: docs/quality/compatibility-matrix.md
type: reference
tier: module ui or ai (also useful for library)
readers: QA, release authors, support, consumers
sources: browserslist or equivalent, engines fields, host-specific code paths, end-to-end test matrices
done when:
  - Every supported target has a support level
  - Each known difference between targets names the code that handles it
  - The release check per target is written and short
-->

# Compatibility matrix

<!-- For: QA and support. Answers: where is it supposed to work, and how well? -->

## Supported targets

<!-- For: a consumer, support. Answers: is my browser, host or runtime supported? -->

| Target   | Version  | Support level              | Notes |
| -------- | -------- | -------------------------- | ----- |
| <target> | <range>  | Full / degraded / none     |       |

## What differs between targets

<!-- For: a developer. Answers: which behaviours change by target, and where is that handled? -->

## Release check per target

<!-- For: a release author. Answers: what do I check on each target before releasing? Short, ordered checks. -->
