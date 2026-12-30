# PeerKart Vocabulary Map (`slop` → Pro Spec)

Référence de traduction rapide pour transformer des demandes floues en spécifications techniques précises pour **Three.js / WebGL / Kart Arcade / P2Play**.

## 1. Rendu, Éclairage & Post-Processing ("plus beau / style AAA")

| Expression casual ("slop") | Terme technique pro | Impact concret dans Three.js |
| --- | --- | --- |
| « plus réaliste / meilleur éclairage » | **IBL (Image-Based Lighting) + HDRI environment map + key/fill/rim light rig** | Utiliser `PMREMGenerator` + HDRI CC0 (Poly Haven / ambientCG) plutôt qu'une simple `AmbientLight` plate. |
| « couleurs qui claquent / pas cramé » | **ACES Filmic tone mapping + sRGB color space pipeline** | `renderer.toneMapping = THREE.ACESFilmicToneMapping`, textures albedo en `SRGBColorSpace`, data maps en `NoColorSpace`. |
| « ombres moches / pixelisées » | **PCFSoftShadowMap + frustum tightening + contact shadow decal** | Recaler la caméra d'ombre directionnelle autour du kart joueur (`shadow.camera`) + blob shadow sous chaque kart. |
| « effet brillant / néon propre » | **Selective Bloom (luminance threshold > 1.0) + HDR emissive materials** | Ne faire briller que les boosters, étincelles de drift, phares et panneaux (`emissiveIntensity > 1.5`). |
| « décor plat / plastique » | **PBR materials (albedo, roughness, metalness, normal/AO maps)** | Casser l'uniformité avec des variations de rugosité (`roughnessMap`) et du relief tangentiel (`normalMap`). |
| « fond de ciel vide / horizon coupé » | **Procedural gradient sky dome + exponential distance fog (`FogExp2`) + aerial perspective** | Fondre le décor lointain et masquer le plan de clip (`far`) naturellement. |
| « style cartoon / Mario Kart » | **Stylized PBR ou cel-shading (`MeshToonMaterial` + gradient map) + inverted-hull outline + vertex color AO** | Couleurs saturées, lisibilité maximale à haute vitesse, coût GPU faible. |

## 2. Shaders & VFX ("étincelles / vitesse / fumée")

| Expression casual ("slop") | Terme technique pro | Impact concret |
| --- | --- | --- |
| « effet vitesse quand on booste » | **Dynamic FOV kick + radial speed lines (screen-space shader) + exhaust ribbon trail + chromatic aberration pulse** | Passé au boost / turbo pour renforcer la sensation d'accélération (façon *Disney Speedstorm*). |
| « particules / étincelles de drift » | **GPU-instanced / ring-buffered particle emitter + emissive color ramp (blue → orange → purple)** | Zéro allocation mémoire par frame (`object pooling`), paliers mini-turbo visuellement lisibles. |
| « bouclier / aura stylée » | **Fresnel rim shader (`onBeforeCompile` ou `ShaderMaterial`/TSL)** | Contour lumineux dépendant de l'angle de vue (`pow(1.0 - dot(N, V), p)`). |
| « eau / lave qui bouge » | **Animated UV scrolling + normal-map distortion + Fresnel/depth-fade water shader** | Surface vivante sans physics lourde ni render targets coûteux sur mobile. |
| « route qui brille / traces de pneus » | **Decal / ribbon mesh skidmarks avec fade-out UV + vertex-color alpha** | Feedback immédiat du grip et du drift sans créer 1000 meshes. |

## 3. Caméra & Game Feel ("ça glisse bien / sensations")

| Expression casual ("slop") | Terme technique pro | Impact concret |
| --- | --- | --- |
| « caméra fluide / pas rigide » | **Critically damped spring-follow chase cam + look-ahead target + drift yaw lag** | La caméra suit avec un léger retard élastique et s'ouvre dans le sens du virage. |
| « coup de poing à l'impact » | **Micro camera shake (Perlin/sinusoidal decay) + subtle hitstop (20–50ms)** | Donne du poids aux carapaces, chocs murs et départs turbo. |
| « kart vivant » | **Procedural chassis pitch/roll/squat + wheel spin/steer + squash-and-stretch hop** | Penche en virage, s'écrase à l'atterrissage, se cabre au boost sans squelette lourd. |
| « contrôles réactifs » | **Input buffering + coyote time (saut en bout de rampe) + steer sensitivity curve** | Évite les entrées "mangées" quand le joueur appuie quelques ms trop tôt/tard. |

## 4. Physique Arcade & Circuit ("drift / saut / bosses")

| Expression casual ("slop") | Terme technique pro | Impact concret |
| --- | --- | --- |
| « physique qui change selon l'écran » | **Fixed timestep accumulator (`FIXED_DT = 1/60`) + interpolation alpha de rendu** | Simulation déterministe identique sur écran 60 Hz, 120 Hz ou 144 Hz (indispensable en P2P). |
| « bon drift Mario Kart » | **Hop-initiated drift state machine + lateral slip angle + counter-steer radius modulation + 3-tier mini-turbo charge** | Contrôle arcade lisible et gratifiant ; préférable à une vraie simu physique réaliste. |
| « circuit qui monte, tourne, penche » | **Catmull-Rom / cubic Bezier track spline + Frenet/parallel-transport banking frame + signed track SDF / surface queries** | Permet placement d'items, IA waypoints, détection hors-piste, anti-wall-clipping et calcul de classement précis (`lap + spline progress`). |
| « bosses / rampes / anti-grav » | **Ray-cast / heightfield ground projection + surface-normal alignment (quaternion slerp)** | Le kart épouse la pente sans rebond instable ni dépendre obligatoirement de Rapier/Bullet. |
| « éviter de traverser les murs » | **Swept collision / continuous push-out along track boundary normal + wall-slide restitution** | Aucun tunnel à grande vitesse, glisse le long de la glissière au lieu de bloquer net. |
| « bots pas trop nuls ni imbattables » | **Spline waypoint follower + lateral racing line offset + look-ahead curvature braking + gentle rubber-banding** | IA fun, compétitive, tournant en pure logique dans `src/core/`. |

## 5. Performance WebGL ("ça rame / ça saccade")

| Expression casual ("slop") | Terme technique pro | Impact concret |
| --- | --- | --- |
| « ça lag en 3D » | **Draw-call batching (`InstancedMesh` / `BatchedMesh`), `mergeGeometries`, LOD, frustum culling** | Viser faible nombre de draw calls (`< 100–150` sur scènes web arcade) vérifié via `renderer.info.render.calls`. |
| « micros freezes en jeu » | **Zero per-frame GC allocation (pre-allocated `Vector3`/`Quaternion` scratchpad) + shader pre-compilation (`renderer.compile`)** | Supprime les pauses garbage collector et les stutters au premier effet VFX. |
| « fichiers 3D trop lourds » | **GLB optimization pipeline (`gltf-transform`: `dedup`, `prune`, `meshopt`/`draco`, `webp` textures ≤ 1024px)** | Chargement instantané et faible mémoire VRAM (crucial pour intégration `hub-p2play` et mobile). |
| « gros monde sans perte de précision » | **Shadow cascade / tight shadow box + mipmaps + anisotropic filtering + DPR cap (`Math.min(devicePixelRatio, 2)`)** | Maintient 60 FPS sur écrans Retina / laptops. |

## 6. Réseau P2P Temps Réel (`p2play-core`) ("ça téléporte / désynchro")

| Expression casual ("slop") | Terme technique pro | Impact concret |
| --- | --- | --- |
| « fluide même avec du ping » | **Client-side prediction + server/host reconciliation + remote entity snapshot interpolation (ring buffer 80–120ms)** | Le kart local répond à 0 ms ; les karts adverses glissent fluidement au lieu de sauter. |
| « ne pas saturer le réseau » | **Input-delta compression / fixed-rate state snapshots (15–30 Hz) + lossy/unreliable channel when supported (`delivery: "lossy"`)** | Ne pas envoyer 60 messages JSON complets/sec en canal fiable (head-of-line blocking). |
| « pas de triche » | **Host-authoritative simulation/validation (`senderPeerId`)** | L'hôte valide usage d'items, ramassage, tours franchis et collisions critiques ; pas de `playerId` fait confiance depuis le payload. |
| « déconnexion / lag joueur » | **Graceful stale-peer extrapolation (dead reckoning cap) + reconnect resync snapshot** | Évite qu'un kart figé ou un onglet en veille bloque la course. |

## 7. Audio Procédural & Assets Gratuits ("bruit moteur / modèles")

| Expression casual ("slop") | Terme technique pro | Impact concret |
| --- | --- | --- |
| « bruit de moteur dynamique » | **Web Audio procedural engine synth (detuned sawtooth + low-pass filter cutoff + filtered noise mapped to RPM/throttle)** | Zéro fichier lourd, 100% open source, réagit en continu à la vitesse et au boost. |
| « petits bruitages arcade » | **Web Audio SFX synth / Tone.js / jsfxr (CC0 / MIT)** | Sons de décompte, drift charge, mini-turbo, item box, impact carapace sans compte ni API payante. |
| « modèles 3D / textures gratuits » | **CC0 asset pipeline (Kenney, Quaternius, Poly Pizza, Poly Haven, ambientCG) + Blender / Blockbench + `gltf-transform`** | 100% gratuit, sans compte obligatoire, licences claires, optimisé GLB. |
