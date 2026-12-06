"""Pioneer 10 and 11 (1972-73, Jupiter, then Pioneer 11 on to Saturn): a hexagonal equipment compartment about 1.4 m
across, the 2.74 m high-gain dish over it, spinning about the dish's axis; two booms about 3 m long, 120 degrees apart,
each carrying two RTGs (finned cylinders); a third, longer boom (about 6.6 m) with the magnetometer (Wikipedia's
Pioneer 10 and Pioneer 11; NASA's NSSDCA pages) *(check the proportions)*.

`build(col, parent=None, name="p10")` returns the root at the compartment's bottom, +Z the spin axis through the dish.
`set_open(u)`: the booms folded up against the dish's rim, the magnetometer's telescoped in (0), or out (1).
"""
import math

import bmesh
import bpy

import common
import craft_models

MODEL = craft_models.PIONEER10_ON


def build(col, parent=None, name="p10"):
    if MODEL:                                             # (the user's model: craft_models.pioneer10)
        return craft_models.pioneer10(col, parent, name)
    gold = common.material(f"{name}-gold", (0.6, 0.5, 0.3), roughness=0.4, metallic=0.9)
    white = common.material(f"{name}-white", (0.88, 0.88, 0.86), roughness=0.5)
    frame = common.material(f"{name}-frame", (0.7, 0.7, 0.68), roughness=0.35, metallic=1.0)
    dark = common.material(f"{name}-dark", (0.12, 0.12, 0.12), roughness=0.4)
    root = common.empty(name, col, parent)
    common.mesh_object(f"{name}-bus", common.lathe([(0.0, 0.0), (0.71, 0.0), (0.71, 0.36), (0.0, 0.36)], 6), col, gold, root)
    common.mesh_object(f"{name}-dish", common.lathe([(0.0, 0.36), (0.6, 0.4), (1.37, 0.75), (1.37, 0.78), (0.0, 0.42)], 64), col, white, root,
                       smooth_angle=50)
    feed = bmesh.new()
    for k in range(3):
        a = 2 * math.pi * k / 3
        common.beam((1.2 * math.cos(a), 1.2 * math.sin(a), 0.72), (0.0, 0.0, 1.5), 0.015, feed)
    common.mesh_object(f"{name}-feed", feed, col, frame, root)
    common.mesh_object(f"{name}-feedhorn", common.lathe([(0.0, 1.45), (0.1, 1.45), (0.1, 1.7), (0.0, 1.7)], 16), col, white, root)
    for k in range(3):
        a = math.pi / 6 + 2 * math.pi * k / 3
        h = common.empty(f"{name}-boom{k}", col, root, (0.7 * math.cos(a), 0.7 * math.sin(a), 0.18))
        h.rotation_euler = (0, 0, a)
        long = k == 2
        b = bmesh.new()
        common.beam((0, 0, 0), (6.6 if long else 3.0, 0, 0), 0.02 if long else 0.03, b)
        common.mesh_object(f"{name}-boom{k}-rod", b, col, frame, h)
        if long:
            common.mesh_object(f"{name}-mag", common.lathe([(0.0, -0.1), (0.09, -0.1), (0.09, 0.1), (0.0, 0.1)], 16), col, white, h,
                               smooth_angle=40).location = (6.6, 0, 0)
        else:
            for j, x in enumerate((2.1, 2.8)):
                rtg = common.empty(f"{name}-rtg{k}-{j}", col, h, (x, 0, 0))
                common.mesh_object(f"{name}-rtg{k}-{j}-body", common.lathe([(0.0, -0.32), (0.18, -0.32), (0.18, 0.32), (0.0, 0.32)], 16), col,
                                   dark, rtg, smooth_angle=40).rotation_euler = (0, math.radians(90), 0)
                for f in range(6):
                    fa = 2 * math.pi * f / 6
                    fin = common.mesh_object(f"{name}-rtg{k}-{j}-fin{f}", common.box((0.6, 0.02, 0.14), (0, 0, 0.24)), col, dark, rtg)
                    fin.rotation_euler = (fa, 0, 0)
    set_open(0.0, name)
    return root


def set_open(u, name="p10"):
    if MODEL:
        craft_models.pioneer10_open(u, name)
        return
    for k in range(3):
        h = bpy.data.objects[f"{name}-boom{k}"]
        h.rotation_euler.y = math.radians(-80) * (1 - u)
        if k == 2:                                           # the magnetometer's boom telescopes out (it fits the shroud)
            h.scale = (0.15 + 0.85 * u, 1, 1)


def key_open(f, u, name="p10"):
    if MODEL:
        craft_models.pioneer10_open(u, name, f)
        return
    set_open(u, name)
    for k in range(3):
        bpy.data.objects[f"{name}-boom{k}"].keyframe_insert("rotation_euler", frame=f)
    bpy.data.objects[f"{name}-boom2"].keyframe_insert("scale", frame=f)


if __name__ == "__main__":
    build(common.collection("p10"))
