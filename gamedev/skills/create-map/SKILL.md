---
name: create-map
description: >-
  Creates a complete, AAA welded-KCL PeerKart circuit from a single natural-language
  creative prompt (matching Caldeira de Feu & Canopée d'Émeraude quality on the first try):
  silently expands the prompt into a concrete internal spec, sculpts custom Blender GLB landmarks/flora/hazards
  (with BOOLEAN EXACT carving and Bishop parallel-transport frames), builds pure src/core welded
  KCL geometry + Zone 0/1/2 vertex colors + enclosing world shell + 3-jump shortcut gauntlet with
  timed hazards + zero dynamic PointLights + 3-layer VFX, and verifies with Vitest, dual builds,
  and Playwright close-up screenshot review.
  Use whenever the user says "/create-map", asks to create a new PeerKart track/circuit,
  or upgrades an existing track to Caldeira de Feu / Canopée d'Émeraude standard.
---

# `/create-map` — Générateur de Circuit AAA PeerKart (du premier coup)

Transforme une idée créative en une seule phrase (ex. *« port corsaire au couchant avec galion, épave et aqueduc »*) en un **circuit 3D jouable, fluide, étanche et vérifié visuellement** au niveau exact de **Caldeira de Feu** (`crete-volcan`) et **Canopée d'Émeraude** (`foret-emeraude`).

Références obligatoires à lire avant de coder :
- [`docs/guides/welded-kcl-circuit-blueprint.md`](../../../docs/guides/welded-kcl-circuit-blueprint.md)
- [`docs/quality/track-and-geometry-rules.md`](../../../docs/quality/track-and-geometry-rules.md) (**Lois 1 à 18**)
- [`docs/STUDIO_TRACKS_BLUEPRINT.md`](../../../docs/STUDIO_TRACKS_BLUEPRINT.md)
- [`docs/tools/peerkart_3d_batch.ipynb`](../../../docs/tools/peerkart_3d_batch.ipynb) (optionnel pour créatures organiques complexes sur Colab)

## Les 2 modèles de référence exacts à cloner

| Template | Quand l'utiliser | Fichiers modèles à cloner |
| --- | --- | --- |
| **Template A — Caverne / Volcan / Enceinte fermée** | Volcans, forges souterraines, grottes d'obsidienne, mondes clos | `src/core/weldedVolcanoBuilder.ts`, `src/game/weldedTrackRenderer.ts`, `src/game/volcanoAtmosphere.ts`, `src/game/volcanoEruptions.ts`, `scripts/build_volcano_assets.py` |
| **Template B — Vallée / Monument colossal / Nature** | Forêts, ports, canyons, palais, stations alpines, jardins géants | `src/core/weldedCanopyBuilder.ts`, `src/core/weldedCanopyHelpers.ts`, `src/game/weldedCanopyRenderer.ts`, `src/game/canopyAtmosphere.ts`, `src/game/canopyFlora.ts`, `scripts/build_canopee_assets.py`, `scripts/build_giant_tunnel_tree.py`, `scripts/build_canopee_flora.py` |

## Règles absolues (zéro exception)

0. **RÈGLE ANTI-COPIER-COLLER (IDENTITÉ UNIQUE OBLIGATOIRE)** : ne jamais reproduire en boucle la formule *« tunnel sombre + pont bois 3 sauts + 3 éruptions + cuvette fermée »*. Chaque circuit doit avoir sa propre architecture de passage (colonnade ouverte, pont de galion, nef, tube acrylique…), son propre type de raccourci (saut unique au-dessus d'un yacht, coupe marée basse, balcon…), son propre horizon (mer ouverte + îles vs canyon vs ville vs espace) et son propre rythme de dangers (R1 = course rapide et fluide sans pièges artificiels).

1. **1 plan dédié par circuit, 1 circuit à la fois** (Loi 17) : ne jamais refaire plusieurs cartes en bloc sans validation visuelle.
2. **Ne jamais casser un circuit déjà validé** (*Caldeira de Feu* `crete-volcan`, etc.) sauf demande explicite, ni écraser les GLB partagés (`hyrule_*`, `ph_*`). *Circuit Azur* (`circuit-azur`) a désormais son propre plan d'extension XXL (`01_circuit_azur`, `2 800 m`) dans le line-up **4 Coupes × 4 Courses (16 circuits)**.
3. **Longueur XXL obligatoire (3 à 5 min pour 3 tours)** (Loi 15) : **`2 800 m à 4 200 m` par tour** (60–95 s/tour), 5–7 zones distinctes.
4. **Contraste immédiat Zone 0 / Zone 1 / Zone 2** (Loi 13) :
   - Z0 = route multi-surfaces (`surfaceSegments`, 4–5 matières par tour).
   - Z1 = hors-piste **clair** coupable au boost (`|lat| <= roadHalfWidth + 34`).
   - Z2 = hors-limite **sombre thématique** (drone de sauvetage).
   - **Piège shader critique** : lorsque `vertexColors` encode `(oob, mask, 0)`, **désactiver obligatoirement `#include <color_fragment>`** et mélanger via `smoothstep(0.18, 0.62, vOob)`.
5. **Zéro lumière dynamique en course** (Loi 18) : **`NUM_POINT_LIGHTS` figé à `1`** (`focusGlowLight` dans `raceRenderer.ts`). **Jamais** de `new THREE.PointLight` par kart, décor, torche ou drone — réutiliser `focusGlowLight` ou du bloom émissif HDR.
6. **Fluidité 60/120 Hz & 24 joueurs** (Lois 12 & 18) : `frustumCulled = false` sur tout `InstancedMesh` / `Points` animé ; zéro `backdrop-blur` sur le HUD ; drift caméra/carrosserie déjà lissés (`camLateral`, `visualDriftYaw`) ; drone de secours pré-alloué et `prewarm()`.
7. **`src/core/` 100 % pur et déterministe** (zéro Three.js, React, DOM, PeerJS, `Math.random()`).
8. **Tous les fichiers `< 500` lignes**, `drawCalls <= 150`, `oxlint` `0/0`, `build` & `build:lib` verts.
9. **Réponse en français simple et concise** — la spécification interne reste silencieuse.

---

## Checklist exacte des fichiers à créer / câbler

1. `src/core/types.ts` — uniquement si un nouveau `HazardKind` ou `BiomeId` est nécessaire.
2. `src/core/tracksCup1.ts` ou `src/core/tracksCup2.ts` — tracé `3 000–4 200 m`, `surfaceSegments`, `tunnelRanges`, `openBarrierRanges`, `gapRanges`, `barrierMode: "opt-in"`, `shortcuts` (`jumpCount: 3`), `hazards` déterministes.
3. `src/core/welded<Theme>Builder.ts` (+ helpers si besoin pour rester `< 500` lignes) — géométrie KCL soudée unique.
4. `src/core/track.ts` — brancher `buildWelded<Theme>` sur le `trackId` concerné.
5. `scripts/build_<slug>_assets.py` (+ `build_<slug>_landmark.py`, `build_<slug>_flora.py`) — GLB Blender sur mesure.
6. `public/assets/models/<slug>_*.glb` — compressés meshopt avec **`--prune false`**.
7. `src/game/modelLoader.ts` — charger les nouveaux GLB dédiés.
8. `src/game/biomes.ts` — horaire unique, ciel, soleil, fog (`fogDensity <= 0.00022` si monument > 1 000 m), exposition.
9. `src/game/welded<Theme>Renderer.ts` — shaders triplanaires espace monde + Zone 0/1/2 + surface de fond vivante.
10. `src/game/<theme>Atmosphere.ts` (+ `<theme>Flora.ts` / `<theme>Hazards.ts`) — VFX 3 couches, instancing décor, `frustumCulled = false`.
11. `src/game/trackMesh.ts` — déléguer en quelques lignes vers `welded<Theme>Renderer.ts`.
12. `src/core/__tests__/` — compléter les tests KCL / boost / raccords / dangers de la carte.

---

## Phase 0 — Traduction en spécification interne (silencieuse)

Fixer avant de coder :
- **Horaire & palette uniques** (jamais un doublon d'une autre carte du Blueprint).
- **Enceinte fermée 360°** (zéro « île jouet », zéro centaines de cônes répétitifs).
- **4–5 surfaces par tour** (`surfaceSegments`).
- **1 monument colossal + 1 passage creusé ou tunnel aligné au dévers**.
- **Zones 0 / 1 / 2** clairement nommées et contrastées.
- **1 raccourci multi-sauts (`jumpCount: 3`)** avec raccords soudés au dévers + 1 autre coupe/raccourci naturel.
- **Dangers thématiques déterministes** (incluant 3 dangers synchronisés `shortcutId` / `shortcutArcM` entre les sauts).
- **Barrières `opt-in`** (`<= 15 %` par côté uniquement sur virages létaux, **0** dans tunnels et zones plates).

---

## Phase 1 — Assets 3D Blender sur mesure

1. Exporter la courbe du tracé traversant le monument (`scratch/<slug>_curve.json`).
2. Générer via Blender CLI (`blender --background --python scripts/build_<slug>_*.py`) :
   - **Échelle colossale** si monument héros (`~1 000–2 200 m`), adapter `camera.far = 5500`, `skyDome = 4800`, `fogDensity = 0.00018`.
   - **Tunnels/passages creusés en vrai** : **`BOOLEAN` `DIFFERENCE` `EXACT`** le long de `scratch/<slug>_curve.json` (jamais de vieux tube collé dessous). Branches/lanternes ancrées strictement à l'intérieur.
   - **Arches/tubes sans pincement** : repère à **transport parallèle (Bishop)** + courbe **C² continue** (zéro `if t < 0.08`).
   - **UV propres** : appeler `bm.normal_update()` avant les projections UV box.
   - **Feuillage 100 % cartes alpha-cutout** (`0..1` UVs, zéro boule verte lisse).
   - **Flore dédiée `<slug>_*.glb`** avec `ySink = 0.55..0.65` sur pentes.
3. Compresser **chaque** GLB avec `--prune false` (vital pour `TEXCOORD_0` et noms de matériaux !) :
   ```bash
   npx --yes @gltf-transform/cli optimize <in.glb> <out.glb> \
     --compress meshopt --palette false --texture-compress false --prune false
   npx --yes @gltf-transform/cli validate <out.glb>
   ```

---

## Phase 2 — Géométrie soudée KCL pure (`src/core/`)

- Utiliser `src/core/weldedMeshHelpers.ts` (terrain continu `152×152` + jupes vibreur `-0.85 m` + enceinte `96×10` ancrée sous `killY`).
- Pour les raccourcis `jumpCount: 3`, utiliser `getChasmJumpSpans(sc)` :
  - Raccords soudés au dévers (`lat * side >= hw + 1.8`, `curbSkip` exact `[dA .. dB - 1]`, anti-nœud papillon, winding vers le haut, détorsion sur `16 m`).
  - Dangers `shortcutId` / `shortcutArcM` au milieu de chaque fosse (`phaseMs` décalés).
- Ne pas ajouter de faux murs : les bords de tunnel utilisent `KCL_WALL` aligné sur `innerHalfW = hw + cw + 0.45`.
- Garder les tests `KCL_OOB` et hors-limite latérale protégés en vol (`kart.grounded &&` ou `kart.y <= centerHit.hitY + 1.2`).

---

## Phase 3 — Rendu Switch-2 Storybook PBR & VFX 3 couches (`src/game/`)

- Shaders **triplanaires espace monde** (zéro rayure étirée).
- Terrain Z1 clair / Z2 sombre via `vertexColors` + **`#include <color_fragment>` désactivé** + `smoothstep(0.18, 0.62, vOob)`.
- **Zéro `new THREE.PointLight`** dans les renderers, props, tunnels ou dangers.
- VFX en **3 couches** par danger : (1) télégraphe orienté au dévers (`makeBasis`), (2) GLB sculpté / volume shader érodé (`discard`), (3) particules d'impact (0 alloc par frame).
- **`frustumCulled = false`** sur tout `InstancedMesh` / `Points` animé.

---

## Phase 4 — Vérification obligatoire avant de répondre

1. **Tests unitaires (`vitest`)** :
   - Déclenchement de **chaque** pad de boost (`boostRemaining > 0`).
   - Continuité altimétrique des raccords d'entrée et sortie du raccourci (pas `< 0.55 m`).
   - Toutes les rampes (`KCL_ROAD` / `KCL_RAMP`) et fosses (`KCL_OOB`) du raccourci multi-sauts.
   - Descente pleine vitesse : `0` bascule `grounded`.
   - Timing et collision de chaque danger déterministe.
   - `RescueDroneSystem` : `0` `PointLight` ajouté et zéro freeze au passage Zone 2.
2. **Checks techniques** :
   - `wc -l` `< 500` sur chaque fichier modifié.
   - `npm run lint` (`0/0`), `npm test`, `npm run build`, `npm run build:lib`, `npx playwright test`.
   - `drawCalls <= 150`, `0` erreur console/WebGL.
3. **Captures Playwright réelles + inspection `read_file` de CHAQUE image** :
   - Départ + arche de départ.
   - Contraste Zone 0 / Zone 1 / Zone 2 à pleine vitesse.
   - Premier boost en conduite réelle.
   - Gros plan entrée **et** sortie du raccourci + vue d'ensemble des 3 sauts avec dangers actifs.
   - Entrée **et** intérieur du tunnel / monument creusé.
   - Panorama intérieur de l'enceinte 360°.
   - Passage Zone 2 → animation Drone de sauvetage sans freeze.
   - Si un défaut visuel apparaît, corriger et recapturer avant de conclure en français simple avec liens `file://`.
