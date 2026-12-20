---
name: p2play-presence-reconnect
description: Disconnect grace, F5 reconnect and seat policy for P2Play games using p2play-core/presence — engine contract (markDisconnected, isDisconnected, remapPlayerId, removePlayer), attachPresenceHandlers wiring in the host useGame, handleJoinGameSeat, REQUEST_RECONNECT protocol, heartbeat and session. Use when adding reconnect or disconnect handling to a game, wiring the host useGame effect, handling JOIN_GAME, or debugging a player who loses their seat after F5 or a network drop.
metadata:
  author: Gabriel Bénétoux
  version: "1.0.0"
---

# Presence and reconnect

`p2play-core/presence` owns the grace timers, the `REQUEST_RECONNECT` protocol and the JOIN seat policy. A game implements only its **business remap** inside the engine. Never copy timers or reconnect handling into a game's `useGame`.

| Layer | Role |
|---|---|
| Heartbeat (`PeerManager`) | PING/PONG; a dead channel surfaces as `onPeerStatusChange(..., 'DISCONNECTED')` |
| Session (`p2play-core/session`) | `p2play:session:{code}` (room reconnect) and `p2play:profile` (durable pseudo/avatar, `saveProfile` / `loadProfile`) |
| Presence (`p2play-core/presence`) | 60 s grace, ACCEPTED / REJECTED, JOIN seat refresh vs spectator |
| Engine | maps keyed by player id and business state |

**Policy**: in a lobby phase (default `["LOBBY"]`, e.g. billard adds `"CONFIG"`) or for a spectator → remove immediately. Seated player in game → `markDisconnected` + grace (default 60 s), then `removePlayer`. A guest that comes back sends `REQUEST_RECONNECT` with its previous peer id → host `remapPlayerId` → `RECONNECT_ACCEPTED` / `RECONNECT_REJECTED` (`grace_expired`, `token_mismatch`).

Hub boundary: reconnect during a match works the same embedded (`externalPeerManager`) and standalone. Auto-rejoin of the hub party room after F5 is not provided, and a host F5 kills the room (no host migration).

## 1. Engine contract

```ts
markDisconnected(id: string): void;
isDisconnected(id: string): boolean;
remapPlayerId(oldId: string, newId: string, profile?: { username?: string; avatar?: string }): boolean;
removePlayer(id: string): void;
```

`remapPlayerId` must move **every** structure keyed by the id: players, current turn / active id, pending actions, hands/bags, spectator locks, votes, shooter id... Use `remapRecordKey(this.state.bags, oldId, newId)` for flat record maps. A missed map = a reconnected player who is stuck or invisible.

## 2. Host `useGame` wiring

```ts
import { attachPresenceHandlers, createSeatEngine, handleJoinGameSeat } from "p2play-core/presence";

const getSeatEngine = () => createSeatEngine({
  getPhase: () => engine.state.phase,
  lobbyPhases: ["LOBBY"],
  getPlayers: () => engine.state.players,
  getSpectators: () => engine.state.spectators,   // omit if the game has none
  markDisconnected: (id) => engine.markDisconnected(id),
  isDisconnected: (id) => engine.isDisconnected(id),
  remapPlayerId: (o, n, p) => engine.remapPlayerId(o, n, p),
  removePlayer: (id) => engine.removePlayer(id),
});

const presence = attachPresenceHandlers({
  peerManager, getEngine: getSeatEngine, graceMs: 60_000,
  onBroadcast: () => broadcastSanitizedStates(engine.state),
  onHostAction: (senderPeerId, msg) => { /* ACTION switch; JOIN_GAME -> handleJoinGameSeat */ },
});
return () => presence.dispose();
```

- Keep the action switch out of `useGame` (300-line rule): `hooks/hostActions.ts` exporting a pure `handleHostAction(...)`, as `uno-p2play` does.
- `attachPresenceHandlers` **chains** the previous `onPeerStatusChange` (voice, `usePeer`). Never overwrite it.
- `JOIN_GAME` always goes through `handleJoinGameSeat` with `trustedName` (see `p2play-network-security`). After a remap, the next `JOIN_GAME` for the new id refreshes avatar / clears disconnected without renaming.

## 3. Client side

`usePeer.joinGame(roomId, profile?)` already stores the session and sends `REQUEST_RECONNECT` when a session exists for that room. Pass a real profile (`username`, `avatar`) to `hostGame` / `joinGame`; otherwise the stored session says `"Joueur"`. Prefill from `loadSession(roomCode)` when useful.

## 4. Checklist for a new game

1. Engine implements the four methods (+ `remapRecordKey` for maps).
2. Host effect: `createSeatEngine` + `attachPresenceHandlers` + `presence.dispose()`.
3. `JOIN_GAME` → `handleJoinGameSeat`.
4. Test: guest F5 mid-game → "disconnected" marker → back within 60 s → actions work; disconnect in lobby → removed immediately; after reconnect the **guest** still sees seats and board (not only the host UI).
5. Unit-test `remapPlayerId` on a state with every keyed structure filled.
