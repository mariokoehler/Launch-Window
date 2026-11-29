"""A capsule coming home, for every capsule clip from Biosatellite on: the open ocean (from the air
and at the surface), parachutes (a drogue and a main: striped canopies with their rigging), and the
recovery aircraft of the 1960s mid-air catches (a generic four-engine high-wing transport, its ramp
open, trailing the catch line and its loop: the Air Force's JC-130s did this *(check the rig's
details)*). No markings.

`ocean(col)` makes the sea; `parachute(col, name, radius, gores)` returns (root, canopy) with the
canopy at the root's +Z; `aircraft(col)` returns its root (nose along +X).
"""
import math

import bmesh
import bpy
from mathutils import Vector

import common
import pad


def _m(bm):
    me = bpy.data.meshes.new("tmp")
    bm.to_mesh(me)
    bm.free()
    pad._TMP.append(me)
    return me


def ocean(col, size=500000.0):
    """Deep blue water, its waves in the normal (several scales of noise), glossy."""
    mat = bpy.data.materials.get("ocean") or bpy.data.materials.new("ocean")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    coords = nt.nodes.new("ShaderNodeTexCoord")
    bump_in = None
    for scale, strength in ((0.08, 0.6), (0.6, 0.35), (3.0, 0.15)):
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = scale
        noise.inputs["Detail"].default_value = 6.0
        nt.links.new(coords.outputs["Object"], noise.inputs["Vector"])
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = strength
        bump.inputs["Distance"].default_value = 0.4
        nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        if bump_in is not None:
            nt.links.new(bump_in, bump.inputs["Normal"])
        bump_in = bump.outputs["Normal"]
    nt.links.new(bump_in, bsdf.inputs["Normal"])
    bsdf.inputs["Base Color"].default_value = (0.012, 0.045, 0.075, 1)
    bsdf.inputs["Roughness"].default_value = 0.12
    bsdf.inputs["IOR"].default_value = 1.33
    mat.diffuse_color = (0.02, 0.06, 0.1, 1)
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=size)
    return common.mesh_object("ocean", bm, col, mat)


def _canopy_material(name, colors):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    coords = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(coords.outputs["Object"], sep.inputs[0])
    atan = nt.nodes.new("ShaderNodeMath")
    atan.operation = "ARCTAN2"
    nt.links.new(sep.outputs["Y"], atan.inputs[0])
    nt.links.new(sep.outputs["X"], atan.inputs[1])
    gores = nt.nodes.new("ShaderNodeMath")
    gores.operation = "MULTIPLY"
    gores.inputs[1].default_value = 12 / (2 * math.pi)
    nt.links.new(atan.outputs[0], gores.inputs[0])
    wrap = nt.nodes.new("ShaderNodeMath")
    wrap.operation = "PINGPONG"
    wrap.inputs[1].default_value = 1.0
    nt.links.new(gores.outputs[0], wrap.inputs[0])
    step = nt.nodes.new("ShaderNodeMath")
    step.operation = "GREATER_THAN"
    step.inputs[1].default_value = 0.5
    nt.links.new(wrap.outputs[0], step.inputs[0])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    nt.links.new(step.outputs[0], mix.inputs["Factor"])
    mix.inputs[6].default_value = (*colors[0], 1)
    mix.inputs[7].default_value = (*colors[1], 1)
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.8
    bsdf.inputs["Subsurface Weight"].default_value = 0.0
    mat.diffuse_color = (*colors[0], 1)
    mat.use_backface_culling = False
    return mat


def parachute(col, name, radius, lines_down=None, colors=((0.95, 0.4, 0.08), (0.92, 0.92, 0.88))):
    """A canopy (a shallow dome with a vent hole, scalloped hem) and its rigging lines gathered to the
    root's origin `lines_down` below the canopy (default 1.3 radius). Returns (root, canopy): scale
    the canopy for inflation."""
    lines_down = lines_down if lines_down is not None else 1.3 * radius
    root = common.empty(name, col)
    canopy = common.empty(f"{name}-canopy", col, root, (0, 0, lines_down))
    prof = []
    for i in range(13):
        a = math.radians(8 + 82 * i / 12)
        prof.append((radius * math.sin(a), radius * 0.55 * math.cos(a)))
    prof = prof[::-1]
    bm = common.lathe(prof, 48)
    for v in bm.verts:
        r = math.hypot(v.co.x, v.co.y)
        if r > radius * 0.97:
            a = math.atan2(v.co.y, v.co.x)
            v.co.z += 0.05 * radius * abs(math.sin(a * 6))      # the hem's scallops between gores
    mat = _canopy_material(f"{name}-cloth", colors)
    common.mesh_object(f"{name}-dome", bm, col, mat, canopy, smooth_angle=60)
    lines = bmesh.new()
    for k in range(16):
        a = 2 * math.pi * k / 16
        common.beam((0, 0, 0), (radius * 0.98 * math.cos(a), radius * 0.98 * math.sin(a), lines_down + 0.02), 0.01 * radius ** 0.5, lines)
    common.mesh_object(f"{name}-lines", lines, col, common.material("chute-line", (0.85, 0.85, 0.8), roughness=0.7), root)
    return root, canopy


def aircraft(col, name="aircraft"):
    """A four-engine high-wing transport, about 30 m long and 40 m across, grey, ramp down, trailing
    the catch rig: two long poles from the ramp holding a nylon loop, the winch line behind."""
    grey = common.material(f"{name}-skin", (0.55, 0.57, 0.58), roughness=0.45, metallic=0.4)
    dark = common.material(f"{name}-dark", (0.08, 0.08, 0.09), roughness=0.4, metallic=0.3)
    glass = common.material(f"{name}-glass", (0.05, 0.07, 0.09), roughness=0.05, metallic=0.3, Coat_Weight=0.8)
    root = common.empty(name, col)
    body = common.lathe([(0.0, -14.0), (0.6, -13.6), (1.6, -12.2), (2.1, -9.5), (2.1, 6.5), (1.7, 10.0), (1.0, 13.0),
                         (0.45, 15.5), (0.0, 16.0)], 32)
    # the lathe runs along Z: lay it along +X, nose forward
    b = common.mesh_object(f"{name}-fuselage", body, col, grey, root, smooth_angle=40)
    b.rotation_euler = (0, math.radians(90), 0)
    b.location = (0, 0, 0)
    common.mesh_object(f"{name}-cockpit", common.box((1.6, 2.6, 0.6), (11.5, 0, 1.75)), col, glass, root)
    for side in (1, -1):
        wing = common.prism([(-2.2, 0), (2.0, 0), (1.3, 20.0), (-1.1, 20.0)], 0.5)  # a planform in XZ, thick in Y
        w = common.mesh_object(f"{name}-wing{side}", wing, col, grey, root)
        w.rotation_euler = (math.radians(-90 * side), 0, 0)
        w.location = (2.0, 0, 2.0)
        for k, span in enumerate((5.5, 10.5)):
            nac = common.lathe([(0.0, -2.5), (0.6, -2.0), (0.65, 1.5), (0.4, 3.2), (0.0, 3.4)], 20)
            o = common.mesh_object(f"{name}-nacelle{side}{k}", nac, col, grey, root, smooth_angle=40)
            o.rotation_euler = (0, math.radians(90), 0)
            o.location = (3.8, side * span, 1.6)
            prop = bmesh.new()
            bmesh.ops.create_circle(prop, cap_ends=True, segments=32, radius=2.0)
            p = common.mesh_object(f"{name}-prop{side}{k}", prop, col,
                                   common.material(f"{name}-disc", (0.2, 0.2, 0.2), roughness=0.5, Alpha=0.25), root)
            p.rotation_euler = (0, math.radians(90), 0)
            p.location = (7.1, side * span, 1.6)
            p.data.materials[0].surface_render_method = "BLENDED"
    tail = common.prism([(-13.5, 2.0), (-9.5, 2.0), (-12.0, 9.0), (-14.2, 9.0)], 0.4)
    common.mesh_object(f"{name}-fin", tail, col, grey, root)
    for side in (1, -1):
        h = common.prism([(-13.8, 0), (-10.5, 0), (-11.3, 7.0), (-13.6, 7.0)], 0.3)
        o = common.mesh_object(f"{name}-tailplane{side}", h, col, grey, root)
        o.rotation_euler = (math.radians(-90 * side), 0, 0)
        o.location = (0, 0, 2.6)
    # the ramp down, the catch poles and loop, the line
    common.mesh_object(f"{name}-ramp", common.box((4.0, 3.0, 0.2), (-13.0, 0, -1.6)), col, dark, root)
    rig = bmesh.new()
    for side in (1, -1):
        common.beam((-12.5, side * 1.2, -1.4), (-23.0, side * 3.0, -7.0), 0.12, rig)
    common.beam((-23.0, 3.0, -7.0), (-23.0, -3.0, -7.0), 0.04, rig)
    common.mesh_object(f"{name}-rig", rig, col, common.material(f"{name}-pole", (0.7, 0.7, 0.68), roughness=0.4, metallic=0.6), root)
    return root


if __name__ == "__main__":
    col = common.collection("recovery")
    ocean(col)
    parachute(col, "main", 6.0)
    aircraft(col).location = (0, 30, 20)
