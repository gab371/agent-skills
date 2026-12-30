---
name: slop-to-spec
description: >-
  Translates casual, vague, or non-technical prompts ("slop prompts") into concrete,
  engineering-grade technical specifications grounded in the active repository's stack,
  architecture, and conventions, teaches key domain vocabulary, and asks for confirmation
  before writing code. Works for any language or domain (web, mobile, backend, CLI,
  data, 2D/3D games). Use whenever the user sends an unstructured feature, UI,
  architecture, performance, reliability, visual, or networking request, or asks to
  rewrite/upgrade a prompt into a technical spec.
---

# Slop-to-Spec (Language- & Domain-Agnostic)

Translates a rough idea into a verifiable technical specification *before* editing code, so every iteration targets clean engineering quality and respects the active project's stack, architecture, and constraints.

## Reference Vocabulary Maps

Read only the reference pack that matches the prompt:
- General software (UI/UX, architecture, performance, data, API/networking, testing, security): [vocab-map.md](./references/vocab-map.md)
- Optional domain pack for 3D / WebGL / shaders / real-time game physics & P2P sync: [vocab-gamedev-3d.md](./references/vocab-gamedev-3d.md)

## Fast-Path Bypass (Do Not Create Friction)

Skip the confirmation gate and execute directly **only** when:
- The prompt starts with `direct:` or `go:` (explicit bypass).
- The request is a trivial micro-tweak (single numeric value, hex color, typo, label text, or simple file lookup).

## Shorthand Macros

Recognize these compact triggers inside any user prompt and expand them automatically in the spec:
- **`juice`**: Add tactile visual/audio feedback layers (micro-animations, transitions, state pulses, haptic/SFX cues, motion polish).
- **`lookdev`**: Run a visual polish pass (layout hierarchy, contrast, spacing, typography, palette/lighting, states: loading/empty/error/hover/focus).
- **`perf`**: Audit the relevant runtime bottlenecks (render/rebuild churn, draw calls, memory/GC allocations, bundle/asset weight, N+1 queries, latency).
- **`qa`**: Add deterministic unit/integration checks plus end-to-end or visual/runtime verification (zero console/log errors, responsive/viewport checks, edge cases).
- **`slice`**: Force minimal vertical-slice scope (smallest working end-to-end version first; defer extra variants, polish, or secondary screens).

## Mandatory Workflow

When triggered on a casual, vague, or multi-part prompt:

1. **STOP — Do not write or edit code yet.**
2. **Decode the Intent (1–2 sentences):** Restate what the user should *experience*, *see*, or *achieve*, plus the concrete scope (vertical slice vs refactor vs polish pass). If the user shared a screenshot, sketch, error log, or example, extract concrete cues (layout, palette, contract, failure mode, motion).
3. **Rewrite as a Pro Spec:** Output a tight, copy-paste-ready specification with these exact blocks:
   - **Goal & Exact Terms:** Rewrite the request using precise domain vocabulary (from [vocab-map.md](./references/vocab-map.md), or [vocab-gamedev-3d.md](./references/vocab-gamedev-3d.md) for 3D/game prompts).
   - **Architecture & Guardrails:** Map each change to the **current repository's** actual layers, folders, and conventions (inspect `AGENTS.md`, `README.md`, or directory layout if needed — never assume a fixed framework). Respect:
     - Separation of concerns (pure domain logic isolated from UI, I/O, and framework glue).
     - Project conventions, existing dependencies, and test/lint tooling.
     - Explicit constraints (offline-first, deterministic simulation, auth/security boundaries, API compatibility, no unnecessary paid/account-gated SaaS unless requested).
   - **Acceptance Criteria (Measurable):** 3–5 concrete checks (numeric budgets, behavior invariants, edge cases, target frame rate or latency, zero lint/runtime warnings, responsive breakpoints if UI).
   - **Verification Plan:** How you will prove it works once executed (exact test suites, static analysis/typecheck, build commands, runtime/browser checks, or benchmarks).
   - **Explicit Non-Goals (Anti-Scope):** 1–3 things intentionally *not* built in this pass to prevent bloat.
4. **Teach Me the Words (Max 8 Terms):** Table or concise bullet list of the key technical terms introduced, with a one-sentence plain-language definition (in the user's language) explaining *why* it matters for this task.
5. **Open Ambiguities (0–2 Questions Max):** Only ask if a genuine design trade-off cannot be inferred from the prompt or codebase. Provide concrete options.
6. **Confirm Gate:** End with: *"Tu valides cette spec (`go`), ou tu veux ajuster un terme / un choix avant que je code ?"* (or English equivalent if the user wrote in English).

## Execution Rule

Only start modifying code or running scaffolds after the user confirms (`go`, `ok`, `vas-y`, or revised spec). After implementing, verify every item in **Verification Plan** and report any gap honestly.

## Skill Self-Check

Before presenting a rewritten spec, verify:
- No code was written before confirmation.
- Every casual adjective ("plus beau", "fluide", "propre", "rapide", "ça rame") was replaced with a concrete technical mechanism.
- Boundaries and file paths match the **actual** repository, not a hardcoded stack.
- Acceptance criteria are measurable and paired with a concrete verification plan.
- Terms taught ≤ 8 and genuinely helpful.
