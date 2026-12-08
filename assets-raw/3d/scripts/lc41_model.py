"""Launch Complex 41 as the user's model (Launch-Complex-41/ in the private model repo, its render copy built by
make_craft_cache.py -- lc41), for the Titan III's pad clips (atlas_pad.py's "titan" kind: the Titan IIIE-Centaur and the
Titan IIIC with the Transtage or a Gemini stack on top) in place of lc12.py's stand-in: lc41.py hands it to atlas_fx.PAD
when `MODEL` (`LW_LC41_MODEL`, default on, with that Titan's model on).

The model's frame: its datum (z 0) the solids' aft skirts' base, the Titan's root (its core's exits, the models' z 0)
ROCKET_Z below it; the grade GROUND below the datum (the pad is raised on its fill). +X north (the service tower parks
there), +Y west (the umbilical tower), the solids on +-X. We lift it by GROUND so the grade is our z 0 (the rocket's root
then at LIFT) and turn it as the Titan models are turned (craft_models.TC_YAW: their solids, on their +-X, onto our +-Y),
so the solids stand on their stands and the booms reach the core where the model's fit put them.

The clips' pad (`build`): the platforms drawn back into the tower (the README: retracted before lift-off) and the Gemini
white room hidden, the service tower parked; the IIIE's Centaur frame and boom and the 1975 sign shown with the Centaur.
At lift-off (`release`): the umbilical booms swing open and the supports drop, both done before the rocket rises.
"""
import math
import os

import bpy
from mathutils import Vector

import atlas
import cape_surroundings
import craft_models

GROUND = 9.75                                  # the grade below the datum (spec.PAD_INTERFACE ground_depth)
ROCKET_Z = 1.85                                # the Titan's root below the datum
LIFT = GROUND - ROCKET_Z                       # the rocket's root above our ground
TURN = math.degrees(craft_models.TC_YAW)       # as the Titan models: their +-X (the solids) onto our +-Y
CENTAUR = atlas.TOP == "centaur"
MODEL = bool(os.environ.get("LW_LC41_MODEL", "1")) and atlas.KIND == "titan" and \
    (craft_models.TITAN3E_ON if CENTAUR else craft_models.TITAN3C_ON)
PLATFORMS = {"L6": 6.17, "L8": 6.17, "L9": 5.47, "L10": 5.62, "L11": 5.62, "L13": 5.62}   # their travel back into the slot
COLLIDERS = ("LC41_Terrain", "LC41_Transporter", "LC41_FlameDuct", "LC41_UmbilicalTower")


def build(col):
    with bpy.data.libraries.load(str(craft_models.MODELS / "lc41" / "lc41_cache.blend"), link=False) as (src, dst):
        dst.objects = list(src.objects)
    for o in dst.objects:
        col.objects.link(o)
        o.animation_data_clear()
    root = bpy.data.objects["LC41_Root"]
    root.location = (0.0, 0.0, GROUND)
    root.rotation_euler = (0.0, 0.0, math.radians(TURN))
    for k, travel in PLATFORMS.items():                     # drawn back into the tower (+Y, the slot)
        p = bpy.data.objects[f"LC41_Platform_{k}"]
        p.location = p.location + Vector((0.0, travel, 0.0))
    for n in ("LC41_CentaurFrame", "LC41_CentaurBoom", "LC41_Sign1975"):
        o = bpy.data.objects[n]
        o.hide_render = o.hide_viewport = not CENTAUR
    w = bpy.data.objects["LC41_GeminiWhiteRoom"]
    w.hide_render = w.hide_viewport = True
    cape_surroundings.add("LC41", root, GROUND)            # the Cape round it (LW_CAPE_SURR), turning with the pad
    bpy.context.view_layer.update()
    return LIFT


def release(n, rel, fps=30):
    """The booms swing fully open over the half second before lift-off (`rel`, seconds), the supports drop over the
    0.3 s before it."""
    booms = [o for o in bpy.data.objects if o.name.startswith("LC41_UmbBoom_")]
    if CENTAUR:
        booms.append(bpy.data.objects["LC41_CentaurBoom"])
    supports = [bpy.data.objects[n] for n in ("LC41_CoreSupport", "LC41_SolidSupport_1", "LC41_SolidSupport_2")]
    rest = {o.name: o.location.z for o in supports}
    for f in range(n + 1):
        t = f / fps
        u = max(0.0, min(1.0, (t - (rel - 0.55)) / 0.5))
        u = u * u * (3 - 2 * u)
        for o in booms:
            o.rotation_axis_angle[0] = math.radians(o.get("open_deg", 95.0)) * u
            o.keyframe_insert("rotation_axis_angle", index=0, frame=f)
        d = max(0.0, min(1.0, (t - (rel - 0.35)) / 0.3))
        for o in supports:
            o.location.z = rest[o.name] - 0.6 * d
            o.keyframe_insert("location", index=2, frame=f)
