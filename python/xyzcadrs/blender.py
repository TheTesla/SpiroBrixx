"""Blender bridge: render a field straight into Blender objects.

Requires an environment where ``bpy`` is importable — i.e. run the script
inside Blender (Text Editor or ``blender -b -P script.py``). Nothing here
touches the filesystem; the mesh goes from the Rust renderer straight into
``bpy.data``::

    import xyzcadrs.blender as xbl

    @njit
    def sphere(p):
        x, y, z = p[:3]
        return 1 if 100.0 > x*x + y*y + z*z else 0

    xbl.render_to_blender(sphere, 0.3, name="Sphere")        # one object
    xbl.render_to_blender(sphere, 0.3, split_materials=True) # one per material

Each object gets a material per material id, colored with the library's
preview palette (the same colors as the OBJ export's MTL).
"""

import time

from xyzcadrs import _ORIGINAL_VERSION, _adapt, _render_native, __version__

__all__ = ["render_to_blender", "mesh_to_blender", "objects_to_collection"]


def _bpy():
    try:
        import bpy  # noqa: F401
    except ImportError as exc:  # pragma: no cover
        raise ImportError(
            "xyzcadrs.blender needs bpy (the Blender Python environment). "
            "Run this inside Blender: as a Text-Editor script or via "
            "'blender -b -P script.py'."
        ) from exc
    return bpy


def mesh_to_blender(mesh, name="xyzcadrs_mesh", collection=None,
                    split_materials=False):
    """Turn a :func:`xyzcadrs.render` result dict into Blender objects.

    ``mesh`` is the dict returned by :func:`xyzcadrs.render` (keys
    ``vertices``, ``groups``, ``polygons``). With ``split_materials=False``
    one merged object is created; with ``True`` one object per material
    group. Returns the list of created objects.
    """
    bpy = _bpy()
    import bmesh

    vertices = mesh["vertices"]
    groups = mesh["groups"]

    targets = groups if split_materials else [
        {"material": groups[0]["material"] if groups else 0,
         "polygons": mesh["polygons"]}
    ]

    if collection is None:
        collection = bpy.context.scene.collection

    objects = []
    for group in targets:
        polys = group["polygons"]
        mesh_data = bpy.data.meshes.new(name)
        mesh_data.from_pydata(
            [tuple(v) for v in vertices], [], [tuple(p) for p in polys]
        )
        mesh_data.validate()
        mesh_data.update()

        obj = bpy.data.objects.new(name, mesh_data)
        collection.objects.link(obj)

        # Material with the preview palette color of the material id.
        mat = bpy.data.materials.new(f"{name}_mat{group['material']}")
        mat.diffuse_color = _preview_color(group["material"], bpy)
        obj.data.materials.append(mat)

        # Consistent outward normals (the renderer's polygon winding is
        # consistent per material; a bmesh recalc fixes borderline cases).
        bm = bmesh.new()
        bm.from_mesh(mesh_data)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(mesh_data)
        bm.free()

        objects.append(obj)
    return objects


def render_to_blender(field, res, params=(), *, name="xyzcadrs_mesh",
                      collection=None, split_materials=False,
                      min_val=-1000.0, max_val=1000.0, eval_limit=0):
    """Render ``field`` and create the mesh directly in Blender.

    Drop-in companion to :func:`xyzcadrs.render_and_save` — same arguments,
    but instead of writing a file the mesh appears as Blender object(s) in
    ``collection`` (default: the scene collection). Returns the list of
    created objects.
    """
    _bpy()  # fail fast with a clear message when not inside Blender
    print(
        f"running rust implementation xyzcadrs {__version__} "
        f"(replacing xyzcad version {_ORIGINAL_VERSION})",
        flush=True,
    )
    t0 = time.perf_counter()
    adapted = _adapt(field, params)
    log_offset = time.perf_counter() - t0
    mesh = _render_native(adapted, res, min_val=min_val,
                          max_val=max_val, eval_limit=eval_limit,
                          log_offset=log_offset)
    objects = mesh_to_blender(
        mesh, name=name, collection=collection, split_materials=split_materials
    )
    print(
        f"[{time.perf_counter() - t0:9.4f}] "
        f"created {len(objects)} Blender object(s), "
        f"{sum(len(g['polygons']) for g in mesh['groups'])} polygons",
        flush=True,
    )
    return objects


def objects_to_collection(objects, collection_name):
    """Move created objects into their own collection (optional helper)."""
    bpy = _bpy()
    coll = bpy.data.collections.get(collection_name)
    if coll is None:
        coll = bpy.data.collections.new(collection_name)
        bpy.context.scene.collection.children.link(coll)
    for obj in objects:
        for c in list(obj.users_collection):
            c.objects.unlink(obj)
        coll.objects.link(obj)
    return coll


def _preview_color(material_id, bpy):
    """RGB(A) preview color for a material id, matching the OBJ/MTL export
    palette (material 0 black, 1 gray, higher ids bit-patterned)."""
    if material_id <= 1:
        rgb = (0.75, 0.75, 0.75) if material_id == 1 else (0.0, 0.0, 0.0)
    else:
        c = material_id - 1

        def bit(shift):
            return ((c >> shift) & 1)

        rgb = (
            0.5 * bit(0) + 0.25 * bit(3) + 0.125 * bit(6),
            0.5 * bit(1) + 0.25 * bit(4) + 0.125 * bit(7),
            0.5 * bit(2) + 0.25 * bit(5) + 0.125 * bit(8),
        )
    return (*rgb, 1.0)
