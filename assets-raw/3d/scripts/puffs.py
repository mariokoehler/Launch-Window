"""Puffs: small soft volumes for exhaust trails, smoke and fireballs, each its own object so a trail
follows any path the rocket flies (a straight climb, a drift, a tumble).

Every puff is a cube (side 2, the volume a soft ball of radius 1 in it, its edge broken up by
4D noise) sharing one mesh; a kind's look is one material, and each puff carries three custom
properties the material reads, keyed over its life:
  - `lw_fade` (0..1): how much of it is there (density)
  - `lw_dark` (0..1): clean white steam (0) to dirty brown-black smoke (1)
  - `lw_heat` (0..1): its glow, for a fireball (orange-yellow emission)
`emit(...)` makes one with its life keyed frame by frame: where it is, how big, its properties.
"""
import math
import random

import bpy

import common

MESH = "lw-puff"


def _mesh():
    me = bpy.data.meshes.get(MESH)
    if me is None:
        bm = common.box((2, 2, 2))
        me = bpy.data.meshes.new(MESH)
        bm.to_mesh(me)
        bm.free()
    return me


def material(name="puff", density=6.0, white=(0.93, 0.92, 0.9), dark=(0.1, 0.085, 0.07),
             heat_color=(1.0, 0.42, 0.1), heat=25.0, noise_scale=1.1):
    """The puffs' material: density, colour and glow from each puff's properties."""
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Absorption Color"].default_value = (1, 1, 1, 1)
    nt.links.new(vol.outputs[0], out.inputs["Volume"])

    def prop(key):
        a = nt.nodes.new("ShaderNodeAttribute")
        a.attribute_type = "OBJECT"
        a.attribute_name = key
        return a.outputs["Fac"]

    coords = nt.nodes.new("ShaderNodeTexCoord")
    info = nt.nodes.new("ShaderNodeObjectInfo")
    dist = nt.nodes.new("ShaderNodeVectorMath")
    dist.operation = "LENGTH"
    nt.links.new(coords.outputs["Object"], dist.inputs[0])
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.noise_dimensions = "4D"
    noise.inputs["Scale"].default_value = noise_scale
    noise.inputs["Detail"].default_value = 5
    noise.inputs["Roughness"].default_value = 0.55
    nt.links.new(coords.outputs["Object"], noise.inputs["Vector"])
    # Each puff boils on its own: W from its random number plus the frame.
    w = nt.nodes.new("ShaderNodeMath")
    w.operation = "MULTIPLY_ADD"
    nt.links.new(info.outputs["Random"], w.inputs[0])
    w.inputs[1].default_value = 100.0
    nt.links.new(prop("lw_time"), w.inputs[2])
    nt.links.new(w.outputs[0], noise.inputs["W"])
    bumpy = nt.nodes.new("ShaderNodeMath")
    bumpy.operation = "MULTIPLY_ADD"
    nt.links.new(noise.outputs["Fac"], bumpy.inputs[0])
    bumpy.inputs[1].default_value = -0.5
    nt.links.new(dist.outputs["Value"], bumpy.inputs[2])
    # the ball's edge stays inside its cube (radius 1) however the noise pushes it, or a puff
    # shows the cube's square sides
    ball = nt.nodes.new("ShaderNodeMapRange")
    ball.inputs["From Min"].default_value = 0.6
    ball.inputs["From Max"].default_value = 0.12
    ball.interpolation_type = "SMOOTHSTEP"
    nt.links.new(bumpy.outputs[0], ball.inputs["Value"])
    d1 = nt.nodes.new("ShaderNodeMath")
    d1.operation = "MULTIPLY"
    nt.links.new(ball.outputs[0], d1.inputs[0])
    nt.links.new(prop("lw_fade"), d1.inputs[1])
    d2 = nt.nodes.new("ShaderNodeMath")
    d2.operation = "MULTIPLY"
    d2.inputs[1].default_value = density
    nt.links.new(d1.outputs[0], d2.inputs[0])
    nt.links.new(d2.outputs[0], vol.inputs["Density"])

    col = nt.nodes.new("ShaderNodeMix")
    col.data_type = "RGBA"
    nt.links.new(prop("lw_dark"), col.inputs["Factor"])
    col.inputs[6].default_value = (*white, 1)
    col.inputs[7].default_value = (*dark, 1)
    nt.links.new(col.outputs[2], vol.inputs["Color"])
    # Dark smoke must absorb: with absorption off a dark puff only scatters less, and reads as a
    # thin pale haze. Steam (dark 0) keeps absorption off and stays bright.
    absorb = nt.nodes.new("ShaderNodeMix")
    absorb.data_type = "RGBA"
    nt.links.new(prop("lw_dark"), absorb.inputs["Factor"])
    absorb.inputs[6].default_value = (1, 1, 1, 1)
    absorb.inputs[7].default_value = (0.45, 0.43, 0.4, 1)     # partly: smoke, not ink
    nt.links.new(absorb.outputs[2], vol.inputs["Absorption Color"])

    glow = nt.nodes.new("ShaderNodeMath")
    glow.operation = "MULTIPLY"
    nt.links.new(prop("lw_heat"), glow.inputs[0])
    nt.links.new(ball.outputs[0], glow.inputs[1])
    g2 = nt.nodes.new("ShaderNodeMath")
    g2.operation = "MULTIPLY"
    g2.inputs[1].default_value = heat
    nt.links.new(glow.outputs[0], g2.inputs[0])
    nt.links.new(g2.outputs[0], vol.inputs["Emission Strength"])
    vol.inputs["Emission Color"].default_value = (*heat_color, 1)
    return mat


def emit(col, mat, name, born, frames, path, size, fade, dark=None, heat=None, fps=30):
    """One puff, keyed from frame `born` to the last of `frames`.

    path(age) -> (x, y, z), size(age) -> radius, fade(age) -> 0..1, dark/heat(age) -> 0..1, with
    age in seconds since `born`. Before it's born and once it has faded it's hidden.
    """
    obj = bpy.data.objects.new(name, _mesh())
    if not obj.data.materials:
        obj.data.materials.append(mat)
    obj.material_slots[0].link = "OBJECT"
    obj.material_slots[0].material = mat
    col.objects.link(obj)
    for key in ("lw_fade", "lw_dark", "lw_heat", "lw_time"):
        obj[key] = 0.0
    last = max(frames)
    obj.hide_render = True
    obj.keyframe_insert("hide_render", frame=born - 1)
    obj.hide_render = False
    obj.keyframe_insert("hide_render", frame=born)
    gone = None
    for f in range(born, last + 1):
        age = (f - born) / fps
        obj.location = path(age)
        r = max(size(age), 0.01)
        obj.scale = (r, r, r)
        obj["lw_fade"] = fade(age)
        obj["lw_dark"] = dark(age) if dark else 0.0
        obj["lw_heat"] = heat(age) if heat else 0.0
        obj["lw_time"] = f / fps * 0.6
        obj.keyframe_insert("location", frame=f)
        obj.keyframe_insert("scale", frame=f)
        for key in ("lw_fade", "lw_dark", "lw_heat", "lw_time"):
            obj.keyframe_insert(f'["{key}"]', frame=f)
        if obj["lw_fade"] <= 0.001 and age > 0.2:
            gone = f
            break
    if gone is not None:
        obj.hide_render = True
        obj.keyframe_insert("hide_render", frame=gone + 1)
    for fc in _fcurves(obj):
        for kp in fc.keyframe_points:
            kp.interpolation = "CONSTANT" if fc.data_path == "hide_render" else "LINEAR"
    return obj


def _fcurves(obj):
    """An object's F-curves, through the slotted actions of Blender 4.4 and later or the old way."""
    ad = obj.animation_data
    if ad is None or ad.action is None:
        return []
    action = ad.action
    if hasattr(action, "fcurves") and len(getattr(action, "fcurves", [])):
        return list(action.fcurves)
    curves = []
    for layer in getattr(action, "layers", []):
        for strip in layer.strips:
            for bag in strip.channelbags:
                curves.extend(bag.fcurves)
    return curves


def jitter(seed):
    rnd = random.Random(seed)
    return lambda a=1.0: rnd.uniform(-a, a)
