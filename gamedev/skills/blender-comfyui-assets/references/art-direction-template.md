# Template de Direction Artistique (`art-direction.md`)

Copie ce bloc à la racine du projet (ou dans `docs/art-direction.md`) et remplis-le **avant** de générer le `style_ref`.

```markdown
# <Nom du projet> — Direction Artistique

- **Référence visuelle & ton** : <ex. jeu de management football moderne européen, énergique et lisible>
- **Médium & texture** : <ex. illustration 2D vectorielle peinte / cel-shading net / semi-réaliste studio>
- **Contours & ombres** : <ex. contours fins bleu nuit / aucun contour / ombres douces franches>
- **Éclairage global** : <ex. projecteurs de stade zénithaux + rim light froid / soleil chaud 3/4 gauche>
- **Palette officielle** :
  - Primaire : `#______`
  - Secondaire : `#______`
  - Accent : `#______`
  - Fond clair / UI : `#______`
  - Fond sombre / Texte : `#______`
  - Couleurs à éviter : <ex. néons criards, brun boueux>
- **Contraintes fixes** :
  - Zéro texte, zéro chiffre, zéro logo/filigrane parasite dans les images.
  - Sprites isolés centrés avec marge, **sans ombre portée au sol** (gérée en code).
  - Fond de génération : `#FFFFFF` (ou `#00D048` si sujet blanc/clair).
- **Ancre de style (`style_ref`)** : `refs/style_ref.png` (seed: `____`)

## `STYLE_CLAUSE` (anglais, à coller dans chaque prompt)
> <2 à 4 phrases descriptives figées : medium, brushwork/edges, lighting, palette harmony, vibe>
```

---

## Exemples de presets prêts à l'emploi

### 1. Football moderne / éditorial (`footcup.fr` style)
- **Médium** : illustration sportive 2D moderne semi-flat, textures de tissu et de cuir subtiles, aplats géométriques nets avec dégradés très doux (style interface FIFA/EA FC / magazines *So Foot* & *The Athletic*).
- **Contours** : quasi absents ou très fins `#0D1B2A`.
- **Éclairage** : projecteurs de stade lumineux, reflets nets *rim light* blancs/bleutés.
- **Palette** : Pelouse `#1E8E4B` / `#146636`, Nuit stade `#0D1B2A`, Or trophée `#F5B700`, Blanc maillot `#F8FAFC`, Accent club variable.
- **`STYLE_CLAUSE`** :
  > *Modern European football game illustration style, crisp clean semi-flat digital painting with subtle fabric and leather textures, sharp athletic silhouettes, sleek minimal shading, vibrant stadium floodlight highlights with cool crisp rim lighting, clean editorial sports aesthetic, zero text, zero numbers, zero watermarks.*
- **Rôle de Blender** : perspective exacte de terrain 2.5D, cages & filets, ballon à coutures, coupes/trophées chromés, bustes de joueurs en rotation uniforme (`3/4 face`), maillots sur mannequin identique (ensuite recolorés par équipe via `Edit` !).
- **Piège spécifique sport** : pour les **maillots blancs / ballons blancs**, toujours générer sur **`#00D048`** (`--bg "#00D048" --mode green`).

### 2. Jeu de ferme / cosy illustré
- **Médium** : peinture 2D douce chaleureuse, traits bruns chauds subtils (jamais noir pur), textures bois/paille/feuillage riches.
- **Éclairage** : lumière dorée de fin d'après-midi, 3/4 haut-gauche.
- **`STYLE_CLAUSE`** :
  > *Charming hand-painted 2D mobile cozy farm game illustration style, soft warm brushwork, clean warm brown outlines, glossy rounded highlights, golden sunlit afternoon lighting, lush cozy atmosphere, no text, no watermark.*

### 3. Tactique / cartes cel-shaded
- **Médium** : cel-shading nerveux type animation japonaise / bande dessinée moderne, ombres à bords francs.
- **Contours** : encre foncée nette à épaisseur légèrement variable.
- **`STYLE_CLAUSE`** :
  > *Crisp stylized cel-shaded 2D game illustration, bold clean dark ink outlines, sharp two-tone shadow bands, vibrant saturated colors, energetic readable silhouette designed for compact cards and mobile screens, no text, no watermark.*
