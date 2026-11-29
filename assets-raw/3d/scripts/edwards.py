"""Edwards Air Force Base's Rogers Dry Lake, where the X-15 landed: a flat pale lakebed (its clay cracked faintly) with the
runways painted on it as dark lines, the desert's scrub round it and low brown hills on the horizon; a clear sky.
`build(col)` lays it out round the origin (the runway along X); `RUNWAY_Y` the painted runway's line. `kind="steppe"`: a Soviet
test airfield instead (the E-154's), a concrete runway on the green-brown steppe.
"""
import math
import random

import bmesh
import bpy

import common

RUNWAY_Y = 0.0


def _lakebed_material(steppe=False):
    m = bpy.data.materials.new("lakebed")
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = 1.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 0.004
    nz.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[0].color = (0.5, 0.46, 0.4, 1) if not steppe else (0.24, 0.25, 0.15, 1)
    ramp.color_ramp.elements[1].position = 0.65
    ramp.color_ramp.elements[1].color = (0.62, 0.58, 0.51, 1) if not steppe else (0.42, 0.38, 0.24, 1)
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    vor = nt.nodes.new("ShaderNodeTexVoronoi")                    # the clay's faint cracks
    vor.feature = "DISTANCE_TO_EDGE"
    vor.inputs["Scale"].default_value = 1.5
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    crack = nt.nodes.new("ShaderNodeMapRange")
    crack.inputs["From Min"].default_value = 0.0
    crack.inputs["From Max"].default_value = 0.03
    crack.inputs["To Min"].default_value = 0.8 if not steppe else 1.0
    crack.inputs["To Max"].default_value = 1.0
    nt.links.new(vor.outputs["Distance"], crack.inputs["Value"])
    mul = nt.nodes.new("ShaderNodeMix")
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 1.0
    nt.links.new(ramp.outputs["Color"], mul.inputs["A"])
    nt.links.new(crack.outputs["Result"], mul.inputs["B"])
    nt.links.new(mul.outputs["Result"], bsdf.inputs["Base Color"])
    return m


def build(col, size=40000.0, seed=3, kind="lakebed"):
    steppe = kind == "steppe"
    plane = bpy.data.objects.new("lakebed", bpy.data.meshes.new("lakebed"))
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=4, y_segments=4, size=size / 2)
    bm.to_mesh(plane.data)
    bm.free()
    plane.data.materials.append(_lakebed_material(steppe))
    col.objects.link(plane)
    paint = common.material("runway-paint", (0.12, 0.1, 0.08), roughness=1.0)
    if steppe:                                                     # a concrete runway, its centre line painted
        concrete = common.material("runway-concrete", (0.5, 0.5, 0.48), roughness=0.9)
        common.mesh_object("runway-slab", common.box((9000.0, 60.0, 0.04), (0, RUNWAY_Y, 0.0)), col, concrete)
        paint = common.material("runway-white", (0.8, 0.8, 0.78), roughness=0.9)
    for dy in (() if steppe else (-45.0, 45.0)):                                       # the runway's edge lines, painted on the clay
        common.mesh_object(f"runway-line{dy:+.0f}", common.box((9000.0, 1.2, 0.02), (0, RUNWAY_Y + dy, 0.01)), col, paint)
    for k in range(40):                                            # the centre line, dashed
        common.mesh_object(f"runway-dash{k}", common.box((25.0, 0.8, 0.02), (-4000.0 + k * 200.0, RUNWAY_Y, 0.01)), col, paint)
    # low hills round the horizon
    hills = common.material("hills", (0.42, 0.33, 0.24) if not steppe else (0.3, 0.3, 0.2), roughness=1.0)
    rnd = random.Random(seed)
    hb = bmesh.new()
    ring = []
    n = 96
    for k in range(n):
        a = 2 * math.pi * k / n
        r = 14000.0
        h = (250.0 + 450.0 * max(0.0, math.sin(3 * a + 1.0)) * rnd.uniform(0.6, 1.0) + rnd.uniform(0, 120)) * (0.3 if steppe else 1.0)
        ring.append((hb.verts.new((r * math.cos(a), r * math.sin(a), -5.0)), hb.verts.new((r * 1.08 * math.cos(a), r * 1.08 * math.sin(a), h))))
    for k in range(n):
        a0, b0 = ring[k]
        a1, b1 = ring[(k + 1) % n]
        hb.faces.new((a0, a1, b1, b0))
    o = common.mesh_object("hills", hb, col, hills)
    for p in o.data.polygons:
        p.use_smooth = True
    return plane


if __name__ == "__main__":
    build(common.collection("edwards"))
