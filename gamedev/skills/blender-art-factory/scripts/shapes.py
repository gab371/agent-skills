"""Geometry helpers for camera.py-style builders. Blender local +Z up."""
from math import cos, sin, tau, pi
import bpy


def _mesh(name, verts, faces, material, at, smooth):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(material)
    mesh.polygons.foreach_set("use_smooth", [smooth]*len(faces))
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = at
    bpy.context.collection.objects.link(obj)
    return obj


def shell(name, mat, at, rings, sides=24, facets=False):
    """Stack closed rings specified as (z, radius X, radius Y, drift X)."""
    if sides < 3 or len(rings) < 2 or any(min(rx,ry) <= 0 for _,rx,ry,_ in rings):
        raise ValueError("Use at least two nonzero rings and three sides")
    verts = [(dx + rx*cos(tau*i/sides), ry*sin(tau*i/sides), z)
             for z, rx, ry, dx in rings for i in range(sides)]
    faces = []
    for j in range(len(rings)-1):
        for i in range(sides):
            a = j*sides+i
            b = j*sides+(i+1)%sides
            faces.append((a,b,b+sides,a+sides))
    faces.extend([tuple(reversed(range(sides))), tuple(range(len(verts)-sides, len(verts)))])
    obj = _mesh(name, verts, faces, mat, at, not facets)
    for polygon in list(obj.data.polygons)[-2:]:
        polygon.use_smooth = False
    return obj


def rosette(name, mat, at, petals=9, radius=.4, curl=.3):
    """Overlapping, cupped petals with a raised keel. Angle the complete flower."""
    if petals < 3 or radius <= 0:
        raise ValueError("Use three or more petals and a positive radius")
    verts, faces = [], []
    for k in range(petals):
        a = tau*k/petals
        start = len(verts)
        for i in range(9):
            t = i/8
            r = radius*(.08+.92*t)*(1+.07*sin(k*9))
            for j in (-1,0,1):
                s = j*radius*(.06+.96*sin(pi*t)**.63)*pi/petals
                z = radius*(curl*t*t+.09*j*j*sin(pi*t)+.05*cos(9*k)*t)
                verts.append((r*cos(a)-s*sin(a),r*sin(a)+s*cos(a),z))
            if i:
                for n in (0,1):
                    v = start+i*3+n
                    faces.append((v-3,v,v+1,v-2))
    obj = _mesh(name, verts, faces, mat, at, True)
    obj.modifiers.new("Petal backs", "SOLIDIFY").thickness = .026*radius
    return obj
