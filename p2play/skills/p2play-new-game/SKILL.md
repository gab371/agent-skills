---
name: p2play-new-game
description: Create a new P2Play game from scratch or port an existing React game to the P2Play stack (Vite + React 19 + TypeScript + Tailwind + p2play-core), including hub registration, CI, tests and README. Use when asked to "create a new P2Play game", "add a game to the hub", "port this game to p2play", or on /p2play-new-game.
argument-hint: "<key> \"<Display name>\" [emoji] [--preconfig]"
metadata:
  author: Gabriel Bénétoux
  version: "1.0.0"
---

# New P2Play game

Build the game as its own repo, standalone first, then register it in the hub. Read the skills this one relies on instead of repeating them: `p2play-architecture`, `p2play-hub-integration`, `p2play-network-security`, `p2play-presence-reconnect`, `p2play-pre-game-config`, `p2play-ui-kit`, `p2play-testing`, `p2play-release`.

Reference implementation: the most recent game repo (`uno-p2play`, `spy-words`, `royal-pirates`). Copy its config files, not its game rules.

## 0. Decide with the user (ask when not given)

- `key` (lowercase, no spaces: it becomes the folder `public/games/<key>/`, the hub key, `mount<Key>`, the `namespacePrefix`) and the repo name (`<name>-p2play` or free).
- Display name, emoji, one-line pitch, theme color (`P2PlayLobby` theme: `violet` hub, `amber`, `red`, `emerald`).
- Pre-game configuration? (`hasPreConfig`: decks, variants, house rules.)
- Spectators? Voice? Both are optional.
- Player count range, turn-based or real-time (real-time needs a host tick and state throttling; turn-based needs `turnNonce`).

## 1. Scaffold

```
<repo>/
  index.html  package.json  vite.config.ts  tailwind.config.js  postcss.config.js
  tsconfig*.json  components.json  playwright.config.ts  .env.example
  public/hub-manifest.json
  src/main.tsx  src/App.tsx  src/index.css
  src/core/{types,gameEngine,decks,sanitize,soundFX}.ts   + __tests__/
  src/network/protocol.ts
  src/hooks/{usePeer,useGame,hostActions}.ts
  src/components/{ui/,game/{LobbyHome,Lobby,GameArena,RulesModal,...}.tsx}
  tests/smoke.spec.ts
  .github/workflows/deploy.yml
```

Create it from the latest game repo's config (`vite.config.ts`, `tailwind.config.js`, `playwright.config.ts`, `deploy.yml`, `tsconfig*`) and adjust the key, port, `GameXxx` lib name and CSS id. Dependencies: `react`, `react-dom`, `peerjs`, `p2play-core` (`github:gab371/p2play-core#<latest tag>`: read the latest version in `p2play-core/package.json` / its tags, do not copy an old pin), Tailwind 3 + `tailwindcss-animate`, `lucide-react`, `class-variance-authority`, `clsx`, `tailwind-merge`; dev: Vite, `@vitejs/plugin-react`, TypeScript, `@playwright/test`, `vitest`, `oxlint`. Node >= 24.

## 2. Build in this order (each step shippable and tested)

1. **Core**: `types.ts`, engine (`addPlayer`, `startGame`, actions, win condition), `sanitize.ts`, plus unit tests with fixtures that bypass the shuffle. No React yet.
2. **Config** (if `--preconfig`): `decks.ts`, `GameConfig`, `setConfig` lobby-only (`p2play-pre-game-config`).
3. **Protocol and host actions**: `network/protocol.ts`, pure `handleHostAction`, `turnNonce` for turn-based games, `senderPeerId` as actor, security tests (`p2play-network-security`).
4. **Hooks**: `usePeer` wrapper (`namespacePrefix: '<key>'`, `sounds` map), `useGame` with host effect, `attachPresenceHandlers`, per-viewer broadcast, embedded population from `lobbyPlayers` staying in `LOBBY` (`p2play-presence-reconnect`, `p2play-hub-integration`).
5. **UI**: `P2PlayLobby` home, connected-room lobby (config panel, ready, spectators), board, Rules modal, `RoomCodeBadge`, chat/journal panels, `SoundToggle` (`p2play-ui-kit`). Files under 300 lines.
6. **Mount contract** in `main.tsx`, `hub-manifest.json`, dual build; verify both `npm run build` and `npx vite build --mode lib` (`p2play-hub-integration`).
7. **Tests and CI**: Vitest, Playwright smoke on a unique port, `deploy.yml` (smoke job, then standalone + lib zips, release, Pages). Enable GitHub Pages (source: GitHub Actions) in the repo settings; tell the user, you cannot assume it.
8. **README**: demo link, features, local run, `p2play-core` pin, hub mention.

## 3. Register in the hub (separate change in `hub-p2play`)

1. Add the key with `{ repo, version }` to `games.json` after the game's first release exists (`p2play-release`).
2. Add the key to `LOCAL_MANIFEST_SOURCES` in `download-games.js` (local sibling folder of the game) so a stale zip gets its manifest refreshed.
3. Add the game to the hub's E2E spec (launch, one round, return, guest assertion).
4. `node download-games.js`, then run the hub and play with two browser contexts.

## 4. Done when

- [ ] `npm run lint`, `npm test`, `npm run build`, `npx vite build --mode lib`, `npx playwright test` pass.
- [ ] Standalone: host and guest play a full match; a guest F5 mid-game reconnects.
- [ ] Hub: launches into the config lobby (if `hasPreConfig`), exit returns to the hub with the connection alive.
- [ ] Spectators and opponents never receive hidden information.
