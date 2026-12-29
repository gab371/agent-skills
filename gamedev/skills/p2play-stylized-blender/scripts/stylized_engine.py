"""
P2Play Stylized Blender 5.3 Core Engine (`v2` — 15/10 Mario Kart World x Zelda OoT Switch 2).
ZERO external downloads! Designed for both human artists and compact LLMs (Qwen 35B, GLM 5.4).

Key Upgrades over v1:
- 4 calibrated cinema lighting presets: "azur", "volcan", "emeraude", "bonus"
- 65+ hand-painted Cycles shaders with Pointiness edge highlights, colored AO crevices,
  world-Z height weathering (moss/sand near z=0), and glowing magma-crack veins
- Real organic spline-lofted 3D tubes (`add_curved_tube`), wind-rippled 3D wave cloth
  (`add_wave_cloth`), sculpted leaf-and-petal botanical clusters (`add_botanical_cluster`),
  curved staggered 3D-shingle roofs, billowing sails, mushroom houses, dragon horns & crystals!
"""
import math
import os
import random
import bpy
import bmesh
from mathutils import Matrix, Vector


def srgb_to_lin(c):
    def f(v):
        v = max(0.0, min(1.0, float(v)))
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (f(c[0]), f(c[1]), f(c[2]), 1.0)


def tint_shift(rgb, mul=(1.0, 1.0, 1.0), add=(0.0, 0.0, 0.0)):
    return (
        max(0.0, min(1.0, rgb[0] * mul[0] + add[0])),
        max(0.0, min(1.0, rgb[1] * mul[1] + add[1])),
        max(0.0, min(1.0, rgb[2] * mul[2] + add[2])),
    )


# ---------------------------------------------------------------------------
# 4 Calibrated Cinema Lighting & Cycles Metal GPU Presets
# ---------------------------------------------------------------------------
BIOME_LIGHT_PRESETS = {
    "azur": {
        "bg_strength": 0.17, "sun_elev": 22.0, "sun_rot": 140.0,
        "air": 1.2, "dust": 1.35, "ozone": 1.9, "exposure": -1.32,
        "key_energy": 3.3, "key_color": (1.0, 0.88, 0.66), "key_euler": (62.0, 10.0, -48.0),
        "bounce": None,
    },
    "volcan": {
        "bg_strength": 0.08, "sky_tint": (0.28, 0.10, 0.06), "exposure": -0.95,
        "key_energy": 2.4, "key_color": (1.0, 0.62, 0.34), "key_euler": (60.0, 8.0, -42.0),
        "bounce": {"color": (1.0, 0.30, 0.08), "energy": 1.25, "euler": (122.0, 0.0, 20.0)},
    },
    "emeraude": {
        "bg_strength": 0.15, "sun_elev": 24.0, "sun_rot": 122.0,
        "air": 1.3, "dust": 1.5, "ozone": 1.75, "exposure": -1.18,
        "key_energy": 3.0, "key_color": (1.0, 0.94, 0.72), "key_euler": (56.0, 12.0, -34.0),
        "bounce": {"color": (0.24, 0.82, 0.68), "energy": 0.65, "euler": (125.0, 0.0, 145.0)},
    },
    "bonus": {
        "bg_strength": 0.18, "sun_elev": 26.0, "sun_rot": 146.0,
        "air": 1.15, "dust": 1.25, "ozone": 2.0, "exposure": -1.28,
        "key_energy": 3.2, "key_color": (1.0, 0.92, 0.76), "key_euler": (58.0, 12.0, -46.0),
        "bounce": None,
    },
}


def setup_biome_studio(preset_name="azur", samples=34, res_x=1920, res_y=1080):
    cfg = BIOME_LIGHT_PRESETS.get(preset_name, BIOME_LIGHT_PRESETS["azur"])
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"

    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.032
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 3
    scene.cycles.use_denoising = True
    try:
        scene.cycles.denoiser = "OPENIMAGEDENOISE"
        scene.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    except Exception:
        pass

    prefs = bpy.context.preferences.addons.get("cycles")
    gpu_ok = False
    if prefs is not None:
        cp = prefs.preferences
        try:
            cp.compute_device_type = "METAL"
            cp.get_devices()
            for d in cp.devices:
                if d.type == "METAL":
                    d.use = True
                    gpu_ok = True
                else:
                    d.use = False
        except Exception:
            gpu_ok = False
    scene.cycles.device = "GPU" if gpu_ok else "CPU"
    if not gpu_ok:
        scene.cycles.samples = min(samples, 20)

    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        scene.view_settings.look = "None"
    scene.view_settings.exposure = cfg["exposure"]

    # World sky (ALWAYS sun_disc=False so SunKey owns crisp shadows with zero blowout!)
    world = bpy.data.worlds.get("P2PlaySky") or bpy.data.worlds.new("P2PlaySky")
    scene.world = world
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = cfg["bg_strength"]
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    if "sky_tint" in cfg:
        bg.inputs["Color"].default_value = srgb_to_lin(cfg["sky_tint"])
        bg.inputs["Strength"].default_value = 0.85
    else:
        sky = nt.nodes.new("ShaderNodeTexSky")
        for attr, val in (
            ("sky_type", "NISHITA"),
            ("sun_disc", False),
            ("sun_elevation", math.radians(cfg["sun_elev"])),
            ("sun_rotation", math.radians(cfg["sun_rot"])),
            ("air_density", cfg["air"]),
            ("dust_density", cfg["dust"]),
            ("ozone_density", cfg["ozone"]),
        ):
            try:
                setattr(sky, attr, val)
            except Exception:
                pass
        nt.links.new(sky.outputs["Color"], bg.inputs["Color"])

    # Primary Sun Key
    sun_d = bpy.data.lights.new("SunKey", type="SUN")
    sun_d.energy = cfg["key_energy"]
    sun_d.color = cfg["key_color"]
    sun_d.angle = math.radians(2.4)
    sun = bpy.data.objects.new("SunKey", sun_d)
    sun.rotation_euler = tuple(math.radians(a) for a in cfg["key_euler"])
    scene.collection.objects.link(sun)

    # Optional colored rim/under-bounce sun (magma orange for volcan, enchanted teal for emeraude!)
    if cfg.get("bounce"):
        bcfg = cfg["bounce"]
        bd = bpy.data.lights.new("BounceRim", type="SUN")
        bd.energy = bcfg["energy"]
        bd.color = bcfg["color"]
        bd.angle = math.radians(18.0)
        bo = bpy.data.objects.new("BounceRim", bd)
        bo.rotation_euler = tuple(math.radians(a) for a in bcfg["euler"])
        scene.collection.objects.link(bo)
    return gpu_ok


# ---------------------------------------------------------------------------
# Hand-Painted Cycles Shader Factory (65+ Materials!)
# ---------------------------------------------------------------------------
def make_mat(
    name, base_rgb, rough=0.68, metallic=0.0, noise_scale=2.4, noise_stretch=(1.0, 1.0, 1.0),
    bump_strength=0.10, ao_dist=1.35, ao_shadow=(0.42, 0.34, 0.52), edge_lift=0.24,
    sss=0.0, emissive_rgb=None, emissive_strength=0.0, stripe_rgb=None, stripe_freq=3.0,
    checker_rgb=None, base_stain_rgb=None, vein_emissive_rgb=None,
):
    existing = bpy.data.materials.get(name)
    if existing:
        return existing
    mat = bpy.data.materials.new(name)
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metallic
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.18 if metallic < 0.2 else 0.72
    if sss > 0.0 and "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = sss
        if "Subsurface Scale" in bsdf.inputs:
            bsdf.inputs["Subsurface Scale"].default_value = 0.12
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    if emissive_rgb is not None:
        ec = srgb_to_lin(emissive_rgb)
        bsdf.inputs["Base Color"].default_value = ec
        bsdf.inputs["Emission Color"].default_value = ec
        bsdf.inputs["Emission Strength"].default_value = emissive_strength
        return mat

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = noise_stretch
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = noise_scale
    noise.inputs["Detail"].default_value = 4.5
    noise.inputs["Roughness"].default_value = 0.60
    nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.28
    ramp.color_ramp.elements[0].color = srgb_to_lin(tint_shift(base_rgb, (0.78, 0.74, 0.84)))
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = srgb_to_lin(tint_shift(base_rgb, (1.10, 1.08, 0.96), (0.04, 0.03, 0.01)))
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    col_out = ramp.outputs["Color"]

    if stripe_rgb is not None:
        wave = nt.nodes.new("ShaderNodeTexWave")
        wave.wave_type = "BANDS"
        wave.bands_direction = "X"
        wave.inputs["Scale"].default_value = stripe_freq
        wave.inputs["Distortion"].default_value = 0.12
        nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])
        wr = nt.nodes.new("ShaderNodeValToRGB")
        wr.color_ramp.interpolation = "CONSTANT"
        wr.color_ramp.elements[0].position = 0.0
        wr.color_ramp.elements[0].color = (0, 0, 0, 1)
        wr.color_ramp.elements[1].position = 0.50
        wr.color_ramp.elements[1].color = (1, 1, 1, 1)
        nt.links.new(wave.outputs["Fac"], wr.inputs["Fac"])
        sm = nt.nodes.new("ShaderNodeMix")
        sm.data_type = "RGBA"
        sm.inputs[7].default_value = srgb_to_lin(stripe_rgb)
        nt.links.new(wr.outputs["Color"], sm.inputs[0])
        nt.links.new(col_out, sm.inputs[6])
        col_out = sm.outputs[2]

    if checker_rgb is not None:
        chk = nt.nodes.new("ShaderNodeTexChecker")
        chk.inputs["Scale"].default_value = 4.0
        chk.inputs["Color1"].default_value = srgb_to_lin(base_rgb)
        chk.inputs["Color2"].default_value = srgb_to_lin(checker_rgb)
        nt.links.new(tc.outputs["Object"], chk.inputs["Vector"])
        col_out = chk.outputs["Color"]

    geom = nt.nodes.new("ShaderNodeNewGeometry")

    # Optional subtle ground-contact stain (moss on forest stone, sand on driftwood)
    if base_stain_rgb is not None:
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(geom.outputs["Position"], sep.inputs["Vector"])
        hmap = nt.nodes.new("ShaderNodeMapRange")
        hmap.clamp = True
        hmap.inputs["From Min"].default_value = 0.0
        hmap.inputs["From Max"].default_value = 2.2
        hmap.inputs["To Min"].default_value = 0.58
        hmap.inputs["To Max"].default_value = 0.0
        nt.links.new(sep.outputs["Z"], hmap.inputs["Value"])
        bmix = nt.nodes.new("ShaderNodeMix")
        bmix.data_type = "RGBA"
        bmix.inputs[7].default_value = srgb_to_lin(base_stain_rgb)
        nt.links.new(hmap.outputs["Result"], bmix.inputs[0])
        nt.links.new(col_out, bmix.inputs[6])
        col_out = bmix.outputs[2]

    # Pointiness hand-painted chamfer highlights!
    pmap = nt.nodes.new("ShaderNodeMapRange")
    pmap.clamp = True
    pmap.inputs["From Min"].default_value = 0.505
    pmap.inputs["From Max"].default_value = 0.58
    pmap.inputs["To Min"].default_value = 0.0
    pmap.inputs["To Max"].default_value = edge_lift
    nt.links.new(geom.outputs["Pointiness"], pmap.inputs["Value"])
    emix = nt.nodes.new("ShaderNodeMix")
    emix.data_type = "RGBA"
    emix.inputs[7].default_value = srgb_to_lin(tint_shift(base_rgb, (1.20, 1.18, 1.06), (0.14, 0.12, 0.08)))
    nt.links.new(pmap.outputs["Result"], emix.inputs[0])
    nt.links.new(col_out, emix.inputs[6])

    # Colored AO crevice shadows!
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = ao_dist
    ar = nt.nodes.new("ShaderNodeValToRGB")
    ar.color_ramp.elements[0].position = 0.08
    ar.color_ramp.elements[0].color = (ao_shadow[0], ao_shadow[1], ao_shadow[2], 1.0)
    ar.color_ramp.elements[1].position = 0.90
    ar.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(ao.outputs["AO"], ar.inputs["Fac"])
    am = nt.nodes.new("ShaderNodeMix")
    am.data_type = "RGBA"
    am.blend_type = "MULTIPLY"
    am.inputs[0].default_value = 0.86
    nt.links.new(emix.outputs[2], am.inputs[6])
    nt.links.new(ar.outputs["Color"], am.inputs[7])
    nt.links.new(am.outputs[2], bsdf.inputs["Base Color"])

    if vein_emissive_rgb is not None:
        vor = nt.nodes.new("ShaderNodeTexVoronoi")
        vor.feature = "DISTANCE_TO_EDGE"
        vor.inputs["Scale"].default_value = 1.6
        nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
        vr = nt.nodes.new("ShaderNodeValToRGB")
        vr.color_ramp.elements[0].position = 0.0
        vr.color_ramp.elements[0].color = srgb_to_lin(vein_emissive_rgb)
        vr.color_ramp.elements[1].position = 0.028
        vr.color_ramp.elements[1].color = (0, 0, 0, 1)
        nt.links.new(vor.outputs["Distance"], vr.inputs["Fac"])
        nt.links.new(vr.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = 2.2

    if bump_strength > 0.001:
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = bump_strength
        bump.inputs["Distance"].default_value = 0.06
        nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_crystal_mat(name, base_rgb, deep_rgb, glow_rgb, glow_strength=0.45):
    existing = bpy.data.materials.get(name)
    if existing:
        return existing
    mat = bpy.data.materials.new(name)
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.05
    if "IOR" in bsdf.inputs:
        bsdf.inputs["IOR"].default_value = 1.544
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = 0.78
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 1.0
    if "Coat Roughness" in bsdf.inputs:
        bsdf.inputs["Coat Roughness"].default_value = 0.03
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.90
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, 1.0, 6.5)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    # Internal cloudy citrine variation + luminous golden Voronoi cleavage veins
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 3.2
    noise.inputs["Detail"].default_value = 5.0
    noise.inputs["Roughness"].default_value = 0.56
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])

    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.feature = "DISTANCE_TO_EDGE"
    vor.inputs["Scale"].default_value = 4.2
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])

    vr = nt.nodes.new("ShaderNodeMapRange")
    vr.clamp = True
    vr.inputs["From Min"].default_value = 0.0
    vr.inputs["From Max"].default_value = 0.14
    vr.inputs["To Min"].default_value = 1.0
    vr.inputs["To Max"].default_value = 0.0
    nt.links.new(vor.outputs["Distance"], vr.inputs["Value"])

    cmix = nt.nodes.new("ShaderNodeMix")
    cmix.data_type = "RGBA"
    cmix.inputs[6].default_value = srgb_to_lin(deep_rgb)
    cmix.inputs[7].default_value = srgb_to_lin(base_rgb)
    nt.links.new(noise.outputs["Fac"], cmix.inputs[0])

    vmix = nt.nodes.new("ShaderNodeMix")
    vmix.data_type = "RGBA"
    vmix.inputs[7].default_value = srgb_to_lin(tint_shift(glow_rgb, (1.15, 1.15, 1.1), (0.12, 0.10, 0.04)))
    nt.links.new(vr.outputs["Result"], vmix.inputs[0])
    nt.links.new(cmix.outputs[2], vmix.inputs[6])

    # Deep smoky crevices via Ambient Occlusion
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 1.4
    ar = nt.nodes.new("ShaderNodeValToRGB")
    ar.color_ramp.elements[0].position = 0.08
    ar.color_ramp.elements[0].color = (0.14, 0.04, 0.02, 1.0)
    ar.color_ramp.elements[1].position = 0.85
    ar.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(ao.outputs["AO"], ar.inputs["Fac"])
    am = nt.nodes.new("ShaderNodeMix")
    am.data_type = "RGBA"
    am.blend_type = "MULTIPLY"
    am.inputs[0].default_value = 0.90
    nt.links.new(vmix.outputs[2], am.inputs[6])
    nt.links.new(ar.outputs["Color"], am.inputs[7])

    # Crisp champagne-amber beveled edge highlights via Pointiness
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    pmap = nt.nodes.new("ShaderNodeMapRange")
    pmap.clamp = True
    pmap.inputs["From Min"].default_value = 0.505
    pmap.inputs["From Max"].default_value = 0.56
    pmap.inputs["To Min"].default_value = 0.0
    pmap.inputs["To Max"].default_value = 0.52
    nt.links.new(geom.outputs["Pointiness"], pmap.inputs["Value"])
    emix = nt.nodes.new("ShaderNodeMix")
    emix.data_type = "RGBA"
    emix.inputs[7].default_value = srgb_to_lin((1.0, 0.92, 0.72))
    nt.links.new(pmap.outputs["Result"], emix.inputs[0])
    nt.links.new(am.outputs[2], emix.inputs[6])
    nt.links.new(emix.outputs[2], bsdf.inputs["Base Color"])

    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = srgb_to_lin(glow_rgb)
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = glow_strength

    # Delicate horizontal quartz growth striations
    stri = nt.nodes.new("ShaderNodeTexNoise")
    stri.inputs["Scale"].default_value = 4.2
    stri.inputs["Detail"].default_value = 3.0
    stri.inputs["Roughness"].default_value = 0.48
    nt.links.new(mp.outputs["Vector"], stri.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.045
    bump.inputs["Distance"].default_value = 0.025
    nt.links.new(stri.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def build_master_palette():
    m = {}
    # 12 Riviera / Storybook Plasters
    for k, rgb in {
        "cream": (0.95, 0.89, 0.76), "ivory": (0.97, 0.93, 0.84), "apricot": (0.94, 0.62, 0.44),
        "peach": (0.95, 0.73, 0.56), "ochre": (0.92, 0.70, 0.30), "sand": (0.90, 0.78, 0.55),
        "terracotta": (0.85, 0.48, 0.36), "sage": (0.64, 0.77, 0.56), "azure": (0.42, 0.74, 0.90),
        "lavender": (0.74, 0.66, 0.86), "rose": (0.92, 0.62, 0.62), "mint": (0.48, 0.84, 0.72),
        "adobe": (0.84, 0.60, 0.38), "snow": (0.92, 0.96, 1.0),
    }.items():
        m[f"pl_{k}"] = make_mat(f"Pl_{k}", rgb, rough=0.76, noise_scale=1.7, bump_strength=0.10, ao_dist=1.5)

    # Stone & Ground
    m["stone_warm"]   = make_mat("Stone_Warm",  (0.76, 0.67, 0.53), rough=0.80, noise_scale=2.5, bump_strength=0.18)
    m["stone_light"]  = make_mat("Stone_Light", (0.88, 0.82, 0.69), rough=0.74, noise_scale=2.1, bump_strength=0.14)
    m["stone_moss"]   = make_mat("Stone_Moss",  (0.62, 0.64, 0.54), rough=0.84, noise_scale=2.6, bump_strength=0.20, base_stain_rgb=(0.24, 0.44, 0.18))
    m["stone_slate"]  = make_mat("Stone_Slate", (0.42, 0.45, 0.52), rough=0.78, noise_scale=2.8, bump_strength=0.18)
    m["basalt"]       = make_mat("Volc_Basalt", (0.19, 0.17, 0.18), rough=0.82, noise_scale=2.8, bump_strength=0.22, ao_shadow=(0.08, 0.04, 0.06), edge_lift=0.26)
    m["obsidian"]     = make_mat("Volc_Obsidian", (0.12, 0.10, 0.15), rough=0.30, metallic=0.38, noise_scale=2.2, bump_strength=0.14, vein_emissive_rgb=(1.0, 0.30, 0.04))
    m["sand_ground"]  = make_mat("Ground_Sand", (0.90, 0.78, 0.50), rough=0.88, noise_scale=0.65, bump_strength=0.06)
    m["cobble"]       = make_mat("Ground_Cobble", (0.66, 0.58, 0.48), rough=0.82, noise_scale=3.8, bump_strength=0.22)
    m["grass"]        = make_mat("Ground_Grass", (0.30, 0.56, 0.22), rough=0.88, noise_scale=0.55, bump_strength=0.06)
    m["grass_moss"]   = make_mat("Ground_Moss", (0.18, 0.40, 0.16), rough=0.90, noise_scale=0.85, bump_strength=0.10)
    m["ash_ground"]   = make_mat("Ground_Ash",  (0.22, 0.18, 0.18), rough=0.92, noise_scale=0.85, bump_strength=0.14, ao_shadow=(0.08, 0.05, 0.07))
    m["sea_water"]    = make_mat("Water_Sea",   (0.08, 0.62, 0.78), rough=0.08, metallic=0.15, noise_scale=1.8, bump_strength=0.05)

    # Woods
    m["timber_dark"]  = make_mat("Timber_Dark",  (0.24, 0.14, 0.08), rough=0.68, noise_scale=3.6, noise_stretch=(1, 1, 4), bump_strength=0.18)
    m["timber_warm"]  = make_mat("Timber_Warm",  (0.48, 0.28, 0.13), rough=0.66, noise_scale=3.2, noise_stretch=(1, 1, 3.5), bump_strength=0.16)
    m["timber_drift"] = make_mat("Timber_Drift", (0.72, 0.59, 0.42), rough=0.74, noise_scale=3.0, noise_stretch=(1, 1, 3), bump_strength=0.14, base_stain_rgb=(0.86, 0.74, 0.52))
    m["timber_bark"]  = make_mat("Timber_Bark",  (0.30, 0.20, 0.12), rough=0.86, noise_scale=4.2, noise_stretch=(1, 1, 5), bump_strength=0.26, base_stain_rgb=(0.20, 0.42, 0.16))
    m["timber_char"]  = make_mat("Timber_Char",  (0.16, 0.12, 0.10), rough=0.84, noise_scale=3.8, bump_strength=0.22)
    m["bamboo"]       = make_mat("Timber_Bamboo",(0.72, 0.58, 0.28), rough=0.62, noise_scale=3.5, noise_stretch=(1, 1, 6), bump_strength=0.14)

    # Roofs & Mushroom Caps
    for k, rgb in {
        "terracotta": (0.80, 0.32, 0.19), "sienna": (0.72, 0.40, 0.20), "moss": (0.26, 0.48, 0.24),
        "azure": (0.14, 0.54, 0.74), "slate": (0.25, 0.32, 0.46), "thatch": (0.82, 0.64, 0.28),
        "crimson": (0.72, 0.20, 0.22), "plum": (0.44, 0.26, 0.52), "ice": (0.58, 0.84, 0.98),
        "mush_red": (0.86, 0.18, 0.18), "mush_teal": (0.14, 0.72, 0.66), "mush_purple": (0.58, 0.24, 0.78),
    }.items():
        m[f"rf_{k}"] = make_mat(f"Roof_{k}", rgb, rough=0.62, noise_scale=3.0, bump_strength=0.14, edge_lift=0.34)

    # Shutters
    for k, rgb in {
        "blue": (0.18, 0.48, 0.72), "teal": (0.16, 0.56, 0.58), "sage": (0.28, 0.52, 0.36),
        "coral": (0.84, 0.34, 0.28), "gold": (0.86, 0.66, 0.20), "navy": (0.14, 0.24, 0.46),
    }.items():
        m[f"sh_{k}"] = make_mat(f"Sh_{k}", rgb, rough=0.58, noise_scale=3.8, bump_strength=0.08)

    # Stripes, Checkers & Banners
    for k, rgb in {
        "azure": (0.12, 0.54, 0.84), "coral": (0.90, 0.34, 0.28), "gold": (0.94, 0.72, 0.18),
        "emerald": (0.18, 0.66, 0.48), "navy": (0.12, 0.24, 0.50), "pink": (0.92, 0.36, 0.58),
    }.items():
        m[f"stripe_{k}"] = make_mat(f"Stripe_{k}", rgb, rough=0.70, stripe_rgb=(0.98, 0.95, 0.88), stripe_freq=2.6)
    m["checkers"]       = make_mat("Checkers_GP", (0.08, 0.08, 0.10), rough=0.55, checker_rgb=(0.96, 0.94, 0.88))
    m["banner_royal"]   = make_mat("Banner_Royal", (0.16, 0.38, 0.76), rough=0.74, edge_lift=0.22)
    m["banner_crimson"] = make_mat("Banner_Crimson", (0.78, 0.18, 0.22), rough=0.74, edge_lift=0.22)
    m["banner_gold"]    = make_mat("Banner_Gold", (0.94, 0.74, 0.22), rough=0.66, edge_lift=0.26)
    m["fabric_sail"]    = make_mat("Fabric_Sail", (0.97, 0.93, 0.84), rough=0.78)
    m["fabric_coral"]   = make_mat("Fabric_Coral", (0.92, 0.36, 0.30), rough=0.74)
    m["fabric_mint"]    = make_mat("Fabric_Mint", (0.28, 0.74, 0.62), rough=0.74)

    # Flora & Blossoms (real SSS!)
    m["leaf"]       = make_mat("Leaf",       (0.20, 0.52, 0.16), rough=0.60, sss=0.38, edge_lift=0.28)
    m["leaf_dark"]  = make_mat("Leaf_Dark",  (0.11, 0.34, 0.13), rough=0.66, sss=0.25, edge_lift=0.20)
    m["leaf_palm"]  = make_mat("Leaf_Palm",  (0.26, 0.60, 0.18), rough=0.56, sss=0.40, edge_lift=0.26)
    m["leaf_scorched"] = make_mat("Leaf_Scorch", (0.22, 0.16, 0.14), rough=0.84)
    for k, rgb in {
        "pink": (0.94, 0.22, 0.54), "orange": (0.98, 0.44, 0.14), "gold": (0.98, 0.82, 0.18),
        "blue": (0.28, 0.54, 0.98), "purple": (0.58, 0.32, 0.92), "cream": (0.98, 0.94, 0.86),
    }.items():
        m[f"fl_{k}"] = make_mat(f"Fl_{k}", rgb, rough=0.54, sss=0.42, edge_lift=0.24)

    # Metals, Glass & Emissives
    m["brass"]        = make_mat("Brass",  (0.90, 0.68, 0.24), rough=0.26, metallic=0.88, bump_strength=0.04, edge_lift=0.36)
    m["bronze"]       = make_mat("Bronze", (0.64, 0.42, 0.22), rough=0.34, metallic=0.86, bump_strength=0.08, edge_lift=0.32)
    m["iron"]         = make_mat("Iron",   (0.18, 0.20, 0.24), rough=0.40, metallic=0.84, bump_strength=0.08, edge_lift=0.34)
    m["glass_dark"]   = make_mat("Glass",  (0.12, 0.30, 0.46), rough=0.12, metallic=0.45, bump_strength=0.02)
    m["win_glow"]     = make_mat("Win_Glow",    (1.0, 0.78, 0.34), emissive_rgb=(1.0, 0.74, 0.28), emissive_strength=3.8)
    m["lantern"]      = make_mat("Lantern",     (1.0, 0.86, 0.44), emissive_rgb=(1.0, 0.80, 0.32), emissive_strength=8.5)
    m["magma"]        = make_mat("Magma",       (1.0, 0.28, 0.03), emissive_rgb=(1.0, 0.26, 0.02), emissive_strength=3.6)
    m["lava_flow"]    = make_mat("Volc_LavaFlow", (0.94, 0.26, 0.04), rough=0.22, edge_lift=0.0, bump_strength=0.18, vein_emissive_rgb=(1.0, 0.78, 0.18), ao_dist=0.5)
    m["crys_deep"]    = make_crystal_mat("Crys_Deep",    (0.48, 0.10, 0.03), (0.14, 0.02, 0.01), (0.65, 0.14, 0.02), 0.25)
    m["crys_amber"]   = make_crystal_mat("Crys_Amber",   (0.94, 0.30, 0.03), (0.42, 0.06, 0.01), (1.00, 0.36, 0.04), 0.45)
    m["crys_crimson"] = make_crystal_mat("Crys_Crimson", (0.96, 0.16, 0.02), (0.38, 0.02, 0.01), (1.00, 0.22, 0.02), 0.50)
    m["crys_gold"]    = make_crystal_mat("Crys_Gold",    (1.00, 0.68, 0.08), (0.68, 0.22, 0.02), (1.00, 0.72, 0.12), 0.55)
    m["rune_teal"]    = make_mat("Rune_Teal",   (0.14, 0.90, 0.78), emissive_rgb=(0.14, 0.90, 0.78), emissive_strength=3.2)
    m["spirit_glow"]  = make_mat("Spirit_Glow", (0.50, 0.96, 0.42), emissive_rgb=(0.48, 0.94, 0.38), emissive_strength=3.0)
    m["ice_glow"]     = make_mat("Ice_Glow",    (0.40, 0.84, 1.0), emissive_rgb=(0.38, 0.82, 1.0), emissive_strength=2.8)
    return m


# ---------------------------------------------------------------------------
# Fast Multi-Material Asset Assembler
# ---------------------------------------------------------------------------
class AssetMesh:
    def __init__(self, name, pal, collection, seed=1):
        self.name = name
        self.pal = pal
        self.col = collection
        self.rng = random.Random(seed)
        self.bm = bmesh.new()
        self.mat_list = []
        self.mat_idx = {}

    def _mi(self, mk):
        if mk in self.mat_idx:
            return self.mat_idx[mk]
        idx = len(self.mat_list)
        self.mat_list.append(self.pal[mk])
        self.mat_idx[mk] = idx
        return idx

    def _assign(self, verts, mk, smooth=False):
        mi = self._mi(mk)
        vset = set(verts)
        for f in self.bm.faces:
            if f.verts[0] in vset and all(v in vset for v in f.verts):
                f.material_index = mi
                f.smooth = smooth

    def box(self, mk, wm, center, size, bevel=0.04, rot=(0, 0, 0), taper_top=1.0, taper_bot=1.0, smooth=False):
        lm = wm @ Matrix.Translation(center) @ Matrix.Rotation(rot[2], 4, "Z") @ Matrix.Rotation(rot[1], 4, "Y") @ Matrix.Rotation(rot[0], 4, "X")
        vs = bmesh.ops.create_cube(self.bm, size=1.0)["verts"]
        sx, sy, sz = size
        for v in vs:
            t = taper_top if v.co.z > 0 else taper_bot
            v.co.x *= sx * t; v.co.y *= sy * t; v.co.z *= sz
            v.co = lm @ v.co
        if bevel > 0.0:
            vset = set(vs)
            edges = [e for e in self.bm.edges if e.verts[0] in vset and e.verts[1] in vset]
            b = bmesh.ops.bevel(self.bm, geom=edges, offset=bevel, segments=1, affect="EDGES", clamp_overlap=True)
            vs = list(set(vs) | set(b["verts"]))
        self._assign(vs, mk, smooth=smooth)
        return vs

    def cyl(self, mk, wm, center, r1, r2, h, segs=12, rot=(0, 0, 0), smooth=True):
        lm = wm @ Matrix.Translation(center) @ Matrix.Rotation(rot[2], 4, "Z") @ Matrix.Rotation(rot[1], 4, "Y") @ Matrix.Rotation(rot[0], 4, "X")
        vs = bmesh.ops.create_cone(self.bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=h, matrix=lm)["verts"]
        self._assign(vs, mk, smooth=smooth)
        return vs

    def sphere(self, mk, wm, center, r, segs=10, rings=7, scale=(1, 1, 1)):
        lm = wm @ Matrix.Translation(center) @ Matrix.Diagonal((scale[0], scale[1], scale[2], 1.0))
        vs = bmesh.ops.create_uvsphere(self.bm, u_segments=segs, v_segments=rings, radius=r, matrix=lm)["verts"]
        self._assign(vs, mk, smooth=True)
        return vs

    def quad(self, mk, wm, p0, p1, p2, p3, smooth=False):
        vs = [self.bm.verts.new(wm @ Vector(p)) for p in (p0, p1, p2, p3)]
        try:
            f = self.bm.faces.new(vs)
            f.material_index = self._mi(mk)
            f.smooth = smooth
        except ValueError:
            pass

    def finish(self, location=(0, 0, 0), rot_z=0.0):
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mat_list:
            me.materials.append(m)
        obj = bpy.data.objects.new(self.name, me)
        obj.location = location
        obj.rotation_euler = (0.0, 0.0, rot_z)
        self.col.objects.link(obj)
        return obj


# ---------------------------------------------------------------------------
# 15/10 Organic & Architectural Sculpting Primitives
# ---------------------------------------------------------------------------
def add_curved_tube(ab, mk, wm, pts, radii, segs=8, cap=True):
    """Smooth twist-free parallel-transport lofted 3D organic tube (arches, roots, palms, horns!)."""
    mi = ab._mi(mk)
    rings = []
    prev_u = None
    for i, (pt, rad) in enumerate(zip(pts, radii)):
        p = Vector(pt)
        if i == 0:
            tan = (Vector(pts[1]) - p).normalized()
        elif i == len(pts) - 1:
            tan = (p - Vector(pts[i - 1])).normalized()
        else:
            tan = (Vector(pts[i + 1]) - Vector(pts[i - 1])).normalized()
        if prev_u is None:
            ref = Vector((0, 1, 0)) if abs(tan.y) < 0.90 else Vector((1, 0, 0))
            u = tan.cross(ref).normalized()
        else:
            proj = prev_u - tan * prev_u.dot(tan)
            u = proj.normalized() if proj.length > 1e-4 else prev_u
        v = tan.cross(u).normalized()
        prev_u = u
        ring = []
        for s in range(segs):
            a = (s / segs) * math.pi * 2.0
            ring.append(ab.bm.verts.new(wm @ (p + (u * math.cos(a) + v * math.sin(a)) * rad)))
        rings.append(ring)
    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        for s in range(segs):
            s1 = (s + 1) % segs
            try:
                f = ab.bm.faces.new((r0[s], r0[s1], r1[s1], r1[s]))
                f.material_index = mi
                f.smooth = True
            except ValueError:
                pass
    if cap and len(rings) >= 2:
        for r_end in (rings[0], rings[-1]):
            try:
                f = ab.bm.faces.new(r_end)
                f.material_index = mi
            except ValueError:
                pass


def add_wave_cloth(ab, mk, wm, pos, rot=(0, 0, 0), w=3.0, h=1.8, amp=0.18, freq=2.4, segs_x=8, segs_z=5, thickness=0.05):
    """Watertight solid 3D wind-rippled cloth mesh (banners, billowing sails, resort awnings!)."""
    lm = wm @ Matrix.Translation(pos) @ Matrix.Rotation(rot[2], 4, "Z") @ Matrix.Rotation(rot[1], 4, "Y") @ Matrix.Rotation(rot[0], 4, "X")
    mi = ab._mi(mk)
    ht = max(0.02, thickness * 0.5)
    g_f = []
    g_b = []
    for iz in range(segs_z + 1):
        tz = iz / segs_z
        rf = []
        rb = []
        for ix in range(segs_x + 1):
            tx = ix / segs_x - 0.5
            wave = math.sin(tx * math.pi * freq + tz * 2.1) * amp * (0.25 + 0.75 * (1.0 - tz))
            rf.append(ab.bm.verts.new(lm @ Vector((tx * w, wave - ht, -tz * h))))
            rb.append(ab.bm.verts.new(lm @ Vector((tx * w, wave + ht, -tz * h))))
        g_f.append(rf)
        g_b.append(rb)
    def _face(vs, sm=True):
        try:
            f = ab.bm.faces.new(vs)
            f.material_index = mi
            f.smooth = sm
        except ValueError:
            pass
    for iz in range(segs_z):
        for ix in range(segs_x):
            _face((g_f[iz][ix], g_f[iz][ix + 1], g_f[iz + 1][ix + 1], g_f[iz + 1][ix]), True)
            _face((g_b[iz][ix + 1], g_b[iz][ix], g_b[iz + 1][ix], g_b[iz + 1][ix + 1]), True)
    # Closed perimeter border rim so normals stay cleanly outward from every viewing angle!
    for ix in range(segs_x):
        _face((g_b[0][ix], g_b[0][ix + 1], g_f[0][ix + 1], g_f[0][ix]), False)
        _face((g_f[segs_z][ix], g_f[segs_z][ix + 1], g_b[segs_z][ix + 1], g_b[segs_z][ix]), False)
    for iz in range(segs_z):
        _face((g_f[iz][0], g_f[iz + 1][0], g_b[iz + 1][0], g_b[iz][0]), False)
        _face((g_b[iz][segs_x], g_b[iz + 1][segs_x], g_f[iz + 1][segs_x], g_f[iz][segs_x]), False)


def add_botanical_cluster(ab, leaf_mk, fl_mks, wm, pos, radius=0.85, count=8):
    """Sculpted faceted leaf blades + layered blossom rosettes (NOT simple spheres!)."""
    lm = wm @ Matrix.Translation(pos)
    for i in range(count):
        a = (i / count) * math.pi * 2.0 + ab.rng.uniform(-0.25, 0.25)
        dist = radius * ab.rng.uniform(0.28, 0.72)
        pitch = ab.rng.uniform(0.35, 0.85)
        bx, by = math.cos(a) * dist, math.sin(a) * dist
        ab.box(leaf_mk if i % 2 == 0 else "leaf_dark", lm, (bx, by, 0.08 + ab.rng.uniform(-0.04, 0.14)), (radius * 0.42, radius * 0.18, 0.05), bevel=0.0, rot=(pitch, 0.0, a))
        if fl_mks:
            fk = fl_mks[i % len(fl_mks)]
            # 3-petal rosette cluster
            for p_i in range(3):
                pa = a + p_i * 2.09
                ab.box(fk, lm, (bx * 0.8 + math.cos(pa) * 0.10, by * 0.8 + math.sin(pa) * 0.10, 0.24 + ab.rng.uniform(0.0, 0.12)), (0.18, 0.11, 0.08), bevel=0.0, rot=(0.45, 0.0, pa))


def add_flower_box(ab, wm, pos, rot_z=0.0, w=1.55, fl_mks=("fl_pink", "fl_gold", "fl_orange")):
    lm = wm @ Matrix.Translation(pos) @ Matrix.Rotation(rot_z, 4, "Z")
    ab.box("timber_dark", lm, (0, -0.24, -0.02), (w, 0.44, 0.34), bevel=0.03)
    add_botanical_cluster(ab, "leaf", fl_mks, lm, (-w * 0.28, -0.28, 0.14), radius=0.58, count=6)
    add_botanical_cluster(ab, "leaf", fl_mks, lm, (w * 0.28, -0.28, 0.14), radius=0.58, count=6)
    # Trailing curved vine tendril
    add_curved_tube(ab, "leaf_dark", lm, [(0.0, -0.44, 0.08), (0.12, -0.52, -0.22), (-0.08, -0.56, -0.52)], [0.09, 0.07, 0.04], segs=5)


def add_plinth_and_quoins(ab, wm, w, d, h_base, stone_mk="stone_warm", lite_mk="stone_light"):
    ab.box(stone_mk, wm, (0, 0, h_base * 0.5), (w + 0.35, d + 0.35, h_base), bevel=0.08, taper_bot=1.05, taper_top=1.0)
    ab.box(lite_mk, wm, (0, 0, h_base + 0.14), (w + 0.58, d + 0.58, 0.28), bevel=0.05)
    nz = max(2, int(h_base / 0.65))
    for iz in range(nz):
        zc = (iz + 0.5) * (h_base / nz)
        qx = 0.52 if iz % 2 == 0 else 0.32
        qy = 0.32 if iz % 2 == 0 else 0.52
        for sx in (-1, 1):
            for sy in (-1, 1):
                ab.box(lite_mk, wm, (sx * (w * 0.5 + 0.12 - qx * 0.25), sy * (d * 0.5 + 0.12 - qy * 0.25), zc), (qx, qy, h_base / nz * 0.78), bevel=0.03)


def add_half_timbering(ab, wm, w, d, z0, h, wood_mk="timber_dark", bays_x=2, bays_y=2, diag=True):
    hw, hd = w * 0.5, d * 0.5
    tk = 0.26
    for sx in (-1, 1):
        for sy in (-1, 1):
            ab.box(wood_mk, wm, (sx * (hw + 0.02), sy * (hd + 0.02), z0 + h * 0.5), (tk, tk, h + 0.10), bevel=0.03)
    for zc in (z0 + 0.08, z0 + h - 0.08):
        for sy in (-1, 1):
            ab.box(wood_mk, wm, (0, sy * (hd + 0.03), zc), (w + 0.24, tk * 0.9, 0.24), bevel=0.03)
        for sx in (-1, 1):
            ab.box(wood_mk, wm, (sx * (hw + 0.03), 0, zc), (tk * 0.9, d + 0.24, 0.24), bevel=0.03)
    for i in range(1, bays_x):
        vx = -hw + (w * i) / bays_x
        for sy in (-1, 1):
            ab.box(wood_mk, wm, (vx, sy * (hd + 0.03), z0 + h * 0.5), (0.19, 0.18, h), bevel=0.02)
    if diag:
        bw = w / bays_x
        ang = math.atan2(bw * 0.85, h * 0.85)
        blen = math.hypot(bw * 0.85, h * 0.85) * 0.84
        for sy in (-1, 1):
            ab.box(wood_mk, wm, (-hw + bw * 0.5, sy * (hd + 0.05), z0 + h * 0.5), (0.14, 0.14, blen), bevel=0.02, rot=(0, ang, 0))
            ab.box(wood_mk, wm, (hw - bw * 0.5, sy * (hd + 0.05), z0 + h * 0.5), (0.14, 0.14, blen), bevel=0.02, rot=(0, -ang, 0))
    for i in range(1, bays_y):
        vy = -hd + (d * i) / bays_y
        for sx in (-1, 1):
            ab.box(wood_mk, wm, (sx * (hw + 0.03), vy, z0 + h * 0.5), (0.18, 0.19, h), bevel=0.02)


def add_corbels(ab, wm, w, d, z_under, wood_mk="timber_dark"):
    n = max(3, int(w / 1.45))
    for i in range(n + 1):
        cx = -w * 0.46 + (w * 0.92 * i) / n
        for sy in (-1, 1):
            ab.box(wood_mk, wm, (cx, sy * (d * 0.5 + 0.24), z_under - 0.18), (0.20, 0.58, 0.34), bevel=0.03)
            ab.box(wood_mk, wm, (cx, sy * (d * 0.5 + 0.12), z_under - 0.44), (0.16, 0.34, 0.28), bevel=0.03)


def add_window(ab, wm, pos, rot_z=0.0, w=1.18, h=1.48, shutter_mk="sh_blue", glow_mk="win_glow", balcony=False, flowers=False, fl_mks=("fl_pink", "fl_gold")):
    lm = wm @ Matrix.Translation(pos) @ Matrix.Rotation(rot_z, 4, "Z")
    fw = 0.14
    ab.box("timber_dark", lm, (0, -0.07, h * 0.5 + fw * 0.35), (w + fw * 2, 0.18, fw), bevel=0.02)
    ab.box("timber_dark", lm, (0, -0.07, -h * 0.5 - fw * 0.35), (w + fw * 2, 0.18, fw), bevel=0.02)
    ab.box("timber_dark", lm, (-w * 0.5 - fw * 0.35, -0.07, 0), (fw, 0.18, h + fw * 1.4), bevel=0.02)
    ab.box("timber_dark", lm, (w * 0.5 + fw * 0.35, -0.07, 0), (fw, 0.18, h + fw * 1.4), bevel=0.02)
    ab.box("stone_light", lm, (0, -0.17, -h * 0.5 - 0.14), (w + 0.52, 0.36, 0.18), bevel=0.03)
    ab.box(glow_mk, lm, (0, -0.08, 0), (w - 0.02, 0.08, h - 0.02), bevel=0.0)
    ab.box("timber_dark", lm, (0, -0.14, 0), (0.08, 0.06, h))
    ab.box("timber_dark", lm, (0, -0.14, h * 0.08), (w, 0.06, 0.08))
    if shutter_mk:
        for sx in (-1, 1):
            sm = lm @ Matrix.Translation((sx * (w * 0.5 + 0.30), -0.14, 0)) @ Matrix.Rotation(sx * 0.26, 4, "Z")
            ab.box(shutter_mk, sm, (0, 0, 0), (w * 0.40, 0.09, h * 0.94), bevel=0.02)
    if balcony:
        ab.box("timber_dark", lm, (0, -0.46, -h * 0.5 - 0.16), (w + 0.78, 0.86, 0.20), bevel=0.03)
        ab.box("iron", lm, (0, -0.84, -h * 0.5 + 0.46), (w + 0.74, 0.08, 0.08), bevel=0.01)
        for bx in (-0.42, -0.21, 0.0, 0.21, 0.42):
            ab.box("iron", lm, (bx * (w + 0.52), -0.84, -h * 0.5 + 0.16), (0.06, 0.06, 0.62))
    if flowers:
        add_flower_box(ab, lm, (0, -0.62 if balcony else -0.18, -h * 0.5 + 0.02), w=w * 1.15, fl_mks=fl_mks)


def add_arched_door(ab, wm, pos, rot_z=0.0, w=1.75, h=2.55, stone_mk="stone_light", door_mk="timber_warm"):
    lm = wm @ Matrix.Translation(pos) @ Matrix.Rotation(rot_z, 4, "Z") @ Matrix.Translation((0, -0.22, 0))
    r = w * 0.5
    pier_h = max(0.8, h - r)
    ab.box(door_mk, lm, (0, 0.02, h * 0.46), (w - 0.10, 0.16, h * 0.92), bevel=0.02)
    ab.box("iron", lm, (-0.15, -0.09, h * 0.28), (w * 0.72, 0.05, 0.09))
    ab.box("iron", lm, (-0.15, -0.09, h * 0.56), (w * 0.72, 0.05, 0.09))
    ab.cyl("brass", lm, (r * 0.46, -0.12, h * 0.40), 0.12, 0.12, 0.06, segs=8, rot=(math.pi * 0.5, 0, 0))
    for sx in (-1, 1):
        ab.box(stone_mk, lm, (sx * (r + 0.24), -0.14, pier_h * 0.5), (0.48, 0.46, pier_h), bevel=0.05)
    for i in range(7):
        a = math.pi * (i + 0.5) / 7.0
        vx, vz = math.cos(a) * (r + 0.20), pier_h + math.sin(a) * (r + 0.20)
        ab.box(stone_mk, lm, (vx, -0.16, vz), (0.50 + (0.08 if i == 3 else 0.0), 0.50, 0.52), bevel=0.04, rot=(0, -(a - math.pi * 0.5), 0))


def add_shingled_curved_roof(ab, wm, w, d, z_base, rise=3.2, overhang=0.95, roof_mk="rf_terracotta", hipped=False, with_shingles=True, sag=0.22, snow_cap=False, moss_patches=False):
    hw, hd = w * 0.5 + overhang, d * 0.5 + overhang
    slab_t = 0.28
    n_raf = max(4, int(hw * 2.0 / 1.15))
    for i in range(n_raf + 1):
        rx = -hw + 0.25 + (2 * hw - 0.5) * (i / n_raf)
        for sy in (-1, 1):
            ab.box("timber_dark", wm, (rx, sy * (hd - 0.35), z_base - 0.08), (0.16, 0.90, 0.18), bevel=0.02)

    def sp(u, t):
        return (u * hw, hd * (1.0 - t), z_base + rise * (t ** 1.38) - sag * (1.0 - u * u) * (t ** 0.7))

    # Watertight thick solid curved roof slab per slope (top, underside, eave fascia, ridge & gable rims!)
    nu, nt_s = 4, 3
    mi_roof = ab._mi(roof_mk)
    def _rface(vs):
        try:
            f = ab.bm.faces.new(vs)
            f.material_index = mi_roof
            f.smooth = False
        except ValueError:
            pass

    for sy in (-1, 1):
        top_g = []
        bot_g = []
        for it in range(nt_s + 1):
            t = it / nt_s
            rt = []
            rb = []
            for iu in range(nu + 1):
                u = -1.0 + (2.0 * iu) / nu
                pt = sp(u, t)
                py = sy * pt[1]
                rt.append(ab.bm.verts.new(wm @ Vector((pt[0], py, pt[2]))))
                rb.append(ab.bm.verts.new(wm @ Vector((pt[0], py, pt[2] - slab_t))))
            top_g.append(rt)
            bot_g.append(rb)
        for it in range(nt_s):
            for iu in range(nu):
                if sy > 0:
                    _rface((top_g[it][iu + 1], top_g[it][iu], top_g[it + 1][iu], top_g[it + 1][iu + 1]))
                    _rface((bot_g[it][iu], bot_g[it][iu + 1], bot_g[it + 1][iu + 1], bot_g[it + 1][iu]))
                else:
                    _rface((top_g[it][iu], top_g[it][iu + 1], top_g[it + 1][iu + 1], top_g[it + 1][iu]))
                    _rface((bot_g[it][iu + 1], bot_g[it][iu], bot_g[it + 1][iu], bot_g[it + 1][iu + 1]))
        for iu in range(nu):
            if sy > 0:
                _rface((top_g[0][iu], top_g[0][iu + 1], bot_g[0][iu + 1], bot_g[0][iu]))
                _rface((top_g[nt_s][iu + 1], top_g[nt_s][iu], bot_g[nt_s][iu], bot_g[nt_s][iu + 1]))
            else:
                _rface((top_g[0][iu + 1], top_g[0][iu], bot_g[0][iu], bot_g[0][iu + 1]))
                _rface((top_g[nt_s][iu], top_g[nt_s][iu + 1], bot_g[nt_s][iu + 1], bot_g[nt_s][iu]))
        for it in range(nt_s):
            if sy > 0:
                _rface((top_g[it][0], bot_g[it][0], bot_g[it + 1][0], top_g[it + 1][0]))
                _rface((top_g[it + 1][nu], bot_g[it + 1][nu], bot_g[it][nu], top_g[it][nu]))
            else:
                _rface((top_g[it + 1][0], bot_g[it + 1][0], bot_g[it][0], top_g[it][0]))
                _rface((top_g[it][nu], bot_g[it][nu], bot_g[it + 1][nu], top_g[it + 1][nu]))

    if not hipped:
        mi_gab = ab._mi("pl_cream")
        gt = 0.28
        for sx in (-1, 1):
            xo = sx * (w * 0.5 + gt * 0.5)
            xi = sx * (w * 0.5 - gt * 0.5)
            for it in range(nt_s):
                pa, pb = sp(sx, it / nt_s), sp(sx, (it + 1) / nt_s)
                ya, yb = pa[1] * 0.86, pb[1] * 0.86
                v_oa = [ab.bm.verts.new(wm @ Vector((xo, -ya, pa[2] - slab_t * 0.4))), ab.bm.verts.new(wm @ Vector((xo, ya, pa[2] - slab_t * 0.4))),
                        ab.bm.verts.new(wm @ Vector((xo, yb, pb[2] - slab_t * 0.4))), ab.bm.verts.new(wm @ Vector((xo, -yb, pb[2] - slab_t * 0.4)))]
                v_in = [ab.bm.verts.new(wm @ Vector((xi, -ya, pa[2] - slab_t * 0.4))), ab.bm.verts.new(wm @ Vector((xi, ya, pa[2] - slab_t * 0.4))),
                        ab.bm.verts.new(wm @ Vector((xi, yb, pb[2] - slab_t * 0.4))), ab.bm.verts.new(wm @ Vector((xi, -yb, pb[2] - slab_t * 0.4)))]
                for fv in (v_oa, list(reversed(v_in)), (v_oa[0], v_oa[1], v_in[1], v_in[0]), (v_oa[2], v_oa[3], v_in[3], v_in[2]),
                           (v_oa[1], v_oa[2], v_in[2], v_in[1]), (v_oa[3], v_oa[0], v_in[0], v_in[3])):
                    try:
                        f = ab.bm.faces.new(fv); f.material_index = mi_gab; f.smooth = False
                    except ValueError:
                        pass
            for sy in (-1, 1):
                for it in range(nt_s):
                    p0, p1 = sp(sx, it / nt_s), sp(sx, (it + 1) / nt_s)
                    mid = ((p0[0] + p1[0]) * 0.5 + sx * 0.08, sy * (p0[1] + p1[1]) * 0.5, (p0[2] + p1[2]) * 0.5 - 0.06)
                    dy, dz = (p1[1] - p0[1]) * sy, p1[2] - p0[2]
                    ab.box("timber_dark", wm, mid, (0.28, math.hypot(dy, dz) + 0.14, 0.34), bevel=0.03, rot=(math.atan2(dz, dy), 0, 0))
    else:
        for sx in (-1, 1):
            pe, pr = sp(sx, 0.0), sp(sx * 0.45, 1.0)
            vt = [ab.bm.verts.new(wm @ Vector((sx * hw, -pe[1], pe[2]))), ab.bm.verts.new(wm @ Vector((sx * hw, pe[1], pe[2]))), ab.bm.verts.new(wm @ Vector((pr[0], 0.0, pr[2])))]
            vb = [ab.bm.verts.new(wm @ Vector((sx * hw, -pe[1], pe[2] - slab_t))), ab.bm.verts.new(wm @ Vector((sx * hw, pe[1], pe[2] - slab_t))), ab.bm.verts.new(wm @ Vector((pr[0], 0.0, pr[2] - slab_t)))]
            _rface(vt)
            _rface((vb[2], vb[1], vb[0]))
            _rface((vt[0], vt[1], vb[1], vb[0]))
            _rface((vt[1], vt[2], vb[2], vb[1]))
            _rface((vt[2], vt[0], vb[0], vb[2]))

    if with_shingles:
        rows = max(4, min(7, int(math.hypot(hd, rise) / 0.85)))
        cols = max(5, min(10, int((hw * 2.0) / 0.96)))
        for sy in (-1, 1):
            for r in range(rows):
                t = (r + 0.45) / rows
                p_cur, p_nxt = sp(0, t), sp(0, min(1.0, (r + 1.0) / rows))
                ang_x = math.atan2(p_nxt[2] - p_cur[2], abs(p_nxt[1] - p_cur[1]) + 1e-4)
                stagger = 0.5 if r % 2 == 1 else 0.0
                for c in range(cols):
                    u = -1.0 + ((c + 0.5 + (stagger if c < cols - 1 else 0.0)) / cols) * 2.0
                    if abs(u) > 0.96:
                        continue
                    pt = sp(u, t)
                    mk = "pl_snow" if (snow_cap and (r >= rows - 2 or ab.rng.random() < 0.35)) else ("rf_moss" if (moss_patches and ab.rng.random() < 0.24) else roof_mk)
                    ab.box(mk, wm, (pt[0], sy * pt[1], pt[2] + 0.11 + ab.rng.uniform(-0.04, 0.05)), (hw * 2.0 / cols * 1.08, math.hypot(hd, rise) / rows * 1.24, 0.16), bevel=0.0, rot=(-sy * (ang_x - 0.10) + ab.rng.uniform(-0.04, 0.04), 0, 0))
    for iu in range(4):
        p0, p1 = sp(-1.0 + iu * 0.5, 1.0), sp(-0.5 + iu * 0.5, 1.0)
        ab.box("pl_snow" if snow_cap else roof_mk, wm, ((p0[0] + p1[0]) * 0.5, 0.0, (p0[2] + p1[2]) * 0.5 + 0.15), (abs(p1[0] - p0[0]) + 0.25, 0.48, 0.38), bevel=0.08)
    for sx in (-1, 1):
        pr = sp(sx, 1.0)
        ab.cyl("brass", wm, (pr[0], 0.0, pr[2] + 0.65), 0.11, 0.04, 1.05, segs=6)
        ab.sphere("brass", wm, (pr[0], 0.0, pr[2] + 1.18), 0.15, segs=6, rings=5)


def add_turret(ab, wm, pos, radius=1.55, z0=0.0, h=7.5, wall_mk="stone_warm", roof_mk="rf_azure"):
    tm = wm @ Matrix.Translation(pos)
    ab.cyl(wall_mk, tm, (0, 0, z0 + h * 0.5), radius * 1.04, radius * 0.98, h, segs=12)
    ab.cyl("timber_dark", tm, (0, 0, z0 + h + 0.18), radius * 1.12, radius * 1.16, 0.42, segs=12)
    ab.cyl(roof_mk, tm, (0, 0, z0 + h + 1.05), radius * 1.38, radius * 0.82, 1.45, segs=12)
    ab.cyl(roof_mk, tm, (0, 0, z0 + h + 2.35), radius * 0.85, radius * 0.36, 1.35, segs=12)
    ab.cyl(roof_mk, tm, (0, 0, z0 + h + 3.65), radius * 0.38, 0.06, 1.45, segs=10)
    ab.cyl("brass", tm, (0, 0, z0 + h + 4.85), 0.07, 0.03, 1.15, segs=6)
    add_window(ab, tm, (0, -radius * 0.98, z0 + h * 0.68), w=0.68, h=1.05, shutter_mk=None)


def add_awning(ab, wm, pos, rot_z=0.0, w=3.2, proj=1.65, drop=0.82, stripe_mk="stripe_azure"):
    """Watertight solid 3D wave-rippled sloped awning projecting forward toward -Y with scalloped valance."""
    lm = wm @ Matrix.Translation(pos) @ Matrix.Rotation(rot_z, 4, "Z")
    mi = ab._mi(stripe_mk)
    nx, ny = 8, 3
    tk = 0.06
    gt = []
    gb = []
    for iy in range(ny + 1):
        ty = iy / ny
        rt = []
        rb = []
        for ix in range(nx + 1):
            tx = ix / nx - 0.5
            ripple = math.sin(tx * math.pi * 6.0) * 0.055 * (0.2 + 0.8 * ty)
            zt = drop * (1.0 - ty) + ripple
            rt.append(ab.bm.verts.new(lm @ Vector((tx * w, -ty * proj, zt))))
            rb.append(ab.bm.verts.new(lm @ Vector((tx * w, -ty * proj, zt - tk))))
        gt.append(rt)
        gb.append(rb)
    def _af(vs, sm=True):
        try:
            f = ab.bm.faces.new(vs); f.material_index = mi; f.smooth = sm
        except ValueError:
            pass
    for iy in range(ny):
        for ix in range(nx):
            _af((gt[iy][ix], gt[iy + 1][ix], gt[iy + 1][ix + 1], gt[iy][ix + 1]), True)
            _af((gb[iy][ix + 1], gb[iy + 1][ix + 1], gb[iy + 1][ix], gb[iy][ix]), True)
    for ix in range(nx):
        _af((gt[0][ix], gt[0][ix + 1], gb[0][ix + 1], gb[0][ix]), False)
        _af((gb[ny][ix], gb[ny][ix + 1], gt[ny][ix + 1], gt[ny][ix]), False)
    for iy in range(ny):
        _af((gt[iy][0], gb[iy][0], gb[iy + 1][0], gt[iy + 1][0]), False)
        _af((gt[iy + 1][nx], gb[iy + 1][nx], gb[iy][nx], gt[iy][nx]), False)
    # Thick scalloped front valance curtain hanging straight down at y = -proj
    for ix in range(nx):
        p0, p1 = (ix / nx - 0.5) * w, ((ix + 1) / nx - 0.5) * w
        dip = 0.34 if ix % 2 == 0 else 0.24
        ab.box(stripe_mk, lm, ((p0 + p1) * 0.5, -proj + 0.02, -dip * 0.5), (abs(p1 - p0) + 0.01, 0.05, dip))
    for sx in (-1, 1):
        ab.box("iron", lm, (sx * (w * 0.46), -proj * 0.5, drop * 0.45), (0.07, proj, 0.07), rot=(math.atan2(drop, proj), 0, 0))


def add_hanging_lantern(ab, wm, pos, glow_mk="lantern"):
    lm = wm @ Matrix.Translation(pos)
    add_curved_tube(ab, "iron", lm, [(0, 0, 0.2), (0, -0.45, 0.28), (0, -0.70, 0.10)], [0.05, 0.04, 0.04], segs=6)
    ab.cyl(glow_mk, lm, (0, -0.70, -0.22), 0.18, 0.24, 0.44, segs=6)
    ab.cyl("iron", lm, (0, -0.70, 0.03), 0.28, 0.08, 0.18, segs=6)


def add_banner(ab, wm, pos, rot_z=0.0, banner_mk="banner_royal", h=3.2):
    lm = wm @ Matrix.Translation(pos) @ Matrix.Rotation(rot_z, 4, "Z")
    ab.cyl("brass", lm, (0, 0, h * 0.5), 0.08, 0.06, h + 1.4, segs=6)
    ab.cyl("brass", lm, (0, 0, h + 0.85), 0.16, 0.03, 0.55, segs=6)
    ab.box("brass", lm, (0, -0.20, h + 0.15), (1.35, 0.08, 0.08))
    add_wave_cloth(ab, banner_mk, lm, (0, -0.20, h + 0.08), w=1.18, h=2.35, amp=0.14, freq=2.0, segs_x=6, segs_z=5)


def add_bunting_strand(ab, wm, p0, p1, sag=1.25, n_flags=11, cols=("banner_royal", "banner_crimson", "banner_gold", "sh_teal", "pl_cream")):
    p0v, p1v = Vector(p0), Vector(p1)
    rope_pts = []
    for i in range(n_flags + 1):
        t = i / n_flags
        cur = p0v.lerp(p1v, t)
        cur.z -= sag * 4.0 * t * (1.0 - t)
        rope_pts.append(cur)
    add_curved_tube(ab, "timber_dark", wm, rope_pts, [0.035] * len(rope_pts), segs=5, cap=False)
    for i in range(n_flags):
        cur = (rope_pts[i] + rope_pts[i + 1]) * 0.5
        tang = (p1v - p0v).normalized()
        rz = math.atan2(tang.y, tang.x)
        ab.box(cols[i % len(cols)], wm, cur - Vector((0, 0, 0.30)), (0.50, 0.05, 0.60), bevel=0.01, rot=(0.06, 0.04, rz))


def add_barrel(ab, wm, pos, scale=1.0):
    lm = wm @ Matrix.Translation(pos) @ Matrix.Diagonal((scale, scale, scale, 1.0))
    ab.cyl("timber_warm", lm, (0, 0, 0.56), 0.42, 0.48, 0.58, segs=10)
    ab.cyl("timber_warm", lm, (0, 0, 1.06), 0.48, 0.40, 0.52, segs=10)
    for zh in (0.38, 0.80, 1.18):
        ab.cyl("iron", lm, (0, 0, zh), 0.49, 0.49, 0.07, segs=10)


def add_palm_tree(ab, wm, pos, h=7.5, lean=1.4):
    lm = wm @ Matrix.Translation(pos)
    pts = [(0, 0, 0), (lean * 0.25, 0.1, h * 0.28), (lean * 0.72, 0.22, h * 0.64), (lean, 0.15, h)]
    add_curved_tube(ab, "timber_drift", lm, pts, [0.46, 0.34, 0.26, 0.20], segs=8)
    crown = Vector(pts[-1])
    for i in range(7):
        a = (i / 7.0) * math.pi * 2.0 + 0.2
        fpts = [
            crown,
            crown + Vector((math.cos(a) * 1.4, math.sin(a) * 1.4, 0.65)),
            crown + Vector((math.cos(a) * 2.9, math.sin(a) * 2.9, -0.35)),
            crown + Vector((math.cos(a) * 3.6, math.sin(a) * 3.6, -1.25)),
        ]
        add_curved_tube(ab, "leaf_palm", lm, fpts, [0.34, 0.42, 0.24, 0.04], segs=5)
    for c_i in range(3):
        a = c_i * 2.1
        ab.sphere("timber_dark", lm, crown + Vector((math.cos(a) * 0.28, math.sin(a) * 0.28, -0.25)), 0.22, segs=6, rings=5)


def add_gnarled_tree(ab, wm, pos, h=8.0, bark_mk="timber_bark", leaf_mk="leaf", scorched=False):
    lm = wm @ Matrix.Translation(pos)
    add_curved_tube(ab, bark_mk, lm, [(0, 0, -0.2), (0.35, 0.15, h * 0.32), (-0.25, 0.28, h * 0.65), (0.15, 0.0, h * 0.85)], [0.95, 0.68, 0.48, 0.28], segs=9)
    # Flared roots gripping ground
    for i in range(4):
        a = i * math.pi * 0.5 + 0.4
        add_curved_tube(ab, bark_mk, lm, [(0, 0, 1.4), (math.cos(a) * 1.1, math.sin(a) * 1.1, 0.45), (math.cos(a) * 2.0, math.sin(a) * 2.0, -0.1)], [0.38, 0.24, 0.10], segs=6)
    # Curved branches + lush stylized canopy puffs
    for i in range(3):
        a = i * 2.09 + 0.3
        tip = Vector((math.cos(a) * 2.6, math.sin(a) * 2.6, h * 0.92 + (i % 2) * 0.8))
        add_curved_tube(ab, bark_mk, lm, [(0, 0, h * 0.62), tip * 0.65 + Vector((0, 0, h * 0.25)), tip], [0.32, 0.20, 0.10], segs=6)
        if not scorched:
            ab.sphere(leaf_mk if i % 2 == 0 else "leaf_dark", lm, tip + Vector((0, 0, 0.8)), 2.2 - i * 0.18, segs=9, rings=7, scale=(1.2, 1.2, 0.78))
    if not scorched:
        ab.sphere(leaf_mk, lm, (0, 0, h * 1.08), 2.55, segs=10, rings=7, scale=(1.25, 1.18, 0.82))


def add_quartz_crystal(
    ab, wm, base_pos, r, shaft_h, tip_h, rot=(0.0, 0.0, 0.0),
    mk="crys_amber", seed_off=0, bevel_w=0.0, growth_step=False, side_twin=False,
):
    """Watertight crystallographic quartz prism: irregular 6-sided cross-section, horizontal
    growth step, alternating r/z rhombohedral shoulder, 2-vertex slanted chisel apex ridge &
    optional micro-beveled edges + nested lateral twin."""
    lm = (
        wm
        @ Matrix.Translation(base_pos)
        @ Matrix.Rotation(rot[2], 4, "Z")
        @ Matrix.Rotation(rot[1], 4, "Y")
        @ Matrix.Rotation(rot[0], 4, "X")
    )
    rng = random.Random(int(seed_off * 131 + round(r * 997) + round(shaft_h * 313) + round(base_pos[0] * 73) + round(base_pos[1] * 41)))
    mi = ab._mi(mk)

    ridge_ang = rng.uniform(0.0, math.pi)
    dirs = []
    for k in range(6):
        ang = ridge_ang + k * (math.tau / 6.0) + rng.uniform(-0.17, 0.17)
        rs = rng.uniform(0.84, 1.16)
        dirs.append((math.cos(ang) * rs * 1.12 * r, math.sin(ang) * rs * 0.88 * r))

    def _mk_ring(z_vals, scales):
        vs = []
        for k in range(6):
            sc = scales[k] if isinstance(scales, (list, tuple)) else scales
            zv = z_vals[k] if isinstance(z_vals, (list, tuple)) else z_vals
            vs.append(ab.bm.verts.new(lm @ Vector((dirs[k][0] * sc, dirs[k][1] * sc, zv))))
        return vs

    r0 = _mk_ring(0.0, 0.90)
    rings = [r0]
    if growth_step:
        step_start = rng.randrange(6)
        step_len = rng.choice((2, 3))
        step_idx = {(step_start + j) % 6 for j in range(step_len)}
        rings.append(_mk_ring(shaft_h * 0.50, 1.04))
        rings.append(_mk_ring(shaft_h * 0.58, 1.04))
        rings.append(_mk_ring(shaft_h * 0.64, [0.85 if k in step_idx else 1.02 for k in range(6)]))
    else:
        rings.append(_mk_ring(shaft_h * 0.52, 1.04))

    sh_z = [shaft_h * (0.92 if k % 2 == 0 else 1.06) for k in range(6)]
    sh_sc = [0.98 if k % 2 == 0 else 0.95 for k in range(6)]
    r_sh = _mk_ring(sh_z, sh_sc)
    rings.append(r_sh)

    ridge_len = r * rng.uniform(0.20, 0.38)
    rx_p = math.cos(ridge_ang) * ridge_len
    ry_p = math.sin(ridge_ang) * ridge_len
    p_a = ab.bm.verts.new(lm @ Vector((rx_p, ry_p, shaft_h + tip_h)))
    p_b = ab.bm.verts.new(lm @ Vector((-rx_p, -ry_p, shaft_h + tip_h * 0.88)))

    created_faces = []
    try:
        created_faces.append(ab.bm.faces.new(list(reversed(r0))))
    except ValueError:
        pass
    for ri in range(len(rings) - 1):
        ra, rb = rings[ri], rings[ri + 1]
        for k in range(6):
            k1 = (k + 1) % 6
            try:
                created_faces.append(ab.bm.faces.new((ra[k], ra[k1], rb[k1], rb[k])))
            except ValueError:
                pass
    for fv in (
        (r_sh[0], r_sh[1], p_a),
        (r_sh[5], r_sh[0], p_a),
        (r_sh[1], r_sh[2], p_b, p_a),
        (r_sh[2], r_sh[3], p_b),
        (r_sh[3], r_sh[4], p_b),
        (r_sh[4], r_sh[5], p_a, p_b),
    ):
        try:
            created_faces.append(ab.bm.faces.new(fv))
        except ValueError:
            pass

    for f in created_faces:
        f.material_index = mi
        f.smooth = False
    if created_faces:
        bmesh.ops.recalc_face_normals(ab.bm, faces=created_faces)

    if bevel_w > 0.0 and created_faces:
        vset = {v for f in created_faces for v in f.verts}
        edges = [e for e in ab.bm.edges if e.verts[0] in vset and e.verts[1] in vset]
        if edges:
            bev = bmesh.ops.bevel(
                ab.bm, geom=edges, offset=bevel_w, segments=1, affect="EDGES", clamp_overlap=True,
            )
            for f in bev.get("faces", []):
                f.material_index = mi
                f.smooth = False

    if side_twin:
        tw_ang = rng.uniform(0.0, math.tau)
        tw_tilt = math.radians(rng.uniform(16.0, 26.0))
        tw_pos = lm @ Vector((math.cos(tw_ang) * r * 0.56, math.sin(tw_ang) * r * 0.56, shaft_h * rng.uniform(0.06, 0.20)))
        tw_rot = (
            rot[0] - math.sin(tw_ang) * tw_tilt,
            rot[1] + math.cos(tw_ang) * tw_tilt,
            rot[2] + rng.uniform(-0.4, 0.4),
        )
        add_quartz_crystal(
            ab, wm, tw_pos if wm == Matrix.Identity(4) else (wm.inverted() @ tw_pos),
            r * 0.52, shaft_h * 0.55, tip_h * 0.58,
            rot=tw_rot, mk=mk, seed_off=seed_off + 77,
            bevel_w=r * 0.03, growth_step=False, side_twin=False,
        )


def add_druzy_crystal_cluster(
    ab, wm, pos=(0.0, 0.0, 0.0), rot=(0.0, 0.0, 0.0), scale=1.0,
    n_hero=5, n_druzy=24, seed=42,
    mks=("crys_crimson", "crys_amber", "crys_gold", "crys_deep"),
    hanging=False,
):
    """Reusable multi-tint bouquet of beveled quartz hero prisms + sparkling un-beveled druzy bed.
    Set `hanging=True` for dramatic cavern ceiling crystal chandeliers pointing downward!"""
    lm = (
        wm
        @ Matrix.Translation(pos)
        @ Matrix.Rotation(rot[2], 4, "Z")
        @ Matrix.Rotation(rot[1], 4, "Y")
        @ Matrix.Rotation(rot[0], 4, "X")
        @ (Matrix.Rotation(math.pi, 4, "X") if hanging else Matrix.Identity(4))
        @ Matrix.Diagonal((scale, scale, scale, 1.0))
    )
    rng = random.Random(int(seed))
    for i in range(max(1, n_hero)):
        if i == 0:
            ox, oy, rr, sh, th = 0.0, 0.0, 1.15, 3.6, 2.0
            rx_a, ry_a = rng.uniform(-0.14, 0.14), rng.uniform(-0.14, 0.14)
        else:
            a = ((i - 1) / max(1, n_hero - 1)) * math.tau + rng.uniform(-0.28, 0.28)
            dist = rng.uniform(0.75, 1.55)
            ox, oy = math.cos(a) * dist, math.sin(a) * dist
            rr = rng.uniform(0.62, 0.96)
            sh = rng.uniform(1.9, 3.1)
            th = rng.uniform(1.1, 1.8)
            tl = math.radians(rng.uniform(18.0, 46.0))
            rx_a, ry_a = -math.sin(a) * tl, math.cos(a) * tl
        mk = mks[i % len(mks)]
        add_quartz_crystal(
            ab, lm, (ox, oy, -0.35), rr, sh, th,
            rot=(rx_a, ry_a, rng.uniform(0.0, math.tau)),
            mk=mk, seed_off=seed * 17 + i, bevel_w=rr * 0.06,
            growth_step=(i < 3), side_twin=(i == 0),
        )
    for di in range(max(0, n_druzy)):
        da = rng.uniform(0.0, math.tau)
        dd = rng.uniform(0.55, 2.65)
        dr = rng.uniform(0.18, 0.42)
        dsh = rng.uniform(0.40, 1.15)
        dth = rng.uniform(0.24, 0.62)
        tl = math.radians(rng.uniform(14.0, 68.0))
        dmk = mks[(di + 1) % len(mks)]
        add_quartz_crystal(
            ab, lm, (math.cos(da) * dd, math.sin(da) * dd, -0.25),
            dr, dsh, dth,
            rot=(-math.sin(da) * tl, math.cos(da) * tl, da),
            mk=dmk, seed_off=seed * 31 + 200 + di, bevel_w=0.0,
            growth_step=False, side_twin=False,
        )


def add_crystal_cluster(ab, wm, pos, mk="crys_amber", scale=1.0, count=5):
    """Legacy crystal helper upgraded to true beveled crystallographic quartz prisms."""
    lm = wm @ Matrix.Translation(pos) @ Matrix.Diagonal((scale, scale, scale, 1.0))
    for i in range(count):
        a = (i / max(1, count)) * math.pi * 2.0
        tilt = 0.28 + (i % 3) * 0.16 if i > 0 else 0.06
        r = 0.62 if i == 0 else (0.38 + (i % 2) * 0.14)
        sh = 2.4 if i == 0 else (1.5 + (i % 2) * 0.65)
        th = 1.3 if i == 0 else (0.85 + (i % 2) * 0.35)
        off = 0.0 if i == 0 else 0.85
        add_quartz_crystal(
            ab, lm, (math.cos(a) * off, math.sin(a) * off, 0.0), r, sh, th,
            rot=(-tilt * math.sin(a), tilt * math.cos(a), a),
            mk=mk, seed_off=i * 19 + int(abs(pos[0] * 7)), bevel_w=r * 0.055,
            growth_step=(i == 0), side_twin=(i == 0),
        )


def add_pointu_boat(ab, wm, hull_mk="stripe_azure"):
    pts = [(-2.6, 0.0, 0.85), (-1.4, 0.92, 0.65), (0.0, 1.12, 0.56), (1.5, 0.88, 0.66), (2.8, 0.0, 0.98)]
    mi = ab._mi(hull_mk)
    rings = []
    for x, hw, zt in pts:
        if hw < 0.05:
            rings.append([ab.bm.verts.new(wm @ Vector((x, 0, 0))), ab.bm.verts.new(wm @ Vector((x, 0, zt)))])
        else:
            rings.append([ab.bm.verts.new(wm @ Vector((x, -hw, zt))), ab.bm.verts.new(wm @ Vector((x, -hw * 0.62, -0.05))), ab.bm.verts.new(wm @ Vector((x, hw * 0.62, -0.05))), ab.bm.verts.new(wm @ Vector((x, hw, zt)))])
    for ri in (1, 2):
        for k in range(3):
            try:
                f = ab.bm.faces.new((rings[ri][k], rings[ri][k + 1], rings[ri + 1][k + 1], rings[ri + 1][k]))
                f.material_index = mi; f.smooth = True
            except ValueError:
                pass
    for ep, mid in ((rings[0], rings[1]), (rings[4], rings[3])):
        for k in range(3):
            try:
                f = ab.bm.faces.new((ep[0], mid[k], mid[k + 1]))
                f.material_index = mi; f.smooth = True
            except ValueError:
                pass
    ab.box("timber_warm", wm, (0, 0, 0.36), (3.4, 1.35, 0.12), bevel=0.02)
    ab.cyl("timber_dark", wm, (0.35, 0, 2.3), 0.08, 0.05, 4.0, segs=6)
    add_wave_cloth(ab, "fabric_sail", wm, (0.05, -0.08, 3.85), rot=(0, 0, math.pi * 0.5), w=2.2, h=2.6, amp=0.28, freq=1.6)


# ---------------------------------------------------------------------------
# Camera / Ground / Render Utilities
# ---------------------------------------------------------------------------
def add_camera(name, loc, target, lens=34.0):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.clip_end = 1200.0
    cam = bpy.data.objects.new(name, cd)
    cam.location = loc
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(cam)
    return cam


def add_ground(pal, mk="grass", size=420.0, z=0.0):
    me = bpy.data.meshes.new(f"Ground_{mk}")
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=size * 0.5, matrix=Matrix.Translation((0, 0, z)))
    bm.to_mesh(me); bm.free()
    me.materials.append(pal[mk])
    obj = bpy.data.objects.new(f"Ground_{mk}", me)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def render_to(cam, out_path):
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    bpy.context.scene.camera = cam
    bpy.context.scene.render.filepath = out_path
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED {out_path}")


# ---------------------------------------------------------------------------
# 15/10 Revolution, Arch, Observatory & Mushroom House Sculpting Primitives
# ---------------------------------------------------------------------------
def add_lathe_mesh(
    ab, mk, wm, profile_rz, segs=20, wave_amp=0.0, wave_freq=0, wave_z_mask=None,
    bend_xy=(0.0, 0.0), cap_bot=True, cap_top=True, smooth=True,
):
    """Organic surface of revolution from [(radius, z), ...] with optional rim scallop & spine bend."""
    mi = ab._mi(mk)
    n_r = len(profile_rz)
    z0, z1 = profile_rz[0][1], profile_rz[-1][1]
    z_span = (z1 - z0) or 1.0
    rings = []
    for ri, (rad, z) in enumerate(profile_rz):
        t = (z - z0) / z_span
        bx = bend_xy[0] * math.sin(t * math.pi * 0.85)
        by = bend_xy[1] * math.sin(t * math.pi * 0.85)
        wm_z = wave_z_mask(ri, n_r, t) if wave_z_mask else 1.0
        row = []
        for s in range(segs):
            a = (s / segs) * math.tau
            r_eff = max(0.01, rad + wave_amp * wm_z * math.sin(a * wave_freq)) if wave_freq else max(0.01, rad)
            row.append(ab.bm.verts.new(wm @ Vector((bx + math.cos(a) * r_eff, by + math.sin(a) * r_eff, z))))
        rings.append(row)
    for ri in range(n_r - 1):
        r0, r1 = rings[ri], rings[ri + 1]
        for s in range(segs):
            s1 = (s + 1) % segs
            try:
                f = ab.bm.faces.new((r0[s], r0[s1], r1[s1], r1[s]))
                f.material_index = mi
                f.smooth = smooth
            except ValueError:
                pass
    if cap_bot:
        bc = ab.bm.verts.new(wm @ Vector((0.0, 0.0, z0)))
        for s in range(segs):
            s1 = (s + 1) % segs
            try:
                f = ab.bm.faces.new((rings[0][s1], rings[0][s], bc))
                f.material_index = mi
                f.smooth = False
            except ValueError:
                pass
    if cap_top:
        tc = ab.bm.verts.new(wm @ Vector((bend_xy[0] * math.sin(0.85 * math.pi), bend_xy[1] * math.sin(0.85 * math.pi), z1)))
        for s in range(segs):
            s1 = (s + 1) % segs
            try:
                f = ab.bm.faces.new((rings[-1][s], rings[-1][s1], tc))
                f.material_index = mi
                f.smooth = False
            except ValueError:
                pass


def add_smooth_arch_tube(
    ab, mk, wm, span=4.2, pier_h=2.0, arch_h=5.2, r_base=0.9, r_top=0.75, n_pts=19, segs=8, style="round",
):
    """Silky multi-point arched tube (ZERO triangular kinks on vine/bark/ice/candy arches!)."""
    pts = []
    radii = []
    for i in range(n_pts):
        t = i / (n_pts - 1)
        if t < 0.16:
            u = t / 0.16
            pts.append((-span, 0.0, u * pier_h))
            radii.append(r_base * (1.0 - 0.12 * u))
        elif t > 0.84:
            u = (1.0 - t) / 0.16
            pts.append((span, 0.0, u * pier_h))
            radii.append(r_base * (1.0 - 0.12 * u))
        else:
            u = (t - 0.16) / 0.68
            th = math.pi * (1.0 - u)
            lift = (1.0 - abs(u - 0.5) * 2.0) ** 2.2 * (arch_h * 0.18) if style == "pointed" else 0.0
            rx = math.cos(th) * span
            rz = pier_h + math.sin(th) * arch_h + lift
            pts.append((rx, 0.0, rz))
            mid_f = math.sin(u * math.pi)
            radii.append(r_base * 0.88 * (1.0 - mid_f) + r_top * mid_f)
    add_curved_tube(ab, mk, wm, pts, radii, segs=segs, cap=True)


def add_sculpted_arch(
    ab, wm, span=4.4, pier_h=3.0, arch_h=4.2, thickness=1.4, depth=1.8,
    n_voussoirs=17, style="round", stone_mk="stone_light", accent_mk="stone_warm", keystone_mk="brass",
):
    """Architectural beveled voussoir arch with stepped pedestals, capitals & proud keystone."""
    for sx in (-1, 1):
        ab.box(accent_mk, wm, (sx * span, 0, 0.42), (thickness * 1.48, depth * 1.38, 0.84), bevel=0.07)
        ab.box(stone_mk, wm, (sx * span, 0, 0.98), (thickness * 1.30, depth * 1.24, 0.30), bevel=0.05)
        ab.box(stone_mk, wm, (sx * span, 0, 1.05 + pier_h * 0.5), (thickness, depth, pier_h), bevel=0.08)
        ab.box(accent_mk, wm, (sx * span, 0, pier_h + 1.15), (thickness * 1.32, depth * 1.28, 0.38), bevel=0.05)
    base_z = pier_h + 1.28
    mid_idx = n_voussoirs // 2
    for i in range(n_voussoirs):
        u = (i + 0.5) / n_voussoirs
        th = math.pi * (1.0 - u)
        lift = 0.0
        rad_x = span
        if style == "pointed":
            lift = (1.0 - abs(u - 0.5) * 2.0) ** 2.2 * (arch_h * 0.24)
        elif style == "horseshoe":
            th = math.pi * 1.12 - u * math.pi * 1.24
            rad_x = span * 1.06
        rx = math.cos(th) * rad_x
        rz = base_z + math.sin(th) * arch_h + lift
        is_key = (i == mid_idx)
        vw = (math.pi * span / n_voussoirs) * (1.18 if not is_key else 1.42)
        vh = thickness * (1.02 if not is_key else 1.34)
        vd = depth * (1.06 if not is_key else 1.24)
        mk = keystone_mk if is_key else (stone_mk if i % 2 == 0 else accent_mk)
        ab.box(mk, wm, (rx, 0, rz), (vw, vd, vh), bevel=0.06, rot=(0, math.pi * 0.5 - th, 0))


def add_ribbed_observatory_dome(
    ab, wm, center, radius=3.0, dome_mk="bronze", rib_mk="brass", base_mk="stone_light", with_telescope=True,
):
    """Architectural ribbed observatory cupola (replaces primitive 'gold sphere on a cylinder'!)."""
    lm = wm @ Matrix.Translation(center)
    # Molded cornice collar & rotating drum rail
    ab.cyl(base_mk, lm, (0, 0, 0.22), radius * 1.12, radius * 1.15, 0.44, segs=18)
    ab.cyl(rib_mk, lm, (0, 0, 0.52), radius * 1.06, radius * 1.06, 0.22, segs=18)
    # Sculpted curved lathe dome shell
    prof = []
    for k in range(10):
        t = k / 9.0
        th = t * (math.pi * 0.48)
        prof.append((radius * math.cos(th) * 0.99, 0.52 + math.sin(th) * radius * 0.96))
    add_lathe_mesh(ab, dome_mk, lm, prof, segs=20, cap_bot=False, cap_top=True, smooth=True)
    # 10 curved structural meridian ribs standing proud of the shell
    for i in range(10):
        a = (i / 10.0) * math.tau
        ca, sa = math.cos(a), math.sin(a)
        pts = [(ca * radius * math.cos(t * math.pi * 0.48) * 1.03, sa * radius * math.cos(t * math.pi * 0.48) * 1.03, 0.52 + math.sin(t * math.pi * 0.48) * radius * 0.99) for t in (0.0, 0.25, 0.50, 0.75, 0.96)]
        add_curved_tube(ab, rib_mk, lm, pts, [0.11] * len(pts), segs=6, cap=False)
    # Crown lantern cap & spire finial
    top_z = 0.52 + radius * 0.96
    ab.cyl(rib_mk, lm, (0, 0, top_z + 0.16), radius * 0.30, radius * 0.24, 0.36, segs=10)
    ab.cyl(rib_mk, lm, (0, 0, top_z + 0.72), 0.12, 0.03, 0.95, segs=6)
    if with_telescope:
        # Slotted observation shutter opening rails + angled stepped brass telescope tube!
        for sx in (-0.42, 0.42):
            pts = [(sx, -radius * math.cos(t * 1.15) * 1.04, 0.58 + math.sin(t * 1.15) * radius * 1.02) for t in (0.05, 0.35, 0.65, 0.95)]
            add_curved_tube(ab, "iron", lm, pts, [0.09] * len(pts), segs=5, cap=False)
        tm = lm @ Matrix.Translation((0.0, -radius * 0.68, 0.55 + radius * 0.52)) @ Matrix.Rotation(0.95, 4, "X")
        ab.cyl("iron", tm, (0, 0, 0.0), 0.34, 0.42, 2.2, segs=12)
        ab.cyl(rib_mk, tm, (0, 0, 0.85), 0.46, 0.48, 0.28, segs=12)
        ab.cyl("ice_glow", tm, (0, 0, 1.12), 0.36, 0.36, 0.10, segs=12)


def add_sculpted_mushroom_house(
    ab, wm, cap_mk="rf_mush_red", stalk_mk="pl_ivory", spot_mk="pl_ivory", glow_mk="win_glow", scale=1.0,
):
    """True lathe-sculpted storybook Mushroom House (bell-curved wavy skirt cap, curved flared stalk, porch & dormer!)."""
    lm = wm @ Matrix.Diagonal((scale, scale, scale, 1.0))
    # Flared mossy foundation ring + 5 curved root spurs gripping the forest floor
    ab.cyl("stone_moss", lm, (0, 0, 0.24), 3.15, 2.85, 0.58, segs=18)
    for i in range(5):
        a = (i / 5.0) * math.tau + 0.55
        if abs(math.atan2(math.sin(a + math.pi * 0.5), math.cos(a + math.pi * 0.5))) < 0.52:
            continue
        add_curved_tube(ab, "timber_bark", lm, [(math.cos(a) * 1.9, math.sin(a) * 1.9, 1.4), (math.cos(a) * 2.85, math.sin(a) * 2.85, 0.55), (math.cos(a) * 3.45, math.sin(a) * 3.45, -0.05)], [0.42, 0.28, 0.12], segs=6)
    # Organic curved & waisted stalk profile (wide belly, slender neck under cap!)
    stalk_prof = [
        (2.75, 0.35), (2.68, 1.15), (2.52, 2.05), (2.28, 2.95),
        (2.02, 3.85), (1.84, 4.65), (1.76, 5.35), (1.92, 5.85),
    ]
    add_lathe_mesh(ab, stalk_mk, lm, stalk_prof, segs=18, bend_xy=(0.14, -0.10), smooth=True)
    # Bell-curved mushroom cap with gentle organic wavy skirt rim!
    cap_prof = [
        (4.55, 5.25), (4.68, 5.60), (4.42, 6.20), (3.92, 6.95), (3.26, 7.65),
        (2.45, 8.22), (1.58, 8.62), (0.76, 8.84), (0.12, 8.92),
    ]
    add_lathe_mesh(
        ab, cap_mk, lm, cap_prof, segs=24, wave_amp=0.16, wave_freq=8,
        wave_z_mask=lambda ri, nr, t: max(0.0, 1.0 - t * 2.4), cap_bot=False, cap_top=True, smooth=True,
    )
    # Recessed underside gill ring with 22 crisp radial gills tucked cleanly beneath the wavy skirt
    ab.cyl(stalk_mk, lm, (0, 0, 5.42), 3.65, 1.92, 0.24, segs=20)
    for i in range(22):
        a = (i / 22.0) * math.tau
        ab.box(stalk_mk, lm, (math.cos(a) * 2.95, math.sin(a) * 2.95, 5.40), (1.85, 0.11, 0.26), bevel=0.02, rot=(0, 0.18, a))
    # 13 sculpted organic cream spots seated strictly on outer cap surface!
    spot_specs = [
        (3.85, 6.90, 0.2, 0.56), (3.78, 6.95, 1.45, 0.48), (3.88, 6.85, 2.75, 0.54), (3.82, 6.92, 4.05, 0.50), (3.84, 6.88, 5.25, 0.46),
        (2.38, 8.22, 0.75, 0.52), (2.42, 8.20, 2.05, 0.46), (2.36, 8.24, 3.45, 0.50), (2.40, 8.21, 4.75, 0.44),
        (4.32, 6.18, 0.90, 0.40), (4.35, 6.16, 2.15, 0.36), (4.30, 6.20, 3.55, 0.42), (4.34, 6.18, 4.85, 0.38),
    ]
    for sr_lat, sz, th, rad_s in spot_specs:
        sx, sy = sr_lat * math.cos(th), sr_lat * math.sin(th)
        ab.sphere(spot_mk, lm, (sx, sy, sz), rad_s, segs=8, rings=6, scale=(1.08, 0.92, 0.48))
    # Cobblestone stoop steps + projecting timber porch with mini pitched roof!
    for st in range(3):
        ab.box("stone_light", lm, (0, -2.85 - st * 0.48, 0.46 - st * 0.15), (2.15 + st * 0.25, 0.56, 0.24), bevel=0.04)
    add_arched_door(ab, lm, (0, -2.56, 0.32), w=1.55, h=2.35, stone_mk="timber_bark", door_mk="timber_warm")
    for sx in (-1.05, 1.05):
        ab.cyl("timber_bark", lm, (sx, -3.35, 1.55), 0.14, 0.12, 2.5, segs=6)
    add_shingled_curved_roof(ab, lm @ Matrix.Translation((0, -2.95, 0.0)), 2.2, 1.4, 2.75, rise=1.05, overhang=0.35, roof_mk="rf_moss", with_shingles=False)
    # Charming arched dormer window nestled into the front slope of the mushroom cap!
    ab.box("timber_warm", lm, (0, -3.28, 6.65), (1.35, 1.35, 1.35), bevel=0.05)
    add_shingled_curved_roof(ab, lm @ Matrix.Translation((0, -3.35, 0.0)), 1.45, 1.2, 7.25, rise=0.88, overhang=0.28, roof_mk="rf_moss", with_shingles=False)
    add_window(ab, lm, (0, -3.96, 6.68), w=0.72, h=0.82, shutter_mk="sh_sage", glow_mk=glow_mk)
    # Flanking shuttered windows + crooked stone chimney + hanging vine lanterns!
    add_window(ab, lm, (1.88, -1.55, 2.95), rot_z=0.78, w=0.88, h=1.02, shutter_mk="sh_sage", glow_mk=glow_mk, flowers=True)
    add_window(ab, lm, (-1.88, -1.55, 2.95), rot_z=-0.78, w=0.84, h=0.98, shutter_mk=None, glow_mk="spirit_glow", flowers=True)
    add_curved_tube(ab, "stone_moss", lm, [(2.15, 0.65, 6.8), (2.35, 0.72, 8.2), (1.98, 0.60, 9.55)], [0.58, 0.44, 0.38], segs=7)
    ab.cyl("stone_light", lm, (1.98, 0.60, 9.65), 0.50, 0.46, 0.22, segs=7)
    ab.cyl("rf_terracotta", lm, (1.98, 0.60, 10.02), 0.28, 0.36, 0.58, segs=7)
    add_hanging_lantern(ab, lm, (-1.25, -3.15, 2.95), glow_mk="spirit_glow")
    add_hanging_lantern(ab, lm, (1.25, -3.15, 2.95), glow_mk="lantern")

