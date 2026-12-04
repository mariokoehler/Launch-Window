"""Mariner 10 (November 1973: Venus, then three passes of Mercury): an octagonal bus about 1.4 m across and 0.46 m
deep; two solar panels, each about 2.7 by 1 m, on opposite sides; a 1.4 m high-gain dish on a boom; a sunshade on
the Sun's side; the TV cameras' two telescopes on a scan platform; a long magnetometer boom and a low-gain
antenna's mast (Wikipedia's Mariner 10; NASA's NSSDCA and JPL pages) *(check the proportions and the folding)*.

`build(col, parent=None, name="m10")` returns the root at the bus's bottom, +Z through the bus (the mast's way).
`set_open(u)`: the panels and the booms folded up along +Z for the fairing (0) or out (1).

With `LW_MARINER10_MODEL` on (craft_models.py) it is the user's model (2026-12-04; `MODEL`): its root at the separation
plane, unfolded on the model's own timeline (craft_models.mariner10_open); alone, turned over so its cameras look
along -Z.
"""
import math

import bmesh
import bpy

import common
import craft_models

MODEL = craft_models.MARINER10_ON
BUS_R = 0.7
BUS_H = 0.46


def build(col, parent=None, name="m10"):
    if MODEL:
        return craft_models.mariner10(col, parent, name)
    bus_m = common.material(f"{name}-bus", (0.55, 0.5, 0.35), roughness=0.4, metallic=0.9)    # gold-ish blankets
    black = common.material(f"{name}-black", (0.05, 0.05, 0.06), roughness=0.4)
    cells = common.material(f"{name}-cells", (0.04, 0.06, 0.2), roughness=0.25, metallic=0.6)
    white = common.material(f"{name}-white", (0.86, 0.86, 0.84), roughness=0.5)
    frame = common.material(f"{name}-frame", (0.7, 0.7, 0.68), roughness=0.35, metallic=1.0)
    root = common.empty(name, col, parent)
    common.mesh_object(f"{name}-bus", common.lathe([(0.0, 0.0), (BUS_R, 0.0), (BUS_R, BUS_H), (0.0, BUS_H)], 8), col, bus_m, root)
    # the sunshade: a white sheet on the bus's -X side
    common.mesh_object(f"{name}-shade", common.box((0.05, 1.6, 0.8), (-BUS_R - 0.1, 0, BUS_H / 2)), col, white, root)
    # two panels, hinged at the bus's +Y and -Y faces, folded up along +Z
    for k, side in enumerate((1, -1)):
        h = common.empty(f"{name}-panel{k}", col, root, (0, side * BUS_R, BUS_H / 2))
        h.rotation_euler = (0, 0, 0 if side > 0 else math.pi)
        common.mesh_object(f"{name}-panel{k}-cells", common.box((0.97, 2.69, 0.03), (0, 0.15 + 1.345, 0)), col, cells, h)
        common.mesh_object(f"{name}-panel{k}-arm", common.box((0.06, 0.2, 0.06), (0, 0.1, 0)), col, frame, h)
    # the high-gain dish on its boom, at +X
    hg = common.empty(f"{name}-hga", col, root, (BUS_R, 0, BUS_H))
    b = bmesh.new()
    common.beam((0, 0, 0), (0.6, 0, 0.5), 0.03, b)
    common.mesh_object(f"{name}-hga-boom", b, col, frame, hg)
    dish = common.mesh_object(f"{name}-hga-dish", common.lathe([(0.0, 0.0), (0.35, 0.03), (0.69, 0.15), (0.69, 0.17), (0.0, 0.02)], 40),
                              col, white, hg, smooth_angle=50)
    dish.location = (0.6, 0, 0.5)
    dish.rotation_euler = (0, math.radians(60), 0)
    # the scan platform with the two telescopes, on the bottom
    for k, y in enumerate((-0.18, 0.18)):
        t = common.mesh_object(f"{name}-tv{k}", common.lathe([(0.0, 0.0), (0.1, 0.0), (0.1, 0.55), (0.0, 0.55)], 20), col, black, root,
                               smooth_angle=40)
        t.location = (0.25, y, -0.05)
        t.rotation_euler = (0, math.radians(180 - 25), 0)
    # the magnetometer boom and the low-gain mast, hinged on top, folded along +Z
    mb = common.empty(f"{name}-magboom", col, root, (-0.4, 0.4, BUS_H))
    b = bmesh.new()
    common.beam((0, 0, 0), (0, 0, 5.8), 0.02, b)
    common.mesh_object(f"{name}-magboom-rod", b, col, frame, mb)
    for z in (3.0, 5.8):
        common.mesh_object(f"{name}-mag{z:.0f}", common.lathe([(0.0, -0.08), (0.07, -0.08), (0.07, 0.08), (0.0, 0.08)], 16), col, white, mb,
                           smooth_angle=40).location = (0, 0, z)
    mast = bmesh.new()
    common.beam((0, 0, BUS_H), (0, 0, BUS_H + 2.85), 0.025, mast)
    common.mesh_object(f"{name}-mast", mast, col, frame, root)
    common.mesh_object(f"{name}-lga", common.lathe([(0.0, 0.0), (0.12, 0.0), (0.12, 0.2), (0.0, 0.2)], 16), col, white, root,
                       smooth_angle=40).location = (0, 0, BUS_H + 2.85)
    set_open(0.0, name)
    return root


def set_open(u, name="m10"):
    if MODEL:
        craft_models.mariner10_open(u, name)
        return
    for k in range(2):
        bpy.data.objects[f"{name}-panel{k}"].rotation_euler.x = math.radians(90) * (1 - u)        # folded up (0) to flat out (1)
    bpy.data.objects[f"{name}-magboom"].rotation_euler.x = math.radians(-100) * u                   # up (0) to out sideways (1)


def key_open(f, u, name="m10"):
    if MODEL:
        craft_models.mariner10_open(u, name, f)
        return
    set_open(u, name)
    for o in [bpy.data.objects[f"{name}-panel{k}"] for k in range(2)] + [bpy.data.objects[f"{name}-magboom"]]:
        o.keyframe_insert("rotation_euler", frame=f)


if __name__ == "__main__":
    build(common.collection("m10"))
