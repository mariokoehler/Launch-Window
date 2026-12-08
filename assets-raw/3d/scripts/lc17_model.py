"""Launch Complex 17 as the user's model (Launch-Complex-17/ in the private model repo, its render copy built by
make_craft_cache.py -- lc17), for the Delta's and the Thor-Able's pad clips: lc17.py hands its `build`, `roll_gantry` and
`COLLIDERS` here when `MODEL` (`LW_LC17_MODEL`, default on, with that rocket's own model on).

The model's frame is ours, unturned: the rocket's axis at the origin, its z 0 the launch deck's top where our rockets'
z 0 (the Thor's nozzle exit) sits, the grade 5.40 m below. We lift it by GROUND so the grade is at our z 0: the rocket's
root then stands at LIFT. The umbilical tower is on +X, the flame flume runs to +Y, the service tower (MST) parks 85 m
out along -Y.

The Delta (Delta G, Pioneer 6) gets the 1965 tower, its post heads and its three umbilicals; the Thor-Able (1958) the
slim 1958 mast in the tower's place, its post heads and its two swags.

Moving parts (AXIS_ANGLE hinges, 0 the saved pose; the MST a slider):
- `LC17_MST`: y -85 parked (saved), y 0 mated; its fold-in platforms stay hanging (0) whenever it rolls;
- `LC17_Catwalk_1/2` (the 1965 tower's): stowed (0) while the MST is near the rocket, swung out (90) to it once the MST
  is back (the prep), stowed again for the countdown;
- the cables: connected (0) until lift-off, then they drop to their `open_deg` and are hidden (the README's rules);
- `LC17_Guys_West` stays hidden (it ran through the MST's path).
"""
import math
import os

import bpy

import cape_surroundings
import craft_models
import delta

THOR_ABLE = delta.KIND == "thor-able"
MODEL = bool(os.environ.get("LW_LC17_MODEL", "1")) and (craft_models.THORABLE_ON if THOR_ABLE else craft_models.DELTA_ON)
GROUND = 5.40                                  # the model's grade below its z 0
LIFT = GROUND                                  # the rocket's root (its z 0 on the deck)
PARK = 85.0
CABLES = ("LC17_Cable_TA_Thor", "LC17_Cable_TA_Able") if THOR_ABLE else \
         ("LC17_Cable_DG_Tail", "LC17_Cable_DG_Upper", "LC17_Cable_DG_Duct")
TOWER = ("LC17_UmbilicalTower", "LC17_Guys", "LC17_Guys_West", "LC17_Catwalk_1", "LC17_Catwalk_2")
COLLIDERS = ("LC17_Terrain", "LC17_Deck", "LC17_Launcher", "LC17_LauncherBuilding")
CATWALK_AT, CATWALK_S = 1.0, 2.5               # the prep's catwalks: out to the rocket from (seconds after the MST stops)


def build(col):
    with bpy.data.libraries.load(str(craft_models.MODELS / "lc17" / "lc17_cache.blend"), link=False) as (src, dst):
        dst.objects = list(src.objects)
    for o in dst.objects:
        col.objects.link(o)
        o.animation_data_clear()
    bpy.data.objects["LC17_Root"].location.z = GROUND
    show = {"LC17_PostHeads_DG": not THOR_ABLE, "LC17_PostHeads_TA": THOR_ABLE, "LC17_Mast1958": THOR_ABLE,
            "LC17_Guys_West": False}
    show.update({n: n in CABLES for n in ("LC17_Cable_TA_Thor", "LC17_Cable_TA_Able", "LC17_Cable_DG_Tail",
                                         "LC17_Cable_DG_Upper", "LC17_Cable_DG_Duct")})
    if THOR_ABLE:                              # (the 1958 mast stands in the 1965 tower's place)
        show.update({n: False for n in TOWER})
    for n, v in show.items():
        bpy.data.objects[n].hide_render = not v
        bpy.data.objects[n].hide_viewport = not v
    cape_surroundings.add("LC17", bpy.data.objects["LC17_Root"], GROUND)   # the Cape round it (LW_CAPE_SURR)
    bpy.context.view_layer.update()
    return LIFT


def _smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def _turn(name, u, f):
    o = bpy.data.objects[name]
    o.rotation_axis_angle[0] = math.radians(o.get("open_deg", 0.0)) * u
    o.keyframe_insert("rotation_axis_angle", index=0, frame=f)


def roll_gantry(start, seconds, n, fps=30, from_pad=True, last=None):
    """lc17.roll_gantry's part: the MST rolling from round the rocket to its park (or kept parked), its platforms
    hanging; the prep's (from_pad) catwalks swing out to the rocket once it has stopped, else they stay stowed. `last`:
    the clip opens with the MST that many metres short of its park, already rolling, easing in over `seconds`."""
    stop = start + seconds
    for f in range(n + 1):
        t = f / fps
        u = 1.0 if not from_pad else max(0.0, min(1.0, (t - start) / seconds))
        m = bpy.data.objects["LC17_MST"]
        m.location.y = -(PARK - last * (1 - u) ** 2 if last is not None else PARK * _smooth(u))
        m.keyframe_insert("location", frame=f)
        if not THOR_ABLE:
            c = _smooth((t - stop - CATWALK_AT) / CATWALK_S) if from_pad else 0.0
            for k in (1, 2):
                _turn(f"LC17_Catwalk_{k}", c, f)


def release(n, rel, fps=30):
    """At lift-off (`rel`: the rocket's first motion, seconds): the cables drop from their plugs to their `open_deg`,
    then go (hidden)."""
    for f in range(n + 1):
        t = f / fps
        for c in CABLES:
            _turn(c, _smooth((t - rel + 0.1) / 0.6), f)
            o = bpy.data.objects[c]
            o.hide_render = t > rel + 0.9
            o.keyframe_insert("hide_render", frame=f)
