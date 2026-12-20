---
name: p2play-pre-game-config
description: Pattern for pre-game configuration in P2Play games — declarative decks/extensions/helper toggles in core/decks.ts, GameConfig on GameState, lobby-only setConfig, host-only CHANGE_CONFIG, config panel in the lobby, never auto-starting in embedded mode. Use when adding a deck, extension, variant, house rule or helper toggle to a game, or building a game's connected-room lobby configuration.
metadata:
  author: Gabriel Bénétoux
  version: "1.0.0"
---

# Pre-game configuration

For any game that lets the host choose decks, extensions, variants, house rules or helper toggles before launch (Royal Bluff decks, Uno house rules, Skull & Roses, Sheriff themes...). The same pattern across `core`, `network`, `hooks`, `components` keeps games consistent inside the hub.

## 1. Core: declarative definitions

One pure module `src/core/decks.ts` (or `houseRules.ts`): no React, no PeerJS.

```ts
export type DeckId = 'CLASSIC' | 'REFORMATION';
export interface DeckDefinition { id: DeckId; name: string; description: string; /* roles, copies, actions, blockOptions */ }
export const DECKS: Record<DeckId, DeckDefinition> = { /* ... */ };
export const DEFAULT_DECK_ID: DeckId = 'CLASSIC';
export const getDeck = (id: DeckId) => DECKS[id] ?? DECKS[DEFAULT_DECK_ID];
```

- `startGame()` builds the deck from `getDeck(state.config.deckId)`; never hardcode composition in the engine.
- Rule resolution (required role for an action, allowed blocks, option lists) reads the **active definition**, not a `switch`.
- A new deck or extension = one more entry. A new `ActionType` / phase only if it adds real mechanics.

## 2. Config lives on `GameState`

```ts
export interface GameConfig { deckId: DeckId; actionHelper: boolean; /* ...toggles */ }
export interface GameState { /* ... */ config: GameConfig }
```

- `createInitialState()` seeds every field with a default.
- `setConfig(partial)` is **lobby-only**: return `false` when `phase !== 'LOBBY'` or when an id is unknown.
- `resetToLobby()` (rematch) keeps `config` and resets only match state.

## 3. Network

- Client action `CHANGE_CONFIG`; the host applies `engine.setConfig(payload.config)` **only when the sender is the host player** (`senderPeerId === myPeerId`), then broadcasts the sanitized states.
- Sanitize any per-viewer secret an extension introduces (e.g. a reveal only sent to its actor).

## 4. Hooks: never auto-start

In embedded mode the host fills players from `peerManager.lobbyPlayers` but **stays in `LOBBY`**; the host presses the game's launch button. Skipping the deck choice is the usual bug here. Set `hasPreConfig: true` in `hub-manifest.json` (see `p2play-hub-integration`).

## 5. UI

- Lobby shows a configuration panel: the host edits, others see values read-only. One card per `Object.values(DECKS)` with name and description; a switch per toggle (`onChangeConfig?.({ actionHelper: !value })`).
- The board **gates every helper visual** behind its toggle (highlights, info badges, tooltips): with the helper off, the board looks like the unassisted game. Extension-only buttons depend on `config.deckId`.
- Lobby exit uses `onExit` when embedded, never `disconnect` (`p2play-hub-integration`).

## 6. Tests and docs

- One engine test per deck/extension: deck size, new action flow, challenge resolution, and "the helper toggle does not change engine state".
- Update the in-game Rules modal and the README with the decks, extension roles and toggle description.

## Checklist for a new game

1. `decks.ts` with ids, definitions, `getDeck`, deck-aware helpers.
2. `GameConfig` on `GameState`, seeded, `setConfig` lobby-only.
3. Rules read the active definition.
4. `CHANGE_CONFIG` host-only + sanitization of new secrets.
5. Lobby config panel, gated helper visuals.
6. No auto-start when embedded.
7. Tests per deck, Rules modal and README updated.

Optional spectator support (`p2play-core/spectator`): use `canChangeRole`, `spectatorConfigFromIds`, `assignLateJoinerAsSpectator`; keep the fog-of-war in the game's own `sanitize*`.
