"""Bake crisp transparent botanical foliage cards using Blender Cycles CPU.
Outputs:
  - <out>/pine_bough_diff.png
  - <out>/oak_foliage_diff.png

Usage:
  blender --background --python bake-foliage-cards.py -- --out ./public/assets/textures --res 1024 --samples 16 --exposure -0.10
"""
import argparse
import math
import os
import random
import sys
import bpy
import bmesh
from mathutils import Matrix, Vector


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--res", type=int, default=1024)
    p.add_argument("--samples", type=int, default=16)
    p.add_argument("--exposure", type=float, default=-0.10)
    return p.parse_args(argv)


def clear_scene():
    bpy.ops.wm.read_homefile(use_empty=True)


def setup_render(out_path, ortho_scale, samples, res, exposure):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = False
    scene.render.resolution_x = res
    scene.render.resolution_y = res
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.filepath = out_path
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = exposure

    cam_data = bpy.data.cameras.new("OrthoCam")
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = ortho_scale
    cam_obj = bpy.data.objects.new("OrthoCam", cam_data)
    cam_obj.location = (0, 0, 5.0)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    world = bpy.data.worlds.new("BakeWorld")
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.68, 0.78, 0.88, 1.0)
    bg.inputs["Strength"].default_value = 0.85
    scene.world = world

    sun_data = bpy.data.lights.new("KeySun", type="SUN")
    sun_data.energy = 2.6
    sun_data.color = (1.0, 0.94, 0.80)
    sun_obj = bpy.data.objects.new("KeySun", sun_data)
    sun_obj.rotation_euler = (0.45, -0.35, 0.5)
    scene.collection.objects.link(sun_obj)


def make_color_mat(name, color, rough=0.62, sss=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    if "Subsurface Weight" in bsdf.inputs and sss > 0:
        bsdf.inputs["Subsurface Weight"].default_value = sss
    return m


def add_tapered_twig(bm, p0, p1, r0, r1, segs=6):
    d = p1 - p0
    if d.length < 1e-4:
        return
    z_ax = d.normalized()
    up = Vector((0, 0, 1)) if abs(z_ax.z) < 0.95 else Vector((1, 0, 0))
    x_ax = up.cross(z_ax).normalized()
    y_ax = z_ax.cross(x_ax).normalized()
    r_a, r_b = [], []
    for i in range(segs):
        a = i / segs * math.pi * 2
        dv = x_ax * math.cos(a) + y_ax * math.sin(a)
        r_a.append(bm.verts.new(p0 + dv * r0))
        r_b.append(bm.verts.new(p1 + dv * r1))
    for i in range(segs):
        j = (i + 1) % segs
        bm.faces.new((r_a[i], r_a[j], r_b[j], r_b[i]))


def bake_pine_bough(out_dir, res, samples, exposure):
    clear_scene()
    out_path = os.path.join(out_dir, "pine_bough_diff.png")
    setup_render(out_path, 2.25, samples, res, exposure)
    rng = random.Random(101)

    m_bark = make_color_mat("TwigBark", (0.24, 0.15, 0.08), rough=0.88)
    m_needles = [
        make_color_mat("NeedleDeep", (0.045, 0.14, 0.055), rough=0.70, sss=0.14),
        make_color_mat("NeedleMid", (0.085, 0.23, 0.070), rough=0.64, sss=0.18),
        make_color_mat("NeedleBright", (0.15, 0.34, 0.095), rough=0.60, sss=0.22),
        make_color_mat("NeedleTip", (0.24, 0.44, 0.12), rough=0.56, sss=0.26),
    ]
    bm_bark = bmesh.new()
    bm_n = [bmesh.new() for _ in m_needles]

    def add_needle(bm, base, direction, length, width, tilt):
        d = direction.normalized()
        up = Vector((0, 0, 1))
        side = d.cross(up)
        side = Vector((1, 0, 0)) if side.length < 1e-4 else side.normalized()
        dt = (d + up * tilt).normalized()
        vs = [
            bm.verts.new(base - side * (width * 0.5)),
            bm.verts.new(base + side * (width * 0.5)),
            bm.verts.new(base + dt * (length * 0.58) - side * (width * 0.36)),
            bm.verts.new(base + dt * (length * 0.58) + side * (width * 0.36)),
            bm.verts.new(base + dt * length),
        ]
        bm.faces.new((vs[0], vs[1], vs[3], vs[2]))
        bm.faces.new((vs[2], vs[3], vs[4]))

    def populate_shoot(p0, p1, r0, r1, n_needles, n_len_base, depth_f):
        add_tapered_twig(bm_bark, p0, p1, r0, r1)
        d = (p1 - p0).normalized()
        side = Vector((-d.y, d.x, 0)).normalized()
        for i in range(n_needles):
            t = 0.08 + 0.90 * (i / max(1, n_needles - 1))
            base = p0.lerp(p1, t)
            for sgn in (-1, 1):
                spread = rng.uniform(0.45, 0.92) * (1.0 - 0.35 * t)
                dv = (d * 0.85 + side * sgn * spread).normalized()
                nl = n_len_base * rng.uniform(0.75, 1.25) * (1.0 - 0.25 * t)
                score = depth_f * 0.55 + t * 0.45 + rng.uniform(-0.16, 0.16)
                idx = 0 if score < 0.30 else 1 if score < 0.56 else 2 if score < 0.80 else 3
                add_needle(bm_n[idx], base + Vector((0, 0, rng.uniform(-0.04, 0.05))), dv, nl, rng.uniform(0.015, 0.024), rng.uniform(-0.18, 0.28))

    pts = [Vector((0.0, -0.96, 0.0)), Vector((0.01, -0.45, 0.01)), Vector((-0.01, 0.12, 0.02)), Vector((0.0, 0.72, 0.01))]
    for k in range(len(pts) - 1):
        populate_shoot(pts[k], pts[k + 1], 0.032 - k * 0.007, 0.024 - k * 0.007, 34, 0.23, 0.15 + k * 0.22)

    specs = [
        (0.14, -1, 56, 0.78, 0.35), (0.17, 1, 54, 0.76, 0.35),
        (0.30, -1, 52, 0.80, 0.45), (0.33, 1, 50, 0.82, 0.45),
        (0.47, -1, 47, 0.72, 0.58), (0.50, 1, 46, 0.70, 0.58),
        (0.64, -1, 43, 0.58, 0.70), (0.67, 1, 42, 0.56, 0.70),
        (0.80, -1, 36, 0.42, 0.82), (0.83, 1, 35, 0.40, 0.82),
    ]
    for to, sgn, ang_d, length, dep in specs:
        p0 = Vector((0.0, -0.82 + to * 1.50, 0.0))
        ang = math.radians(ang_d)
        p1 = p0 + Vector((sgn * math.sin(ang), math.cos(ang), rng.uniform(-0.04, 0.06))).normalized() * length
        populate_shoot(p0, p1, 0.018, 0.007, 30, 0.20, dep)
        for st in (0.30, 0.58):
            sp0 = p0.lerp(p1, st)
            for ss in (-1, 1):
                if ss == -sgn and st > 0.5:
                    continue
                sa = ang + ss * math.radians(rng.uniform(26, 38))
                sp1 = sp0 + Vector((sgn * math.sin(sa), math.cos(sa), 0.02)).normalized() * (length * (0.44 if st < 0.5 else 0.35))
                populate_shoot(sp0, sp1, 0.010, 0.004, 17, 0.16, min(1.0, dep + 0.20))

    populate_shoot(Vector((0.0, 0.68, 0.01)), Vector((0.0, 0.98, 0.02)), 0.012, 0.005, 22, 0.17, 0.92)

    for nm, bm, mat in [("Bark", bm_bark, m_bark)] + [(f"Needles_{i}", b, m_needles[i]) for i, b in enumerate(bm_n)]:
        me = bpy.data.meshes.new(nm)
        bm.to_mesh(me)
        bm.free()
        me.materials.append(mat)
        bpy.context.scene.collection.objects.link(bpy.data.objects.new(nm, me))

    bpy.ops.render.render(write_still=True)
    print(f"BAKED {out_path}")


def bake_oak_foliage(out_dir, res, samples, exposure):
    clear_scene()
    out_path = os.path.join(out_dir, "oak_foliage_diff.png")
    setup_render(out_path, 2.2, samples, res, exposure)
    rng = random.Random(202)

    m_bark = make_color_mat("OakTwig", (0.26, 0.17, 0.09), rough=0.88)
    m_leaves = [
        make_color_mat("LeafDeep", (0.06, 0.18, 0.05), rough=0.60, sss=0.20),
        make_color_mat("LeafMid", (0.13, 0.30, 0.075), rough=0.54, sss=0.26),
        make_color_mat("LeafSun", (0.24, 0.44, 0.10), rough=0.50, sss=0.32),
        make_color_mat("LeafGold", (0.38, 0.54, 0.13), rough=0.46, sss=0.36),
    ]
    bm_bark = bmesh.new()
    bm_l = [bmesh.new() for _ in m_leaves]

    def add_leaf(bm, center, angle, scale, z_off, roll):
        pts_l = [
            Vector((0.0, -0.02, 0.0)), Vector((-0.24, 0.18, 0.02)), Vector((-0.34, 0.44, 0.05)),
            Vector((-0.26, 0.72, 0.04)), Vector((-0.11, 0.94, 0.00)), Vector((0.0, 1.12, -0.05)),
            Vector((0.11, 0.94, 0.00)), Vector((0.26, 0.72, 0.04)), Vector((0.34, 0.44, 0.05)),
            Vector((0.24, 0.18, 0.02)),
        ]
        rot = Matrix.Rotation(angle, 3, "Z") @ Matrix.Rotation(roll, 3, "X")
        vs = [bm.verts.new(center + Vector((0, 0, z_off)) + rot @ (p * scale)) for p in pts_l]
        cm = bm.verts.new(center + Vector((0, 0, z_off)) + rot @ (Vector((0.0, 0.46, 0.01)) * scale))
        for i in range(len(vs)):
            bm.faces.new((cm, vs[i], vs[(i + 1) % len(vs)]))

    for p0, p1, r0, r1 in [
        (Vector((0.0, -0.88, -0.05)), Vector((0.0, -0.10, -0.02)), 0.030, 0.018),
        (Vector((0.0, -0.10, -0.02)), Vector((-0.52, 0.42, 0.0)), 0.018, 0.008),
        (Vector((0.0, -0.10, -0.02)), Vector((0.54, 0.36, 0.0)), 0.018, 0.008),
        (Vector((0.0, -0.10, -0.02)), Vector((-0.05, 0.64, 0.0)), 0.018, 0.007),
        (Vector((0.0, -0.52, -0.04)), Vector((-0.54, -0.16, -0.01)), 0.016, 0.007),
        (Vector((0.0, -0.46, -0.04)), Vector((0.56, -0.12, -0.01)), 0.016, 0.007),
    ]:
        add_tapered_twig(bm_bark, p0, p1, r0, r1)

    centers = [
        Vector((0.0, 0.56, 0.0)), Vector((-0.44, 0.30, 0.0)), Vector((0.46, 0.26, 0.0)),
        Vector((-0.46, -0.16, 0.0)), Vector((0.48, -0.14, 0.0)), Vector((0.0, 0.06, 0.0)),
        Vector((0.0, -0.40, 0.0)), Vector((-0.24, 0.58, 0.0)), Vector((0.26, 0.56, 0.0)),
    ]
    for ci, c in enumerate(centers):
        for _ in range(44 if ci < 6 else 34):
            rad = rng.uniform(0.01, 0.30)
            th = rng.uniform(0, math.pi * 2)
            pos = c + Vector((math.cos(th) * rad, math.sin(th) * rad, 0.0))
            if pos.length > 0.84:
                pos = pos.normalized() * 0.82
            z_off = rng.uniform(-0.07, 0.14)
            lum = (z_off + 0.07) / 0.21 * 0.54 + max(0.0, pos.y + 0.35) * 0.28 + rng.uniform(-0.18, 0.18)
            li = 0 if lum < 0.30 else 1 if lum < 0.55 else 2 if lum < 0.78 else 3
            add_leaf(bm_l[li], pos, math.atan2(-pos.x, pos.y) + rng.uniform(-0.85, 0.85), rng.uniform(0.11, 0.22), z_off, rng.uniform(-0.28, 0.28))

    for nm, bm, mat in [("OakBark", bm_bark, m_bark)] + [(f"Leaves_{i}", b, m_leaves[i]) for i, b in enumerate(bm_l)]:
        me = bpy.data.meshes.new(nm)
        bm.to_mesh(me)
        bm.free()
        for p in me.polygons:
            p.use_smooth = True
        me.materials.append(mat)
        bpy.context.scene.collection.objects.link(bpy.data.objects.new(nm, me))

    bpy.ops.render.render(write_still=True)
    print(f"BAKED {out_path}")


if __name__ == "__main__":
    a = parse_args()
    os.makedirs(a.out, exist_ok=True)
    bake_pine_bough(a.out, a.res, a.samples, a.exposure)
    bake_oak_foliage(a.out, a.res, a.samples, a.exposure)
