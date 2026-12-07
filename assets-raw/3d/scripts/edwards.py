"""Edwards Air Force Base's Rogers Dry Lake, where the X-15 landed: a flat pale lakebed (its clay cracked faintly) with the
runways painted on it as dark lines, the desert's scrub round it and low brown hills on the horizon; a clear sky.
`build(col)` lays it out round the origin (the runway along X); `RUNWAY_Y` the painted runway's line. `kind="steppe"`: a Soviet
test airfield instead (the E-154's), a concrete runway on the green-brown steppe. `runway="concrete"`: Edwards' main runway
(04/22, 4.6 km of concrete, the NB-52's take-off) along the same line instead of the lakebed's painted one.

The runways read as moving under a rolling plane (user, 2026-12-07: a pale runway with pale paint looked like a plane
tipping back where it stood): dark concrete in 7.5 m panels with tar joints and a tyre-stained middle
(`concrete_material`), white edge lines, 36 m centre dashes every 60 m and threshold stripes (`runway_markings`); the
lakebed's black paint dashed as densely.
"""
import math
import random

import bmesh
import bpy
from mathutils import Matrix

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
    ramp.color_ramp.elements[0].color = (0.46, 0.42, 0.36, 1) if not steppe else (0.24, 0.25, 0.15, 1)
    ramp.color_ramp.elements[1].position = 0.65
    ramp.color_ramp.elements[1].color = (0.58, 0.54, 0.47, 1) if not steppe else (0.42, 0.38, 0.24, 1)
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
    out = mul.outputs["Result"]
    if not steppe:                       # (user, 2026-12-07: the clay read as one white sheet, a landing plane not moving
        # over it) blotches a few metres across and the big desiccation polygons' dark seams, seen from a landing's camera
        mid = nt.nodes.new("ShaderNodeTexNoise")
        mid.inputs["Scale"].default_value = 0.07
        mid.inputs["Detail"].default_value = 4.0
        nt.links.new(tc.outputs["Object"], mid.inputs["Vector"])
        blot = nt.nodes.new("ShaderNodeMapRange")
        blot.inputs["From Min"].default_value, blot.inputs["From Max"].default_value = 0.3, 0.7
        blot.inputs["To Min"].default_value, blot.inputs["To Max"].default_value = 0.72, 1.0
        nt.links.new(mid.outputs["Fac"], blot.inputs["Value"])
        poly = nt.nodes.new("ShaderNodeTexVoronoi")
        poly.feature = "DISTANCE_TO_EDGE"
        poly.inputs["Scale"].default_value = 0.11
        nt.links.new(tc.outputs["Object"], poly.inputs["Vector"])
        seam = nt.nodes.new("ShaderNodeMapRange")
        seam.inputs["From Min"].default_value, seam.inputs["From Max"].default_value = 0.0, 0.012
        seam.inputs["To Min"].default_value, seam.inputs["To Max"].default_value = 0.62, 1.0
        nt.links.new(poly.outputs["Distance"], seam.inputs["Value"])
        for fac in (blot, seam):
            mx = nt.nodes.new("ShaderNodeMix")
            mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"
            mx.inputs["Factor"].default_value = 1.0
            nt.links.new(out, mx.inputs["A"])
            nt.links.new(fac.outputs["Result"], mx.inputs["B"])
            out = mx.outputs["Result"]
    nt.links.new(out, bsdf.inputs["Base Color"])
    return m


CONCRETE = ((0.15, 0.145, 0.135), (0.11, 0.105, 0.1), (0.065, 0.062, 0.058))   # two panel shades, the tar in the joints
PANEL = 7.5                                    # (m) the slabs' joints, along and across
MAIN_RUNWAY = (4600.0, 91.0)                   # Edwards' 04/22: 15,000 ft by 300 ft


def concrete_material(name="runway-concrete", y0=RUNWAY_Y):
    """Dark concrete (the steppe's airfield, 2026-12-07: 0.5 read white) in PANEL slabs, each a shade of its own, the tar
    joints between them darker, blotched, the middle darkened by tyres and oil (along `y0`)."""
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = 0.95
    bsdf.inputs["Specular IOR Level"].default_value = 0.1
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset, brick.squash = 0.0, 1.0
    brick.inputs["Scale"].default_value = 1.0 / PANEL
    brick.inputs["Brick Width"].default_value = 1.0
    brick.inputs["Row Height"].default_value = 1.0
    brick.inputs["Mortar Size"].default_value = 0.02            # (15 cm of tar)
    brick.inputs["Mortar Smooth"].default_value = 0.2
    brick.inputs["Bias"].default_value = 0.0
    for k, c in zip(("Color1", "Color2", "Mortar"), CONCRETE):
        brick.inputs[k].default_value = (*c, 1.0)
    nt.links.new(tc.outputs["Object"], brick.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")                      # blotches: rain, rubber, patches
    nz.inputs["Scale"].default_value = 0.06
    nz.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    blot = nt.nodes.new("ShaderNodeMapRange")
    blot.inputs["From Min"].default_value, blot.inputs["From Max"].default_value = 0.35, 0.65
    blot.inputs["To Min"].default_value, blot.inputs["To Max"].default_value = 0.7, 1.15
    nt.links.new(nz.outputs["Fac"], blot.inputs["Value"])
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")                  # the tyre-stained middle
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    off = nt.nodes.new("ShaderNodeMath")
    off.operation = "SUBTRACT"
    nt.links.new(sep.outputs["Y"], off.inputs[0])
    off.inputs[1].default_value = y0
    ab = nt.nodes.new("ShaderNodeMath")
    ab.operation = "ABSOLUTE"
    nt.links.new(off.outputs[0], ab.inputs[0])
    band = nt.nodes.new("ShaderNodeMapRange")
    band.inputs["From Min"].default_value, band.inputs["From Max"].default_value = 4.0, 14.0
    band.inputs["To Min"].default_value, band.inputs["To Max"].default_value = 0.65, 1.0
    nt.links.new(ab.outputs[0], band.inputs["Value"])
    m1 = nt.nodes.new("ShaderNodeMix")
    m1.data_type, m1.blend_type = "RGBA", "MULTIPLY"
    m1.inputs["Factor"].default_value = 1.0
    nt.links.new(brick.outputs["Color"], m1.inputs["A"])
    nt.links.new(blot.outputs["Result"], m1.inputs["B"])
    m2 = nt.nodes.new("ShaderNodeMix")
    m2.data_type, m2.blend_type = "RGBA", "MULTIPLY"
    m2.inputs["Factor"].default_value = 1.0
    nt.links.new(m1.outputs["Result"], m2.inputs["A"])
    nt.links.new(band.outputs["Result"], m2.inputs["B"])
    nt.links.new(m2.outputs["Result"], bsdf.inputs["Base Color"])
    return m


def runway_markings(col, half_len, width, y0=RUNWAY_Y, z=0.03, dark=False, parent=None):
    """The paint, one object (`runway-marks`): both edge lines, the centre line's 36 m dashes every 60 m, eight threshold
    stripes at each end; white (`dark`: black, the lakebed's)."""
    paint = (common.material("runway-black", (0.05, 0.045, 0.04), roughness=1.0) if dark
             else common.material("runway-white", (0.85, 0.85, 0.83), roughness=0.9))
    bm = bmesh.new()

    def bar(sx, sy, cx, cy):
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((cx, cy, z)) @ Matrix.Diagonal((sx, sy, 0.02, 1.0)))

    for side in (-1, 1):
        bar(2 * half_len, 0.9, 0.0, y0 + side * (width / 2 - 1.5))           # the edge lines
    x = -half_len + 80.0
    while x + 36.0 < half_len - 80.0:                                        # the centre line
        bar(36.0, 0.9, x + 18.0, y0)
        x += 60.0
    stripes = 8
    gap = (width - 6.0) / (2 * stripes)
    for end in (-1, 1):                                                      # the thresholds
        for k in range(stripes):
            for side in (-1, 1):
                bar(45.0, 1.8, end * (half_len - 30.0), y0 + side * (3.0 + gap * (k + 0.5)))
    o = common.mesh_object("runway-marks", bm, col, paint)
    if parent is not None:
        o.parent = parent
        o.matrix_parent_inverse.identity()
    return o


def build(col, size=40000.0, seed=3, kind="lakebed", runway="lakebed"):
    steppe = kind == "steppe"
    plane = bpy.data.objects.new("lakebed", bpy.data.meshes.new("lakebed"))
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=4, y_segments=4, size=size / 2)
    bm.to_mesh(plane.data)
    bm.free()
    plane.data.materials.append(_lakebed_material(steppe))
    col.objects.link(plane)
    if steppe or runway == "concrete":                              # a concrete runway (the steppe's, or Edwards' main one)
        ln, wd = (9000.0, 60.0) if steppe else MAIN_RUNWAY
        common.mesh_object("runway-slab", common.box((ln, wd, 0.04), (0, RUNWAY_Y, 0.0)), col, concrete_material())
        runway_markings(col, ln / 2, wd)
    else:                                                           # the lakebed's runway, painted black on the clay
        runway_markings(col, 4500.0, 93.0, z=0.01, dark=True)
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
