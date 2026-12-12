"""Headless verification of xyzcadrs.blender.render_to_blender (run by the
agent inside Blender; NOT the user-facing demo)."""

import sys

sys.path.insert(0, "/home/stefan/projects/xyzcadrs/python")

import bpy

import xyzcadrs.blender as xbl

bpy.ops.wm.read_factory_settings(use_empty=True)


def sphere(p):
    x, y, z = p[:3]
    return 1 if 100.0 > x * x + y * y + z * z else 0


def two_mat(p):
    x, y, z = p[:3]
    r2 = x * x + y * y + z * z
    if r2 < 64.0:
        return 1
    if r2 < 144.0:
        return 2
    return 0


# --- 1: merged sphere -------------------------------------------------------
objs = xbl.render_to_blender(sphere, 0.3, name="Sphere")
assert len(objs) == 1, objs
obj = objs[0]
n_verts = len(obj.data.vertices)
n_polys = len(obj.data.polygons)
assert n_verts == 20910, n_verts
assert n_polys == 20912, n_polys
assert obj.data.materials[0].diffuse_color[:3] == (0.75, 0.75, 0.75)

# watertightness of the created mesh: over POLYGONS (obj.data.edges is a
# cached subset that undercounts after from_pydata), every edge used exactly
# twice
import collections

edge_use = collections.Counter()
for poly in obj.data.polygons:
    vs = list(poly.vertices)
    for k in range(len(vs)):
        edge_use[tuple(sorted((vs[k], vs[(k + 1) % len(vs)])))] += 1
assert all(c == 2 for c in edge_use.values()), "not watertight"

# --- 2: two-material field, split objects -----------------------------------
objs2 = xbl.render_to_blender(two_mat, 1.0, name="Nested", split_materials=True)
assert len(objs2) == 1, [o.name for o in objs2]  # interface sheet -> mat 2 only
assert objs2[0].name.startswith("Nested"), objs2[0].name
assert len(objs2[0].data.polygons) == 1208, len(objs2[0].data.polygons)  # pinned: polygons counter
assert objs2[0].data.materials[0].diffuse_color[:3] == (0.5, 0.0, 0.0)  # gen_color(2)

# --- 3: own collection ------------------------------------------------------
coll = xbl.objects_to_collection(objs, "RenderedParts")
assert coll.name == "RenderedParts"
assert objs[0].name in [o.name for o in coll.objects]

print("VERIFY_OK verts={} polys={} objects2={}".format(n_verts, n_polys, len(objs2)))
