"""Build lush arched-card alpha-cutout trees in Blender with vertical bark UVs & vertex-color AO.
Outputs:
  - <out>/hyrule_pine_raw.glb  (2 materials: PineBark, PineBough)
  - <out>/hyrule_oak_raw.glb   (2 materials: OakBark, OakFoliage)

Usage:
  blender --background --python build-foliage-trees.py -- --out ./scratch/raw_trees
"""
import argparse
import math
import os
import random
import sys
import bpy
import bmesh
from mathutils import Vector


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    return p.parse_args(argv)


def clear_scene():
    bpy.ops.wm.read_homefile(use_empty=True)


def make_mat(name, color=(0.5, 0.5, 0.5, 1.0), rough=0.82):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = rough
    return m


def add_curved_tube(bm, uv_layer, col_layer, pts, radii, segs=8, uv_v_scale=0.35):
    rings = []
    acc = 0.0
    for k, p in enumerate(pts):
        if k > 0:
            acc += (p - pts[k - 1]).length
        t_dir = (pts[1] - pts[0]).normalized() if k == 0 else (pts[-1] - pts[-2]).normalized() if k == len(pts) - 1 else (pts[k + 1] - pts[k - 1]).normalized()
        up = Vector((1, 0, 0)) if abs(t_dir.x) < 0.8 else Vector((0, 1, 0))
        x_ax = up.cross(t_dir).normalized()
        y_ax = t_dir.cross(x_ax).normalized()
        rings.append([(bm.verts.new(p + (x_ax * math.cos(i / segs * math.pi * 2) + y_ax * math.sin(i / segs * math.pi * 2)) * radii[k]), i / segs, acc * uv_v_scale) for i in range(segs)])
    for k in range(len(rings) - 1):
        ao0 = 0.65 + 0.35 * (k / max(1, len(rings) - 1))
        ao1 = 0.65 + 0.35 * ((k + 1) / max(1, len(rings) - 1))
        for i in range(segs):
            j = (i + 1) % segs
            v00, u0, vv0 = rings[k][i]
            v01, u1, _ = rings[k][j]
            v11, _, vv1 = rings[k + 1][j]
            v10, _, _ = rings[k + 1][i]
            if j == 0:
                u1 = 1.0
            f = bm.faces.new((v00, v01, v11, v10))
            for loop, (u, v, ao) in zip(f.loops, ((u0, vv0, ao0), (u1, vv0, ao0), (u1, vv1, ao1), (u0, vv1, ao1))):
                # Swap UV so horizontal plank/wood textures run vertically up trunks!
                loop[uv_layer].uv = (v, u)
                loop[col_layer] = (ao, ao, ao, 1.0)


def add_arched_card(bm, uv_layer, col_layer, origin, fwd, up_hint, width, length, droop, arch_u, c_base, c_tip):
    f = fwd.normalized()
    side = f.cross(up_hint)
    side = Vector((1, 0, 0)) if side.length < 1e-4 else side.normalized()
    up = side.cross(f).normalized()
    grid = []
    for iy in range(3):
        v = iy / 2.0
        row = []
        for ix in range(3):
            u = ix / 2.0
            du = (u - 0.5) * 2.0
            pos = origin + f * (v * length) + side * (du * width * 0.5) + up * (-(v * v) * droop + (1.0 - du * du) * arch_u)
            ao = (c_base[0] * (1 - v) + c_tip[0] * v, c_base[1] * (1 - v) + c_tip[1] * v, c_base[2] * (1 - v) + c_tip[2] * v, 1.0)
            row.append((bm.verts.new(pos), u, v, ao))
        grid.append(row)
    for iy in range(2):
        for ix in range(2):
            v00, u00, w00, c00 = grid[iy][ix]
            v01, u01, w01, c01 = grid[iy][ix + 1]
            v11, u11, w11, c11 = grid[iy + 1][ix + 1]
            v10, u10, w10, c10 = grid[iy + 1][ix]
            face = bm.faces.new((v00, v01, v11, v10))
            for loop, (u, w, c) in zip(face.loops, ((u00, w00, c00), (u01, w01, c01), (u11, w11, c11), (u10, w10, c10))):
                loop[uv_layer].uv = (u, w)
                loop[col_layer] = c


def finish_and_export(objs, name, filepath):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    res = bpy.context.view_layer.objects.active
    res.name = name
    bpy.ops.export_scene.gltf(filepath=filepath, export_format="GLB", use_selection=True, export_yup=True, export_apply=False)
    print(f"EXPORTED {filepath}: {len(res.data.polygons)} polys")


def build_pine(out_dir):
    clear_scene()
    rng = random.Random(303)
    m_bark = make_mat("PineBark", (0.28, 0.19, 0.12, 1.0), rough=0.90)
    m_bough = make_mat("PineBough", (0.95, 0.98, 0.92, 1.0), rough=0.72)
    bm_t = bmesh.new()
    uv_t, col_t = bm_t.loops.layers.uv.verify(), bm_t.loops.layers.color.new("Color")
    trunk_pts = [Vector((0, 0, -1.5)), Vector((0, 0, 0)), Vector((0.08, 0.04, 3.0)), Vector((0.14, -0.05, 6.2)), Vector((0.06, -0.08, 9.6)), Vector((-0.04, 0.02, 12.6)), Vector((0, 0, 15.0))]
    add_curved_tube(bm_t, uv_t, col_t, trunk_pts, [0.56, 0.42, 0.31, 0.23, 0.16, 0.10, 0.04], uv_v_scale=0.30)

    def sample_trunk(z):
        for k in range(len(trunk_pts) - 1):
            if trunk_pts[k].z <= z <= trunk_pts[k + 1].z:
                return trunk_pts[k].lerp(trunk_pts[k + 1], (z - trunk_pts[k].z) / max(1e-4, trunk_pts[k + 1].z - trunk_pts[k].z))
        return trunk_pts[-1]

    bm_f = bmesh.new()
    uv_f, col_f = bm_f.loops.layers.uv.verify(), bm_f.loops.layers.color.new("Color")
    for ti, (tz, cnt, b_len, b_w, pitch_z) in enumerate([
        (2.4, 7, 4.6, 4.6, -0.62), (3.8, 7, 4.2, 4.3, -0.58), (5.3, 7, 3.8, 3.9, -0.52), (6.8, 6, 3.4, 3.5, -0.46),
        (8.3, 6, 2.9, 3.1, -0.40), (9.7, 5, 2.4, 2.7, -0.32), (11.1, 5, 2.0, 2.2, -0.22), (12.5, 4, 1.55, 1.85, -0.08),
    ]):
        base_ang = ti * 0.54 + rng.uniform(-0.18, 0.18)
        for j in range(cnt):
            ang = base_ang + (j / cnt) * math.pi * 2 + rng.uniform(-0.22, 0.22)
            zj = tz + rng.uniform(-0.34, 0.34)
            orig = sample_trunk(zj) + Vector((math.cos(ang) * 0.08, math.sin(ang) * 0.08, 0.0))
            fwd = (Vector((math.cos(ang), math.sin(ang), 0.0)) + Vector((0, 0, pitch_z + rng.uniform(-0.12, 0.12)))).normalized()
            roll = (0.42 if j % 2 == 0 else -0.42) + rng.uniform(-0.14, 0.14)
            up_h = Vector((math.sin(ang) * roll, -math.cos(ang) * roll, 1.0)).normalized()
            hf = (zj - 2.0) / 13.0
            add_arched_card(bm_f, uv_f, col_f, orig, fwd, up_h, b_w * rng.uniform(0.92, 1.22), b_len * rng.uniform(0.90, 1.18), 1.18 * (1.0 - hf * 0.45), 0.34,
                            (0.36 + hf * 0.14, 0.42 + hf * 0.16, 0.38 + hf * 0.14), (0.86 + hf * 0.24, 0.96 + hf * 0.20, 0.78 + hf * 0.16))

    top_o = sample_trunk(12.6)
    for k in range(3):
        a = k * (math.pi / 3.0)
        add_arched_card(bm_f, uv_f, col_f, top_o, Vector((0, 0, 1)), Vector((math.cos(a), math.sin(a), 0)), 2.15, 3.1, 0.0, 0.18, (0.56, 0.62, 0.56), (1.10, 1.14, 0.94))

    objs = []
    for nm, bm, mat in (("pine_trunk", bm_t, m_bark), ("pine_foliage", bm_f, m_bough)):
        me = bpy.data.meshes.new(nm + "_me")
        bm.to_mesh(me)
        bm.free()
        for p in me.polygons:
            p.use_smooth = True
        me.materials.append(mat)
        o = bpy.data.objects.new(nm, me)
        bpy.context.scene.collection.objects.link(o)
        objs.append(o)
    finish_and_export(objs, "hyrule_pine", os.path.join(out_dir, "hyrule_pine_raw.glb"))


def build_oak(out_dir):
    clear_scene()
    rng = random.Random(404)
    m_bark = make_mat("OakBark", (0.30, 0.21, 0.13, 1.0), rough=0.90)
    m_leaf = make_mat("OakFoliage", (0.95, 0.98, 0.90, 1.0), rough=0.68)
    bm_t = bmesh.new()
    uv_t, col_t = bm_t.loops.layers.uv.verify(), bm_t.loops.layers.color.new("Color")
    add_curved_tube(bm_t, uv_t, col_t, [Vector((0, 0, -1.5)), Vector((0, 0, 0)), Vector((0.18, 0.08, 1.8)), Vector((-0.05, 0.16, 3.6)), Vector((0.08, -0.05, 5.2))], [0.78, 0.56, 0.44, 0.36, 0.26])

    tips = []
    for zs, ang, rad, ze, r0 in [(3.2, 0.3, 2.7, 5.9, 0.24), (3.4, 1.9, 2.9, 6.2, 0.23), (3.6, 3.4, 2.6, 5.8, 0.22), (3.5, 4.9, 2.8, 6.3, 0.23)]:
        p0, p1 = Vector((0, 0, zs)), Vector((math.cos(ang) * rad, math.sin(ang) * rad, ze))
        add_curved_tube(bm_t, uv_t, col_t, [p0, p0.lerp(p1, 0.52), p1], [r0, r0 * 0.72, 0.09], segs=6, uv_v_scale=0.4)
        tips.append(p1)
    tips.extend([Vector((0, 0, 7.6)), Vector((0.4, -0.3, 6.9))])

    bm_f = bmesh.new()
    uv_f, col_f = bm_f.loops.layers.uv.verify(), bm_f.loops.layers.color.new("Color")
    crown = Vector((0, 0, 6.6))
    for tip in tips:
        for k in range(8):
            ang = k / 8 * math.pi * 2 + rng.uniform(-0.35, 0.35)
            elev = rng.uniform(-0.28, 0.68)
            od = Vector((math.cos(ang) * math.cos(elev), math.sin(ang) * math.cos(elev), math.sin(elev))).normalized()
            orig = tip + od * rng.uniform(-0.35, 0.55)
            rel = orig - crown
            sc = max(0.0, min(1.0, (rel.z + 2.2) / 4.4 * 0.75 + rel.x * 0.12 + rel.y * 0.08 + 0.12))
            add_arched_card(bm_f, uv_f, col_f, orig - od * 0.7, od, Vector((rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), 1.0)).normalized(),
                            rng.uniform(3.4, 4.5), rng.uniform(3.1, 4.1), 0.65, 0.52,
                            (0.44 + sc * 0.22, 0.48 + sc * 0.22, 0.42 + sc * 0.14), (0.86 + sc * 0.28, 0.94 + sc * 0.22, 0.70 + sc * 0.16))

    objs = []
    for nm, bm, mat in (("oak_trunk", bm_t, m_bark), ("oak_foliage", bm_f, m_leaf)):
        me = bpy.data.meshes.new(nm + "_me")
        bm.to_mesh(me)
        bm.free()
        for p in me.polygons:
            p.use_smooth = True
        me.materials.append(mat)
        o = bpy.data.objects.new(nm, me)
        bpy.context.scene.collection.objects.link(o)
        objs.append(o)
    finish_and_export(objs, "hyrule_oak", os.path.join(out_dir, "hyrule_oak_raw.glb"))


if __name__ == "__main__":
    a = parse_args()
    os.makedirs(a.out, exist_ok=True)
    build_pine(a.out)
    build_oak(a.out)
