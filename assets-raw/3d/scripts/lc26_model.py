"""Launch Complex 26 as the user's model (Launch-Complex-26/ in the private model repo, its render copy built by
make_craft_cache.py -- lc26), for the Juno I's and the Juno II's pad clips (style_tests.build_scene, in place of pad.py's
pad) and the Mercury-Redstone's (atlas_pad.py's "redstone" kind, in place of lc12.py's stand-in): `MODEL`
(`LW_LC26_MODEL`, default on, with that rocket's own model on).

The model's frame: the rocket's axis at the origin, its z 0 the launcher table's support pads where each rocket's z 0
(its base) rests, the slab GROUND below; the gantry parks along local +Y. We lift it by GROUND so the slab is at our z 0.
Each rocket stands turned ROCKET_YAW in it (its plugs, its tail coupling between two fins). The clips keep their
rocket's own turn (the Juno's -21 degrees, the Redstone's 0), so the pad turns round the rocket instead, by
(the rocket's turn - its ROCKET_YAW) plus the quarter turn that best keeps the gantry where the clip's old pad parked
its own (`gantry_deg`): a whole quarter turn keeps the fins and the tail coupling between them.

Moving parts the clips key (`release`): at lift-off the booster's cable mast falls sideways and the tail coupling drops
(their `open_deg`) over the rocket's first 1.2 m; the Mercury-Redstone's capsule mast falls with them. The gantry stays
parked (doors open, its inserts, hatch cover and escape deflector hidden: the README's rules before it rolls).
"""
import math
import os

import bpy
from mathutils import Matrix, Vector

import cape_surroundings
import craft_models

GROUND = 1.60                                  # the slab below the support pads
ROCKET_YAW = {"JI": 180.0, "J2": 195.0, "MR": 180.0}
TAIL = {"JI": (0.94, 0.60, 225.0), "J2": (1.38, 1.00, 210.0), "MR": (0.94, 0.60, 225.0)}   # (r, z, phi) the coupling
ON = bool(os.environ.get("LW_LC26_MODEL", "1"))
COLLIDERS = ("LC26_Terrain", "LC26_Launcher", "LC26_Deflector")


def model_for(key):
    """Whether the pad's model goes under this rocket (its own model on)."""
    return ON and {"JI": craft_models.JUNO1_ON, "J2": craft_models.JUNO2_ON, "MR": craft_models.MERCURY_ON}[key]


def build(col, key, rocket_deg, gantry_deg):
    """The pad under rocket `key` (JI, J2, MR) standing turned `rocket_deg` in our frame, the gantry parked as near
    `gantry_deg` (its bearing from the rocket) as a quarter turn allows. Returns the support pads' height (GROUND) and
    the pad's world matrix."""
    with bpy.data.libraries.load(str(craft_models.MODELS / "lc26" / "lc26_cache.blend"), link=False) as (src, dst):
        dst.objects = list(src.objects)
    for o in dst.objects:
        col.objects.link(o)
        o.animation_data_clear()
    base = rocket_deg - ROCKET_YAW[key]
    k = min(range(4), key=lambda k: abs(((base + 90 * k + 90.0) - gantry_deg + 180.0) % 360.0 - 180.0))
    root = bpy.data.objects["LC26_Root"]
    root.location = (0.0, 0.0, GROUND)
    root.rotation_euler = (0.0, 0.0, math.radians(base + 90 * k))
    for n, o in [(o.name, o) for o in dst.objects]:
        show = None
        if n.startswith(("LC26_Plug_", "LC26_Tail_")):
            show = n.endswith("_" + key)
        elif n == "LC26_CapsuleMast":
            show = key == "MR"
        elif n in ("LC26_Inserts_Redstone", "LC26_HatchCover", "LC26_EscDeflector"):
            show = False
        elif n.startswith("LC26_RoomDoor_"):
            o.rotation_axis_angle[0] = math.radians(o.get("open_deg", 100.0))
        if show is not None:
            o.hide_render = o.hide_viewport = not show
    cape_surroundings.add("LC26", root, GROUND)            # the Cape round it (LW_CAPE_SURR), turning with the pad
    bpy.context.view_layer.update()
    return GROUND, root.matrix_world.copy()


def coupling(key):
    """The tail coupling's end on the rocket (world): where pad.lox_service's hose plugs in."""
    r, z, phi = TAIL[key]
    p = math.radians(phi)
    return bpy.data.objects["LC26_Root"].matrix_world @ Vector((r * math.cos(p), r * math.sin(p), z))


def lamps():
    """The night scene's lamps: the model's floodlight poles' heads (pad.py's four, where its poles stood, when the
    model doesn't say)."""
    return [(24 * math.cos(a), 24 * math.sin(a), 14.3) for a in (-0.4, 0.9, 2.75, 3.4)]


def release(n, rise, fps=30):
    """The masts and the tail coupling dropping over the rocket's first 1.2 m: `rise(f)` its height above its rest (m)."""
    parts = [o for o in bpy.data.objects if o.name in ("LC26_CableMast", "LC26_CapsuleMast")
             or o.name.startswith("LC26_Tail_")]
    for f in range(n + 1):
        u = max(0.0, min(1.0, rise(f) / 1.2))
        u = u * u * (3 - 2 * u)
        for o in parts:
            o.rotation_axis_angle[0] = math.radians(o.get("open_deg", 0.0)) * u
            o.keyframe_insert("rotation_axis_angle", index=0, frame=f)
