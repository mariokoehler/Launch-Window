"""The Moon's ground at the landing sites (2026-12-01, user's pick): BlenderKit's "Moon Surface Terrain" (EB Adventure
Photoscans, royalty-free: renders may use it, the file stays on the NAS, never in the repo; assets/CREDITS.md) in place of
lunar_ground's own mesh, whose craters cut away under the landers' pads.

The asset is one 1540 m tileable tile (71 m of relief). Each program's site is one of its flat spots (found by
inspection: within 0.25-0.6 m over 36 m, tilting 1-2 deg), levelled within 24 m (eased back into the natural ground by
50 m) so a rigid lander stands on all its pads, and turned to its own heading: every program its own backdrop, one mission's
clips the same one. Tiles laid 13 x 13 round it (the liftoff's camera, 19 m up, sees the horizon 8.2 km out), the outer
rings decimated, each tile lowered by the Moon's curvature at its centre. Our regolith shading over it (its colour map
greyed as broad lighter and darker ground, its normal map under our bump); `height()` by ray cast.

    lunar_ground.build(..., site=<key>) builds it; LW_NO_MOON_SCAN brings back lunar_ground's own mesh.
"""
import math
import os

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

BLEND = r"O:\Video\LaunchWindow\replay-3d\models\moon-terrain-blenderkit\moon_surface_terrain.blend"
PERIOD = 1539.7477                                       # the tile's width (BlenderKit's dimensions)
R_MOON = 1.7374e6
LEVEL, EASE = 24.0, 50.0                                 # the site level within LEVEL m, eased back into the ground by EASE
GRID = 6                                                 # tiles out from the centre one each way (13 x 13: 9.2 km)
# each program's site: a flat spot of the tile (its own coordinates) and the heading the terrain is turned to (deg)
SITES = {"gemini-da": (-104.0, 280.0, 0.0), "apollo": (592.0, 344.0, 120.0), "lk": (224.0, 248.0, 240.0),
         "lk700": (-400.0, -472.0, 330.0), "eor": (-248.0, -88.0, 60.0), "luna": (-128.0, -600.0, 300.0),
         "lunokhod": (-392.0, 80.0, 180.0), "surveyor": (16.0, -176.0, 90.0)}
_STATE = {}


def _tile_mesh():
    """The tile's mesh, appended once (its own material and images come with it)."""
    with bpy.data.libraries.load(BLEND, link=False) as (src, dst):
        dst.objects = [n for n in src.objects]
    ob = next(o for o in dst.objects if o and o.type == "MESH")
    me = ob.data
    me.name = "moon-scan"
    for o in dst.objects:
        if o:
            bpy.data.objects.remove(o, do_unlink=True)
    return me


def _level(me, sx, sy):
    """The ground round (sx, sy) set level at its height there (the mean within LEVEL m), eased back by EASE m."""
    n = len(me.vertices)
    co = np.empty(n * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    d = np.hypot(co[:, 0] - sx, co[:, 1] - sy)
    inner = d < LEVEL
    z0 = float(co[inner, 2].mean()) if inner.any() else 0.0
    u = np.clip((d - LEVEL) / (EASE - LEVEL), 0.0, 1.0)
    w = 1.0 - u * u * (3 - 2 * u)
    co[:, 2] += (z0 - co[:, 2]) * w
    me.vertices.foreach_set("co", co.ravel())
    me.update()
    return z0


def _decimated(me, ratio, name):
    tmp = bpy.data.objects.new("scan-tmp", me)
    bpy.context.scene.collection.objects.link(tmp)
    mod = tmp.modifiers.new("dec", "DECIMATE")
    mod.ratio = ratio
    dg = bpy.context.evaluated_depsgraph_get()
    out = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    out.name = name
    bpy.data.objects.remove(tmp, do_unlink=True)
    return out


def _scan_images(scan_mat):
    imgs = {n.image.name: n.image for n in scan_mat.node_tree.nodes if n.type == "TEX_IMAGE" and n.image}
    return next(i for k, i in imgs.items() if "Color" in k), next(i for k, i in imgs.items() if "Normal" in k)


def _material(scan_mat):
    """lunar_ground's regolith, its base colour multiplied by the scan's colour map (greyed, normalised round 1 from its
    mean ~0.72, contrast 0.6: broad lighter and darker ground) and its bump laid over the scan's normal map."""
    import lunar_ground
    mat = lunar_ground.material("regolith-scan")
    nt = mat.node_tree
    col_img, nrm_img = _scan_images(scan_mat)
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bump = next(n for n in nt.nodes if n.type == "BUMP")
    uv = nt.nodes.new("ShaderNodeUVMap")
    tc = nt.nodes.new("ShaderNodeTexImage")
    tc.image = col_img
    nt.links.new(uv.outputs["UV"], tc.inputs["Vector"])
    grey = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(tc.outputs["Color"], grey.inputs["Color"])
    norm = nt.nodes.new("ShaderNodeMath")
    norm.operation = "MULTIPLY"
    norm.inputs[1].default_value = 1 / 0.72
    nt.links.new(grey.outputs["Val"], norm.inputs[0])
    contrast = nt.nodes.new("ShaderNodeBrightContrast")
    contrast.inputs["Contrast"].default_value = 0.6
    nt.links.new(norm.outputs[0], contrast.inputs["Color"])
    base_link = next(l for l in nt.links if l.to_node == bsdf and l.to_socket.name == "Base Color")
    src = base_link.from_socket
    nt.links.remove(base_link)
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    nt.links.new(src, mix.inputs[6])
    nt.links.new(contrast.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    tn = nt.nodes.new("ShaderNodeTexImage")
    tn.image = nrm_img
    tn.image.colorspace_settings.name = "Non-Color"
    nt.links.new(uv.outputs["UV"], tn.inputs["Vector"])
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(tn.outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], bump.inputs["Normal"])
    return mat


def build(col, site, name="lunar-ground"):
    """The site's ground, its centre at the origin (level there, z = 0), +Z up; returns the centre tile."""
    sx, sy, heading = SITES[site]
    me = _tile_mesh()
    scan_mat = me.materials[0]
    me.materials[0] = _material(scan_mat)
    sz = _level(me, sx, sy)
    for p in me.polygons:
        p.use_smooth = True
    mid = _decimated(me, 0.08, "moon-scan-mid")           # rings 2-3: ~50k triangles a tile
    far = _decimated(me, 0.02, "moon-scan-far")           # rings 4-6: ~12k
    for m in (mid, far):
        for p in m.polygons:
            p.use_smooth = True
    bvh = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
    root = bpy.data.objects.new(f"{name}-turn", None)
    col.objects.link(root)
    root.rotation_euler = (0.0, 0.0, math.radians(heading))
    centre = None
    for i in range(-GRID, GRID + 1):
        for j in range(-GRID, GRID + 1):
            ring = max(abs(i), abs(j))
            ox, oy = i * PERIOD - sx, j * PERIOD - sy
            o = bpy.data.objects.new(name if ring == 0 else f"{name}-{i}{j}", me if ring <= 1 else mid if ring <= 3 else far)
            col.objects.link(o)
            o.parent = root
            drop = 0.0 if ring <= 1 else (ox * ox + oy * oy) / (2 * R_MOON)     # (the inner tiles: no step near the site)
            o.location = (ox, oy, -sz - drop)
            if ring == 0:
                centre = o
    _STATE.clear()
    _STATE.update(bvh=bvh, sx=sx, sy=sy, sz=sz, turn=math.radians(heading))
    return centre


def height(px, py):
    """The ground's height at (px, py) (the last build's; the inner 3 x 3 tiles, within ~2 km)."""
    st = _STATE
    c, s = math.cos(-st["turn"]), math.sin(-st["turn"])
    qx, qy = c * px - s * py, s * px + c * py
    x = (qx + st["sx"] + PERIOD / 2) % PERIOD - PERIOD / 2
    y = (qy + st["sy"] + PERIOD / 2) % PERIOD - PERIOD / 2
    hit = st["bvh"].ray_cast(Vector((x, y, 500.0)), Vector((0, 0, -1)))
    return (hit[0].z if hit[0] else st["sz"]) - st["sz"]
