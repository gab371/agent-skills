# Vocabulary Map (`slop` → Pro Spec — General Software)

Quick translation reference for turning casual requests into concrete engineering specs across **any language or stack** (Web, Mobile, Backend, CLI, Data, Games).

For 3D rendering, shaders, arcade physics, WebGL performance, and real-time P2P game sync, see [vocab-gamedev-3d.md](./vocab-gamedev-3d.md).

## 1. UI / UX & Visual Polish ("plus beau / moderne / propre")

| Casual phrase ("slop") | Pro technical term | Concrete engineering meaning |
| --- | --- | --- |
| « plus joli / plus pro » | **Design tokens + typographic hierarchy + spacing scale** | Centralize palette, spacing, radii, and text styles in a shared theme instead of ad-hoc inline values. |
| « ça déborde / cassé sur tel » | **Adaptive responsive layout (breakpoints, flex/wrap, max-width constraints)** | Adapt layout strictly to available container width (not device type) and prevent overflow at phone and desktop widths. |
| « l'interface fige / on sait pas ce qui se passe » | **Explicit async state matrix (`loading` / `empty` / `error` / `success`)** | Render purposeful feedback for every state, including retry/recovery paths and disabled controls during submission. |
| « accessible / lisible » | **WCAG contrast ratio + semantic labels + focus/keyboard navigation** | Ensure readable foreground/background contrast, tap-target sizing, and keyboard/screen-reader accessibility. |
| « trop chargé / fouillis » | **Progressive disclosure + information hierarchy** | Surface primary actions and summaries first; move dense details behind expandable panels, tabs, or detail sheets. |
| « animations fluides / vivant » | **Hardware-accelerated transitions + micro-interactions + reduced-motion support** | Animate opacity/transform cleanly, avoid layout thrash, and respect OS reduced-motion preferences. |

## 2. Architecture & Maintainability ("code propre / modulable")

| Casual phrase ("slop") | Pro technical term | Concrete engineering meaning |
| --- | --- | --- |
| « tout est mélangé » | **Layered separation of concerns (domain / data / presentation)** | Keep pure business rules isolated from UI rendering, network clients, and storage adapters. |
| « facile à tester » | **Dependency injection + pure functions + deterministic clock/RNG** | Pass storage, HTTP, clock, and RNG interfaces explicitly so tests run fast and deterministically in memory. |
| « éviter de tout casser » | **Schema versioning + contract tests + backward-compatible migrations** | Version persisted/serialized payloads and keep explicit validation (`FormatException`/typed errors) instead of silent fallbacks. |
| « trop gros fichier » | **Cohesive module decomposition + single responsibility** | Split bloated files by domain capability with narrow public APIs and clear boundaries. |
| « éviter les bugs bizarres » | **Strict typing + exhaustive pattern matching + fast-fail validation** | Validate inputs at boundaries, eliminate implicit casts/nulls, and handle every enum/union variant explicitly. |

## 3. Performance & Scalability ("ça rame / lent / lourd")

| Casual phrase ("slop") | Pro technical term | Concrete engineering meaning |
| --- | --- | --- |
| « la liste lag » | **Virtualized / lazy rendering + memoized selectors / keys** | Render only visible items (`ListView.builder`, windowing, pagination) and avoid unnecessary full-tree rebuilds. |
| « l'appel API est lent » | **Query profiling + N+1 elimination + pagination + bounded caching** | Batch database/API reads, index hot columns, cap payload sizes, and cache with explicit invalidation rules. |
| « l'app met du temps à démarrer » | **Lazy loading / code splitting + asset compression + deferred initialization** | Defer non-critical imports/services, compress persisted/static assets, and avoid blocking the main thread on startup. |
| « ça bloque l'interface » | **Background offloading (worker / isolate / async queue)** | Move heavy CPU parsing, compression, or batch simulation off the UI/event-loop thread. |
| « la sauvegarde grossit trop » | **Compact serialization + retention cap + archival summarization** | Trim high-volume logs to a fixed window and fold historical records into compact summaries. |

## 4. State, Concurrency & Reliability ("ça bug parfois / désynchro")

| Casual phrase ("slop") | Pro technical term | Concrete engineering meaning |
| --- | --- | --- |
| « parfois ça double-clique / envoie 2 fois » | **Idempotency + in-flight locking / debouncing** | Guard mutating actions against duplicate triggers and ensure retries do not duplicate side effects. |
| « données pas à jour / incohérentes » | **Single source of truth + atomic state transitions** | Derive computed views from one canonical state object rather than syncing duplicate mutable copies. |
| « quand y'a plus d'internet » | **Offline-first persistence + optimistic updates + retry/conflict policy** | Persist locally first, surface sync status clearly, and define deterministic conflict resolution. |
| « crash silencieux » | **Explicit error boundaries + structured logging + graceful degradation** | Catch expected failures at boundaries with actionable context instead of swallowing exceptions. |

## 5. API, Security & Data Integrity ("sécurisé / pas de triche")

| Casual phrase ("slop") | Pro technical term | Concrete engineering meaning |
| --- | --- | --- |
| « pas de triche / sécurisé » | **Server/host-authoritative validation + server-derived identity** | Never trust client-supplied prices, roles, scores, or user IDs; validate every command against canonical state. |
| « protéger les accès » | **Authentication vs authorization (RBAC/ownership checks) + rate limiting** | Verify both identity and resource-level permissions on every mutating or sensitive endpoint. |
| « pas de fuite de secrets » | **Environment-based config + secret redaction + gitignore hygiene** | Keep API keys/tokens out of source control, client bundles, and error logs. |

## 6. Testing & Verification ("vérifie que ça marche")

| Casual phrase ("slop") | Pro technical term | Concrete engineering meaning |
| --- | --- | --- |
| « teste que ça marche » | **Test pyramid (unit + integration/contract + critical-path E2E)** | Test pure rules exhaustively in unit tests, boundaries in integration tests, and core journeys end-to-end. |
| « évite les régressions » | **Regression test reproducing the bug before/with the fix** | Lock down exact failure inputs and invariants in an automated test so the issue cannot silently return. |
| « vérifie l'équilibrage / les stats » | **Statistical / property-based simulation suite (fixed seed)** | Run hundreds/thousands of deterministic trials asserting invariant bounds (rates, drift, conservation). |
