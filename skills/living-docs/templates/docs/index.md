---
title: <Project name> documentation
description: Map of the <project name> documentation, by audience.
---

<!-- template
path: docs/index.md
type: reference
tier: core
readers: every reader, as the entry point
sources: the docs tree
done when:
  - Every page under docs/ is linked exactly once, directly or through its folder index (adr/index.md links the ADRs, functional/index.md the use cases, docs-guide.md the generated pages)
  - Root files outside the site (CHANGELOG.md) are named as text when the site cannot link them
  - Each link has one line saying what the reader gets there
  - Sections follow audiences, not folders
-->

# <Project name> documentation

<!-- For: every reader. Answers: what is this documentation and how is it kept true? Two sentences: what the docs cover, that they live with the code and change in the same pull requests. Link README.md for setup and docs-guide.md for how the docs work. -->

## Start here

<!-- For: anyone new. Answers: what do I read first? overview/product.md, overview/glossary.md, getting-started/local-setup.md, overview/ownership.md. -->

## Developers

<!-- For: developers changing the code. Answers: how do I work here and where do I look things up? getting-started/*, reference/*, guides/*. -->

## Reviewers and architects

<!-- For: tech leads, architects, security reviewers. Answers: how is it built and why? architecture/*, adr/index.md, security/*, quality/*. risks.md is linked once, under Product and stakeholders. -->

## Operations and support

<!-- For: whoever runs it or answers users. Answers: how do I deploy, watch and fix it? operations/*, reference/events.md. Omit the section when the deployed module is off. -->

## Product and stakeholders

<!-- For: product owners, managers, partner teams. Answers: what does it do, what is it worth, what is at risk? overview/product.md, functional/index.md (use-cases module), quality/quality-requirements.md, risks.md, CHANGELOG.md. -->
