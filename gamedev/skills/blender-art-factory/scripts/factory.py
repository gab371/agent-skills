"""Blender 5.x: assemble an editable library and batch static, solid PBR models."""
import json
import re
import struct
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector


def bounds(objects):
    corners = np.array([o.matrix_world @ Vector(p) for o in objects for p in o.bound_box])
    if not np.isfinite(corners).all():
        raise ValueError("Non-finite bounds")
    return corners.min(axis=0), corners.max(axis=0)


def finish(name, metal, rough, emission=None):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Metallic"].default_value = metal
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Base Color"].default_value = (1, 1, 1, 1)
    if emission:
        bsdf.inputs["Emission Color"].default_value = emission[:4]
        bsdf.inputs["Emission Strength"].default_value = emission[4]
    return mat


def swatch(mat, library):
    if mat is None:
        raise ValueError("Every face needs a material")
    bsdf = mat.node_tree.nodes.get("Principled BSDF") if mat.use_nodes else None
    if bsdf:
        if any(bsdf.inputs[k].is_linked for k in ("Base Color", "Metallic", "Roughness", "Normal", "Emission Color")):
            raise ValueError(f"{mat.name}: bake textured inputs before using the solid-color exporter")
        color = list(bsdf.inputs["Base Color"].default_value)
        metal = bsdf.inputs["Metallic"].default_value
        rough = bsdf.inputs["Roughness"].default_value
        glow = tuple(bsdf.inputs["Emission Color"].default_value) + (bsdf.inputs["Emission Strength"].default_value,)
    else:
        color, metal, rough, glow = list(mat.diffuse_color), mat.metallic, mat.roughness, (0,) * 5
    if glow[4] and max(glow[:3]) > 0:
        key = ("Light", glow)
    elif metal > .45:
        key = ("Alloy", None)
    elif rough < .37:
        key = ("Enamel", None)
    elif rough < .65:
        key = ("Paint", None)
    else:
        key = ("Matte", None)
    name, emission = key
    if key not in library:
        values = {"Light": (0, .27), "Alloy": (.78, .29), "Enamel": (.1, .23),
                  "Paint": (.02, .48), "Matte": (0, .81)}
        library[key] = finish("Studio" + name, *values[name], emission)
    return color[:3] + [1.], library[key]


def batch(objects, slug):
    """Flatten evaluated copies only. Keep original material slots in the .blend."""
    graph = bpy.context.evaluated_depsgraph_get()
    library, copies, cache = {}, [], {}
    for source in objects:
        evaluated = source.evaluated_get(graph)
        mesh = bpy.data.meshes.new_from_object(evaluated, depsgraph=graph)
        if not mesh.polygons:
            bpy.data.meshes.remove(mesh)
            continue
        mesh.transform(evaluated.matrix_world)
        if evaluated.matrix_world.to_3x3().determinant() < 0:
            mesh.flip_normals()
        obj = bpy.data.objects.new("Export", mesh)
        bpy.context.scene.collection.objects.link(obj)
        copies.append(obj)
        materials = [slot.material for slot in evaluated.material_slots]
        colors = []
        for i, mat in enumerate(materials):
            if mat not in cache:
                cache[mat] = swatch(mat, library)
            color, mesh.materials[i] = cache[mat]
            colors.append(color)
        if not colors:
            raise ValueError(f"{slug}: missing material on {source.name}")
        for layer in list(mesh.uv_layers):
            mesh.uv_layers.remove(layer)
        for attr in list(mesh.color_attributes):
            mesh.color_attributes.remove(attr)
        indices = np.empty(len(mesh.polygons), dtype=np.int32)
        counts = np.empty_like(indices)
        mesh.polygons.foreach_get("material_index", indices)
        mesh.polygons.foreach_get("loop_total", counts)
        rgba = np.repeat(np.asarray(colors, dtype=np.float32)[indices], counts, axis=0)
        attr = mesh.color_attributes.new(name="Tint", type="BYTE_COLOR", domain="CORNER")
        attr.data.foreach_set("color", rgba.ravel())
        mesh.color_attributes.active_color = attr

    bpy.ops.object.select_all(action="DESELECT")
    for obj in copies:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = copies[0]
    if len(copies) > 1:
        bpy.ops.object.join()
    obj = copies[0]
    # Object.join can retain duplicate slots from the first object.
    m = obj.data
    slots = list(m.materials)
    unique = list(dict.fromkeys(slots))
    remap = np.array([unique.index(mat) for mat in slots], dtype=np.int32)
    indices = np.empty(len(m.polygons), dtype=np.int32)
    m.polygons.foreach_get("material_index", indices)
    m.materials.clear()
    for mat in unique:
        m.materials.append(mat)
    m.polygons.foreach_set("material_index", remap[indices])
    m.update()
    obj.name = slug + "-static"
    return obj


def measure(path):
    data = path.read_bytes()
    size = struct.unpack_from("<I", data, 12)[0]
    gltf = json.loads(data[20:20 + size])
    parts = [p for m in gltf["meshes"] for p in m["primitives"]]
    if not parts or not all("COLOR_0" in p["attributes"] and "NORMAL" in p["attributes"] for p in parts):
        raise ValueError(f"Missing vertex colors or normals in {path}")
    triangles = sum(gltf["accessors"][p["indices"]]["count"] // 3 for p in parts)
    return {"file": "glb/" + path.name, "bytes": len(data), "triangles": triangles, "draws": len(parts)}


def build(builders, out, name):
    if not bpy.app.background:
        raise RuntimeError("Use a fresh background Blender process")
    out = Path(out).resolve()
    (out / "glb").mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    scene = bpy.context.scene
    manifest = {}
    for index, (slug, builder) in enumerate(builders.items()):
        if not re.fullmatch("[a-z0-9-]+", slug):
            raise ValueError(slug)
        before = set(scene.objects)
        builder()
        bpy.context.view_layer.update()
        new = [o for o in scene.objects if o not in before]
        meshes = [o for o in new if o.type in {"MESH", "CURVE", "FONT", "SURFACE"}]
        if not meshes:
            raise ValueError(f"{slug}: no geometry")
        lo, hi = bounds(meshes)
        delta = Vector((-(lo[0]+hi[0])/2, -(lo[1]+hi[1])/2, -lo[2]))
        col = bpy.data.collections.new(slug)
        scene.collection.children.link(col)
        roots = [obj for obj in new if obj.parent is None]
        for obj in new:
            for original in list(obj.users_collection):
                original.objects.unlink(obj)
            col.objects.link(obj)
        for obj in roots:
            obj.location += delta
        bpy.context.view_layer.update()
        proxy = batch(meshes, slug)
        # Curves and rotated local boxes can overestimate the occupied bounds.
        bpy.context.view_layer.update()
        lower, upper = bounds([proxy])
        correction = Vector((-(lower[0]+upper[0])/2, -(lower[1]+upper[1])/2, -lower[2]))
        proxy.location += correction
        path = out / "glb" / (slug + ".glb")
        bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", use_selection=True,
                                  export_yup=True, export_normals=True, export_texcoords=False,
                                  export_vertex_color="ACTIVE", export_all_vertex_colors=False,
                                  export_animations=False, export_cameras=False, export_lights=False)
        record = measure(path)
        record["sizeXYZ"] = [round(float((upper - lower)[axis]), 4) for axis in (0, 2, 1)]
        manifest[slug] = record
        print(slug, record, flush=True)
        bpy.data.objects.remove(proxy, do_unlink=True)
        offset = Vector(((index % 4 - 1.5)*10, (index // 4)*10, 0))
        for obj in roots:
            obj.location += correction + offset
        col.instance_offset = offset
        col.asset_mark()
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.update()
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out / (name + ".blend")), compress=True)
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
