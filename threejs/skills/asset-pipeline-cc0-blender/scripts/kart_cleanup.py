"""Headless / MCP Blender helper to normalize, optionally decimate, and export a .glb asset.

Usage (headless):
  blender --background --python kart_cleanup.py -- \
    --input raw.glb --output clean.glb --target-length 2.6 --max-tris 10000

Usage (inside Blender MCP execute_blender_code):
  Import or adapt clean_and_export(...) on the current scene.
"""
from __future__ import annotations

import argparse
import os
import sys

import bpy
from mathutils import Vector


def mesh_objects():
    return [obj for obj in bpy.context.scene.objects if obj.type == "MESH"]


def total_triangles(objs) -> int:
    depsgraph = bpy.context.evaluated_depsgraph_get()
    total = 0
    for obj in objs:
        eval_obj = obj.evaluated_get(depsgraph)
        mesh = eval_obj.to_mesh()
        mesh.calc_loop_triangles()
        total += len(mesh.loop_triangles)
        eval_obj.to_mesh_clear()
    return total


def world_bounds(objs):
    mins = Vector((float("inf"), float("inf"), float("inf")))
    maxs = Vector((float("-inf"), float("-inf"), float("-inf")))
    for obj in objs:
        for corner in obj.bound_box:
            wc = obj.matrix_world @ Vector(corner)
            mins.x = min(mins.x, wc.x)
            mins.y = min(mins.y, wc.y)
            mins.z = min(mins.z, wc.z)
            maxs.x = max(maxs.x, wc.x)
            maxs.y = max(maxs.y, wc.y)
            maxs.z = max(maxs.z, wc.z)
    return mins, maxs


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def import_file(path: str):
    ext = os.path.splitext(path)[1].lower()
    if ext in (".glb", ".gltf"):
        bpy.ops.import_scene.gltf(filepath=path)
    elif ext == ".fbx":
        bpy.ops.import_scene.fbx(filepath=path)
    elif ext == ".obj":
        bpy.ops.wm.obj_import(filepath=path)
    else:
        raise ValueError(f"Unsupported input format: {ext}")


def apply_transforms(objs):
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objs:
        obj.select_set(True)
    if objs:
        bpy.context.view_layer.objects.active = objs[0]
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)


def normalize_scale_and_ground(objs, target_length: float | None):
    mins, maxs = world_bounds(objs)
    size = maxs - mins
    horiz_max = max(size.x, size.y, 1e-6)
    if target_length is not None and target_length > 0:
        factor = target_length / horiz_max
        for obj in objs:
            if obj.parent is None:
                obj.scale *= factor
        bpy.context.view_layer.update()
        apply_transforms(objs)
        mins, maxs = world_bounds(objs)

    center_x = (mins.x + maxs.x) * 0.5
    center_y = (mins.y + maxs.y) * 0.5
    offset = Vector((-center_x, -center_y, -mins.z))
    for obj in objs:
        if obj.parent is None:
            obj.location += offset
    bpy.context.view_layer.update()


def decimate_to_budget(objs, max_tris: int):
    current = total_triangles(objs)
    if max_tris <= 0 or current <= max_tris:
        return current
    ratio = max(0.05, min(0.95, max_tris / float(current)))
    for obj in objs:
        mod = obj.modifiers.new(name="AutoDecimate", type="DECIMATE")
        mod.decimate_type = "COLLAPSE"
        mod.ratio = ratio
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.modifier_apply(modifier=mod.name)
    return total_triangles(objs)


def clean_and_export(input_path: str, output_path: str, target_length: float | None = None, max_tris: int = 0):
    clear_scene()
    import_file(input_path)
    objs = mesh_objects()
    if not objs:
        raise RuntimeError(f"No mesh objects found in {input_path}")

    apply_transforms(objs)
    before_tris = total_triangles(objs)
    normalize_scale_and_ground(objs, target_length)
    after_tris = decimate_to_budget(objs, max_tris)
    mins, maxs = world_bounds(objs)

    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=output_path,
        export_format="GLB",
        export_yup=True,
        export_apply=True,
        export_texcoords=True,
        export_normals=True,
        export_materials="EXPORT",
    )
    print(f"[kart_cleanup] input={input_path} tris={before_tris}->{after_tris} bounds={tuple(round(v, 3) for v in (maxs - mins))} out={output_path}")


def parse_args():
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1 :]
    else:
        argv = []
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--target-length", type=float, default=None)
    parser.add_argument("--max-tris", type=int, default=0)
    return parser.parse_args(argv)


if __name__ == "__main__":
    args = parse_args()
    clean_and_export(args.input, args.output, args.target_length, args.max_tris)
