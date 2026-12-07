"""The Sun as a disc in the frame (the solar clips' background, user, 2026-12-07): a far emissive sphere at the Sun's own
angular size as seen from where the probe is, its surface boiling (granulation, darker toward the limb, orange at the
edge), and a corona round it that fades out. For a long lens: at 300 mm a 0.7 degree Sun spans a tenth of the frame.

`build(direction, distance, diameter_deg)`: `direction` from the scene's origin toward the Sun (style_tests.sun's),
`distance` inside the camera's clip_end. The light itself stays style_tests.sun's.
"""
import math

import bpy
from mathutils import Vector

import common


def _surface():
    m = bpy.data.materials.new("sun-surface")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    # granulation: fine cells, boiling with time (the 4D noise's W keyed by the frame)
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.voronoi_dimensions = "4D"
    vor.feature = "F1"
    vor.inputs["Scale"].default_value = 28.0
    vor.inputs["Randomness"].default_value = 1.0
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.noise_dimensions = "4D"
    nz.inputs["Scale"].default_value = 4.0
    nz.inputs["Detail"].default_value = 8.0
    nz.inputs["Roughness"].default_value = 0.6
    drv_w = nt.nodes.new("ShaderNodeValue")
    drv_w.name = "boil"
    fc = drv_w.outputs[0].driver_add("default_value")
    fc.driver.expression = "frame / 90.0"
    for n in (vor, nz):
        nt.links.new(tc.outputs["Generated"], n.inputs["Vector"])      # (0..1 across the sphere, whatever its size)
        nt.links.new(drv_w.outputs[0], n.inputs["W"])
    mix = nt.nodes.new("ShaderNodeMath")
    mix.operation = "MULTIPLY_ADD"                     # cells darkened a little at their edges, plus the slow mottling
    nt.links.new(vor.outputs["Distance"], mix.inputs[0])
    mix.inputs[1].default_value = 0.9
    nt.links.new(nz.outputs["Fac"], mix.inputs[2])
    # limb darkening: the edge dimmer and redder (facing: 1 at the centre, 0 at the edge)
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.5
    inv = nt.nodes.new("ShaderNodeMath")
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1.0
    nt.links.new(lw.outputs["Facing"], inv.inputs[1])
    both = nt.nodes.new("ShaderNodeMath")
    both.operation = "MULTIPLY"
    nt.links.new(mix.outputs[0], both.inputs[0])
    nt.links.new(inv.outputs[0], both.inputs[1])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.0, (0.55, 0.12, 0.01, 1)
    els[1].position, els[1].color = 0.75, (1.0, 0.85, 0.45, 1)
    mid = els.new(0.35)
    mid.color = (1.0, 0.45, 0.06, 1)
    nt.links.new(both.outputs[0], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
    em.inputs["Strength"].default_value = 1.8
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def _corona():
    m = bpy.data.materials.new("sun-corona")
    m.use_nodes = True
    m.surface_render_method = "BLENDED"
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (1.0, 0.55, 0.15, 1)
    em.inputs["Strength"].default_value = 1.0
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.5
    # (facing on the shell: about 0.1 where the disc's edge is, 1 at the shell's rim) bright next to the disc, fading out
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.interpolation_type = "SMOOTHERSTEP"
    nt.links.new(lw.outputs["Facing"], mr.inputs["Value"])
    mr.inputs["From Min"].default_value = 0.08
    mr.inputs["From Max"].default_value = 0.4
    mr.inputs["To Min"].default_value = 1.0
    mr.inputs["To Max"].default_value = 0.0
    pw = nt.nodes.new("ShaderNodeMath")
    pw.operation = "POWER"
    nt.links.new(mr.outputs["Result"], pw.inputs[0])
    pw.inputs[1].default_value = 2.5
    inv = nt.nodes.new("ShaderNodeMath")
    inv.operation = "MULTIPLY"
    nt.links.new(pw.outputs[0], inv.inputs[0])
    inv.inputs[1].default_value = 0.45
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(inv.outputs[0], mix.inputs["Fac"])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return m


def build(direction, distance=5000.0, diameter_deg=0.7, at=Vector((0, 0, 0)), corona=1.9):
    import bmesh
    col = common.collection("sun-disc")
    r = distance * math.tan(math.radians(diameter_deg) / 2)
    c = Vector(at) + Vector(direction).normalized() * distance
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=64, v_segments=32, radius=r)
    disc = common.mesh_object("sun-disc", bm, col, _surface(), smooth_angle=180)
    disc.location = c
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=64, v_segments=32, radius=r * corona)
    shell = common.mesh_object("sun-corona", bm, col, _corona(), smooth_angle=180)
    shell.location = c
    for o in (disc, shell):
        o.visible_shadow = False
    return disc
