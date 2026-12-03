"""The Ranger Block II (Rangers 3-5, 1962): a hexagonal bus 1.5 m across with the electronics round it;
two solar panels hinged to the bus, folded up beside the tower for launch and opening flat to about
5.2 m across; a dish antenna 1.2 m across hinged under the bus; a truss tower above carrying the
lunar capsule (a balsa-cased sphere 0.65 m across on its braking motor) with an omni antenna on top
(Wikipedia's Ranger 3 and Ranger program; NASA's NSSDCA Ranger 3 page). About 3.1 m tall. Gold and
silver finishes; the panels' cells dark blue *(check the tower's and capsule's proportions)*.

`build(col, parent=None)` returns the root at the bus's underside, +Z up the tower. `panels()` lists the
panels' hinges (rotate about local Y: 0 folded up, `OPEN` flat); `dish()` the dish's hinge (0 stowed
flat under the bus, `DISH_OPEN` swung out); `capsule()` the capsule's root (for its separation).

`MODEL` (`craft_models.RANGER_ON`): the user's Ranger 3 model in place of our meshes (craft_models.ranger3), its frame
ours (its base plane our root's, the panels on +-X, the dish's yoke on +Y). `set_open` poses it too; `key` poses and keys
its parts one by one: the panels, the dish, the gamma-ray boom (`gamma`, telescoping out on -Y), the omni antenna
(`omni`, swung off the sphere's top) and the radar altimeter (`altimeter`).
"""
import math

import bmesh
import bpy

import common
import craft_models

BUS_R = 0.75
BUS_H = 0.42
OPEN = math.radians(90)
DISH_OPEN = math.radians(-115)
MODEL = craft_models.RANGER_ON


def build(col, parent=None, name="ranger"):
    gold = common.material(f"{name}-gold", (0.82, 0.62, 0.28), roughness=0.3, metallic=1.0)
    silver = common.material(f"{name}-silver", (0.78, 0.78, 0.76), roughness=0.25, metallic=1.0)
    white = common.material(f"{name}-white", (0.86, 0.86, 0.84), roughness=0.45)
    cells = common.material(f"{name}-cells", (0.04, 0.06, 0.2), roughness=0.3, metallic=0.5)
    dark = common.material(f"{name}-dark", (0.06, 0.06, 0.06), roughness=0.5)
    balsa = common.material(f"{name}-balsa", (0.72, 0.6, 0.42), roughness=0.8)
    root = common.empty(name, col, parent)
    # the bus: a hexagonal ring of boxes, gold on its faces
    bus = common.lathe([(0.0, 0.0), (BUS_R, 0.0), (BUS_R, BUS_H), (0.0, BUS_H)], 6)
    common.mesh_object(f"{name}-bus", bus, col, gold, root)
    common.mesh_object(f"{name}-bus-rim", common.lathe([(BUS_R + 0.01, BUS_H - 0.04), (BUS_R + 0.01, BUS_H)], 6), col, silver, root)
    # the tower: six legs from the bus's top tapering to a ring under the capsule
    tower = bmesh.new()
    top_z, top_r = 1.75, 0.28
    for k in range(6):
        a = 2 * math.pi * k / 6
        b = a + 2 * math.pi / 6
        common.beam((0.6 * math.cos(a), 0.6 * math.sin(a), BUS_H), (top_r * math.cos(a), top_r * math.sin(a), top_z), 0.025, tower)
        common.beam((0.6 * math.cos(a), 0.6 * math.sin(a), BUS_H), (top_r * math.cos(b), top_r * math.sin(b), top_z), 0.015, tower)
    common.mesh_object(f"{name}-tower", tower, col, silver, root)
    common.mesh_object(f"{name}-tower-ring", common.lathe([(top_r - 0.04, top_z), (top_r + 0.04, top_z), (top_r + 0.04, top_z + 0.06),
                                                          (top_r - 0.04, top_z + 0.06)], 24), col, silver, root)
    cap = common.empty(f"{name}-capsule", col, root, (0, 0, top_z + 0.06))
    common.mesh_object(f"{name}-retro", common.lathe([(0.0, 0.0), (0.22, 0.0), (0.26, 0.15), (0.26, 0.55), (0.0, 0.62)], 32), col, white,
                       cap, smooth_angle=40)
    b = bmesh.new()
    bmesh.ops.create_uvsphere(b, u_segments=32, v_segments=16, radius=0.33)
    s = common.mesh_object(f"{name}-sphere", b, col, balsa, cap, smooth_angle=60)
    s.location = (0, 0, 0.88)
    common.mesh_object(f"{name}-omni", common.lathe([(0.0, 1.18), (0.05, 1.18), (0.04, 1.32), (0.12, 1.32), (0.0, 1.4)], 16), col,
                       silver, cap, smooth_angle=40)
    # the solar panels: hinged at the bus's rim on +-X, folded up (0) or flat (OPEN)
    for side in (1, -1):
        h = common.empty(f"{name}-panel{side}", col, root, (side * (BUS_R - 0.02), 0, BUS_H))
        h.rotation_euler = (0, 0, 0 if side > 0 else math.pi)
        frame = common.box((0.04, 0.76, 1.95), (0.03, 0, 1.0))
        common.mesh_object(f"{name}-panel{side}-frame", frame, col, silver, h)
        common.mesh_object(f"{name}-panel{side}-cells", common.box((0.05, 0.72, 1.9), (0.035, 0, 1.0)), col, cells, h)
    # the dish: hinged at the bus's underside, stowed flat beneath it
    d = common.empty(f"{name}-dish", col, root, (0.0, BUS_R - 0.1, 0.0))
    dish = common.lathe([(0.0, -0.18), (0.25, -0.15), (0.45, -0.08), (0.6, 0.02), (0.58, 0.04), (0.0, -0.15)], 48)
    o = common.mesh_object(f"{name}-dish-bowl", dish, col, silver, d, smooth_angle=40)
    o.location = (0.0, -(BUS_R - 0.1), -0.05)
    common.mesh_object(f"{name}-dish-feed", common.lathe([(0.0, -0.15), (0.02, -0.15), (0.02, -0.45), (0.0, -0.45)], 8), col, dark, d).location = \
        (0.0, -(BUS_R - 0.1), 0.0)
    if MODEL:
        craft_models.ranger3(name)
    return root


def panels(name="ranger"):
    return [bpy.data.objects[f"{name}-panel{s}"] for s in (1, -1)]


def set_open(panel_u=1.0, dish_u=1.0, name="ranger"):
    """Panels and dish part way open (0 stowed, 1 deployed); the model's other parts with the dish."""
    for p in panels(name):
        p.rotation_euler.y = OPEN * panel_u
    bpy.data.objects[f"{name}-dish"].rotation_euler.x = DISH_OPEN * dish_u
    if MODEL:
        craft_models.ranger_set(name, panels=panel_u, dish=dish_u, gamma=dish_u, omni=dish_u, altimeter=dish_u)


def key(f, name="ranger", **deployed):
    """The model's parts (craft_models.R3_PARTS' groups) part way deployed (1) or stowed (0), keyed at frame `f`."""
    for o, path in craft_models.ranger_set(name, **deployed):
        o.keyframe_insert(path, frame=f)


def dish(name="ranger"):
    return bpy.data.objects[f"{name}-dish"]


def capsule(name="ranger"):
    return bpy.data.objects[f"{name}-capsule"]


if __name__ == "__main__":
    build(common.collection("ranger"))
