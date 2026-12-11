"""Launch Complex 39A with Mobile Launcher 1 as the user's model (Launch-Complex-39A/ in the private model repo, its render
copy built by make_craft_cache.py -- lc39), for Apollo's pad clips (apollo_pad.py, in place of lc39.py's stand-in):
`MODEL` (`LW_LC39_MODEL`, default on, with the Saturn V's model on).

The model's frame: its datum (z 0) our Saturn V's hold-down plane (the S-IC's base), the rocket's root (the Saturn V
model's z 0, `SV_Root`) ROCKET_Z below it; the hardstand's top, where the launcher's pedestals stand, GROUND below. x
east, y north, the tower on +Y. We lift it by GROUND so the hardstand is our z 0 (the rocket's root then at LIFT) and
turn it a quarter turn so its tower is on our -X, where the Saturn V model's position II faces (craft_models.S5_YAW)
and the stand-in's tower stood.

Moving parts:
- the swing arms `LC39_SwingArm_1..9` (AXIS_ANGLE about z, each to its own `open_deg`, clockwise to lie along the
  tower's face): the clips key empties `lc39-arm0..8` the way they keyed the stand-in's arms (rotation_euler z, -80
  degrees swung away); each arm follows its empty by a driver, scaled to its own swing;
- the hold-downs `LC39_HoldDown_1..4` (0 -> 32) and the tail service masts `LC39_TSM_*` (0 -> 62) at lift-off, and
  the four lowest arms (which the clips never key) swinging back with them (`release`).
"""
import math
import os

import bpy

import cape_surroundings
import craft_models

GROUND = 17.5                                  # the hardstand's top below the datum (spec.PAD_INTERFACE ground_depth)
ROCKET_Z = 6.256                               # the rocket's root below the datum
LIFT = GROUND - ROCKET_Z                       # the rocket's root above our ground
TURN = 90.0                                    # the model's +Y (its tower) onto our -X
STAND_ARM_DEG = 80.0                           # the clips' arms swung away (pegasus_pad, lc37.swing_arms)
MODEL = bool(os.environ.get("LW_LC39_MODEL", "1")) and craft_models.SATURN5_ON
REST = {}                                      # an arm's or mast's rest (degrees, AXIS_ANGLE) clear of a wider rocket
#                                                (nova.LC39_CLEAR_DEG, set by apollo_pad.py), its swing scaled from there
COLLIDERS = ("LC39_Terrain", "LC39_Hardstand", "LC39_LauncherBase", "LC39_Mounts", "LC39_UmbilicalTower")


def build(col):
    with bpy.data.libraries.load(str(craft_models.MODELS / "lc39" / "lc39_cache.blend"), link=False) as (src, dst):
        dst.objects = list(src.objects)
    for o in dst.objects:
        col.objects.link(o)
        o.animation_data_clear()
    root = bpy.data.objects["LC39_Root"]
    root.location = (0.0, 0.0, GROUND)
    root.rotation_euler = (0.0, 0.0, math.radians(TURN))
    cape_surroundings.add("LC39", root, GROUND)            # the Cape round it (LW_CAPE_SURR), the marsh 12.8 m down
    for k in range(9):
        a = bpy.data.objects[f"LC39_SwingArm_{k + 1}"]
        e = bpy.data.objects.new(f"lc39-arm{k}", None)
        col.objects.link(e)
        d = a.driver_add("rotation_axis_angle", 0).driver
        d.type = "SCRIPTED"
        v = d.variables.new()
        v.name = "r"
        v.type = "SINGLE_PROP"                          # (a TRANSFORMS variable read 0 on these empties)
        v.targets[0].id_type = "OBJECT"
        v.targets[0].id = e
        v.targets[0].data_path = "rotation_euler[2]"
        rest = REST.get(a.name, 0.0)
        d.expression = f"{math.radians(rest):.6f} + r * {(a.get('open_deg', -60.0) - rest) / -STAND_ARM_DEG:.5f}"
    for o in root.children_recursive:                   # (the masts held back from the start)
        if o.name in REST and not o.name.startswith("LC39_SwingArm_"):
            o.rotation_axis_angle[0] = math.radians(REST[o.name])
    bpy.context.view_layer.update()
    return LIFT


def arms():
    return [bpy.data.objects[f"lc39-arm{k}"] for k in range(9)]


def release(n, rel, fps=30):
    """At lift-off (`rel`, seconds): the hold-downs open, the tail service masts swing up, the four lowest arms swing
    back (as the clips' own arms do, over 0.9 s)."""
    holds = [bpy.data.objects[f"LC39_HoldDown_{k}"] for k in range(1, 5)]
    tsms = [o for o in bpy.data.objects if o.name.startswith("LC39_TSM_")]
    low = [bpy.data.objects[f"lc39-arm{k}"] for k in range(4)]
    for f in range(n + 1):
        t = f / fps
        x = max(0.0, min(1.0, (t - rel + 0.05) / 0.5))
        x = x * x * (3 - 2 * x)
        for o in holds + tsms:
            rest = REST.get(o.name, 0.0)
            o.rotation_axis_angle[0] = math.radians(rest + (o.get("open_deg", 0.0) - rest) * x)
            o.keyframe_insert("rotation_axis_angle", index=0, frame=f)
        u = max(0.0, min(1.0, (t - rel) / 0.9))
        for p in low:
            p.rotation_euler = (0, 0, -math.radians(STAND_ARM_DEG) * (u * u * (3 - 2 * u)))
            p.keyframe_insert("rotation_euler", frame=f)
