"""Probe: why is the from_pydata mesh not watertight? Count edge uses."""

import sys

sys.path.insert(0, "/home/stefan/projects/xyzcadrs/python")

import bpy

import xyzcadrs.blender as xbl

bpy.ops.wm.read_factory_settings(use_empty=True)


def sphere(p):
    x, y, z = p[:3]
    return 1 if 100.0 > x * x + y * y + z * z else 0


objs = xbl.render_to_blender(sphere, 0.3, name="S")
mesh = objs[0].data
print("verts:", len(mesh.vertices), "edges:", len(mesh.edges), "polys:", len(mesh.polygons))

import collections

use = collections.Counter()
for poly in mesh.polygons:
    vs = list(poly.vertices)
    for k in range(len(vs)):
        use[tuple(sorted((vs[k], vs[(k + 1) % len(vs)])))] += 1
hist = collections.Counter(use.values())
print("per-face edge use histogram:", dict(hist))

# duplicate vertex positions?
pos = collections.Counter(tuple(round(c, 6) for c in v.co) for v in mesh.vertices)
dups = {k: c for k, c in pos.items() if c > 1}
print("duplicate positions:", len(dups))

print("mat2 diffuse as stored:", tuple(round(c,4) for c in bpy.data.objects["S"].data.materials[0].diffuse_color))

print("mat1 diffuse as stored:", tuple(round(c, 4) for c in bpy.data.objects["S"].data.materials[0].diffuse_color))
