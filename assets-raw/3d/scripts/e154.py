"""The OKB-MiG E-154 (the game's own Soviet X-15, design.md §1.2: as the user's art shows it, `assets-raw/blueprints/references/
mig-e-154-spaceplane.png`) and its carrier, drawn as a Tu-95 *(the carrier is a default: an era's Soviet bomber, the E-154
under its belly)*.
- The E-154: a silver fuselage about 15 m long with a long pointed nose (a pitot), the cockpit's canopy, sharply swept
  wings, a tall swept fin, small swept tailplanes, a ventral fin, a long fairing down each side, four rocket chambers in
  a square at the tail; wheeled landing gear.
- The Tu-95: a fuselage about 46 m long, swept wings (50 m span) with four turboprops (each two contra-rotating
  propellers, drawn as discs), the tall swept fin, the E-154 semi-recessed under its belly.

The names are the X-15's and the NB-52's (`x15`, `x15-gear`, `x15-ventral`, `x15-nozzle`; `b52`, `b52-pylon`,
`b52-engine...`), so x15_clips.py flies them as it does those: `e154(col, parent=None, name="x15")`, `tu95(col,
parent=None, name="b52")`.
"""
import math

import bmesh
import bpy

import common
import r7
import x15 as x15mod

_body = x15mod._body


def e154(col, parent=None, name="x15"):
    silver = common.material(f"{name}-silver", (0.66, 0.67, 0.68), roughness=0.4, metallic=0.4)      # (less: it mirrored the black of space)
    glass = common.material(f"{name}-glass", (0.05, 0.07, 0.09), roughness=0.1, metallic=0.5)
    red = common.material(f"{name}-red", (0.6, 0.06, 0.05), roughness=0.5)
    green = common.material(f"{name}-green", (0.25, 0.32, 0.22), roughness=0.6)
    nozzle = common.material(f"{name}-nozzle", (0.12, 0.09, 0.07), roughness=0.4, metallic=0.9)
    metal = common.material(f"{name}-metal", (0.5, 0.5, 0.5), roughness=0.3, metallic=1.0)
    root = common.empty(name, col, parent)
    fus = _body([(0.0, 8.6), (0.03, 7.6), (0.25, 6.4), (0.6, 4.0), (0.72, 2.0), (0.72, -5.8), (0.66, -6.6), (0.0, -6.7)])
    common.mesh_object(f"{name}-fuselage", fus, col, silver, root, smooth_angle=35)
    for side in (1, -1):
        fr = _body([(0.0, 2.0), (0.2, 1.2), (0.2, -5.6), (0.0, -6.2)], 16)
        common.mesh_object(f"{name}-fairing{side}", fr, col, silver, root, smooth_angle=35).location = (0, side * 0.7, 0.05)
    can = _body([(0.0, 5.0), (0.24, 4.4), (0.27, 3.4), (0.0, 2.6)], 16)
    common.mesh_object(f"{name}-canopy", can, col, glass, root, smooth_angle=35).location = (0, 0, 0.55)
    for side in (1, -1):
        w = [(1.2, 0.0), (-2.6, 0.0), (-4.2, 3.6), (-3.4, 3.6)]
        o = common.mesh_object(f"{name}-wing{side}", common.prism([(x, side * y) for x, y in w], 0.07), col, silver, root)
        o.location = (0, 0, -0.25)
        o.rotation_euler = (math.radians(-90), 0, 0)
        st = [(-4.6, 0.0), (-6.0, 0.0), (-6.9, 2.0), (-6.4, 2.0)]
        t = common.mesh_object(f"{name}-stab{side}", common.prism([(x, side * y) for x, y in st], 0.05), col, silver, root)
        t.location = (0, 0, -0.2)
        t.rotation_euler = (math.radians(-90), 0, 0)
        common.mesh_object(f"{name}-star{side}", common.box((0.4, 0.4, 0.02), (-2.6, side * 2.4, -0.2)), col, red, root)
    common.mesh_object(f"{name}-fin", common.prism([(-3.2, 0.6), (-6.4, 0.6), (-7.4, 3.6), (-6.4, 3.6)], 0.16), col, silver, root)
    common.mesh_object(f"{name}-fintip", common.prism([(-6.3, 3.3), (-7.3, 3.3), (-7.4, 3.6), (-6.4, 3.6)], 0.17), col, green, root)
    common.mesh_object(f"{name}-finstar", common.box((0.5, 0.18, 0.5), (-5.6, 0, 2.3)), col, red, root)
    v = common.empty(f"{name}-ventral", col, root)
    common.mesh_object(f"{name}-ventral-fin", common.prism([(-4.8, -0.6), (-5.6, -1.4), (-6.6, -1.4), (-6.4, -0.6)], 0.12), col, silver, v)
    for k, (dy, dz) in enumerate(((0.3, 0.3), (-0.3, 0.3), (0.3, -0.3), (-0.3, -0.3))):
        n = common.mesh_object(f"{name}-nozzle{k}" if k else f"{name}-nozzle", r7._chamber(0.26, 0.45), col, nozzle, root, smooth_angle=50)
        n.location = (-6.7, dy, dz)
        n.rotation_euler = (0, math.radians(90), 0)
    gear = common.empty(f"{name}-gear", col, root)
    g = bmesh.new()
    common.beam((3.6, 0, -0.6), (3.6, 0, -1.25), 0.06, g)
    for side in (1, -1):
        common.beam((-2.4, side * 1.4, -0.3), (-2.4, side * 1.6, -1.15), 0.07, g)
    common.mesh_object(f"{name}-gear-struts", g, col, metal, gear)
    for k, (x, y) in enumerate(((3.6, 0.0), (-2.4, 1.6), (-2.4, -1.6))):
        w = bmesh.new()
        bmesh.ops.create_cone(w, cap_ends=True, segments=16, radius1=0.28 if k else 0.2, radius2=0.28 if k else 0.2, depth=0.16)
        wo = common.mesh_object(f"{name}-wheel{k}", w, col, nozzle, gear)
        wo.location = (x, y, -1.3 + (0.08 if k == 0 else 0.0))
        wo.rotation_euler = (math.radians(90), 0, 0)
    return root


def tu95(col, parent=None, name="b52"):
    grey = common.material(f"{name}-skin", (0.7, 0.71, 0.72), roughness=0.35, metallic=0.75)
    dark = common.material(f"{name}-dark", (0.15, 0.15, 0.16), roughness=0.4)
    glass = common.material(f"{name}-glass", (0.05, 0.07, 0.09), roughness=0.1, metallic=0.5)
    prop = common.material(f"{name}-prop", (0.2, 0.2, 0.2), roughness=0.5)
    pb = next(n for n in prop.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    pb.inputs["Alpha"].default_value = 0.18                                     # a blur of blades
    try:
        prop.surface_render_method = "DITHERED"
    except (AttributeError, TypeError):
        pass
    root = common.empty(name, col, parent)
    fus = _body([(0.0, 23.0), (0.9, 22.0), (1.45, 18.5), (1.5, 13.0), (1.5, -14.0), (1.0, -20.0), (0.3, -23.0), (0.0, -23.2)])
    common.mesh_object(f"{name}-fuselage", fus, col, grey, root, smooth_angle=35)
    common.mesh_object(f"{name}-windows", common.box((1.6, 2.0, 0.5), (19.5, 0, 1.25)), col, glass, root)
    sweep = math.radians(35)
    for side in (1, -1):
        le = lambda y: 5.0 - y * math.tan(sweep)                   # noqa: E731
        span = 25.0
        pts = [(le(0), 0.0), (le(0) - 9.0, 0.0), (le(span) - 3.0, span), (le(span), span)]
        w = common.mesh_object(f"{name}-wing{side}", common.prism([(x, side * y) for x, y in pts], 0.4), col, grey, root)
        w.location = (0, 0, 0.3)
        w.rotation_euler = (math.radians(-90), 0, 0)
        for k, y in enumerate((7.0, 14.5)):
            x = le(y) + 1.0
            nac = _body([(0.0, 3.0), (0.55, 2.4), (0.7, 0.0), (0.6, -4.0), (0.0, -5.0)], 20)
            o = common.mesh_object(f"{name}-engine{side}-{k}", nac, col, grey, root, smooth_angle=35)
            o.location = (x, side * y, 0.2)
            for j, dx in enumerate((0.2, 0.0)):                    # two contra-rotating propellers, drawn as discs
                d = bmesh.new()
                bmesh.ops.create_cone(d, cap_ends=True, segments=32, radius1=2.8, radius2=2.8, depth=0.03)
                p = common.mesh_object(f"{name}-prop{side}-{k}-{j}", d, col, prop, root)
                p.location = (x + 3.2 + dx, side * y, 0.2)
                p.rotation_euler = (0, math.radians(90), 0)
        h = [(-17.0, 0.0), (-20.5, 0.0), (-22.5, 6.5), (-21.0, 6.5)]
        st = common.mesh_object(f"{name}-stab{side}", common.prism([(x, side * y) for x, y in h], 0.25), col, grey, root)
        st.location = (0, 0, 0.9)
        st.rotation_euler = (math.radians(-90), 0, 0)
    common.mesh_object(f"{name}-fin", common.prism([(-14.0, 1.3), (-20.0, 1.3), (-23.0, 9.5), (-20.0, 9.5)], 0.4), col, grey, root)
    pylon = common.empty(f"{name}-pylon", col, root, (0.0, 0.0, -0.9))    # the E-154 under the belly
    common.mesh_object(f"{name}-pylon-body", common.box((5.0, 0.6, 0.6), (0, 0, 0.6)), col, dark, pylon)
    gear = bmesh.new()
    for x in (8.0, -2.0):
        for dy in (-3.5, 3.5) if x < 0 else (-0.6, 0.6):
            common.beam((x, dy, -1.0), (x, dy, -2.9), 0.12, gear)
    common.mesh_object(f"{name}-gear", gear, col, dark, root)
    return root


if __name__ == "__main__":
    t = tu95(common.collection("tu95"))
    e154(common.collection("e154"), bpy.data.objects["b52-pylon"])
