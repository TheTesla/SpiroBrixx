"""Probe: does the display transform change material.diffuse_color?"""

import sys

sys.path.insert(0, "/home/stefan/projects/xyzcadrs/python")

import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)

for rgb in [(0.5, 0.0, 0.0), (0.75, 0.75, 0.75), (0.0, 0.5, 0.0)]:
    mat = bpy.data.materials.new("m")
    mat.diffuse_color = (*rgb, 1.0)
    print("set", rgb, "-> stored", tuple(round(c, 4) for c in mat.diffuse_color))

bpy.context.scene.display_settings.display_device = "Standard"
mat2 = bpy.data.materials.new("m2")
mat2.diffuse_color = (0.5, 0.0, 0.0, 1.0)
print("Standard device: set (0.5,0,0) -> stored", tuple(round(c, 4) for c in mat2.diffuse_color))
