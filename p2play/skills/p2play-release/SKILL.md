---
name: p2play-release
description: "Release and version-bump flow of the P2Play ecosystem — p2play-core tags (auto-tag on version bump), game releases (dist.zip + standalone.zip via deploy.yml), bumping the p2play-core pin in games with a forced lockfile refresh, and pinning released versions in hub-p2play games.json. Use when releasing p2play-core, releasing a game, upgrading the core in the games, or updating the hub's game pins. Outward-facing (tags, releases, pushes): only when the user asks."
argument-hint: "core | game <repo> | pins | upgrade-core <version>"
disable-model-invocation: true
metadata:
  author: Gabriel Bénétoux
  version: "1.0.0"
---

# P2Play release flow

Order of dependency: `p2play-core` → games → `hub-p2play`. Pushing branches, tags and releases is outward-facing: do it only when the user asked in this invocation, and show the plan first.

## Facts to read, not to assume

- Current core version: `p2play-core/package.json` and its git tags.
- A game's version and core pin: its `package.json` (`version`, `dependencies.p2play-core` = `github:gab371/p2play-core#v<x.y.z>`).
- The hub pins: `hub-p2play/games.json`.
- The ecosystem drifts (games on different core versions are normal); never "fix" a pin the user did not ask about.

## A. Release p2play-core

1. Work on a branch, change `src/`, then `npm run typecheck` and `npm run build` (the CI runs exactly these two; also run `npm test`).
2. Bump `version` in `package.json` (semver: breaking → major or 0.minor while < 1.0; feature → minor; fix → patch) and add the entry at the top of `CHANGELOG.md` (security fixes labelled `Security:`).
3. Update the docs touched by the change (`README.md`, `docs/api-reference.md`, the relevant guide).
4. Merge to `main`: the CI workflow tags `v<version>` automatically when that tag does not exist yet. Check the tag exists.
5. Consumers pin the **tag** (`github:gab371/p2play-core#v<version>`), so nothing changes for them until step B.

## B. Upgrade the core in a game

1. In the game: `npm install p2play-core@github:gab371/p2play-core#v<version>` (a plain `npm install` can keep the old resolved commit in `package-lock.json`). Check `package-lock.json` resolves the new tag.
2. Read the core CHANGELOG between the old and new version; apply breaking changes.
3. `npm run lint`, `npm test`, `npm run build`, `npx vite build --mode lib`, `npx playwright test`.
4. Use `file:../p2play-core` only for local iteration; switch back to the tag before committing.

## C. Release a game

1. Bump `version` in the game's `package.json` (and the README if it names a version).
2. Merge to `main` (or push a `v*` tag). `deploy.yml` runs the smoke job, then builds standalone and lib, zips `standalone.zip` and `dist.zip`, creates or updates the GitHub release `v<package.json version>` (or the pushed tag) and deploys GitHub Pages.
3. Check the release has both assets and the `dist.zip` contains `index.js`, `style.css` and `hub-manifest.json`.

## D. Pin it in the hub

1. In `hub-p2play/games.json`, set `version` of the game's key to the released tag. The pin must match a real release.
2. `node download-games.js` (or `npm run catalog`), then run the hub and launch the game with two browser contexts.
3. Update hub docs only if the contract changed. Merge to `main`: the hub's `deploy.yml` smoke-tests every game from the released zips, then deploys.

## Order for a core change that games must adopt

core release (A) → each game upgrade (B) and release (C) → hub pins (D). A hub pin to a game that still uses an older core is valid; only bump what the change requires.
