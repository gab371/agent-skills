---
name: comfyui-pbr-textures
description: Local GPU pipeline to generate seamless PBR texture sets (Albedo, Tangent Normal, Roughness, Metallic, AO, ORM) and foliage alpha cards using ComfyUI (Qwen-Image-2.1 Viggle Turbo, Flux, CHORD/Marigold) or full 3D PBR GLBs (TRELLIS / Hunyuan3D), calibrated for Three.js and Blender with zero oily/plastic shine. Use whenever creating custom stylized (Zelda/Nintendo Switch 2) or photorealistic (GT7/Ice Racing) PBR materials and assets on a local GPU machine.
---

# ComfyUI PBR Textures & 3D PBR Assets Pipeline

Pipeline local GPU (`http://localhost:8188`) pour générer de **vraies textures PBR sans couture** (*Albedo + Normal + Roughness + Metallic + AO + ORM*), des **cartes alpha de feuillage** (branches de sapin, feuilles, herbes), des **skyboxes panoramiques**, ou des **assets 3D PBR `.glb`** prêts pour **Three.js** et **Blender**.

> **Rappel PBR en 4 lignes** :
> - **Albedo (`*_albedo.png`)** : couleur pure **sans ombres portées ni reflets** (`SRGBColorSpace`).
> - **Normal (`*_normal.png`)** : micro-relief en espace tangent (OpenGL `+Y`, linéaire).
> - **Roughness (`*_roughness.png`)** : rugosité en niveaux de gris (`0` = miroir, `255` = mat total). **C'est elle qui empêche l'effet plastique/huileux.**
> - **Metallic (`*_metallic.png`)** : `0` = diélectrique (pierre, bois, crépi, tissu, herbe), `255` = métal pur (laiton, acier, chrome).
> - **ORM (`*_orm.png`)** : pack optimisé 1 texture (`R = AO`, `G = Roughness`, `B = Metallic`).

---

## Quand utiliser ce skill

- Tu veux des surfaces **Zelda Switch 2 / Mario Kart World** (peintes à la main, mates, riches en grain) ou **GT7 / GTA 6 / Ice Racing** (photoréalistes, patinées) dans Three.js ou Blender.
- Tu travailles sur ton **PC GPU avec ComfyUI** (`http://localhost:8188`) et **Qwen-Image-2.1 Viggle Turbo** (déjà configuré dans `blender-comfyui-assets`), ou avec **Flux / CHORD / Marigold / TRELLIS / Hunyuan3D**.
- Tu veux éviter les textures procédurales bruitées plates ou les couleurs unies sans relief.

---

## Règle d'or anti-plastique (« Zero Oil »)

La cause n° 1 d'un rendu « plastique / huilé » dans Three.js est une `Roughness` trop basse ou un `clearcoat` appliqué sur des matériaux mats.

| Preset (`--preset`) | Roughness calibrée (0–1) | Metallic | Clearcoat Three.js | Exemples |
|---|---|---|---|---|
| `stone` | `0.78 – 0.94` | `0.0` | `0.0` | Pavés secs, pierre de taille, murets |
| `terracotta` | `0.74 – 0.90` | `0.0` | `0.0` | Tuiles de toit, brique, poterie mate |
| `wood` | `0.70 – 0.88` | `0.0` | `0.0` | Colombages, planches chêne/cèdre brutes |
| `plaster` | `0.82 – 0.95` | `0.0` | `0.0` | Crépi, stuc, enduit à la chaux |
| `fabric` | `0.84 – 0.96` | `0.0` | `0.0` | Auvents, écharpes, toile de dirigeable |
| `foliage` | `0.68 – 0.86` | `0.0` | `0.0` | Feuilles, herbe, pétales, branches de sapin |
| `asphalt` | `0.72 – 0.90` | `0.0` | `0.0` | Route, gravier, terre battue |
| `ice` | `0.18 – 0.55` | `0.0` | `0.15` | Glace griffée, neige tassée (style *Ice Racing*) |
| `paint` | `0.24 – 0.44` | `0.15` | `0.45` | Carrosserie auto, émail laqué uniquement |
| `metal` | `0.24 – 0.46` | `0.88` | `0.0` | Laiton brossé, acier, rivets, grilles |

---

## Workflow 1 — Générer un pack PBR complet en 1 commande (`Qwen-Image-2.1` + dérivation PBR)

### 1. Générer l'Albedo via ComfyUI + extraire automatiquement Normal / Roughness / AO / ORM

```bash
python scripts/comfy_pbr_client.py \
  --prompt "weathered hand-split golden terracotta roof shingles with subtle moss in crevices, painterly Zelda Switch 2 style" \
  --preset terracotta \
  --size 1024 \
  --seed 42 \
  --make-seamless \
  --out textures/roof_shingles
```

Sortie produite dans `textures/` :
- `roof_shingles_albedo.png` (sans couture, 1024×1024)
- `roof_shingles_normal.png` (tangent-space OpenGL `+Y`)
- `roof_shingles_roughness.png` (calibrée mat `0.74–0.90`)
- `roof_shingles_ao.png`
- `roof_shingles_metallic.png`
- `roof_shingles_orm.png` (`R=AO`, `G=Roughness`, `B=Metallic`)

> **Astuce de cohérence DA** : passe `--style-ref refs/style_anchor.png` pour verrouiller toutes les textures d'un même village/circuit sur la même palette et le même coup de pinceau (utilise le mode Edit de `Qwen-Image-2.1`).

### 2. Extraire des maps PBR à partir d'une image déjà générée (ou d'un dossier entier)

```bash
# Une texture unique
python scripts/pbr_from_albedo.py raw/cobbles.png --preset stone --make-seamless --size 1024 --out textures/cobbles

# Carte alpha de branche de sapin (fond noir #000000 -> alpha propre)
python scripts/pbr_from_albedo.py raw/pine_branch.png --preset foliage --alpha-from-black --out textures/pine_branch

# Lot complet sur un dossier
python scripts/pbr_from_albedo.py raw_textures/ --preset wood --make-seamless --out textures/
```

---

## Workflow 2 — Extraction PBR neuronale avancée dans ComfyUI (PC GPU)

Pour du photoréalisme maximal (type *GT7 / Ice Racing*) où les normal maps doivent distinguer la vraie profondeur 3D plutôt que la luminance :

1. **Tiling natif dans ComfyUI** : active le nœud `SeamlessTile` (ou `CircularVAEDecode`) avant le KSampler pour un raccord parfait sans feathering.
2. **Modèles d'extraction PBR recommandés dans ComfyUI** :
   - **CHORD (Ubisoft)** : Albedo + Normal + Roughness + Metallic + Height en une passe depuis une image.
   - **Marigold (IID Appearance + Normals)** : sépare éclairage, albedo, roughness et normales avec grande fidélité.
   - **DeepBump** : ultra-rapide pour convertir Albedo → Height → Normal + Curvature.
3. Lance ton workflow exporté en API JSON via :
   ```bash
   python scripts/comfy_pbr_client.py --workflow workflows/chord_pbr_api.json --out textures/custom
   ```

---

## Workflow 3 — Assets 3D PBR complets (`.glb`) sur PC GPU

Pour des héros complexes (voiture de rallye, abeille réaliste, bâtiment sculpté, rochers) :
1. Génère une vue orthogonale ou 3/4 propre sur fond uni avec **Qwen-Image-2.1** (via `blender-comfyui-assets`).
2. Passe l'image dans **TRELLIS / TRELLIS.2** ou **Hunyuan3D 2.x** dans ComfyUI → exporte un `.glb` déjà muni d'UVs et de textures PBR.
3. Passe dans Blender pour : centrer X/Z, poser au sol `Y=0`, orienter face `+Z`, décimer si nécessaire (`<= 60k` tris par héros), vérifier les `roughness` (remonter les zones trop brillantes), et compresser avec `@gltf-transform/cli`.

---

## Templates de prompts PBR (Albedo propre sans ombres)

Ajoute toujours les garde-fous PBR : `flat diffuse albedo texture, orthographic top-down view, even overcast lighting, zero cast shadows, zero specular glare, seamless tileable`.

- **Style Nintendo Switch 2 / Zelda OoT Remake** :
  - *Tuiles* : `hand-painted weathered golden ochre and terracotta overlapping wooden roof shingles, subtle moss in dark seams, stylized AAA Nintendo Switch 2 art direction, matte finish`
  - *Pavés* : `hand-painted Hyrule stone courtyard cobblestones, warm weathered sandstone and slate, dry earthy mortar with tiny moss tufts, matte dry stone`
  - *Crépi* : `hand-painted aged warm cream stucco plaster wall with subtle trowel grain and fine weathering, matte dry plaster`
- **Style Ultra Réaliste (GT7 / GTA 6 / Ice Racing)** :
  - *Pavés* : `photorealistic top-down scan of dry European alpine granite cobblestones, recessed dirt mortar joints, subtle dust and lichen, dry matte stone`
  - *Tuiles* : `photorealistic top-down scan of aged European terracotta and cedar roof tiles, realistic grit, subtle color variation, dry matte`
  - *Neige/Glace* : `photorealistic top-down scan of scraped rally ice track with tire grooves and packed snow dust, crisp crystalline detail`
  - *Branche de sapin (carte alpha)* : `photorealistic isolated alpine spruce pine branch with dense dark green needles, centered on pure solid #000000 black background, flat even studio lighting`

---

## Intégration Three.js (propre, zéro plastique)

```js
import * as T from 'three'

export function loadPbrMaterial(loader, basePath, { repeat = [4, 4], matte = true, normalScale = 1.0 } = {}) {
  const prep = (tex, srgb = false) => {
    tex.wrapS = tex.wrapT = T.RepeatWrapping
    tex.repeat.set(...repeat)
    tex.anisotropy = 8
    if (srgb) tex.colorSpace = T.SRGBColorSpace
    return tex
  }
  const map = prep(loader.load(`${basePath}_albedo.png`), true)
  const normalMap = prep(loader.load(`${basePath}_normal.png`), false)
  const orm = prep(loader.load(`${basePath}_orm.png`), false)

  return new T.MeshStandardMaterial({
    map,
    normalMap,
    normalScale: new T.Vector2(normalScale, normalScale),
    aoMap: orm,
    roughnessMap: orm,
    metalnessMap: orm,
    roughness: 1.0, // laisse la roughnessMap piloter 100 % la valeur calibrée
    metalness: matte ? 0.0 : 1.0,
    envMapIntensity: matte ? 0.28 : 0.85,
  })
}
```

---

## QA Visuelle, Éclairage & Règles Studio 3D (check-list pro)

Règles clés issues des workflows studio 3D multi-agents (Blender + Three.js) pour éviter les rendus plats, flous ou mal éclairés :

1. **Test *Squint* (niveaux de gris 160 px)** : convertis le rendu final en niveaux de gris réduit à 160 px de large. Si le sujet principal ne se détache pas immédiatement du fond en gris, **corrige l'éclairage avant la couleur**.
2. **Règle d'éclairage 3 points** :
   - **Key** : une seule source chaude à 45° côté + au-dessus (la seule qui projette une ombre forte).
   - **Fill** : ~1/6 de la puissance du key, plus froide (ciel/ombre bleutée).
   - **Rim** : petite et vive derrière le sujet pour découper sa silhouette du fond.
   - **Ombre de contact** sous tout ce qui touche le sol.
3. **3 options de lumière avant d'animer** : rends 1 image fixe avec 3 éclairages côte à côte (soleil rasant gauche, fenêtre douce, lampe zénithale) sur la même caméra avant de verrouiller la scène.
4. **Turnaround 4 angles + contrôle numérique** : pour tout asset héros Blender, rends `0°, 35°, 90°, 180°` (en tournant l'objet, pas la lumière) et vérifie numériquement qu'aucune pièce ne traverse une autre ni ne s'enfonce dans le sol (`Y=0`).
5. **Décrire la réaction à la lumière** : dans tes prompts (ComfyUI ou Three.js), précise toujours *comment la matière réagit à la lumière* (ex. « terre cuite mate sans spéculaire », « laiton brossé à reflets étirés », « verre ambré translucide ») plutôt que des adjectifs vagues (« beau », « réaliste »).
6. **Revue indépendante orientée chiffres** : un agent reviewer inspecte les images **avant** de lire le code et rapporte au max 7 défauts triés du pire au moins grave (`plan | problème | mesure | responsable`). Ne jamais valider « ça a l'air bien » sans mesure.

> **Bonus motion design** : pour des animations 3D bouclées avec son synchronisé (`timing.json`, motion blur 16 subframes, 7 agents), voir aussi la skill publique `npx skills add flxrnc/glint` (de `@woodxbt`).

