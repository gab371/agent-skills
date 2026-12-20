---
name: p2play-testing
description: Testing conventions for P2Play games and the hub — Vitest on the pure core engine with fixtures that bypass the shuffle, host-action security tests, Playwright smoke and E2E (dev server per game, window.__testHooks__, two-browser-context hub tests asserting the guest), CI test job. Use when writing or fixing tests in a P2Play game, hub-p2play or p2play-core, adding test hooks or fixtures, or configuring vitest/playwright.
metadata:
  author: Gabriel Bénétoux
  version: "1.0.0"
---

# P2Play testing

Three layers, from cheapest to most realistic. Follow what the game already has before adding a new style.

## 1. Engine unit tests (Vitest, Node)

- Config in `vite.config.ts`: `test: { environment: "node", include: ["src/**/*.test.ts"] }`; script `"test": "vitest run"`. Tests live in `src/core/__tests__/`.
- `core/` is pure, so tests need no React, no PeerJS, no DOM.
- Shared helpers in `__tests__/testHelpers.ts` (Uno): `setupPlayers(ids, config)` builds an engine with seated players and started game; `dealFixed(engine, { top, hands, activeId, drawPile })` **bypasses the shuffle** with fixed cards and an active player; `card(id, color, rank)` builds cards. Reset any global id sequence (`resetCardSeq(0)`) for stable ids.
- Per feature: base rules, each house rule/deck, scoring, end of game, and `remapPlayerId` with every keyed structure filled (`p2play-presence-reconnect`).
- **Host action security tests**: call the pure `handleHostAction(engine, myPeerId, msg, ...)` with a forged packet and assert nothing changed: stale `turnNonce`, spoofed `payload.playerId`, out-of-turn action, config change by a non-host, `JOIN_GAME` rename. Example: 20 stale `DRAW` dispatches leave the hand unchanged.
- Fakes over mocks when a dependency holds state; `vi.fn()` for plain delegation (see `testing-strategy`).

## 2. Per-game Playwright (standalone, one browser)

- `playwright.config.ts`: `testDir ./tests`, `workers: 1`, `fullyParallel: false`, `retries: CI ? 2 : 0`, `timeout 60_000`, `trace: on-first-retry`, chromium only, `webServer: npx vite --port <unique> --strictPort` (a distinct port per game, e.g. 3017 for Uno) with `reuseExistingServer: !CI`.
- Smoke test: home lobby renders (heading, create-table button).
- Rules E2E without PeerJS: `window.__testHooks__` (Royal Bluff `src/testHooks.ts`), exposed **only in dev/non-production builds**: `createEngine`, `forceHands`, `forceCoins`, `setPhase`, `act(method, args)`, `getState`, `getEngine`. Deterministic by forcing state; no seeded RNG, no second browser. A test checks the hooks exist in dev; the production build must strip them.
- Do not let a debug flag leak to production (`VITE_ALLOW_DEBUG_MODE`, default on in `vite`, off in production builds).

## 3. Hub E2E (two browser contexts)

`hub-p2play/tests/hub-games.spec.ts` pattern, hub port from `HUB_PORT` (default 3004), games downloaded first (`node download-games.js`):

1. Host context creates a salon, reads the 6-letter code.
2. Guest context joins by code; poll until the host lists 2 connected players.
3. Per game: launch from the hub, the host reaches the pre-game lobby (games do not auto-start), configure, "Lancer la partie", play one round action, return to the hub lobby.
4. Collect `console` errors and `pageerror` per page (informational).

**Assert the guest as well as the host** (seats visible, deck/theme synced, a board marker). A host-only assertion stays green while the guest sees 0 players. `__testHooks__` suites do not cover PeerJS identity or sync.

## 4. CI

Game `deploy.yml`, job `smoke-test` on every PR and push (Node 24): `npm install`, `npm test` (when the game has Vitest), `npx playwright install --with-deps chromium`, `npx playwright test`, upload `playwright-report/` (14 days). `deploy` runs only on non-PR events and `needs: smoke-test`. `p2play-core` CI runs `npm run typecheck` and `npm run build`; its `npm test` (session helpers only) is not in the CI workflow, run it locally.

## Checklist for a new game

- [ ] `src/core/__tests__/` with helpers + base rules + action security.
- [ ] `playwright.config.ts` with a unique port, one smoke test.
- [ ] Test hooks (dev only) if the rules need deterministic E2E.
- [ ] Hub spec updated for the new `key` (launch, one round, return, guest assertion).
