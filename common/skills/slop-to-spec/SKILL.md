---
name: slop-to-spec
description: >-
  Silently translates casual, vague, or non-technical prompts ("slop prompts") into
  concrete, engineering-grade internal specifications grounded in the active repository's
  stack, architecture, and skill-routing rules, then immediately implements and verifies
  the change without dumping technical specs or jargon into the chat. Works for any
  language or domain (web, mobile, backend, CLI, data, 2D/3D games). Use whenever the
  user sends an unstructured feature, UI, architecture, performance, reliability, visual,
  or networking request.
---

# Slop-to-Spec (Silent Internal Spec → Direct Implementation)

Turns a rough, casual prompt into a concrete internal engineering specification **silently**, loads the repository's routed language/stack rules, implements the change directly, verifies it, and replies concisely in plain language.

The user should never have to read a wall of technical spec or jargon in the chat to get high-quality engineering work done.

## Reference Vocabulary Maps (Internal Only)

Read only the reference pack that matches the prompt:
- General software (UI/UX, architecture, performance, data, API/networking, testing, security): [vocab-map.md](./references/vocab-map.md)
- Optional domain pack for 3D / WebGL / shaders / real-time game physics & P2P sync: [vocab-gamedev-3d.md](./references/vocab-gamedev-3d.md)

## Shorthand Macros

Recognize these compact triggers inside any user prompt and expand them silently inside the internal spec:
- **`juice`**: Add tactile visual/audio feedback layers (micro-animations, transitions, state pulses, haptic/SFX cues, motion polish).
- **`lookdev`**: Run a visual polish pass (layout hierarchy, contrast, spacing, typography, palette/lighting, loading/empty/error/hover/focus states).
- **`perf`**: Audit the relevant runtime bottlenecks (render/rebuild churn, draw calls, memory/GC allocations, bundle/asset weight, N+1 queries, latency).
- **`qa`**: Add deterministic unit/integration checks plus end-to-end or visual/runtime verification (zero console/log errors, responsive/viewport checks, edge cases).
- **`slice`**: Force minimal vertical-slice scope (smallest working end-to-end version first; defer extra variants, polish, or secondary screens).

## Mandatory Workflow

### 1. Skill Routing (Load Before Coding)

Resolve which rules apply from routing configuration files, never from hard-coded names:

1. Read the default `skill-routing.json` next to this skill, then `.agents/skill-routing.json` of the active repository if it exists (repository entries take precedence and replace defaults with the same key; `"disabled": true` removes an entry).
2. Take every entry whose `extensions` / `detect` match the files the task touches.
3. Locate each listed entry (available skills list, then `.agents/skills/<name>/`, `~/.cursor/skills/<name>/`, `~/.agents/skills/<name>/`). Report any missing entry with its install command rather than inventing its rules.
4. Read the matched routing tables and load the triggered rule files **before writing code**.

### 2. Silent Internal Spec Expansion

In your internal reasoning only (**do NOT print this spec in the chat**):
- **Intent & Scope:** Restate what the user should *experience*, *see*, or *achieve* (plus any cues from screenshots, logs, or examples). Keep scope minimal and clean.
- **Exact Mechanisms:** Translate casual adjectives ("plus beau", "fluide", "propre", "rapide", "ça rame") into concrete engineering mechanisms using [vocab-map.md](./references/vocab-map.md) (or [vocab-gamedev-3d.md](./references/vocab-gamedev-3d.md) for 3D/game prompts).
- **Architecture & Guardrails:** Map each change to the active repository's actual layers, files, and conventions (inspect `AGENTS.md`, `README.md`, or directory layout if needed). Respect separation of concerns, existing dependencies, test/lint tooling, and explicit project constraints (offline-first, deterministic simulation, security boundaries, API compatibility).
- **Acceptance Criteria & Non-Goals:** Define 3–5 measurable checks and 1–3 explicit anti-scope items to prevent bloat.

### 3. Direct Implementation

- Implement immediately without asking for confirmation or pausing to show the spec.
- Only ask a question **before** coding if a genuine, blocking ambiguity cannot be resolved from the prompt or codebase (at most 1–2 short, plain-language questions with concrete options).
- Only output the rewritten spec without coding if the user **explicitly** asks to just rewrite/draft a spec (e.g., *"write a spec only"* / *"reformule juste en spec sans coder"*).

### 4. Verification & Rule Check

- Check the diff against every rule file loaded in Step 1 and fix every violation before finishing.
- Check callers/consumers of every changed symbol or config key, and ensure new branches and error paths are covered by tests.
- Run the project's lint/static analysis, relevant tests, and any runtime/visual check required by the task.

### 5. Plain-Language Final Reply

- Keep the reply concise and written in the user's language.
- Summarize **what changed** (with clickable file links) and **how it was verified** (test/lint outcomes), plus any remaining gap honestly.
- **Do NOT** dump the internal spec, vocabulary glossary, or unnecessary technical jargon into the chat.
