---
name: p2play-network-security
description: Security rules for host-authoritative P2P rooms built on p2play-core (PeerJS) — host-only authoritative messages, actor identity from the DataConnection, locked display names, trusted salon names, voice and session rules, turn nonces, per-viewer state broadcast. Use when writing or reviewing host action handlers, JOIN_GAME handling, chat/voice identity, state broadcast or reconnect code in a P2Play game or the hub.
metadata:
  author: Gabriel Bénétoux
  version: "1.0.0"
---

# P2P network security

Rooms are host-authoritative over a PeerJS mesh. A guest can send any packet: **never trust client-supplied identity or state**. Rules come from p2play-core fixes (v0.6.4 to v0.6.6; see its `CHANGELOG.md`); require at least v0.6.6 and prefer the current core version.

## 1. Authoritative messages come from the host only

Guests accept `STATE_UPDATE`, `CHAT`, `CHAT_HISTORY_SYNC`, `SYNC_*`, voice moderation and custom host packets **only from the host connection**.

**Do not compare `conn.peer === hostPeerId` alone.** In standalone mode the client stores the host link under the short room code while `conn.peer` is the namespaced PeerJS id, so a naive check drops every host packet (empty lobby, no sync). Use the core helper (`PeerManager.isHostConnection` / `HubPeerManager.isHostConnection`: map key, equality, or a suffix match). Never write a suffix match that accepts an empty string (`endsWith("")` matches every id).

## 2. Actor identity = the connection, not the payload

```ts
onHostAction: (senderPeerId, msg) => {
  if (msg.type !== "ACTION") return;
  const playerId = senderPeerId;      // NOT msg.playerId, NOT msg.sender
```

## 3. Display names

| Source | Trusted? |
|---|---|
| `CHAT.sender`, `sendChat(senderName, ...)` | No. The host rewrites it (`resolveChatSender`); the argument is ignored on the wire |
| `JOIN_GAME` `payload.name` when a salon identity exists | No. Pass `trustedName: peerManager.getTrustedUsername?.(playerId)` |
| Re-`JOIN_GAME` of a seated player | Must not rename (avatar / disconnected flag only) |
| `REQUEST_RECONNECT` `username` | Ignored for the seat name (token + remap only) |
| `registerPeerProfile` | First write wins; never overwrite a locked salon name |

```ts
handleJoinGameSeat({
  engine: getSeatEngine(), playerId,
  payload: { name: payload?.name, avatar: payload?.avatar },
  trustedName: peerManager.getTrustedUsername?.(playerId),
  isHostPlayer: playerId === myPeerId,
  addPlayer: (id, n, a, isHost) => engine.addPlayer(id, n, a, isHost),
  addSpectator: (id, n, a) => engine.addSpectator(id, n, a),
});
```

Bind the local lobby seat id when PeerJS opens; a guest left at `peerId: ""` until `SYNC_LOBBY` falls back to `"Joueur"`.

## 4. Voice and session

- Host rewrites `VOICE_STATE_UPDATE.voiceState.peerId` / `username` from the connection; guests never apply a peer-injected `VOICE_MODERATION_ACTION`.
- Reconnect requires `REGISTER_SESSION` + `sessionToken`; mismatch → `RECONNECT_REJECTED` (`token_mismatch`). The seat id is remapped; the client `username` is not applied.

## 5. Turn-bound actions (anti action-queue)

Out-of-turn spam can sit in the PeerJS queue and apply when the turn comes. Pattern used by `uno-p2play`: `GameState.turnNonce` bumped on every turn or playable-phase change, the client echoes it in turn-bound actions (`PLAY_CARD`, `DRAW`, `PASS_TURN`...), and `handleHostAction` drops mismatches **before** the action switch. Add it to any game where a late action could be harmful.

## 6. Broadcasting state

- One sanitized state per recipient (`sanitizeForPlayer`, `sanitizeForSpectator`); never broadcast the raw state (hands, roles, draw pile).
- Mark both `player.id` and `conn.peer` as "already sent". Do not skip peers with a fuzzy `endsWith` "already known" gate: it can block the only send path.

## 7. Review checklist

- [ ] Handler uses `senderPeerId`, never `payload.playerId`.
- [ ] Seat names come from `trustedName` or the first join, never re-applied.
- [ ] No host check by raw `conn.peer === hostPeerId`.
- [ ] Per-viewer sanitization on every `STATE_UPDATE`.
- [ ] Turn-bound actions carry and check `turnNonce` where relevant.
- [ ] E2E asserts the **guest** view (seats, deck/theme sync, board marker), not only the host: a green host smoke can hide a guest with 0 players. Per-game `__testHooks__` suites do not cover PeerJS.
