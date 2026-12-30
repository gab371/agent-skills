---
name: blender-comfyui-assets
description: Generic, style-agnostic game & app asset production pipeline combining Blender blockouts with local ComfyUI Qwen-Image-2.1 Viggle Turbo v0.3 (T2I + Edit), surgical RGBA cutouts, shared bounding boxes, multi-state alignment, and visual QA. Use whenever creating or refreshing cohesive visual assets for any project (e.g. footcup.fr, cozy sims, card games, mobile apps) with a customizable Art Direction (DA).
---

# Blender → ComfyUI (`Qwen-Image-2.1 Viggle Turbo`) Asset Pipeline

Pipeline générique **indépendant du style** pour produire des séries d'assets parfaitement cohérentes (personnages, objets à états multiples, décors, stades, terrains, maillots, trophées, icônes, calques d'effets) sur GPU local (`http://localhost:8188`).

> **Principe directeur** : Blender verrouille la **géométrie et la perspective** ; ComfyUI (`Qwen-Image-2.1` + `ViggleTurboLora`) verrouille le **rendu et la direction artistique (DA)** grâce à une ou deux images de référence figées (`style_ref`).

---

## Quand utiliser chaque outil

| Besoin | Approche recommandée |
|---|---|
| Définir la DA initiale (0 asset existant) | **ComfyUI T2I** (`scripts/comfy_qwen_client.py t2i`) → valider 1–2 héros → figer en `style_ref` |
| Prop, bâtiment, stade, trophée, terrain à angle précis | **Blender blockout** (argile simple / primitives propres, bonne caméra) → **ComfyUI Edit** (`image_1` = blockout, `image_2` = `style_ref`) |
| Objet à **états multiples** (`vide/plein`, `off/on`, `neuf/abîmé`, `stade 1..3`) | Générer **une seule base propre**, puis réinjecter **cette même base** en `image_1` pour chaque état → alignement au pixel près |
| Variantes de couleur / tenue / race / équipe (`maillot domicile/extérieur`, `5 races`, `tailles`) | Générer **un modèle neutre** → réinjecter ce modèle en `image_1` + prompt ciblé (et `style_ref` en `image_2`) |
| Effet dynamique (boue, sueur, rayures, usure, paille, pluie) | **Calque RGBA séparé** clippé en code (`Multiply` + passe diffuse pour sujets foncés) plutôt que multiplier les sprites |
| Icônes UI simples (navigation, boutons, stats) | Vectoriel natif (Material/Lucide/SVG) ou petit lot `1:1` généré en Edit avec le même `style_ref` |

---

## Workflow en 5 phases

### Phase 0 — Verrouiller la Direction Artistique (`art-direction.md`)
Avant de générer le moindre asset, crée un fichier `art-direction.md` dans le projet à partir de [references/art-direction-template.md](references/art-direction-template.md).
Renseigne impérativement les **6 piliers** :
1. **Référence visuelle & ton** (ex. *illustration sportive éditoriale moderne*, *ferme cosy peinte*, *cel-shading tactique*).
2. **Médium & texture** (brosse peinte douce, aplats vectoriels nets, grain papier, rendu plastique satiné, semi-réaliste…).
3. **Contours & ombres** (aucun contour, contour chaud brun, trait encre épais, ombres dures/douces).
4. **Éclairage global** (zénithal stade nocturne, soleil doré 3/4 gauche, studio neutre doux…).
5. **Palette officielle (hex)** (primaire, secondaire, accent, neutres clairs/foncés, couleurs interdites).
6. **Contraintes négatives** (zéro texte/chiffre/filigrane, pas d'ombre au sol pour sprites isolés, marge de respiration).

> Astuce : traduis ces 6 piliers en un bloc **`STYLE_CLAUSE`** anglais concis (2–4 phrases) réutilisé **tel quel** dans tous les prompts du projet.

### Phase 1 — Créer l'ancre de style (`style_ref`)
1. Génère **2 à 4 candidats** de ton asset héros (ex. un joueur/mascotte/maillot ou un terrain phare pour `footcup.fr`) via **T2I** :
   ```powershell
   python scripts/comfy_qwen_client.py t2i `
     --prompt "<description sujet> + <STYLE_CLAUSE>" `
     --width 768 --height 768 --seed 42 --out refs/style_anchor_a.png
   ```
2. Fais valider le meilleur par l'utilisateur **avant** de lancer un batch.
3. Aplatis-le sur fond blanc propre (`#FFFFFF`) si transparent → fige-le comme `style_ref.png`.

### Phase 2 — Blockout Blender (uniquement quand la perspective compte)
- **Ne perds pas de temps** à texturer dans Blender si l'objectif est un rendu 2D stylisé/illustré : Qwen repeint toute la matière.
- Modélise uniquement : silhouette juste, proportions, angles, emplacement des éléments clés (poignées, filet de but, coutures, poteaux, tribunes, socle).
- Rendu blockout propre :
  - Fond `#FFFFFF` uni (ou `#00D048` si le sujet final doit être blanc/très clair : maillot blanc, ballon, glace, cochon blanc).
  - Éclairage simple qui marque bien les volumes dans le **même sens** que la DA.
  - Résolution = multiple de **16** (zone idéale ~0,5 à 1,0 MP : `640×640`, `768×512`, `768×448`, `1024×1024`).

### Phase 3 — Génération Edit / Multi-états / Variantes
Utilise `scripts/comfy_qwen_client.py edit` :
- **Passer d'un blockout à un asset final** :
  ```powershell
  python scripts/comfy_qwen_client.py edit `
    --images blockout.png refs/style_ref.png `
    --prompt "Redraw the <subject> from image 1 in the exact style of image 2 (<STYLE_CLAUSE>). Keep the exact same shape, proportions, camera angle and placement as image 1. Isolated on a pure solid flat white #FFFFFF background with no ground shadow." `
    --width 768 --height 512 --out out/prop_base.png
  ```
- **Générer les autres états sans décalage** :
  - Passe `out/prop_base.png` en **`image_1`** (et `refs/style_ref.png` en `image_2` si besoin).
  - Décris **explicitement** ce qui **ne change pas** et ce qui change (*« Keep the exact same shape, camera angle, handles, and framing from image 1. Only fill the interior with… »*).
- **Sujets blancs / très clairs** : ajoute `--bg "#00D048"` et demande *« solid flat chroma green #00D048 background »* dans le prompt → détourage propre sans ronger les blancs !
- **Décors / terrains complets** : compose le sujet ou la géométrie sur la texture de sol de base, puis repeins **tout le cadre** en Edit pour unifier ombres de contact et atmosphère.

### Phase 4 — Détourage chirurgical & Bounding Box d'union
Utilise `scripts/cutout_rgba.py` :
- **Règle d'or anti-trous** : ne **jamais** supprimer automatiquement toutes les poches blanches enfermées (ça perce les reflets du métal, du verre, des ballons, des yeux et des dents !).
- Utilise :
  1. Flood-fill connecté aux bords (`white`) ou chroma key + despill (`green`).
  2. Graines explicites `--hole x,y` (coordonnées normalisées `0..1`) uniquement pour les vrais trous fermés (anse, entre-jambes, filet).
  3. **Union bounding box** (`--union`) pour que tous les états d'un même objet (`prop_0..3`, `maillot_home/away`) gardent exactement le même cadrage.

```powershell
# Exemple objet standard à 2 états avec trous explicites
python scripts/cutout_rgba.py --mode white --hole 0.675,0.375 --union `
  --out-dir assets/images/props --qa-sheet qa/props_check.png `
  raw/prop_off.png raw/prop_on.png

# Exemple sujet blanc sur fond vert chroma
python scripts/cutout_rgba.py --mode green `
  --out-dir assets/images/players --qa-sheet qa/white_kit_check.png `
  raw/player_white.png
```

### Phase 5 — Contrôle qualité visuel obligatoire
Ouvre systématiquement la planche `--qa-sheet` (fond **magenta `#FF00FF`**, fond **sombre**, fond **crème**) **avant** de livrer ou compiler :
- Aucun halo blanc/vert sur la silhouette.
- Aucun trou percé dans les reflets métalliques, blancs d'yeux ou coutures.
- Aucun décalage d'un pixel entre les états d'un même objet.
- Cohérence de style, de température lumineuse et d'épaisseur de contour avec `style_ref`.
- Zéro texte, chiffre ou artefact parasite (sauf si volontairement demandé).

---

## Contrat technique ComfyUI vérifié (Qwen-Image-2.1 Viggle Turbo v0.3)

- **URL locale par défaut** : `http://localhost:8188` (vérifier si Pinokio/ComfyUI est démarré avant le batch ; voir le skill `pinokio` si besoin).
- **Modèles par défaut** :
  - UNet : `qwen_image_2.1_int8_convrot.safetensors` (overridable via `--unet`, ex. checkpoint spécialisé)
  - LoRA : `Qwen-Image-2.1-viggle-turbo-v0.3-6step-lora-r128.safetensors` (`ViggleTurboLora`, **unmerged**)
  - Text Encoder : `qwen3vl_8b_int8_convrot.safetensors` (`type: "qwen_image"`)
  - VAE : `qwen_image_2.1_vae_bf16.safetensors`
- **Pièges connus** :
  1. Le node `ViggleTurboLora` attend la clé API **`"strength"`** (et **pas** `"strength_model"` → HTTP 400).
  2. Ne pas utiliser un scheduler KSampler classique : garder **`KSamplerSelect: euler`**, **`BasicGuider`** (CFG désactivé, `negative_prompt: ""`), et **`ViggleTurboSigmas`** (`"1.0, 0.9375, 0.875, 0.75, 0.5, 0.25"` en 6 steps ; ou 9 steps `"1.0, 0.9583, 0.9167, 0.875, 0.75, 0.5, 0.25, 0.166, 0.083"` pour les détails complexes).
  3. Toujours garder `width` et `height` multiples de **16** (~0,5–1 MP optimal sur RTX 8 Go avec `--lowvram`).
  4. Le prompt est **toujours en anglais** et descriptif (matières, éclairage, angles, arrière-plan exact).
  5. Ne jamais remplacer un lot validé à l'aveugle : conserver les sources brutes dans un dossier séparé (`assets_raw/` ou `scratch/`) hors du bundle final.
