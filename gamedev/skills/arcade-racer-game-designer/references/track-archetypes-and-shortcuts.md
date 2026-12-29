# Track Archetypes & Authentic Shortcut Grammar

Reference playbook for designing non-reskinned arcade kart circuits inside Three.js (`drawCalls <= 150`).

## 1. Distinct Spatial World Shells (Zero Copy-Pasted Grass Islands)

| World Shell | Floor / Surround | Geometry Signature | Best For |
| --- | --- | --- | --- |
| **Open Coastal Island** | Heightfield + ocean shader | Sweeping coves, headland lighthouse, village hills | Cup 1 Starter (`Circuit Azur`) |
| **Void Skyway / Rainbow** | **No terrain mesh** — infinite clouds/stars below | Ribbon deck with luminous guardrails, banked corkscrews, open drops | Cup Finale / Rainbow Highway |
| **Volcanic Magma Cavern** | Lava chasm floor (`y = -18m`), jagged cavern arches | Narrow stone bridges over lava, overhead stalactites, erupting geysers | Extreme Volcano / Bowser-style |
| **Underwater Glass Tube** | Deep ocean void + caustics + kelp/coral instancing | Transparent curved acrylic dome tube enclosing road + floating fish/rays | Mid-Cup Spectacle / Speedstorm |
| **Neon Cyber-Metropolis** | Dark grid canyon abyss far below | Clustered instanced skyscrapers, glowing highway overpasses, giant holo-gates | High-Speed Urban / Figure-8 |
| **Glacier Ice Canyon** | Vertical carved ice walls + frozen lake basin | Half-pipe banks, translucent ice cavern, ski-jump over glacial crevasse | Drift/Slip Technical Track |
| **Haunted Clocktower / Keep** | Enclosed stone atrium / abyssal courtyard | Vaulted interior ceiling, giant rotating clock gears, split upper balcony | Precision / Atmospheric Track |
| **Ancient Canyon & Ruins** | Multi-tier stepped sandstone mesas | Natural stone bridges, canyon slot tunnels, rolling boulder/sand hazards | Off-Road / Ramp Rally Track |

## 2. True Overpass, Chasm & Split-Route Math

In `src/core/`, support vertical multi-layer tracks cleanly without full 3D mesh collision engines:
- **Height-aware spline projection**: Pass current `kart.y` to `sampleTrack` and score candidates with `d2 = dx*dx + dz*dz + (dy * 2.8)^2` (plus strong bonus toward `sampleHint` window). This immediately unlocks **figure-8 overpasses**, **spiral towers**, and **upper/lower split decks**!
- **Chasm / Respawn volumes**: Each track defines `gapRanges: Array<{ sStart, sEnd, minSafeY }>` or `killY`. Dropping below `killY` (missing a chasm jump or sliding off a void skyway) triggers a snappy **Lakitu/Drone recovery respawn** (`1.1s` fade + drop onto nearest safe centerline sample with zero speed + invincibility blink).
- **Dynamic Track Hazards (deterministic from `raceTimeMs`)**: Pure functions `sampleHazards(track, raceTimeMs)` in `src/core/` (sweeping pendulum hammers, pulsing lava geysers, moving boulders, rolling traffic blocks, rotating gear platforms) — **100% deterministic across all P2P peers with zero extra network traffic!**

## 3. Shortcut Risk/Reward Matrix

| Shortcut Type | Gate | Time Saved | Failure Penalty | Visual Telegraph (no minimap) |
| --- | --- | --- | --- | --- |
| **Boost Off-Road Cut** | Boost active (`MT2/MT3`, Boost item, Star) | `1.8 – 3.2 s` | `0.50–0.58×` mud/sand/snow crawl | Broken fence + dirt/snow strip + subtle side chevron |
| **Chasm / Gap Jump** | Ramp + speed (`>= 28 m/s`) or Boost | `2.5 – 4.5 s` | Fall into abyss/lava → `1.1s` respawn | Neon/gold angled ramp lip + glowing landing target |
| **Split Upper Deck** | Clean ramp entry or early turn-in | `1.5 – 2.5 s` | Miss entry → stay on slower safe lower road | Overhead bridge visible earlier + hanging boost rings |
| **Narrow Precision Cave / Arch** | Zero boost needed; tight drift angle | `1.2 – 2.2 s` | Wall bounce slows exit | Glowing lantern tunnel entrance tucked inside apex |

## 4. Cup Pacing & Difficulty Curve

- **Cup 1 — Coupe Solaire (Onboarding & Classic Flow)**: 4 vibrant daylight/coastal/canyon/ruin tracks, forgiving cuts, clear overpasses, gentle learning curve.
- **Cup 2 — Coupe Aventure (Atmosphere & Verticality)**: 4 contrasting enclosed/exotic worlds (Magma Cavern, Underwater Glass Sanctuary, Alpine Glacier Canyon, Haunted Clocktower), real chasm jumps, moving hazards.
- **Cup 3 — Coupe Étoile (High-Speed Mastery & Finale)**: 4 extreme showcase circuits (Neon Cyber-Metropolis figure-8, Sky Citadel Airship Run, Orbital Gravity Station, Starlight Rainbow Highway — void edges, chained trick ramps, multi-tier split decks).

## 5. Rank-Weighted Item Table (24-Player Scale Reference)

| Rank Band | Primary Drops | Design Purpose |
| --- | --- | --- |
| **1st – 2nd** | Shield (40%), Trap/Mine (45%), Single Boost (15%) | Defend lead; never spam boosts at the front |
| **3rd – 8th** | Single Boost (30%), Homing Shell (25%), Straight Shell (25%), Trap (20%) | Active dueling & tactical shortcut taking |
| **9th – 16th** | Triple Boost (30%), Homing Shell (25%), Shield (20%), Single Boost (25%) | Pack recovery & boost-cut plays |
| **17th – 24th** | Golden Mega-Boost (35%), Star Invincibility (30%), Shockwave (15%), Triple Boost (20%) | Dramatic comebacks & full-lap shortcut chains |
