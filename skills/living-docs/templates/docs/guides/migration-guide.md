---
title: Migrating from <X> to <Y>
description: What breaks between <project name> <X> and <Y>, and how to upgrade step by step.
---

<!-- template
path: docs/guides/migrating-to-v<Y>.md
type: how-to
tier: module library (one per major version), also api when a contract version is retired
readers: consumer developers upgrading
sources: the CHANGELOG Breaking and Removed entries between the two versions, the diff of the public API, deprecation markers in the code
done when:
  - Every Breaking or Removed entry of CHANGELOG.md between X and Y has a step here
  - Each step shows before and after code
  - The guide says how to check the upgrade worked, and which versions of peers are needed
  - Linked from CHANGELOG.md (the Y entry) and reference/compatibility.md
-->

# Migrating from <X> to <Y>

<!-- For: a consumer planning the upgrade. Answers: how big is this, and must I do it now? Effort, support end of X (link compatibility.md), what you gain. -->

## Before you start

<!-- For: the consumer. Answers: what must already be true? Runtime and peer dependency versions, a clean test suite, the last version of X installed. -->

## Breaking changes

<!-- For: the consumer doing the work. Answers: what do I change, exactly? One subsection per change, in the order they should be done. -->

### <Change>

- **Why:** <reason>
- **Before:**

```text
<old usage>
```

- **After:**

```text
<new usage>
```

## Deprecated, still working

<!-- For: the consumer. Answers: what can wait, and until when? -->

## Check the upgrade

<!-- For: the consumer. Answers: how do I know I am done? Tests to run, warnings that must have disappeared. -->
