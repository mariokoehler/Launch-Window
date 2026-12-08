"""Launch Complex 37B as the user's model (Launch-Complex-37B/ in the private model repo, its render copy built by
make_craft_cache.py -- lc37), for the Saturn I/IB's pad clips (pegasus_pad.py and its kinds): lc37.py hands its `build`,
`arms`, `roll_service` and `COLLIDERS` here when `MODEL` (`LW_LC37_MODEL`, default on, with the Saturn model on).

The model's frame is ours, unturned: the rocket's axis at the origin, its z 0 the Saturn IB's H-1 exits (the Saturn
model's z 0), grade GROUND below. We lift it by GROUND so the grade is at our z 0: the rocket's root then stands at LIFT.
The umbilical tower and its plates are on phi 315 (TOWER_PHI), the rails and the service structure's park on phi 45, the
flame out along both ends of that line.

Moving parts:
- the swing arms `LC37_SwingArm_1..5` (D, C, B, A and the command module's, bottom up; AXIS_ANGLE, `open_deg` 130): the
  clips key empties `lc37-arm0..4` the way they keyed the stand-in's pivots (rotation_euler z, -80 deg swung away); each
  arm follows its empty by a driver, scaled to its own swing. The command module's arm is shown only with a CSM;
- `LC37_MSS`: parked `travel_m` out along +S (saved); roll_service keys it in toward the rocket and back;
- the hold-downs `LC37_HoldDown_1..8` (`open_deg` 70): they release at lift-off (release).
"""
import math
import os

import bpy
from mathutils import Vector

import cape_surroundings
import craft_models

MODEL = bool(os.environ.get("LW_LC37_MODEL", "1")) and craft_models.SATURN_ON and     os.environ.get("LW_SAT_PREFIX") != "apollo"   # (Apollo's Saturn V clips: LC-39, and the ascent's ground shot keeps the stand-in)
GROUND = 10.368                                # the model's grade below its z 0 (README / spec.PAD_INTERFACE)
LIFT = GROUND                                  # the rocket's root (its z 0) above our ground
TOWER_PHI = 315.0                              # the umbilical tower (the stand-in's at 180)
STAND_ARM_DEG = 80.0                           # the clips' arms swung away (lc37.swing_arms)


def build(col, csm=True):
    with bpy.data.libraries.load(str(craft_models.MODELS / "lc37" / "lc37_cache.blend"), link=False) as (src, dst):
        dst.objects = list(src.objects)
    for o in dst.objects:
        col.objects.link(o)
        o.animation_data_clear()
    root = bpy.data.objects["LC37_Root"]
    root.location.z = GROUND
    cape_surroundings.add("LC37", root, GROUND)            # the Cape round it (LW_CAPE_SURR): the sea, the MSS's park
    cm = bpy.data.objects["LC37_SwingArm_5"]
    cm.hide_render = cm.hide_viewport = not csm
    for k in range(5):
        a = bpy.data.objects[f"LC37_SwingArm_{k + 1}"]
        e = bpy.data.objects.new(f"lc37-arm{k}", None)
        col.objects.link(e)
        d = a.driver_add("rotation_axis_angle", 0).driver
        d.type = "SCRIPTED"
        v = d.variables.new()
        v.name = "r"
        v.type = "SINGLE_PROP"                          # (a TRANSFORMS variable read 0 on these empties)
        v.targets[0].id_type = "OBJECT"
        v.targets[0].id = e
        v.targets[0].data_path = "rotation_euler[2]"
        d.expression = f"-r * {a.get('open_deg', 130.0) / STAND_ARM_DEG:.5f}"
    s = bpy.data.objects["LC37_MSS"]
    s["lw_park"] = tuple(s.location)
    col.objects.link(bpy.data.objects.new("lc37-service", None))   # (the clips name it; roll_service keys LC37_MSS)
    bpy.context.view_layer.update()
    return LIFT


def arms():
    return [bpy.data.objects[f"lc37-arm{k}"] for k in range(5)]


def roll_service(service, start, seconds, n, fps=30, distance=None, last=None):
    """lc37.roll_service's part: the service structure (`service` is ignored: the model's LC37_MSS) rolling back to its
    park from round the rocket (or `last` metres short of it, already rolling, easing in over `seconds`)."""
    s = bpy.data.objects["LC37_MSS"]
    park = Vector(s["lw_park"])
    ax = Vector(s.get("travel_axis", (0.0, -1.0, 0.0)))
    travel = s.get("travel_m", 100.0)
    near = last if last is not None else (distance if distance is not None else travel)
    for f in range(n + 1):
        t = f / fps
        u = max(0.0, min(1.0, (t - start) / seconds))
        ease = 1 - (1 - u) ** 2 if last is not None else u * u * (3 - 2 * u)
        s.location = park + ax * (min(near, travel) * (1.0 - ease))
        s.keyframe_insert("location", frame=f)


def release(n, rel, fps=30):
    """The hold-downs swinging clear from the rocket's first motion (`rel`, seconds)."""
    for f in range(n + 1):
        x = max(0.0, min(1.0, (f / fps - rel + 0.05) / 0.5))
        for k in range(8):
            o = bpy.data.objects[f"LC37_HoldDown_{k + 1}"]
            o.rotation_axis_angle[0] = math.radians(o.get("open_deg", 70.0)) * x * x * (3 - 2 * x)
            o.keyframe_insert("rotation_axis_angle", index=0, frame=f)


COLLIDERS = ("LC37_Terrain", "LC37_Pedestal", "LC37_FlameDeflector", "LC37_UmbilicalTower")
