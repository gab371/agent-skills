# Material Nodes Reference (Blender 5.3 Cycles)

## Hand-Painted Node Recipe inside `make_mat()`
```
Object TexCoord -> Mapping (stretch) -> Noise (Scale=1.6..4.2, Detail=4.5)
                -> ColorRamp (shadow hue -> lit warm hue)
                -> [Optional] Wave Stripes / Checker / Base Height Stain (z=0..2.2)
                -> Mix with Geometry.Pointiness (MapRange 0.505..0.58 -> warm edge lift)
                -> Multiply with Ambient Occlusion (Distance=1.0..1.6, colored shadow)
                -> Principled BSDF (Roughness=0.62..0.86, Specular IOR=0.18)
                -> Subtle Bump (Strength=0.06..0.22)
```

## Key Material Prefixes in `build_master_palette()`
- **Plasters:** `pl_cream`, `pl_ivory`, `pl_apricot`, `pl_peach`, `pl_ochre`, `pl_sand`, `pl_terracotta`, `pl_sage`, `pl_azure`, `pl_lavender`, `pl_rose`, `pl_mint`, `pl_adobe`, `pl_snow`
- **Roofs:** `rf_terracotta`, `rf_sienna`, `rf_moss`, `rf_azure`, `rf_slate`, `rf_thatch`, `rf_crimson`, `rf_plum`, `rf_ice`, `rf_mush_red`, `rf_mush_teal`, `rf_mush_purple`
- **Stone & Terrain:** `stone_warm`, `stone_light`, `stone_moss`, `stone_slate`, `basalt`, `obsidian` (lava veins!), `sand_ground`, `cobble`, `grass`, `grass_moss`, `ash_ground`, `sea_water`
- **Wood:** `timber_dark`, `timber_warm`, `timber_drift`, `timber_bark`, `timber_char`, `bamboo`
- **Cloth & Stripes:** `stripe_azure`, `stripe_coral`, `stripe_gold`, `stripe_emerald`, `stripe_navy`, `stripe_pink`, `checkers`, `banner_royal`, `banner_crimson`, `banner_gold`, `fabric_sail`, `fabric_coral`, `fabric_mint`
- **Emissives:** `win_glow` (3.8), `lantern` (8.5), `magma` (3.6), `lava_flow` (vein emissive 2.2), `rune_teal` (3.2), `spirit_glow` (3.0), `ice_glow` (2.8)
- **Translucent Quartz/Citrine Gemstones (`make_crystal_mat`):** `crys_deep` (smoky garnet base), `crys_amber` (burnt tangerine body), `crys_crimson` (blazing ruby-crimson hero spires), `crys_gold` (honey-gold sunlit citrine)
- **Flora (SSS):** `leaf`, `leaf_dark`, `leaf_palm`, `leaf_scorched`, `fl_pink`, `fl_orange`, `fl_gold`, `fl_blue`, `fl_purple`, `fl_cream`
- **Metals & Glass:** `brass`, `bronze`, `iron`, `glass_dark`

## Translucent Gemstone Node Recipe inside `make_crystal_mat()`
```
Principled BSDF: Roughness=0.06, IOR=1.544, Transmission Weight=0.68,
                 Coat Weight=1.0, Coat Roughness=0.03, Specular IOR Level=0.90
Object TexCoord -> Noise (Scale=3.2, Detail=5.0) -> Mix(deep_rgb, base_rgb)
                -> Mix Voronoi (DISTANCE_TO_EDGE, Scale=4.2, 0.0..0.14) -> luminous golden internal veins!
                -> Multiply AO (Distance=1.4, smoky dark shadow (0.14, 0.04, 0.02))
                -> Mix Geometry.Pointiness (0.505..0.56 -> warm champagne edge highlight)
                -> Emission (glow_strength 0.35..0.55 for fiery backlit translucent pop!)
Stretched Noise (1, 1, 6.0, Scale=4.5) -> Subtle horizontal Bump (Strength=0.05)
```

## Blender 5.3 Gotchas
- `ShaderNodeMix` with `data_type="RGBA"` uses socket indices: `[0]` Factor, `[6]` A, `[7]` B, output `[2]` Result.
- Do not set `material.use_nodes = True` (deprecated in Blender 5.x; node trees exist by default).
