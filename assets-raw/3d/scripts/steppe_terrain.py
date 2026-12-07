"""The steppe as the user's model (Steppe-Landing-Terrain/ in the private model repo, approved 2026-12-07), for the Soviet
landing clips (Vostok's, Voskhod's, Soyuz's and the LK-700's landings, Luna 15's descent) and the E-154's steppe airfield.
`build(spot)` replaces the old 40 km noise plane (`steppe-ground`, site1's steppe material).

The model: root empty `Steppe_Root` at the landing point, Z 0 its ground there; a landing patch flat to 15 m with only
short grass; about 92,000 plants scattered by geometry nodes out to 320 m (`Steppe_Ground_Near`, its `Scatter`
modifier, the wind driven by scene time: nothing to bake); swells, hills and a ridge out to 30 km, the best of them
toward +Y/-X, where the landing cameras look. No lights or world: the clean look lights it. The haze is in its
materials, so cameras need `clip_end` of at least CLIP_END.

The cache is a plain copy of the model's .blend (every image packed; make_craft_cache.py's pruning to one root would
drop the plant sources the scatter instances): `blender -b --python steppe_terrain.py` refreshes it.
`LW_STEPPE_MODEL=0` keeps the old plane (for a before/after).
"""
import os
import shutil
from pathlib import Path

import bpy

import common

SOURCE = Path(r"R:\LaunchWindow\3d-models\Steppe-Landing-Terrain\blender\steppe_terrain.blend")
CACHE = Path(r"X:\Video\LaunchWindow\replay-3d\models\steppe\steppe_cache.blend")
MODEL = os.environ.get("LW_STEPPE_MODEL", "1") != "0"
CLIP_END = 31000.0                 # (the terrain's farthest vertex is 30 km out)
NEAR = "Steppe_Ground_Near"        # the ground the plants stand on (r <= 320 m), for anything that drapes onto it


def build(spot=(0.0, 0.0, 0.0)):
    """Appends the terrain with its root at `spot` (the landing point). Returns the root."""
    with bpy.data.libraries.load(str(CACHE), link=False) as (src, dst):
        dst.collections = ["Steppe"]
    coll = dst.collections[0]
    bpy.context.scene.collection.children.link(coll)
    root = bpy.data.objects["Steppe_Root"]
    root.location = spot
    for cam in bpy.data.objects:
        if cam.type == "CAMERA" and cam.data.clip_end < CLIP_END:
            cam.data.clip_end = CLIP_END
    bpy.context.view_layer.update()
    return root


def _strip_group(half_x, half_y, y0):
    """A geometry-nodes group deleting the scatter's instances in a strip (the near ground's own frame)."""
    ng = bpy.data.node_groups.new("steppe-clear-strip", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    n = ng.nodes
    gi, go = n.new("NodeGroupInput"), n.new("NodeGroupOutput")
    pos = n.new("GeometryNodeInputPosition")
    sep = n.new("ShaderNodeSeparateXYZ")
    ng.links.new(pos.outputs[0], sep.inputs[0])

    def within(axis_out, centre, half):
        sub = n.new("ShaderNodeMath")
        sub.operation = "SUBTRACT"
        ng.links.new(sep.outputs[axis_out], sub.inputs[0])
        sub.inputs[1].default_value = centre
        ab = n.new("ShaderNodeMath")
        ab.operation = "ABSOLUTE"
        ng.links.new(sub.outputs[0], ab.inputs[0])
        lt = n.new("ShaderNodeMath")
        lt.operation = "LESS_THAN"
        ng.links.new(ab.outputs[0], lt.inputs[0])
        lt.inputs[1].default_value = half
        return lt.outputs[0]

    both = n.new("ShaderNodeMath")
    both.operation = "MULTIPLY"
    ng.links.new(within(0, 0.0, half_x), both.inputs[0])
    ng.links.new(within(1, y0, half_y), both.inputs[1])
    gt = n.new("ShaderNodeMath")
    gt.operation = "GREATER_THAN"
    ng.links.new(both.outputs[0], gt.inputs[0])
    gt.inputs[1].default_value = 0.5
    de = n.new("GeometryNodeDeleteGeometry")
    de.domain = "INSTANCE"
    ng.links.new(gi.outputs[0], de.inputs["Geometry"])
    ng.links.new(gt.outputs[0], de.inputs["Selection"])
    ng.links.new(de.outputs[0], go.inputs[0])
    return ng


def clear_strip(half_x, half_y, y0=0.0):
    """No plants in |x| < half_x, |y - y0| < half_y of the root's frame (a runway): a modifier after the scatter."""
    near = bpy.data.objects[NEAR]
    mod = near.modifiers.new("ClearStrip", "NODES")
    mod.node_group = _strip_group(half_x, half_y, y0)


def _flat_group(half_x, half_y, fade, y0):
    """A geometry-nodes group pressing the ground flat (z 0) in a strip, easing back over `fade` metres."""
    ng = bpy.data.node_groups.new("steppe-flat-strip", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    n = ng.nodes
    gi, go = n.new("NodeGroupInput"), n.new("NodeGroupOutput")
    pos = n.new("GeometryNodeInputPosition")
    sep = n.new("ShaderNodeSeparateXYZ")
    ng.links.new(pos.outputs[0], sep.inputs[0])

    def keep(axis_out, centre, half):            # 0 inside the strip, 1 from `fade` beyond its edge
        sub = n.new("ShaderNodeMath")
        sub.operation = "SUBTRACT"
        ng.links.new(sep.outputs[axis_out], sub.inputs[0])
        sub.inputs[1].default_value = centre
        ab = n.new("ShaderNodeMath")
        ab.operation = "ABSOLUTE"
        ng.links.new(sub.outputs[0], ab.inputs[0])
        mr = n.new("ShaderNodeMapRange")
        mr.interpolation_type = "SMOOTHSTEP"
        ng.links.new(ab.outputs[0], mr.inputs["Value"])
        mr.inputs["From Min"].default_value = half
        mr.inputs["From Max"].default_value = half + fade
        return mr.outputs["Result"]

    k = n.new("ShaderNodeMath")
    k.operation = "MAXIMUM"
    ng.links.new(keep(0, 0.0, half_x), k.inputs[0])
    ng.links.new(keep(1, y0, half_y), k.inputs[1])
    z = n.new("ShaderNodeMath")
    z.operation = "MULTIPLY"
    ng.links.new(sep.outputs[2], z.inputs[0])
    ng.links.new(k.outputs[0], z.inputs[1])
    comb = n.new("ShaderNodeCombineXYZ")
    ng.links.new(sep.outputs[0], comb.inputs[0])
    ng.links.new(sep.outputs[1], comb.inputs[1])
    ng.links.new(z.outputs[0], comb.inputs[2])
    sp = n.new("GeometryNodeSetPosition")
    ng.links.new(gi.outputs[0], sp.inputs["Geometry"])
    ng.links.new(comb.outputs[0], sp.inputs["Position"])
    ng.links.new(sp.outputs[0], go.inputs[0])
    return ng


def airfield(col, half_len, width=60.0, y0=0.0, dashes=(25.0, 0.8, 200.0)):
    """A concrete runway along X through the root (its frame), centre line dashed white: the ground pressed flat under
    it and a margin beside it (the near ground's swells reach 0.8 m; the middle's a couple of metres), no plants on it."""
    root = bpy.data.objects["Steppe_Root"]
    fg = _flat_group(half_len + 30.0, width / 2 + 15.0, 120.0, y0)
    for name in (NEAR, "Steppe_Ground_Middle"):
        g = bpy.data.objects[name]
        mod = g.modifiers.new("FlatStrip", "NODES")
        mod.node_group = fg
        g.modifiers.move(g.modifiers.find(mod.name), 0)          # (before the scatter, which plants on what it gets)
    clear_strip(half_len + 5.0, width / 2 + 3.0, y0)
    concrete = common.material("runway-concrete", (0.13, 0.125, 0.115), roughness=1.0, Specular_IOR_Level=0.1)   # (the steppe's ground is dark: 0.5 read white)
    paint = common.material("runway-white", (0.8, 0.8, 0.78), roughness=0.9)
    objs = [common.mesh_object("runway-slab", common.box((2 * half_len, width, 0.04), (0, y0, 0.0)), col, concrete)]
    ln, w, step = dashes
    for k in range(int((2 * half_len - 80.0) // step) + 1):
        objs.append(common.mesh_object(f"runway-dash{k}", common.box((ln, w, 0.02), (-half_len + 40.0 + k * step, y0, 0.03)),
                                       col, paint))
    for o in objs:
        o.parent = root
        o.matrix_parent_inverse.identity()
    return objs


if __name__ == "__main__":
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(SOURCE, CACHE)
    print("copied", SOURCE, "->", CACHE)
