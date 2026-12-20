---
name: p2play-hub-integration
description: How a P2Play game plugs into hub-p2play without iframes — dual standalone/lib Vite builds, window.mountXxx contract, hub-manifest.json, externalPeerManager handover, embedded lobby bypass, onExit vs disconnect, games.json pins, local hub testing. Use when creating or changing a game's main.tsx, vite.config.ts, hub-manifest.json, embedded-mode code in useGame/App, or the hub's games.json and download-games.js.
metadata:
  author: Gabriel Bénétoux
  version: "1.0.0"
---

# Hub integration

The hub is a single-page app: games are compiled as isolated ES modules (`index.js` + `style.css`), injected with a `<script type="module">`, and mounted into a full-screen container. The hub owns the WebRTC session and passes it to the game as `externalPeerManager`. No iframe, no `postMessage` proxy. Read the hub's `docs/architecture.md`, `docs/game-mount-contract.md` and `docs/developer-guide-new-game.md` when in doubt; the code of a recent game (`uno-p2play`) is the freshest reference, the docs can lag behind it.

## 1. Dual build

| Mode | Command | Output |
|---|---|---|
| standalone | `npm run build` (`tsc -b && vite build`) | full web app, deployed to GitHub Pages |
| lib | `npx vite build --mode lib` (script `build:lib`) | `dist/index.js` + `dist/style.css`, loaded by the hub |

`vite.config.ts` (pattern of `uno-p2play`):
- `base: './'` (relative, sub-folder safe).
- `resolve.dedupe: ["react", "react-dom"]`, and in lib mode alias `react`, `react-dom`, `react-dom/client`, `react/jsx-runtime`, `react/jsx-dev-runtime` to the game's own `node_modules` (one React instance).
- Root-level `define`: `__APP_VERSION__`, `process.env.NODE_ENV` = `"production"`, `process.env` = `{}`.
- Lib: `build.lib` with `entry: src/main.tsx`, `formats: ['es']`, `fileName: () => 'index.js'`, `rollupOptions.output.assetFileNames: 'style.css'`. Never externalize react/react-dom.
- Tailwind `content` must scan `./node_modules/p2play-core/dist/**/*.{js,mjs}` (see `p2play-ui-kit`).

## 2. Mount contract (`src/main.tsx`)

- Export `mount(element, options)` that returns the unmount function, and set `window.mount<Key>` (`mountUno`, `mountSkull`...). `<Key>` = hub key capitalized; override only with `mountFn` in the manifest.
- Options the hub passes: `peerId`, `playerName`, `playerAvatar`, `externalPeerManager`, `onExit`, and (current hub) `isHost`, `lateJoin`, `gameConfig`, `hubPhase`. Forward all of them to `<App isEmbedded ... />`.
- Inject the game stylesheet once (`id="game-style-<key>"`, `link.href` relative to the hub: `./games/<key>/style.css`).
- Standalone boot guard: render `<App />` into `#root` only when `import.meta.env.MODE !== 'lib'` and `#root` is empty.
- Scope game CSS under a unique class (`.theme-<key>`) so it cannot leak into the hub. Assets via Vite imports or relative paths.

## 3. Declare the game: `public/hub-manifest.json`

```json
{ "key": "uno", "name": "P2Uno", "emoji": "🃏", "desc": "Short pitch",
  "hasPreConfig": true, "avatars": ["🃏"], "shellBackground": "radial-gradient(...)",
  "repo": "gab371/uno-p2play" }
```

- `key` = folder in `public/games/<key>/` = key in the hub `games.json` = suffix of `mount<Key>`.
- `hasPreConfig: true` → the hub launches into the game's config lobby instead of straight into play.
- Validate with `defineHubGameManifest` from `p2play-core`. Never put names, descriptions, avatars or backgrounds in the hub's `games.json`.

## 4. Hub side: `games.json`

Only pins what to download: `{ "<key>": { "repo": "gab371/<repo>", "version": "vX.Y.Z" } }`. `download-games.js` downloads each release's `dist.zip`, requires `hub-manifest.json`, writes `public/games/catalog.json`, prunes orphan folders. Removing a key removes the game from the picker.

## 5. Embedded behavior (required)

1. **Bypass the local home screen** when `isEmbedded && externalPeerManager`: the hub already collected pseudo/avatar and players.
2. Host fills the engine from `peerManager.lobbyPlayers`. If the game has pre-game config (`hasPreConfig`), **stay in `LOBBY`** and never call `engine.startGame()` automatically; the host launches from the game's own lobby button.
3. **Exit button calls `onExit`**, never `disconnect()` / `peerManager.disconnect()`: the connection belongs to the hub.
4. Reuse the hub's session: `usePeer({ externalPeerManager, namespacePrefix: '<key>' })`; the prefix is only used standalone and must be unique per game.
5. Pass a real profile (`username`, `avatar`) to `hostGame` / `joinGame` so the stored session is not `"Joueur"`.
6. Wire presence on the host (`p2play-presence-reconnect`) and keep the security rules (`p2play-network-security`).
7. Never overwrite `onPeerStatusChange` without chaining the previous handler (voice and presence depend on it).

## 6. Local testing with the hub

- `hub-p2play`'s `npm run dev` runs `download-games.js` first and **overwrites `public/games/`** with GitHub release zips. To test a locally built game: build with `build:lib`, copy `dist/index.js` and `style.css` into `hub-p2play/public/games/<key>/`, then start the hub with `npx vite` (or `npm run dev:local`) and refresh the catalog with `npm run catalog` (`--catalog-only`).
- Stale zips hide sync and identity bugs: always test the bundle you just built.
- Hub index.html carries a `window.process` polyfill (`process.env.NODE_ENV`); do not remove it.
