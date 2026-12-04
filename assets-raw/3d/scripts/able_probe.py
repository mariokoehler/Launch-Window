"""The Able lunar probe (Pioneer 0, 1 and 2, 1958): a short cylinder with a squat truncated cone on each side,
74 cm across and 76 cm from end to end, a solid retro motor (to brake into lunar orbit) protruding from
one end and eight small vernier rockets round the other; spin-stabilized; painted in light and dark
stripes for its temperature (Wikipedia's Pioneer 1 and Pioneer 2; NASA's NSSDCA pages) *(check the
stripes)*.

`build(col, parent=None, name="p2")` returns the root at the retro's end, +Z through the probe.
With `LW_PIONEER2_MODEL` on (craft_models.py) it is the user's Pioneer 2 model (2026-12-04), its root at the attach plane.
"""
import math

import bmesh
import bpy

import common
import craft_models

MODEL = craft_models.PIONEER2_ON
R = 0.37
H = 0.76


def _striped(name):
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
    ang = nt.nodes.new("ShaderNodeMath")
    ang.operation = "ARCTAN2"
    nt.links.new(sep.outputs["Y"], ang.inputs[0])
    nt.links.new(sep.outputs["X"], ang.inputs[1])
    wave = nt.nodes.new("ShaderNodeMath")
    wave.operation = "SINE"
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = 8.0                    # eight stripes round it
    nt.links.new(ang.outputs[0], mul.inputs[0])
    nt.links.new(mul.outputs[0], wave.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    ramp.color_ramp.elements[0].color = (0.08, 0.08, 0.08, 1)
    ramp.color_ramp.elements[1].position = 0.5
    ramp.color_ramp.elements[1].color = (0.82, 0.82, 0.8, 1)
    rng = nt.nodes.new("ShaderNodeMapRange")
    nt.links.new(wave.outputs[0], rng.inputs["Value"])
    rng.inputs["From Min"].default_value = -1.0
    nt.links.new(rng.outputs[0], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.4
    bsdf.inputs["Metallic"].default_value = 0.3
    mat.diffuse_color = (0.5, 0.5, 0.5, 1)
    return mat


def build(col, parent=None, name="p2"):
    if MODEL:
        return craft_models.pioneer2(col, parent, name)
    skin = _striped(f"{name}-skin")
    metal = common.material(f"{name}-metal", (0.7, 0.7, 0.68), roughness=0.3, metallic=1.0)
    dark = common.material(f"{name}-nozzle", (0.08, 0.06, 0.05), roughness=0.4, metallic=0.9)
    root = common.empty(name, col, parent)
    body = common.lathe([(0.0, 0.12), (0.2, 0.12), (R, 0.32), (R, 0.56), (0.2, 0.76), (0.0, 0.76)], 96)
    common.mesh_object(f"{name}-body", body, col, skin, root, smooth_angle=40)    # round, the cones' edges kept
    common.mesh_object(f"{name}-retro", common.lathe([(0.0, 0.0), (0.1, 0.0), (0.13, 0.08), (0.13, 0.16), (0.0, 0.16)], 24), col, metal, root,
                       smooth_angle=40)
    nz = common.lathe([(0.0, 0.02), (0.04, 0.02), (0.07, -0.08), (0.06, -0.08), (0.0, -0.01)], 16)
    common.mesh_object(f"{name}-retro-nozzle", nz, col, dark, root, smooth_angle=50)
    for k in range(8):
        a = 2 * math.pi * k / 8 + math.pi / 8
        v = common.lathe([(0.0, 0.0), (0.025, 0.0), (0.025, 0.08), (0.0, 0.08)], 10)
        o = common.mesh_object(f"{name}-vernier{k}", v, col, metal, root)
        o.location = (0.21 * math.cos(a), 0.21 * math.sin(a), 0.76)
    ant = bmesh.new()
    common.beam((0, 0, 0.76), (0, 0, 1.1), 0.008, ant)
    common.mesh_object(f"{name}-antenna", ant, col, metal, root)
    return root


if __name__ == "__main__":
    build(common.collection("p2"))
