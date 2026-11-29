"""Lunokhod 1 (Luna 17, November 1970, the first rover on another world): a pressurized tub on eight wire-mesh
wheels, about 2.3 m long and 1.6 m wide; a round lid hinged at the back, solar cells on its inside, opened by
day; TV cameras at the front, a cone antenna, a helical high-gain antenna and rod antennas; the isotope heater
at the back (Wikipedia's Lunokhod 1; NASA's NSSDCA page) *(check the proportions)*.

`build(col, parent=None)` returns the root at the wheels' contact plane, +X forward, +Z up. `lid()` the lid's
hinge (rotate about local Y: 0 closed, `LID_OPEN` open); `wheels()` the wheels (spin about local Y).
"""
import math

import bmesh
import bpy

import common

WHEEL_R = 0.255
LID_OPEN = math.radians(-115)


def build(col, parent=None, name="lk"):
    tub = common.material(f"{name}-tub", (0.72, 0.72, 0.7), roughness=0.5, metallic=0.3)
    dark = common.material(f"{name}-dark", (0.06, 0.06, 0.06), roughness=0.5)
    cells = common.material(f"{name}-cells", (0.04, 0.06, 0.2), roughness=0.3, metallic=0.5)
    mesh = common.material(f"{name}-mesh", (0.6, 0.6, 0.58), roughness=0.4, metallic=1.0)
    white = common.material(f"{name}-white", (0.86, 0.86, 0.84), roughness=0.45)
    root = common.empty(name, col, parent)
    body = common.empty(f"{name}-body", col, root, (0, 0, WHEEL_R + 0.25))
    # the tub: wider at the top, its rim round
    prof = [(0.0, 0.0), (0.62, 0.0), (0.78, 0.55), (0.8, 0.6), (0.0, 0.6)]
    t = common.lathe(prof, 48)
    for v in t.verts:
        v.co.x *= 1.35                                       # longer than wide
    common.mesh_object(f"{name}-tub", t, col, tub, body, smooth_angle=40)
    # the lid, hinged at the back, its inside lined with cells
    hinge = common.empty(f"{name}-lid", col, body, (-0.8 * 1.35, 0, 0.6))
    lid = common.lathe([(0.0, 0.18), (0.6, 0.12), (0.82, 0.02), (0.82, 0.0), (0.0, 0.0)], 48)
    for v in lid.verts:
        v.co.x = v.co.x * 1.35 + 0.8 * 1.35
    common.mesh_object(f"{name}-lid-shell", lid, col, tub, hinge, smooth_angle=40)
    cl = common.lathe([(0.0, -0.005), (0.78, -0.005), (0.78, 0.0), (0.0, 0.0)], 48)
    for v in cl.verts:
        v.co.x = v.co.x * 1.35 + 0.8 * 1.35
    common.mesh_object(f"{name}-lid-cells", cl, col, cells, hinge, smooth_angle=40)
    # cameras at the front, the antennas
    for k, y in enumerate((-0.25, 0.25)):
        c = common.mesh_object(f"{name}-cam{k}", common.lathe([(0.0, 0.0), (0.06, 0.0), (0.06, 0.12), (0.0, 0.12)], 16), col, dark, body)
        c.location = (0.82 * 1.35, y, 0.4)
        c.rotation_euler = (0, math.radians(90), 0)
    cone = common.mesh_object(f"{name}-cone", common.lathe([(0.0, 0.0), (0.03, 0.0), (0.2, 0.35), (0.0, 0.33)], 24), col, white, body,
                              smooth_angle=40)
    cone.location = (0.3, 0.55, 0.6)
    helix = bmesh.new()
    pts = [(0.08 * math.cos(a * 0.6), 0.08 * math.sin(a * 0.6), 0.6 + 0.02 * a) for a in range(0, 30)]
    for p0, p1 in zip(pts, pts[1:]):
        common.beam(p0, p1, 0.008, helix)
    common.beam((0, 0, 0.6), (0, 0, 1.25), 0.01, helix)
    h = common.mesh_object(f"{name}-helix", helix, col, white, body)
    h.location = (0.35, -0.5, 0.0)
    rods = bmesh.new()
    common.beam((-0.6, 0.6, 0.6), (-0.6, 0.6, 1.5), 0.008, rods)
    common.beam((-0.6, -0.6, 0.6), (-0.6, -0.6, 1.4), 0.008, rods)
    common.mesh_object(f"{name}-rods", rods, col, white, body)
    common.mesh_object(f"{name}-heater", common.lathe([(0.0, 0.0), (0.12, 0.0), (0.12, 0.3), (0.0, 0.3)], 16), col, dark, body).location = \
        (-1.15, 0, 0.25)
    # eight wheels, four a side
    for k in range(8):
        side = 1 if k < 4 else -1
        x = -0.85 + 0.57 * (k % 4)
        w = common.empty(f"{name}-wheel{k}", col, root, (x, side * 0.8, WHEEL_R))
        wb = common.lathe([(0.0, -0.1), (WHEEL_R - 0.02, -0.1), (WHEEL_R, -0.06), (WHEEL_R, 0.06), (WHEEL_R - 0.02, 0.1), (0.0, 0.1)], 24)
        o = common.mesh_object(f"{name}-wheel{k}-rim", wb, col, mesh, w, smooth_angle=30)
        o.rotation_euler = (math.radians(90), 0, 0)
        for j in range(6):                                  # grousers: so a turning wheel shows it turns
            g = common.box((0.03, 0.2, 0.03), (WHEEL_R * math.cos(j * math.pi / 3), 0, WHEEL_R * math.sin(j * math.pi / 3)))
            common.mesh_object(f"{name}-wheel{k}-g{j}", g, col, dark, w)
    return root


def lid(name="lk"):
    return bpy.data.objects[f"{name}-lid"]


def wheels(name="lk"):
    return [bpy.data.objects[f"{name}-wheel{k}"] for k in range(8)]


if __name__ == "__main__":
    build(common.collection("lk"))
