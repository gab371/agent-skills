---
title: Release and rollback
description: How a version of <project name> is cut, published or deployed, announced and rolled back.
---

<!-- template
path: docs/operations/release.md
type: how-to
tier: core (deployed services deploy, libraries publish)
readers: release authors, operators, consumers of a library
sources: release scripts and pipeline stages, tag conventions, publishing configuration (registry, publishConfig), change management requirements, CHANGELOG
done when:
  - A release author can cut a release from this page alone
  - Rollback says how, how long it takes and what cannot be rolled back (migrations, published packages)
  - Change management steps (approvals, change tickets) are listed when the organisation requires them
-->

# Release and rollback

<!-- For: a release author. Answers: how do I ship a version, and undo it? -->

## Versioning

<!-- For: a release author, a consumer. Answers: how is the version chosen and where does it appear? Link CHANGELOG.md and reference/compatibility.md. -->

## Cutting a release

<!-- For: a release author. Answers: what are the steps, in order? Numbered steps with commands, including updating CHANGELOG.md. For a library: build, publish, tag, announce. For a service: promotion through environments (link environments.md).  Releases through a store or directory (app stores, AI host directories, marketplaces) get their own subsection: package, review, submission, what happens after publication.-->

1. <step>

## Change management

<!-- For: a release author. Answers: which approvals, change tickets or freeze windows apply? "None:" when there are none. -->

## Rolling back

<!-- For: an operator under pressure. Answers: how do I go back, and how long does it take? What cannot be rolled back (schema migrations, published versions: deprecate and release a fix instead). -->

## Feature flags and progressive rollout

<!-- For: a release author. Answers: can a change be released dark or progressively? Link reference/configuration.md. "None:" when not available. -->
