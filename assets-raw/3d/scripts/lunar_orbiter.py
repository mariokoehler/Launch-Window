"""Lunar Orbiter (1966-67, five flights mapping the Moon for Apollo's landing sites): a truncated cone of
frame 1.65 m across at its base and 2.08 m tall, its photo system's pressurized shell inside the base with
the two lenses looking down; four solar panels folding out from the base (3.72 m across them, open); a
dish (0.92 m) on a boom one side and the low-gain antenna's long boom the other; the velocity-control
engine on top under a heat shield (Wikipedia's Lunar Orbiter program; NASA's NSSDCA pages). Thermal
blankets silver, the shell gold *(check the finishes)*.

With `LW_LO_MODEL` on (craft_models.py) these are the user's model (2026-12-04): its root at the separation plane.

`build(col, parent=None)` returns the root at the base's centre, +Z up through the engine. `set_open(u)`
folds (0, for the shroud: the panels up the sides, the booms down) or opens (1) its panels and booms.
"""
import math

import bmesh
import bpy

import common
import craft_models

MODEL = craft_models.LO_ON
BASE_R = 0.82
H = 2.08


def build(col, parent=None, name="lo"):
    if MODEL:
        root = craft_models.lunar_orbiter(col, parent, name)
        set_open(1.0, name)
        return root
    silver = common.material(f"{name}-silver", (0.75, 0.75, 0.73), roughness=0.35, metallic=0.9)
    gold = common.material(f"{name}-gold", (0.82, 0.62, 0.28), roughness=0.3, metallic=1.0)
    white = common.material(f"{name}-white", (0.86, 0.86, 0.84), roughness=0.45)
    cells = common.material(f"{name}-cells", (0.04, 0.06, 0.2), roughness=0.3, metallic=0.5)
    dark = common.material(f"{name}-dark", (0.05, 0.05, 0.05), roughness=0.4)
    root = common.empty(name, col, parent)
    frame = bmesh.new()
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        common.beam((BASE_R * math.cos(a), BASE_R * math.sin(a), 0.1), (0.3 * math.cos(a), 0.3 * math.sin(a), H - 0.35), 0.03, frame)
    common.mesh_object(f"{name}-frame", frame, col, silver, root)
    common.mesh_object(f"{name}-deck", common.lathe([(0.0, 0.0), (BASE_R, 0.0), (BASE_R, 0.12), (0.0, 0.12)], 32), col, silver, root,
                       smooth_angle=40)
    common.mesh_object(f"{name}-shell", common.lathe([(0.0, 0.12), (0.45, 0.12), (0.5, 0.4), (0.42, 0.95), (0.0, 1.05)], 32), col, gold, root,
                       smooth_angle=40)
    common.mesh_object(f"{name}-blanket", common.lathe([(0.62, 0.12), (0.32, H - 0.5), (0.28, H - 0.35)], 32), col, silver, root,
                       smooth_angle=30)
    for k, dx in enumerate((-0.12, 0.12)):          # the lenses, looking down
        o = common.mesh_object(f"{name}-lens{k}", common.lathe([(0.0, -0.06), (0.07, -0.06), (0.08, 0.0), (0.0, 0.0)], 20), col, dark, root,
                               smooth_angle=50)
        o.location = (dx, 0.2, 0.0)
    common.mesh_object(f"{name}-shield", common.lathe([(0.0, H - 0.35), (0.34, H - 0.35), (0.34, H - 0.3), (0.0, H - 0.3)], 32), col, white,
                       root, smooth_angle=40)
    common.mesh_object(f"{name}-engine", common.lathe([(0.0, H - 0.3), (0.08, H - 0.3), (0.16, H), (0.15, H), (0.0, H - 0.25)], 24), col,
                       dark, root, smooth_angle=50)
    for k in range(4):                               # the panels: hinged at the deck's rim
        a = k * math.pi / 2
        h = common.empty(f"{name}-panel{k}", col, root, (BASE_R * math.cos(a), BASE_R * math.sin(a), 0.06))
        h.rotation_euler = (0, 0, a)
        common.mesh_object(f"{name}-panel{k}-cells", common.box((1.05, 0.7, 0.03), (0.55, 0, 0)), col, cells, h)
    d = common.empty(f"{name}-dish-boom", col, root, (0.0, -BASE_R, 0.5))
    bm = bmesh.new()
    common.beam((0, 0, 0), (0, -1.3, 0), 0.02, bm)
    common.mesh_object(f"{name}-dish-arm", bm, col, silver, d)
    dish = common.mesh_object(f"{name}-dish", common.lathe([(0.0, 0.0), (0.2, 0.01), (0.46, 0.09), (0.44, 0.1), (0.0, 0.02)], 32), col,
                              white, d, smooth_angle=40)
    dish.location = (0, -1.3, 0)
    dish.rotation_euler = (math.radians(90), 0, 0)
    o = common.empty(f"{name}-omni-boom", col, root, (0.0, BASE_R, 0.5))
    bm = bmesh.new()
    common.beam((0, 0, 0), (0, 2.0, 0), 0.012, bm)
    common.mesh_object(f"{name}-omni-arm", bm, col, silver, o)
    set_open(1.0, name)
    return root


def set_open(u, name="lo"):
    """Folded (0: the panels up the sides, the booms down along them) or open (1)."""
    if MODEL:
        craft_models.lunar_orbiter_set(u, name)
        return
    for k in range(4):
        p = bpy.data.objects[f"{name}-panel{k}"]
        p.rotation_euler.y = -math.radians(90) * (1 - u)          # folded up against the frame
    bpy.data.objects[f"{name}-dish-boom"].rotation_euler.x = math.radians(-90) * (1 - u)
    bpy.data.objects[f"{name}-omni-boom"].rotation_euler.x = math.radians(90) * (1 - u)


def key_open(f, u, name="lo"):
    if MODEL:
        craft_models.lunar_orbiter_set(u, name, frame=f)
        return
    set_open(u, name)
    for k in range(4):
        bpy.data.objects[f"{name}-panel{k}"].keyframe_insert("rotation_euler", frame=f)
    for b in ("dish-boom", "omni-boom"):
        bpy.data.objects[f"{name}-{b}"].keyframe_insert("rotation_euler", frame=f)


if __name__ == "__main__":
    build(common.collection("lo"))
