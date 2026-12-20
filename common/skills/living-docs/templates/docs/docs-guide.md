---
title: How these docs work
description: Where the documentation lives, how it is written, generated, built and kept true to the code.
---

<!-- template
path: docs/docs-guide.md
type: explanation + how-to
tier: core
readers: anyone writing or reviewing documentation, the /living-docs command itself
sources: the docs tree, the docs site configuration, generators, CI checks, the chosen modules
done when:
  - The Template table is filled: the /living-docs command reads it to know the version, modules and language
  - Every generated page is listed with its command and its drift check
  - The code-to-doc map covers every top-level source folder, CI and deployment configuration
-->

# How these docs work

<!-- For: a contributor about to edit a page. Answers: what are the rules here? One paragraph, then the sections below. -->

## Template

<!-- For: the /living-docs command and a maintainer upgrading the template. Answers: which template version and modules does this project follow? Keep this table exactly in this shape; the command parses it. -->

| Key              | Value                                       |
| ---------------- | ------------------------------------------- |
| Template version | <x.y.z>                                     |
| Modules          | core, <module>, <module>                    |
| Language         | <English>                                   |
| Translations     | None                                        |
| Format           | Markdown                                    |
| ADR naming       | `NNNN-slug`                                 |
| Path mapping     | None                                        |
| Code-to-doc map  | [Below](#code-to-doc-map) or `<other path>` |

## Where docs live and why

<!-- For: a contributor. Answers: why docs in the repository, and what stays elsewhere? Docs-as-code in the same pull request as the code; what lives in the wiki, the tracker or the design tool, and the rule that the repository is the source for technical content (a wiki page links here, it does not hold its own copy). When the project keeps template pages at other paths, list the mapping here and set Path mapping to "Below". Link the ADR if one exists. -->

## Writing rules

<!-- For: a writer. Answers: how is a page written here? Link or inline the writing rules: front-matter, one H1, relative links, Mermaid, the TO CONFIRM marker, one fact per page, no secrets or personal data. -->

## Generated pages

<!-- For: a contributor whose change touches a generated table. Answers: how do I refresh it, and what fails if I do not? "None:" with a reason when nothing is generated. -->

| Page                                 | Generated from | Command     | Drift check            |
| ------------------------------------ | -------------- | ----------- | ---------------------- |
| `reference/generated/<page>.md`      | `<source>`     | `<command>` | `<test or CI step>`    |

## Code-to-doc map

<!-- For: the author of any pull request, and /living-docs update. Answers: which pages must I update when I change this path? One row per code area; several rows can apply to one change. Every page path must exist. -->

| When this changes | Update               |
| ----------------- | -------------------- |
| `<path or glob>`  | `<page>`, `<page>`   |

## Building and previewing

<!-- For: a contributor checking how a page renders. Answers: how do I see the site locally and where is it published? Commands, URL, which CI job builds it and what fails the build (broken links, missing title). "None: no docs site, pages are read in the repository browser." when there is no site. -->

## Keeping it true

<!-- For: maintainers. Answers: how does the documentation stay correct over time? The pull request Documentation section, /living-docs update on every change, /living-docs audit cadence (for example before each release), who acts on the audit. -->
