---
name: p2play-architecture
description: Code structure rules for P2Play games and the hub (Vite + React + TypeScript + PeerJS via p2play-core) — core/network/hooks/components layering, pure testable game engine, 300-line file limit, single responsibility, narrow props, Open-Closed card/option config. Use when creating or modifying a P2Play game or hub file, adding a component, hook, engine rule or network action, or when a file grows past 300 lines.
metadata:
  author: Gabriel Bénétoux
  version: "1.0.0"
---

# P2Play architecture

Applies to every P2Play game (`royal-bluff`, `skull-and-roses`, `sheriff-smugglers`, `billard-p2play`, `uno-p2play`, `royal-pirates`, `spy-words`, ...) and to `hub-p2play`. The repository's own `AGENTS.md` / README wins where it differs.

## Layers

```
src/
  core/        pure game logic: types, engine, rules, scoring, decks, sanitize. No React, no PeerJS.
  network/     protocol.ts: game-specific ActionTypes / message types. Transport is p2play-core.
  hooks/       React glue: useGame.ts (engine <-> React), usePeer.ts (thin wrapper), hostActions.ts
  components/  ui/ (generic shadcn) and game/ (lobby, board, panels)
```

1. **`core/` imports nothing from `network/`, `hooks/`, `components/`.** It must run in Node (Vitest). Allowed exceptions: pure helpers of `p2play-core/spectator` and `p2play-core/presence` (e.g. `remapRecordKey`).
2. **Never copy `PeerManager`** into a game. Transport, `usePeer`, spectator, voice, session, presence all come from `p2play-core`.
3. **UI does not know PeerJS.** Components get state and callbacks from hooks; no `DataConnection`, no packet parsing in `components/`.
4. **Game rules never live in React state hooks.** Shuffling, scoring, turn order, validation: `src/core/`, tested without React.
5. **Standalone-first.** The game works alone; hub mode is the same code with `externalPeerManager` (see `p2play-hub-integration`).

## File size

- Target < 300 lines (code, comments and imports included). Hard ceiling 500.
- Past 300 while you edit or add: split in the same change. Typical split: state/effects into a hook (`hooks/useGamePhase.ts`), panels into `components/game/*`, action dispatch out of `useGame` into `hooks/hostActions.ts` (the Uno pattern: a pure `handleHostAction(engine, myPeerId, msg, ...)` function that tests can call).

## Component rules

- **Single responsibility**: one job per hook/component. A hand component renders cards; it does not format packets.
- **Narrow props**: never pass the whole `GameState` to a display component (`Card`, `ScoreBadge`); give it the fields it shows.
- **Depend on callbacks, not managers**: receive `onAction(...)` and state via props/hooks so the component renders in isolation.
- **Open-Closed**: card types, decks, options are declarative records (`cards.ts`, `decks.ts`). Adding a card = adding an entry, not another `if (card.id === ...)` in the engine. See `p2play-pre-game-config`.

## Engine conventions seen in the games

- One engine class (`UnoGameEngine`, `RoyalBluffEngine`) owning `state`, with methods the host calls: `addPlayer`, `addSpectator`, `startGame`, `setConfig`, plus `markDisconnected` / `isDisconnected` / `remapPlayerId` / `removePlayer` (see `p2play-presence-reconnect`).
- Per-viewer state filtering in `core/sanitize.ts` (`sanitizeForPlayer`, `sanitizeForSpectator`): clone, hide opponents' private data, drop the draw pile. The host broadcasts one sanitized state per recipient, never the raw state.
- Dead-simple determinism for tests: fixtures that bypass the shuffle (`dealFixed`), no `Math.random` inside rules you want to assert on (see `p2play-testing`).

## Pitfalls

- Hooks and UI in one file, PeerJS subscriptions inside components.
- Hardcoding deck composition or block options in the engine.
- Transmitting secrets (hands, roles) in the broadcast state; always sanitize per viewer.
- Hardcoding a deploy base path: keep Vite `base: './'` so the game works under a GitHub Pages sub-folder.
- `define` nested in `build` in `vite.config.ts`: it goes at the root of the config object.
- Dual React (`Invalid hook call`, black screen): `resolve.dedupe: ["react", "react-dom"]`, and no nested `react` inside a `file:../p2play-core` install.
