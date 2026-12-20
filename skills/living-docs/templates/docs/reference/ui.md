---
title: UI reference
description: Every screen, component or widget of <project name>, its states, and every deviation from the design system.
---

<!-- template
path: docs/reference/ui.md
type: reference
tier: module ui
readers: frontend developers, designers, testers
sources: route or page definitions, component folders, design-system imports and overrides, CSP or embedding configuration, design files the user links
done when:
  - Every page, screen or embeddable unit is listed with its states (loading, empty, error)
  - Every override of the design system is listed with why and a removal condition
  - Browser or host support links quality/compatibility-matrix.md
-->

# UI reference

<!-- For: a frontend developer or designer. Answers: what does the UI consist of? Link the design files, the design system and the living catalogue (Storybook, Ladle, a preview route) when one exists: the catalogue owns props and visual states, this page owns where each unit is used and why it deviates. -->

## At a glance

<!-- For: a designer, a tester. Answers: what screens or units exist and where are they used? -->

| Screen or component | Purpose    | Used in   | Design link |
| ------------------- | ---------- | --------- | ----------- |

## <Screen or component>

<!-- For: a developer changing it. Answers: what does it take, show and do in each state? -->

- **Inputs:**
- **States:** loading, empty, error, <others>
- **Actions:**
- **Embedding and security policy:** <CSP, iframe, host constraints, or None>

## Rendering and SEO

<!-- For: a frontend developer, an SEO owner. Answers: how is each page rendered and indexed? Table: route or page type, rendering mode (static, server, client, incremental), cache lifetime, canonical and hreflang rules, structured data, robots. "None: not indexed (embedded widgets, authenticated app)" when nothing is public. -->

| Route or page type | Rendering | Cached for | Indexed | Notes |
| ------------------ | --------- | ---------- | ------- | ----- |

## Content mapping

<!-- For: a developer and a content author. Answers: which CMS or backend block renders as which component, and what happens with an unknown one? Table: block or content type, component, required fields, fallback. "None: content is not driven by a CMS" when it is not. -->

| Block or content type | Component | Required fields | When unknown or invalid |
| --------------------- | --------- | --------------- | ----------------------- |

## Design system

<!-- For: a designer, a developer. Answers: which design system and version, and where do we deviate? -->

| Deviation | Where     | Why    | Remove when |
| --------- | --------- | ------ | ----------- |

## Performance budget

<!-- For: a frontend developer. Answers: what limits apply to bundle size and loading metrics, and where are they checked? "None: no budget" is acceptable but should be a row in risks.md. -->
