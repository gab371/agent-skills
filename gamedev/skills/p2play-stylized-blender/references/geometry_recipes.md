# Geometry Recipes Reference (`stylized_engine.py`)

## Coordinate Convention
- Front facade faces **`-Y` Blender** (`+Z` Three.js when exported with `export_yup=True`).
- Ground plane sits strictly at **`z = 0.0`**.

## Standard Multi-Story Cartoon Building Recipe
1. Ground floor: `ab.box(pl_k, wm, (0, 0, 1.6), (w, d, 3.2), bevel=0.07, taper_bot=1.04)`
2. Base masonry & quoins: `add_plinth_and_quoins(ab, wm, w, d, 1.4)`
3. Door (auto-proud of plinth): `add_arched_door(ab, wm, (-w*0.2, -d*0.5, 0), w=1.7, h=2.55)`
4. Jettied upper floor: `add_corbels(ab, wm, w, d, 3.2)` + wider flared box `(w+0.5, d+0.5, 2.75)` with `taper_top=1.03`
5. Half-timbering: `add_half_timbering(ab, wm, w+0.5, d+0.5, 3.2, 2.75, diag=True)`
6. Cozy glowing windows: `add_window(ab, wm, (x, -(d+0.5)*0.5-0.05, 4.6), shutter_mk="sh_teal", balcony=True, flowers=True)`
7. Curved 3D-shingled roof: `add_shingled_curved_roof(ab, wm, w+0.5, d+0.5, 5.95, rise=2.9, overhang=0.92, roof_mk="rf_terracotta", with_shingles=True)`
8. Storytelling finish: `add_awning(...)`, `add_turret(...)`, `add_hanging_lantern(...)`, `add_banner(...)`, `add_barrel(...)`, `add_botanical_cluster(...)`.

## Organic Silhouette Helpers
- `add_curved_tube(ab, mk, wm, pts, radii, segs=8)` — smooth lofted spline tube for roots, palm trunks, curved arches, dragon horns.
- `add_wave_cloth(ab, mk, wm, pos, rot, w, h, amp, freq)` — sinusoidal wind-rippled banners, sails & curtains.
- `add_botanical_cluster(ab, leaf_mk, fl_mks, wm, pos, radius, count)` — faceted leaves + 3-petal blossom rosettes.
- `add_quartz_crystal(ab, wm, base_pos, r, shaft_h, tip_h, rot, mk, seed_off, bevel_w, growth_step, side_twin)` — watertight crystallographic quartz prism (irregular 6-sided cross-section, horizontal growth step, alternating r/z rhombohedral shoulder, 2-vertex slanted chisel apex ridge, optional micro-beveled ridges & nested twin).
- `add_druzy_crystal_cluster(ab, wm, pos, rot, scale, n_hero, n_druzy, seed, mks, hanging)` — ready-made multi-tint bouquet of beveled hero prisms + sparkling un-beveled druzy bed (upright for geodes/walls/portals, `hanging=True` for cavern ceiling chandeliers!).
- `add_crystal_cluster(ab, wm, pos, mk, scale, count)` — legacy alias upgraded to `add_quartz_crystal`.

## Crystallographic Quartz & Druzy Cluster Recipe
1. **Never use symmetric cones or bare hexagonal pencils.** Use irregular 6-sided quartz prisms with a 2-vertex slanted chisel apex ridge (`add_quartz_crystal`).
2. **Always layer 3 tiers:**
   - **Hero prisms** (`bevel_w = r * 0.06..0.07`, `growth_step=True`, `side_twin=True` on top spires).
   - **Mid secondary prisms** (`bevel_w = r * 0.05`, alternating `growth_step`).
   - **Dense druzy crust** (`bevel_w = 0.0` to stay lean on triangles!) bursting out over the rock rim.
3. **Color zoning:** mix `crys_deep` (lower front/outer crevices), `crys_crimson` (dominant center spire), `crys_amber` (mid body), and `crys_gold` (sunlit front-left citrine sector).
4. **Keep rock cradles low on the front face** so the golden druzy bed stays clearly visible from ground/kart height!

## Anatomical Sculpting & Recessed Magma Seams
- **Never glue flat orange planks onto dark stone** — recess `lava_flow` curved tubes slightly inside carved stone lips/alcoves (monoliths, Titan Gates, lava arches).
- **Never use sphere eggs for flames** — build flared bronze/iron cauldrons with claws + 5 twisting curved `lava_flow` flame tongues.
- **Skulls, horns & arches:** sculpt angular cranium plates, sagittal crests, recessed dark sockets, ringed curved horns (10+ growth rings), and 17–21 voussoir arches crowned with beveled crystal keystones.
