"""Wallops Island Launch Area 3A as the user's model (Wallops-Launch-Area-3/ in the private model repo, its render copy
built by make_craft_cache.py -- la3), for the Scout's clips (ofo_clips.py), in place of wallops.py's launcher, pad and
shelter: `MODEL` (`LW_LA3_MODEL`, default on, with the Scout's model on). wallops.py keeps its marsh, beach, sea, reeds
and blockhouse round it.

The model's frame: its datum (z 0) our Scout's base plane on its axis with the boom vertical, the ground GROUND below;
the launch heads +X (the turntable at 0), the boom on the rocket's -X side. We lift it by GROUND so its ground is our
z 0. The boom hinges about +Y at HINGE (0 vertical, 90 lying toward +X): the clips' pivot (`wallops-boom`, rotation_euler
y = 90 - elevation, the same sense) stands on that hinge and drives the model's boom by a driver; the Scout's root rides
the pivot at MOUNT, where the model's LA3A_RocketMount is.

Moving parts: the boom (by the pivot), the shelter (`roll_shelter`: saved parked, travel_m along -X covers the lying
launcher; its west door rolled up), and at lift-off (`release`) the clamps, the lower ring-pin and the umbilical arms
open as the rocket starts to rise. The turntable stays at 0, the jacks follow the boom by their own constraints.
"""
import math
import os

import bpy
from mathutils import Vector

import cape_surroundings
import craft_models

GROUND = 4.30                                  # the ground below the datum (spec.PAD_INTERFACE ground_depth)
HINGE = Vector((-1.20, 0.0, GROUND - 1.00))    # the boom's hinge (our frame)
MOUNT = (1.20, 0.0, 1.00)                      # the rocket's root on the boom, from the hinge
MODEL = bool(os.environ.get("LW_LA3_MODEL", "1")) and craft_models.SCOUT_ON
COLLIDERS = ("LA3A_Terrain", "LA3A_Pad", "LA3A_Turntable", "LA3A_Boom")
OPENERS = ("LA3A_RingPinUpper_N", "LA3A_RingPinUpper_S", "LA3A_ArmC_N", "LA3A_ArmC_S", "LA3A_ArmD_N", "LA3A_ArmD_S",
           "LA3A_RingPinLower", "LA3A_UmbB", "LA3A_UmbC", "LA3A_UmbD", "LA3A_UmbPayload")


def build(col, pivot_name="wallops-boom"):
    """The model, and the clips' pivot on its hinge (returned)."""
    with bpy.data.libraries.load(str(craft_models.MODELS / "la3" / "la3_cache.blend"), link=False) as (src, dst):
        dst.objects = list(src.objects)
    for o in dst.objects:
        col.objects.link(o)
        o.animation_data_clear()
    root = bpy.data.objects["LA3A_Root"]
    root.location = (0.0, 0.0, GROUND)
    global SURROUNDINGS
    SURROUNDINGS = cape_surroundings.add("WI3", root, GROUND)   # the island round it (LW_CAPE_SURR; wallops.py hides its own)
    b = bpy.data.objects["LA3A_Blockhouse"]              # (wallops.py brings its own)
    b.hide_render = b.hide_viewport = True
    for n in ("LA3A_ShelterDoor_W", "LA3A_ShelterDoor_E"):
        bpy.data.objects[n]["open"] = 1.0
        bpy.data.objects[n].update_tag()
    pivot = bpy.data.objects.new(pivot_name, None)
    col.objects.link(pivot)
    pivot.location = HINGE
    boom = bpy.data.objects["LA3A_Boom"]
    d = boom.driver_add("rotation_axis_angle", 0).driver
    d.type = "SCRIPTED"
    v = d.variables.new()
    v.name = "r"
    v.type = "SINGLE_PROP"                              # (a TRANSFORMS variable read 0 on the empty)
    v.targets[0].id_type = "OBJECT"
    v.targets[0].id = pivot
    v.targets[0].data_path = "rotation_euler[1]"
    d.expression = "r"
    s = bpy.data.objects["LA3A_Shelter"]
    s["lw_park"] = tuple(s.location)
    bpy.context.view_layer.update()
    return pivot


def shelter_at(u):
    """The shelter's place: u 1 parked (saved), 0 over the lying launcher."""
    s = bpy.data.objects["LA3A_Shelter"]
    park = Vector(s["lw_park"])
    s.location = park - Vector((s.get("travel_m", 43.0) * (1.0 - u), 0.0, 0.0))
    return s


def release(n, rel, fps=30):
    """The clamps, the lower ring-pin and the umbilical arms open as the rocket starts to rise (`rel`, seconds)."""
    parts = [bpy.data.objects[k] for k in OPENERS]
    for f in range(n + 1):
        u = max(0.0, min(1.0, (f / fps - rel + 0.05) / 0.4))
        u = u * u * (3 - 2 * u)
        for o in parts:
            o.rotation_axis_angle[0] = math.radians(o.get("open_deg", 60.0)) * u
            o.keyframe_insert("rotation_axis_angle", index=0, frame=f)
