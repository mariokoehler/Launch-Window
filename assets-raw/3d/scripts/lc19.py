"""Launch Complex 19 at Cape Canaveral (1964-66, the Gemini-Titans' pad): the user's own model (2026-12-02, the private
Launch-Window-3d repo's Launch-Complex-19/; render copy by make_craft_cache.py), for atlas_pad.py's Gemini clips in place
of the LC-12 stand-in (craft_models.LC19_ON).

The model's frame is ours: the rocket's axis at the origin, the umbilical tower on +X, the erector lowering to -X onto
the service ramp, the flame buckets' mouths facing -Y. `build(col)` returns the stand's top (the Titan's nozzle exits,
6.70 m: README "Putting the rocket on the pad").

Moving parts (one angle each, the model's own hinges): the erector (0 upright round the rocket, 90 lowered: how the
model is saved) and the seven swing arms (0 connected, their `swing_max_deg` swung away). The README's clearance table:
arm 7 (the J-boom on the capsule's nose) must be away before T-0, arms 6, 4, 5 within the first metres of the climb.
"""
import math

import bpy

import cape_surroundings
import common
import craft_models

LIFT = 6.70
NAMES = ["LC19_Root", "LC19_Ground", "LC19_LaunchDeck", "LC19_FlameBuckets", "LC19_ServiceRamp", "LC19_LaunchStand",
         "LC19_SecondaryMount", "LC19_SmallTower", "LC19_UmbilicalTower", "LC19_Erector", "LC19_Crane", "LC19_RocketMount"] + \
        [f"LC19_Arm_{k}" for k in range(1, 8)]
COLLIDERS = ("LC19_Ground", "LC19_LaunchDeck", "LC19_LaunchStand", "LC19_ServiceRamp", "LC19_FlameBuckets")
ERECTOR_DOWN = 90.0


def build(col):
    p = craft_models.append(craft_models.LC19, NAMES, "")
    for o in p.values():
        col.objects.link(o)
    cape_surroundings.add("LC19", p["LC19_Root"], 0.0)     # the Cape round it (LW_CAPE_SURR); the grade at the root
    arms(0, 0.0)
    erector(0, 1.0)
    return LIFT


def erector(f, u, key=False):
    """The erector `u` of the way down (0 upright, 1 lowered)."""
    e = bpy.data.objects["LC19_Erector"]
    e.rotation_axis_angle[0] = math.radians(ERECTOR_DOWN * u)
    if key:
        e.keyframe_insert("rotation_axis_angle", index=0, frame=f)


def arm(k, f, u, key=False):
    a = bpy.data.objects[f"LC19_Arm_{k}"]
    a.rotation_axis_angle[0] = math.radians(a.get("swing_max_deg", 85.0) * u)
    if key:
        a.keyframe_insert("rotation_axis_angle", index=0, frame=f)


def arms(f, u, which=range(1, 8), key=False):
    for k in which:
        arm(k, f, u, key)


def _smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def roll_gantry(start, seconds, n, fps=30, from_pad=True, last=None):
    """lc17.roll_gantry's part here: the erector lowering from round the rocket to the ramp (or kept lowered). `last`:
    the clip opens with it that many metres of LC-17's roll short (read as degrees x 4: already tilting), easing in."""
    for f in range(n + 1):
        t = f / fps
        u = 1.0 if not from_pad else max(0.0, min(1.0, (t - start) / seconds))
        if last is not None:
            v = 1.0 - min(1.0, last * 4.0 / ERECTOR_DOWN) * (1 - u) ** 2
        else:
            v = _smooth(u)
        erector(f, v, key=True)
        arms(f, 0.0, key=True)


def release_arms(n, release, fps=30):
    """The swing arms at liftoff (`release`: the rocket's first motion): arm 7 off the nose before it, the A/C duct (6)
    and the hoses (4, 5) as it rises; arms 1-3 stay (the rocket never reaches them, README)."""
    starts = {7: release - 0.9, 6: release - 0.25, 4: release - 0.1, 5: release + 0.1}
    spans = {7: 0.7, 6: 0.9, 4: 1.0, 5: 1.1}
    for f in range(n + 1):
        t = f / fps
        for k in range(1, 8):
            arm(k, f, _smooth((t - starts[k]) / spans[k]) if k in starts else 0.0, key=True)


if __name__ == "__main__":
    build(common.collection("lc19"))
