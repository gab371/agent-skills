"""Blender 5.x: assemble an editable library and batch solid or baked PBR models."""
import json
import math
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


# ---------------------------------------------------------------------------
# Textured PBR Baking Pipeline (Cycles -> self-contained glTF/GLB)
# ---------------------------------------------------------------------------

def _setup_cycles(scene, samples, tex_size):
    scene.render.engine = "CYCLES"
    scene.cycles.samples = max(1, int(samples))
    scene.cycles.use_denoising = False
    scene.cycles.use_adaptive_sampling = False
    scene.cycles.max_bounces = 2
    scene.cycles.diffuse_bounces = 1
    scene.cycles.glossy_bounces = 1
    scene.render.bake.margin = max(4, int(tex_size) // 64)
    scene.render.bake.use_clear = True
    scene.cycles.device = "CPU"
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        for dev_type in ("METAL", "CUDA", "OPTIX", "HIP"):
            try:
                prefs.compute_device_type = dev_type
                prefs.get_devices()
                gpu_devs = [d for d in prefs.devices if d.type == dev_type]
                if gpu_devs:
                    for d in prefs.devices:
                        d.use = (d.type == dev_type)
                    scene.cycles.device = "GPU"
                    break
            except Exception:
                continue
    except Exception:
        pass


def _prepare_pbr_proxy(objects, slug, auto_uv=True):
    """Evaluate meshes, keep original materials & UVs, join into one bake proxy."""
    graph = bpy.context.evaluated_depsgraph_get()
    copies = []
    any_missing_uv = False
    for source in objects:
        evaluated = source.evaluated_get(graph)
        mesh = bpy.data.meshes.new_from_object(evaluated, depsgraph=graph)
        if not mesh.polygons:
            bpy.data.meshes.remove(mesh)
            continue
        mesh.transform(evaluated.matrix_world)
        if evaluated.matrix_world.to_3x3().determinant() < 0:
            mesh.flip_normals()
        if not mesh.uv_layers:
            any_missing_uv = True
            mesh.uv_layers.new(name="UVMap")
        elif mesh.uv_layers.active.name != "UVMap":
            mesh.uv_layers.active.name = "UVMap"
        # Ensure every object has at least one material slot.
        if not mesh.materials:
            fallback = bpy.data.materials.new(f"{slug}_Fallback")
            fallback.use_nodes = True
            mesh.materials.append(fallback)
        obj = bpy.data.objects.new("BakeProxy", mesh)
        bpy.context.scene.collection.objects.link(obj)
        copies.append(obj)

    if not copies:
        raise ValueError(f"{slug}: no bakeable mesh polygons")

    bpy.ops.object.select_all(action="DESELECT")
    for obj in copies:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = copies[0]
    if len(copies) > 1:
        bpy.ops.object.join()
    proxy = copies[0]
    proxy.name = f"{slug}-pbr"

    # Deduplicate and clone materials so original editable collections stay untouched.
    m = proxy.data
    orig_slots = [slot for slot in m.materials]
    unique_orig = list(dict.fromkeys(orig_slots))
    clones = []
    for idx, orig in enumerate(unique_orig):
        if orig is None:
            mat = bpy.data.materials.new(f"{slug}_Mat_{idx}")
            mat.use_nodes = True
        else:
            mat = orig.copy()
            mat.name = f"_bake_{slug}_{idx}"
            if not mat.use_nodes:
                mat.use_nodes = True
                bsdf = mat.node_tree.nodes.get("Principled BSDF")
                if bsdf:
                    bsdf.inputs["Base Color"].default_value = (*mat.diffuse_color[:3], 1.0)
                    bsdf.inputs["Metallic"].default_value = mat.metallic
                    bsdf.inputs["Roughness"].default_value = mat.roughness
        clones.append(mat)
    remap = np.array([unique_orig.index(mat) for mat in orig_slots], dtype=np.int32)
    indices = np.empty(len(m.polygons), dtype=np.int32)
    m.polygons.foreach_get("material_index", indices)
    m.materials.clear()
    for mat in clones:
        m.materials.append(mat)
    m.polygons.foreach_set("material_index", remap[indices])
    m.update()

    # Auto Smart UV Project when meshes are missing UVs or combined from multiple parts.
    if auto_uv and (any_missing_uv or len(copies) > 1):
        bpy.ops.object.select_all(action="DESELECT")
        proxy.select_set(True)
        bpy.context.view_layer.objects.active = proxy
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(
            angle_limit=math.radians(66.0),
            island_margin=0.015,
            area_weight=0.0,
            correct_aspect=True,
            scale_to_bounds=True,
        )
        bpy.ops.object.mode_set(mode="OBJECT")

    return proxy, clones


def _ensure_bake_nodes(mat):
    nt = mat.node_tree
    nodes, links = nt.nodes, nt.links
    out = next((n for n in nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output), None)
    if out is None:
        out = next((n for n in nodes if n.type == "OUTPUT_MATERIAL"), None)
    if out is None:
        out = nodes.new("ShaderNodeOutputMaterial")
    bsdf = next((n for n in nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf is None:
        bsdf = nodes.new("ShaderNodeBsdfPrincipled")
        links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    orig_surface = out.inputs["Surface"].links[0].from_socket if out.inputs["Surface"].is_linked else bsdf.outputs["BSDF"]
    emit = nodes.new("ShaderNodeEmission")
    tex = nodes.new("ShaderNodeTexImage")
    tex.name = "_BakeTarget"
    nodes.active = tex
    return {"nt": nt, "nodes": nodes, "links": links, "out": out, "bsdf": bsdf,
            "orig_surface": orig_surface, "emit": emit, "tex": tex}


def _wire_channel_to_emit(info, channel):
    nodes, links, bsdf, emit, out = info["nodes"], info["links"], info["bsdf"], info["emit"], info["out"]
    inp = bsdf.inputs[channel]
    for l in list(emit.inputs["Color"].links):
        links.remove(l)
    if inp.is_linked:
        links.new(inp.links[0].from_socket, emit.inputs["Color"])
    else:
        val = inp.default_value
        if hasattr(val, "__len__"):
            emit.inputs["Color"].default_value = (val[0], val[1], val[2], 1.0)
        else:
            v = float(val)
            emit.inputs["Color"].default_value = (v, v, v, 1.0)
    emit.inputs["Strength"].default_value = 1.0
    for l in list(out.inputs["Surface"].links):
        links.remove(l)
    links.new(emit.outputs["Emission"], out.inputs["Surface"])


def _restore_surface(info):
    links, out = info["links"], info["out"]
    for l in list(out.inputs["Surface"].links):
        links.remove(l)
    links.new(info["orig_surface"], out.inputs["Surface"])


def _new_bake_image(name, size, colorspace="sRGB"):
    img = bpy.data.images.new(name, width=size, height=size, alpha=False, float_buffer=(colorspace == "Non-Color"))
    img.colorspace_settings.name = colorspace
    return img


def _bake_pbr(proxy, clones, slug, tex_size=1024, samples=16):
    """Bake Base Color, Roughness, Metallic, Normal, and optional Emission into a single PBR material."""
    scene = bpy.context.scene
    _setup_cycles(scene, samples, tex_size)
    infos = [_ensure_bake_nodes(mat) for mat in clones]

    has_metal = any(
        i["bsdf"].inputs["Metallic"].is_linked or i["bsdf"].inputs["Metallic"].default_value > 0.001
        for i in infos
    )
    has_normal = any(i["bsdf"].inputs["Normal"].is_linked for i in infos)
    has_emit = any(
        i["bsdf"].inputs["Emission Strength"].is_linked or (
            i["bsdf"].inputs["Emission Strength"].default_value > 0.001 and (
                i["bsdf"].inputs["Emission Color"].is_linked or
                max(i["bsdf"].inputs["Emission Color"].default_value[:3]) > 0.001
            )
        )
        for i in infos
    )

    bpy.ops.object.select_all(action="DESELECT")
    proxy.select_set(True)
    bpy.context.view_layer.objects.active = proxy

    def run_bake(img, bake_type="EMIT", channel=None):
        for i in infos:
            i["tex"].image = img
            i["nodes"].active = i["tex"]
            if channel is not None:
                _wire_channel_to_emit(i, channel)
            else:
                _restore_surface(i)
        if bake_type == "NORMAL":
            bpy.ops.object.bake(
                type="NORMAL",
                normal_space="TANGENT",
                normal_r="POS_X",
                normal_g="POS_Y",
                normal_b="POS_Z",
            )
        else:
            bpy.ops.object.bake(type=bake_type)
        img.pack()

    albedo_img = _new_bake_image(f"{slug}_albedo", tex_size, "sRGB")
    run_bake(albedo_img, "EMIT", channel="Base Color")

    rough_img = _new_bake_image(f"{slug}_roughness", tex_size, "Non-Color")
    run_bake(rough_img, "EMIT", channel="Roughness")

    metal_img = None
    if has_metal:
        metal_img = _new_bake_image(f"{slug}_metallic", tex_size, "Non-Color")
        run_bake(metal_img, "EMIT", channel="Metallic")

    normal_img = None
    if has_normal:
        normal_img = _new_bake_image(f"{slug}_normal", tex_size, "Non-Color")
        run_bake(normal_img, "NORMAL", channel=None)

    emit_img = None
    if has_emit:
        emit_img = _new_bake_image(f"{slug}_emission", tex_size, "sRGB")
        run_bake(emit_img, "EMIT", channel=None)

    # Assemble one clean baked Principled BSDF material (1 draw call).
    baked = bpy.data.materials.new(f"{slug}_PBR")
    baked.use_nodes = True
    nt = baked.node_tree
    nodes, links = nt.nodes, nt.links
    bsdf = nodes.get("Principled BSDF")

    def add_tex(img, loc):
        t = nodes.new("ShaderNodeTexImage")
        t.image = img
        t.location = loc
        return t

    t_albedo = add_tex(albedo_img, (-420, 300))
    links.new(t_albedo.outputs["Color"], bsdf.inputs["Base Color"])

    t_rough = add_tex(rough_img, (-420, 0))
    links.new(t_rough.outputs["Color"], bsdf.inputs["Roughness"])

    if metal_img is not None:
        t_metal = add_tex(metal_img, (-420, -280))
        links.new(t_metal.outputs["Color"], bsdf.inputs["Metallic"])
    else:
        bsdf.inputs["Metallic"].default_value = 0.0

    if normal_img is not None:
        t_norm = add_tex(normal_img, (-680, -540))
        nmap = nodes.new("ShaderNodeNormalMap")
        nmap.space = "TANGENT"
        nmap.location = (-320, -540)
        links.new(t_norm.outputs["Color"], nmap.inputs["Color"])
        links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])

    if emit_img is not None:
        t_emit = add_tex(emit_img, (-420, -820))
        links.new(t_emit.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = 1.0

    mesh = proxy.data
    mesh.materials.clear()
    mesh.materials.append(baked)
    zeros = np.zeros(len(mesh.polygons), dtype=np.int32)
    mesh.polygons.foreach_set("material_index", zeros)
    mesh.update()

    # Clean up temporary cloned materials.
    for mat in clones:
        bpy.data.materials.remove(mat)

    return baked, [img for img in (albedo_img, rough_img, metal_img, normal_img, emit_img) if img]


def measure_pbr(path):
    data = path.read_bytes()
    size = struct.unpack_from("<I", data, 12)[0]
    gltf = json.loads(data[20:20 + size])
    parts = [p for m in gltf["meshes"] for p in m["primitives"]]
    if not parts or not all("TEXCOORD_0" in p["attributes"] and "NORMAL" in p["attributes"] for p in parts):
        raise ValueError(f"Missing UVs or normals in {path}")
    triangles = sum(gltf["accessors"][p["indices"]]["count"] // 3 for p in parts)
    return {
        "file": "glb/" + path.name,
        "bytes": len(data),
        "triangles": triangles,
        "draws": len(parts),
        "textures": len(gltf.get("textures", [])),
    }


def export_pbr(objects, path, slug, tex_size=1024, samples=16, image_format="WEBP", auto_uv=True):
    """Bake procedural materials on objects and export a grounded, centered, +Z-facing GLB."""
    path = Path(path).resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    proxy, clones = _prepare_pbr_proxy(objects, slug, auto_uv=auto_uv)
    bpy.context.view_layer.update()
    lower, upper = bounds([proxy])
    correction = Vector((-(lower[0] + upper[0]) / 2, -(lower[1] + upper[1]) / 2, -lower[2]))
    proxy.location += correction
    bpy.context.view_layer.update()

    baked_mat, baked_imgs = _bake_pbr(proxy, clones, slug, tex_size=tex_size, samples=samples)
    bpy.ops.object.select_all(action="DESELECT")
    proxy.select_set(True)
    bpy.context.view_layer.objects.active = proxy
    bpy.ops.export_scene.gltf(
        filepath=str(path),
        export_format="GLB",
        use_selection=True,
        export_yup=True,
        export_normals=True,
        export_texcoords=True,
        export_materials="EXPORT",
        export_image_format=image_format,
        export_animations=False,
        export_cameras=False,
        export_lights=False,
    )
    record = measure_pbr(path)
    record["sizeXYZ"] = [round(float((upper - lower)[axis]), 4) for axis in (0, 2, 1)]
    bpy.data.objects.remove(proxy, do_unlink=True)
    bpy.data.materials.remove(baked_mat)
    for img in baked_imgs:
        bpy.data.images.remove(img)
    return record, correction


def build_pbr(builders, out, name, tex_size=1024, samples=16, image_format="WEBP", auto_uv=True):
    """Build procedural PBR models, bake Cycles textures, and export self-contained GLBs."""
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
        delta = Vector((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]))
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

        path = out / "glb" / (slug + ".glb")
        record, correction = export_pbr(
            meshes, path, slug, tex_size=tex_size, samples=samples,
            image_format=image_format, auto_uv=auto_uv,
        )
        manifest[slug] = record
        print(slug, record, flush=True)
        offset = Vector(((index % 4 - 1.5) * 10, (index // 4) * 10, 0))
        for obj in roots:
            obj.location += correction + offset
        col.instance_offset = offset
        col.asset_mark()
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.update()
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out / (name + ".blend")), compress=True)
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
