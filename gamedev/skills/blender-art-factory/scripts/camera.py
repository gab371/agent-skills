"""Executable example: a pocket camera. Pass the art director's palette.json."""
import argparse
import json
from math import pi, cos, sin
from pathlib import Path
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from factory import build, finish


def paint(name, rgb, metal=0, rough=.49):
    def linear(b):
        c = b / 255
        return c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
    color = tuple(linear(b) for b in bytes.fromhex(rgb.removeprefix("#"))) + (1,)
    mat = finish(name, metal, rough)
    mat.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = color
    mat.diffuse_color = color
    return mat


def part(label, material, width):
    obj = bpy.context.object
    obj.name = label
    obj.data.materials.append(material)
    if width:
        bevel = obj.modifiers.new("Soft edges", "BEVEL")
        bevel.width = width
        bevel.segments = 3
        obj.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    return obj


def block(label, mat, at, dims, bevel):
    bpy.ops.mesh.primitive_cube_add(size=1, location=at)
    obj = bpy.context.object
    obj.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return part(label, mat, bevel)


def dial(label, mat, at, radius, depth, vertical=False):
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=radius, depth=depth, location=at,
                                       rotation=(0 if vertical else pi/2, 0, 0))
    return part(label, mat, min(.022, depth*.22))


def camera(palette):
    body = paint("Lacquer", palette["main"], .13, .29)
    rubber = paint("Leather", palette["ink"], 0, .79)
    paper = paint("Porcelain", palette["paper"], 0, .3)
    enamel = paint("Release", palette["accent"], .1, .26)
    metal = paint("Brass", "#efb25a", .86, .24)
    glass = paint("Glass", "#183457", .16, .12)
    block("Chassis", body, (0,0,.68), (2.06,.76,1.36), .16)
    block("Shoulder", paper, (0,0,1.135), (2.088,.786,.46), .11)
    for z in (.13,.948):
        block("Pinstripe", metal, (0,0,z), (2.08,.785,.058), .028)
    block("Viewfinder", rubber, (.601,-.38,1.147), (.481,.097,.267), .044)
    block("Window", glass, (.601,-.438,1.147), (.354,.06,.169), .029)
    block("Window glint", paper, (.503,-.47,1.186), (.103,.012,.018), .004)
    for i in range(6):
        block("Grip", rubber, (-.84+i*.055,-.38,.54), (.036,.05,.58), .017)
    for mat, y, r, depth in [(metal,-.407,.55,.104),(rubber,-.491,.509,.161),
                              (metal,-.578,.452,.06),(body,-.632,.41,.117),
                              (paper,-.696,.369,.04),(rubber,-.718,.338,.041),
                              (glass,-.744,.269,.044)]:
        dial("Lens stack", mat, (.061,y,.602), r, depth)
    for i in range(40):
        a = i*pi/20
        block("Focus grip", rubber, (.061+.504*cos(a),-.499,.602+.504*sin(a)),
              (.042,.111,.039),.01).rotation_euler.y = -a
    for x,z,r in ((-.035,.711,.046),(.179,.543,.016)):
        dial("Lens glint", paper, (x,-.766,z), r,.014)
    dial("Pilot light", enamel, (-.667,-.397,1.151),.086,.057)
    dial("Collar", metal, (-.665,0,1.389),.205,.085,True)
    dial("Shutter", enamel, (-.665,0,1.472),.136,.117,True)
    dial("Film advance", metal, (.659,0,1.41),.214,.109,True)
    block("Advance slot", rubber, (.659,0,1.468), (.22,.038,.01), .004)
    block("Rear display", rubber, (0,.378,.547), (1.225,.052,.691), .024)
    block("Ground glass", glass, (0,.409,.547), (1.118,.018,.601), .009)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    parser.add_argument("--palette", type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    palette = json.loads(args.palette.read_text()) if args.palette else {
        "main": "#157c82", "accent": "#e94335", "paper": "#ffedce", "ink": "#272034"}
    if args.out.exists():
        parser.error("Pick a fresh output directory")
    build({"camera": lambda: camera(palette)}, args.out, "camera")
