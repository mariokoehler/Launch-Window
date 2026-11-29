"""The X-15 (1959-68) and its carrier, the NB-52 (Wikipedia's North American X-15, Boeing NB-52; NASA's X-15 pages)
*(check the proportions)*.
- The X-15: a black fuselage about 15.5 m long and 1.2 m across with its side fairings, the cockpit's canopy, short
  thin wings (6.8 m span), the wedge-shaped upper fin and the lower ventral fin (dropped before the landing), the
  XLR99 rocket's nozzle at the tail; for the landing a nose wheel and two skids at the tail.
- The NB-52: a fuselage about 48 m long, swept wings of 56 m span with eight engines in four pods, the tall fin, the
  pylon under the right wing between the body and the inboard pods where the X-15 hangs.

`x15(col, parent=None, name="x15")` returns the root at its centre of mass, +X forward, +Z up; `x15-ventral` (the lower
fin, to drop), `x15-nozzle` (its exit along -X), `x15-gear` (shown for the landing). `b52(col, parent=None, name="b52")`
returns the root at its centre, +X forward; `b52-pylon` the X-15's mount (an empty its root is placed on).
"""
import math

import bmesh
import bpy

import common
import r7


def _body(prof, segs=32):
    """A body of revolution along +X: `prof` (radius, x) pairs."""
    bm = common.lathe([(r, x) for r, x in prof], segs)
    for v in bm.verts:
        v.co = (v.co.z, v.co.x, v.co.y)
    return bm


def x15(col, parent=None, name="x15"):
    black = common.material(f"{name}-black", (0.03, 0.03, 0.035), roughness=0.45, metallic=0.3)
    glass = common.material(f"{name}-glass", (0.05, 0.07, 0.09), roughness=0.1, metallic=0.5)
    metal = common.material(f"{name}-metal", (0.5, 0.5, 0.5), roughness=0.3, metallic=1.0)
    nozzle = common.material(f"{name}-nozzle", (0.08, 0.06, 0.05), roughness=0.4, metallic=0.9)
    root = common.empty(name, col, parent)
    fus = _body([(0.0, 7.8), (0.25, 6.8), (0.55, 5.0), (0.62, 3.0), (0.62, -6.6), (0.5, -7.6), (0.0, -7.7)])
    common.mesh_object(f"{name}-fuselage", fus, col, black, root, smooth_angle=35)
    for side in (1, -1):                                          # the side fairings (propellant lines)
        fr = _body([(0.0, 4.2), (0.22, 3.4), (0.22, -6.0), (0.0, -6.6)], 16)
        o = common.mesh_object(f"{name}-fairing{side}", fr, col, black, root, smooth_angle=35)
        o.location = (0, side * 0.62, 0.0)
    can = _body([(0.0, 5.6), (0.22, 5.0), (0.25, 4.0), (0.0, 3.4)], 16)
    c = common.mesh_object(f"{name}-canopy", can, col, glass, root, smooth_angle=35)
    c.location = (0, 0, 0.5)
    wing = [(-1.0, 0.0), (1.4, 0.0), (-1.6, 3.4), (-2.6, 3.4)]
    for side in (1, -1):
        pts = [(x, side * y) for x, y in wing]
        w = common.mesh_object(f"{name}-wing{side}", common.prism(pts, 0.08), col, black, root)     # (prism: the XZ plane;
        w.location = (0, 0, -0.15)                                                                  # turned flat)
        w.rotation_euler = (math.radians(-90), 0, 0)
        h = [(-5.6, 0.0), (-4.8, 0.0), (-6.6, 2.0), (-7.3, 2.0)]
        pts = [(x, side * y) for x, y in h]
        t = common.mesh_object(f"{name}-stab{side}", common.prism(pts, 0.06), col, black, root)
        t.rotation_euler = (math.radians(-90 - 15 * side), 0, 0)     # flat, with its anhedral
    common.mesh_object(f"{name}-fin", common.prism([(-4.6, 0.5), (-7.6, 0.5), (-7.7, 2.5), (-6.4, 2.5)], 0.3), col, black, root)
    v = common.empty(f"{name}-ventral", col, root)
    common.mesh_object(f"{name}-ventral-fin", common.prism([(-4.6, -0.5), (-6.4, -2.1), (-7.7, -2.1), (-7.6, -0.5)], 0.3), col, black, v)
    n = common.mesh_object(f"{name}-nozzle", r7._chamber(0.45, 0.6), col, nozzle, root, smooth_angle=50)
    n.location = (-7.7, 0, 0)
    n.rotation_euler = (0, math.radians(90), 0)                  # its exit along -X
    gear = common.empty(f"{name}-gear", col, root)
    g = bmesh.new()
    common.beam((4.5, 0, -0.5), (4.5, 0, -1.0), 0.06, g)
    for side in (1, -1):
        common.beam((-5.0, side * 0.6, -0.5), (-5.6, side * 0.9, -1.0), 0.05, g)
    common.mesh_object(f"{name}-gear-struts", g, col, metal, gear)
    for side in (1, -1):
        common.mesh_object(f"{name}-skid{side}", common.box((0.9, 0.12, 0.05), (-5.6, side * 0.9, -1.02)), col, metal, gear)
    w = bmesh.new()
    bmesh.ops.create_cone(w, cap_ends=True, segments=16, radius1=0.22, radius2=0.22, depth=0.12)
    wo = common.mesh_object(f"{name}-noseweel", w, col, metal, gear)
    wo.location = (4.5, 0, -1.05)
    wo.rotation_euler = (math.radians(90), 0, 0)
    return root


def b52(col, parent=None, name="b52"):
    grey = common.material(f"{name}-skin", (0.62, 0.63, 0.64), roughness=0.35, metallic=0.7)
    dark = common.material(f"{name}-dark", (0.15, 0.15, 0.16), roughness=0.4)
    glass = common.material(f"{name}-glass", (0.05, 0.07, 0.09), roughness=0.1, metallic=0.5)
    root = common.empty(name, col, parent)
    fus = _body([(0.0, 24.0), (1.0, 22.5), (1.6, 19.0), (1.7, 14.0), (1.7, -14.0), (1.2, -20.0), (0.4, -23.5), (0.0, -24.0)])
    common.mesh_object(f"{name}-fuselage", fus, col, grey, root, smooth_angle=35)
    win = common.mesh_object(f"{name}-windows", common.box((1.4, 2.4, 0.4), (20.5, 0, 1.35)), col, glass, root)
    sweep = math.radians(35)
    for side in (1, -1):
        root_c, tip_c, span = 11.0, 3.5, 28.0
        le = lambda y: 6.0 - y * math.tan(sweep)                   # noqa: E731
        pts = [(le(0), 0.0), (le(0) - root_c, 0.0), (le(span) - tip_c, span), (le(span), span)]
        pts = [(x, side * y) for x, y in pts]
        w = common.mesh_object(f"{name}-wing{side}", common.prism(pts, 0.45), col, grey, root)
        w.location = (0, 0, 1.4)
        w.rotation_euler = (math.radians(-90), 0, 0)
        for k, y in enumerate((8.5, 18.0)):                        # two pods a side, two engines each
            x = le(y) + 1.5
            for j, dy in enumerate((-0.6, 0.6)):
                pod = _body([(0.0, 2.5), (0.55, 2.0), (0.55, -2.2), (0.4, -2.6), (0.0, -2.6)], 20)
                o = common.mesh_object(f"{name}-engine{side}-{k}-{j}", pod, col, grey, root, smooth_angle=35)
                o.location = (x, side * (y + dy), 0.1)
            pyl = common.mesh_object(f"{name}-strut{side}-{k}", common.box((3.0, 0.2, 1.1), (x - 0.5, side * y, 0.8)), col, grey, root)
        tip = common.mesh_object(f"{name}-outrigger{side}", common.box((0.6, 0.3, 1.2), (le(25.5) - 2.0, side * 25.5, 0.6)), col, dark, root)
        h = [(-18.5, 0.0), (-22.0, 0.0), (-24.5, 7.0), (-23.0, 7.0)]
        pts = [(x, side * y) for x, y in h]
        st = common.mesh_object(f"{name}-stab{side}", common.prism(pts, 0.25), col, grey, root)
        st.location = (0, 0, 1.2)
        st.rotation_euler = (math.radians(-90), 0, 0)
    common.mesh_object(f"{name}-fin", common.prism([(-15.0, 1.5), (-22.5, 1.5), (-24.5, 12.0), (-20.5, 12.0)], 0.4), col, grey, root)
    # the pylon under the right wing, between the body and the inboard pods
    pylon = common.empty(f"{name}-pylon", col, root, (-1.5, -5.0, -0.6))
    common.mesh_object(f"{name}-pylon-body", common.box((4.0, 0.4, 1.4), (0, 0, 1.3)), col, dark, pylon)
    gear = bmesh.new()
    for x in (8.0, -6.0):
        for dy in (-0.8, 0.8):
            common.beam((x, dy, -1.2), (x, dy, -2.4), 0.12, gear)
    common.mesh_object(f"{name}-gear", gear, col, dark, root)
    return root


if __name__ == "__main__":
    b = b52(common.collection("b52"))
    x15(common.collection("x15"), bpy.data.objects["b52-pylon"])
