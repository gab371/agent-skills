---
name: p2play-ui-kit
description: Shared UI and capability modules of p2play-core for P2Play games — P2PlayLobby home screen and theming, CopyRoomLinkButton/RoomCodeBadge, TextChatPanel/JournalPanel, SoundToggle and p2play-core/ui primitives, voice chat panels, spectator role hook, Tailwind content scan and CSS variables. Use when building or changing a game's home lobby, room code or copy-link UI, chat or journal panel, sound toggle, voice or spectator UI, or when a shared component renders unstyled.
metadata:
  author: Gabriel Bénétoux
  version: "1.0.0"
---

# p2play-core UI kit

Reuse the shared components; do not rebuild them per game. The authoritative docs live in `p2play-core/docs/` (`api-reference.md`, `lobby-guide.md`, `voice-chat-guide.md`, `spectator-guide.md`); check the installed version's exports (`node_modules/p2play-core/dist/**/index.d.ts`) before assuming a prop exists.

## Entry points

`p2play-core` (usePeer, PeerManager, P2PlayLobby, CopyRoomLinkButton, RoomCodeBadge, hub manifest helpers), `/ui`, `/chat`, `/voice`, `/spectator`, `/session`, `/presence`, `/url`.

## Setup every game needs

1. Tailwind `content` includes `./node_modules/p2play-core/dist/**/*.{js,mjs}` (and `../p2play-core/src/**/*.{ts,tsx}` when using the local `file:` pin). Without it the shared components are unstyled.
2. The app provides the shadcn CSS variables (`--background`, `--primary`, `--border`, `--radius`...) and the `tailwindcss-animate` plugin.
3. Core dependencies are peer/installed: `react`, `react-dom`, `peerjs`.

## Home lobby: `<P2PlayLobby />`

Standalone create/join screen. Never reimplement the host/join form. The connected-room lobby (ready, spectators, config) stays game-specific.

```tsx
<P2PlayLobby title="MY GAME" theme="amber" status={status} error={error}
  showVoiceToggle={false} compactHostSection joinLayout="side-by-side"
  onHost={(name, avatar) => hostRoom(name, avatar)}
  onJoin={(name, avatar, code) => joinRoom(name, avatar, code)}
  classes={{ root: "...", urlNotice: "..." }} />
```

- Always pass `theme` (`violet` hub, `amber`, `red`, `emerald`, or a custom `P2PlayLobbyTheme`), even with `classes`: the URL-invitation badge still uses it.
- Always style `urlNotice` so the deep-link invitation (`#/CODE`, `?room=`) matches the game's look.
- Against shadcn defaults, pass explicit `classes` resets (background, height, border) so the game tokens beat `dark:bg-input/30` / `h-8`.
- Pass the chosen username/avatar on to `hostGame` / `joinGame` (profile) so session reconnect has the right identity. Seed order in the lobby: room session, durable profile, random.

## Room code and link

No text "Copier le lien" button. `CopyRoomLinkButton code={...}` (icon next to the code in lobbies) and `RoomCodeBadge code label accentClassName` (pill in the in-game header). Both copy the shareable room URL.

## Chat and journal

`TextChatPanel` / `JournalPanel` from `p2play-core/chat` with `scrollbarAccent` matching the theme; `typeClassNames` only for custom journal event types. The host rewrites `CHAT.sender`; never trust or display a client-provided sender (`p2play-network-security`).

## Sound and primitives

`SoundToggle` (inject the game's `soundManager`; persisted key `p2play:sound:muted`), `Button`, `Badge`, `Dialog`, `Input`, `Slider`, `Avatar`, `Popover`, `Tooltip`, `Toggle`, `ScrollArea`... from `p2play-core/ui`. The hub may keep its own `components/ui/` for hub-only surfaces.

## Voice and spectator

- Voice: `useVoiceChat`, `VoiceChatPanel` (optional `draggable` + `dragStorageKey`), `VoiceBubble` from `p2play-core/voice`. Games usually leave the lobby voice toggle off (voice lives in the hub).
- Spectator: opt-in. `useSpectatorRole({ peerManager, isHost, myPeerId, gameState, sanitizeForViewer })` gives `currentRole`, `assignRole`, `toggleLock`, `sanitizedGameState`. Hidden information is the game's job (`sanitizeForViewer`); late joiners during a match go through `assignLateJoinerAsSpectator`.

## Pitfalls

- Duplicating `SoundToggle` or shadcn primitives in each game.
- Forgetting the Tailwind content scan (symptom: shared panels render with no styles).
- Wiring chat or voice by hand instead of the shared panels.
