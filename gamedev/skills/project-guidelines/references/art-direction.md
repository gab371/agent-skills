# PeerKart Art Direction — Switch 2 Storybook PBR

Target look: cohesive, sunlit, vibrant **Nintendo Switch 2 (*Zelda: Ocarina of Time Remake × Mario Kart World*)** outdoor diorama paired with a realistic **cracked Poly Haven asphalt road**.

## Golden Rule: High-Value Albedo + Calm Exposure

Never brighten a dark scene by blasting sun energy or exposure (that causes sky glare, washed-out clouds, and blinding reflections). Keep exposure calm and lift the **material albedos** and **cool-sky shadow fill** instead.

## Lighting, Sky & Post-Processing Calibration

| Parameter | Value | File |
| --- | --- | --- |
| Tone mapping | `ACESFilmicToneMapping` | `src/game/raceRenderer.ts` |
| Exposure | `0.90` | `src/game/raceRenderer.ts` |
| Sky backdrop | `sky_golden_clouds_4k.jpg` (SRGB, `backgroundIntensity: 0.92`, `rotY: 0.45`) | `src/game/raceRenderer.ts` |
| HDRI IBL | `sky_golden_clouds_1k.hdr` (`environmentIntensity: 0.62`) | `src/game/raceRenderer.ts` |
| Hemisphere fill | sky `#a4dcff`, ground `#649a4c`, intensity `0.92` | `src/game/raceRenderer.ts` |
| Key sun | `#fff1d6`, intensity `2.35`, `SUN_DIR = (0.52, 0.72, 0.42)` | `src/game/raceRenderer.ts` |
| Distance fog | `FogExp2(0xa6d2f0, 0.00055)` | `src/game/raceRenderer.ts` |
| Selective bloom | `strength: 0.20`, `radius: 0.26`, `threshold: 1.85` | `src/game/postPipeline.ts` |
| Color grade | soft S-curve `0.06`, rim vignette `0.08` | `src/game/postPipeline.ts` |

## Approved Palette & Shader Tints

| Surface / Asset | Hex / Linear Tint | Notes |
| --- | --- | --- |
| Cream limestone (`stone`) | `#efe5d4` | Grandstand, gantry piers, viaducts, roadside wall, lighthouse white bands |
| Warm plaster (`plaster`) | `#fff6e6` | Kakariko cottages, windmill tower |
| Honey timber (`timber`) | `#dcb07c` (`#d2a474` bark) | Tudor beams, grandstand trusses, tree trunks (vertical UVs!) |
| Terracotta roof (`roof`) | `#df6442` (or `src × 1.18`) | Grandstand, cottages, lighthouse red bands `#d9483b` |
| Architectural slate iron | `#364358` – `#3d4b60` | Gantry truss, guardrail posts, lamp posts (never near-black charcoal) |
| Galvanized guardrail | `#e2e8f0`, `metalness: 0.28`, `shadowLift: 0.48` | Stays steel-grey even in shadow |
| Cracked asphalt road | `diffuse × (0.64, 0.68, 0.74)`, cool shadow lift `0.32` | Preserves Poly Haven cracks + crisp white/yellow lane lines |
| Mossy road verge | `#649a42` (`meadow` PBR) | Country grass shoulder (never desert beige sand) |
| Meadow terrain | `mix(A,B) × (0.42, 0.84, 0.30)` → `(0.84, 1.05, 0.48)` | Macro sunlit patches + track contact AO |
| Meadow grass blades | root `#245618`, mid `#428624`, tip `#8cd638` | `14,000` curved tufts, upward-biased velvety normals (`1` draw call) |
| Wildflowers | `#f472b6`, `#60a5fa`, `#facc15`, `#f8fafc`, `#c084fc` | `2,400` 3-blossom clusters hugging roadside banks (`1` draw call) |
| Death Mountain basalt | skirt `(0.14, 0.28, 0.16)`, basalt `(0.18,0.22,0.30)`→`(0.34,0.36,0.42)`, ash `(0.50,0.42,0.36)` | Soft amber caldera rim glow + gentle aerial haze |
| Lagoon / ocean | shallow `#0abbb5`, deep `#073b88` | Subtle shoreline foam (`max 0.42`) so inland coves stay vibrant turquoise |
| Boost pads | carbon grid `#0c131d` + `#12d8ff`→`#ffd026` chevrons | Titanium bevel frame (`#364358`), GLSL capped `<= 1.62` HDR |
| Botanical tree cards | `pine_bough_diff.png` & `oak_foliage_diff.png` | Baked Cycles exposure `-0.10`, airy sky fill `0.85`, `alphaTest: 0.42`, backlit SSS |

## Anti-Patterns (Do Not Reintroduce)

- **Flat 2-band cel-shading** (reads like DS/3DS, destroys normal-map tactility).
- **Scalloped cone trees or tropical palms** next to Hyrule castles and cottages.
- **Flat fog-wall billboard planes** intersecting hills or trees (use `FogExp2` + aerial shader haze instead).
- **Desert sand verge** inside road barriers.
- **Over-brightened sun/exposure (`> 0.96`)** causing blinding white glare on clouds and curbs.
- **Solid closed wheel cylinders** or `> 2` materials per wheel on `hero_kart.glb`.
- **Distant ridge planes inside `radial < 1.22`** (causes pale grey "holes" poking through foreground hills).
- **Fuzzy 2D canvas boost stickers** with blown-out neon bloom.
