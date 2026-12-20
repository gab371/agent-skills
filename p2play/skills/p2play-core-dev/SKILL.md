---
name: p2play-core-dev
description: Working inside the p2play-core library itself — module layout (peer, react, chat, voice, spectator, session, presence, ui, url, hub), tsup entry points and package exports, peer-dependency rules, backward-compatible API changes, security-sensitive host/guest code, docs and changelog. Use when adding or changing code in p2play-core, adding a new entry point, or changing PeerManager, usePeer, presence, session or a shared component.
metadata:
  author: Gabriel Bénétoux
  version: "1.0.0"
---

# Working on p2play-core

A shared library used by every game and the hub: a careless change breaks all of them at their next upgrade. Build and release steps are in `p2play-release`; game-side usage in `p2play-ui-kit` and `p2play-hub-integration`.

## Layout

```
src/
  index.ts                  main entry (usePeer, PeerManager, PeerManagerLike, P2PlayLobby, RoomCodeBadge, hub manifest...)
  peer/    PeerManager, PeerManagerLike, types       transport, heartbeat, host ingress rules
  react/   usePeer, Lobby, RoomCodeBadge
  chat/ voice/ spectator/ session/ presence/ ui/ url/   one folder per entry point
  hub/manifest.ts           HubGameManifest + defineHubGameManifest
docs/                       api-reference, lobby, presence, spectator, voice guides, skills/project-guidelines
```

## Adding or changing an entry point (three places, kept in sync)

1. `src/<module>/index.ts`.
2. `tsup.config.ts` `entry` (`"<module>/index": "src/<module>/index.ts"`).
3. `package.json` `exports` (`"./<module>": { types, import }` pointing at `./dist/<module>/index.*`).
Then `npm run build` and check `dist/<module>/index.js` and `.d.ts` exist.

## Rules

- ESM only, `dts: true`. `react`, `react-dom`, `peerjs`, `radix-ui`, `lucide-react`, `class-variance-authority`, `clsx`, `tailwind-merge` stay **external** in tsup; `react`, `react-dom`, `peerjs` are peer dependencies (games must not end up with two Reacts).
- **Backward compatible by default.** Public API changes (props, options, message shapes) are additive with defaults; a breaking change needs a major/minor bump and a CHANGELOG line that says what games must change.
- `PeerManagerLike` is the contract the hub implements (`HubPeerManager`) and games consume; changing it means updating the hub too.
- The `core` stays framework-neutral where it can: pure helpers in `presence/` and `spectator/` have no React import (games import them from their own `core/`).
- Security-sensitive code (host-only ingress, `isHostConnection`, `resolveChatSender`, `getTrustedUsername`, session tokens, voice moderation) follows `p2play-network-security`; a change there needs a CHANGELOG `Security:` entry and an E2E that asserts the guest.
- Shared UI uses Tailwind classes only (apps scan the package, see `p2play-ui-kit`); no CSS file, no hard-coded absolute asset path.
- Persisted keys are part of the API: `p2play:session:{code}`, `p2play:profile`, `p2play:sound:muted`. Do not rename without a migration.
- Do not rely on `conn.peer === hostPeerId` (namespaced ids); use the helper.

## Verify

`npm run typecheck`, `npm run build`, `npm test` (session helpers). For a behavior change also run a consumer: link it (`file:../p2play-core` in a game, with `resolve.dedupe` for React) and play host + guest. Add tests next to the code (`*.test.ts`, `node --import tsx --test`).

## Docs and changelog

Same change: update `docs/api-reference.md` and the matching guide, the README feature list when a capability is added, and `CHANGELOG.md` (newest first, one bullet per user-visible change). The version bump and release are in `p2play-release`.
