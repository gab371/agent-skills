---
name: slop-to-spec
description: >-
  Translates casual, vague, or non-technical game development prompts ("slop prompts")
  into concrete, engineering-grade specs grounded in Three.js, arcade kart physics,
  AAA visual/game-feel terminology, and P2Play (p2play-core) constraints, teaches
  key domain vocabulary, and gets confirmation before writing code. Use whenever the
  user sends an unstructured feature, visual, physics, audio, or networking request
  for PeerKart or asks to rewrite/upgrade a prompt into a technical spec.
---

# Slop-to-Spec (3D Arcade Kart / Three.js + P2Play)

Translates a rough idea into a verifiable technical specification *before* editing code, so every iteration aims for polished, arcade-AAA quality without breaking P2Play architecture or using paid/account-gated tools.

Read [vocab-map.md](./references/vocab-map.md) whenever translating casual phrases into 3D graphics, shaders, game feel, physics, audio, or P2P networking terms.

## Fast-Path Bypass (Do Not Create Friction)

Skip the confirmation gate and execute directly **only** when:
- The prompt starts with `direct:` or `go:` (explicit bypass).
- The request is a trivial micro-tweak (single numeric value, hex color, typo, label text, or simple file lookup).

## Shorthand Macros

Recognize these compact triggers inside any user prompt and expand them automatically in the spec:
- **`juice`**: Add visual/audio feedback layers (hitstop/micro-shake, FOV kick, particle bursts, emissive pulse, pitch-mapped Web Audio SFX, squash-and-stretch).
- **`lookdev`**: Run a lighting, PBR material, tone-mapping, environment/HDRI, skybox, shadow, and post-processing polish pass (target AAA readability).
- **`perf`**: Audit `renderer.info` (draw calls, triangles, geometries/textures), instancing/merging, shadow frustum sizing, GC allocations in the render loop, and GLB size.
- **`qa`**: Run deterministic Vitest checks on `src/core/` plus headless browser visual/runtime verification (WebGL console errors, FPS/frame stability, screenshot inspection).
- **`slice`**: Force minimal vertical-slice scope (smallest playable end-to-end version first; defer extra tracks, characters, or polish).

## Mandatory Workflow

When triggered on a casual, vague, or multi-part prompt:

1. **STOP — Do not write or edit code yet.**
2. **Decode the Intent (1–2 sentences):** Restate what the player should *feel* or *see*, plus the concrete scope (vertical slice vs polish pass). If the user shared a screenshot/sketch/video, extract concrete cues (camera angle, palette, lighting contrast, silhouette, motion cadence).
3. **Rewrite as a Pro Spec:** Output a tight, copy-paste-ready specification with these exact blocks:
   - **Goal & Exact Terms:** Rewrite the request using precise domain vocabulary (from [vocab-map.md](./references/vocab-map.md)) — rendering, shaders, kinematics, game feel, audio, P2P sync.
   - **Architecture & Guardrails:** Map where each piece belongs using PeerKart's layout (`src/core/` pure deterministic logic, `src/network/` via `p2play-core`, `src/hooks/` React glue, `src/components/` UI/viewport). Respect:
     - Files `< 300` lines (hard ceiling `500`), zero React/PeerJS inside `src/core/`.
     - Fixed timestep simulation (e.g. `1/60s` accumulator) decoupled from `requestAnimationFrame` rendering.
     - Host-authoritative validation (`senderPeerId`), client-side prediction + snapshot interpolation/reconciliation, and throttled/lossy state updates where supported by `p2play-core`.
     - **100% Free / Open Source / No-Account stack only** (no paid APIs, no cloud SaaS SDKs, no account-gated downloads).
   - **Acceptance Criteria (Measurable):** 3–5 concrete checks (e.g., numeric drift/boost thresholds, draw-call budget, target `60 FPS`, zero WebGL warnings, deterministic test cases, mobile/landscape input check if relevant).
   - **Verification Plan:** How you will prove it works once executed (e.g., `vitest` unit tests, build + `build:lib`, `gltf-transform inspect`, browser screenshot + console check via DevTools/Playwright).
   - **Explicit Non-Goals (Anti-Scope):** 1–3 things intentionally *not* built in this pass to prevent bloat.
4. **Teach Me the Words (Max 8 Terms):** Table or concise bullet list of the key technical terms introduced, with a one-sentence plain-language definition (in the user's language) explaining *why* it matters for PeerKart.
5. **Open Ambiguities (0–2 Questions Max):** Only ask if a genuine design trade-off cannot be inferred (e.g., Mario Kart hop-and-drift vs grip-drift, or local AI bots vs 2P-only). Provide concrete options.
6. **Confirm Gate:** End with: *"Tu valides cette spec (`go`), ou tu veux ajuster un terme / un choix avant que je code ?"* (or English equivalent if the user wrote in English).

## Execution Rule

Only start modifying code or running scaffolds after the user confirms (`go`, `ok`, `vas-y`, or revised spec). After implementing, verify every item in **Verification Plan** and report any gap honestly.

## Skill Self-Check

Before presenting a rewritten spec, verify:
- No code was written before confirmation.
- Every casual adjective ("plus beau", "fluide", "nerveux", "ça rame") was replaced with a concrete technical mechanism.
- No paid or account-required tool/service slipped into the spec.
- P2Play boundaries (`src/core` purity, host authority, dual build) are respected whenever gameplay or networking is touched.
- Terms taught ≤ 8 and genuinely helpful.
