"""Launch Complex 12 as the user's model (Launch-Complex-12/ in the private model repo, its render copy built by
make_craft_cache.py -- lc12), for the Atlas-Agena's, the Atlas-Centaur's and the Mercury-Atlas's pad clips: lc12.py hands
its `build`, `roll_gantry` and `COLLIDERS` here when `MODEL` (`LW_LC12_MODEL`, default on) and the Atlas is one of those
(the Titans and the Redstone keep the stand-in until their own pads).

The model's frame is ours, unturned: the rocket's axis at the origin, its z 0 the Atlases' booster exits (craft_models'
AA_Z, -0.55 in atlas.py's frame), the ground 8 m below. We lift it 8 m (GROUND) so the ground is at our z 0: the rocket's
root then stands at LIFT. The ramp runs to -Y, the flame trench to -X, the service tower (MST) parks 80 m out along +X;
the umbilical tower at phi 305, 9.4 m out.

Moving parts (AXIS_ANGLE hinges, 0 the launch-day pose; the MST a slider):
- `LC12_MST`: x 0 mated round the rocket, x 80 parked (roll_gantry);
- `LC12_Boom`: tilted back against the tower (stowed, `open_deg` 12.3) or connected (0); its cables (`LC12_Cables_AA`/
  `_AC`, `LC12_Cable_MA` on the tower) shown only while connected. The README's rules: the cables go before the boom
  stows, the boom stows before the MST moves (it lies in the MST's path past 72 m of its roll in);
- `LC12_SupportArm_1/2` (28 deg) and `LC12_AFrame_1/2` (60 deg): the pins swing clear as the rocket rises (release).
"""
import math
import os

import bpy

import atlas
import cape_surroundings
import craft_models

MODEL = bool(os.environ.get("LW_LC12_MODEL", "1")) and atlas.KIND in ("agena", "centaur", "mercury")
GROUND = 8.0                                   # the model's ground below its z 0
LIFT = GROUND - craft_models.AA_Z              # the rocket's root (atlas.py's frame) on the pins
PARK = 80.0
CABLES = {"agena": "LC12_Cables_AA", "centaur": "LC12_Cables_AC", "mercury": "LC12_Cable_MA"}[atlas.KIND] if MODEL else None
COLLIDERS = ("LC12_Terrain", "LC12_Stand", "LC12_Launcher")
BOOM_AT, BOOM_S = 1.5, 2.5                     # the prep's boom: down onto the rocket from (seconds after the MST stops)


def build(col):
    with bpy.data.libraries.load(str(craft_models.MODELS / "lc12" / "lc12_cache.blend"), link=False) as (src, dst):
        dst.objects = list(src.objects)
    for o in dst.objects:
        col.objects.link(o)
        o.animation_data_clear()
    bpy.data.objects["LC12_Root"].location.z = GROUND
    show = {"LC12_Cables_AA": atlas.KIND == "agena", "LC12_Cables_AC": atlas.KIND == "centaur",
            "LC12_Cable_MA": atlas.KIND == "mercury", "LC12_TowerTop_Centaur": atlas.KIND == "centaur"}
    for n, v in show.items():
        bpy.data.objects[n].hide_render = not v
        bpy.data.objects[n].hide_viewport = not v
    cape_surroundings.add("LC12", bpy.data.objects["LC12_Root"], GROUND)   # the Cape round it (LW_CAPE_SURR)
    bpy.context.view_layer.update()
    return LIFT


def _smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def _turn(name, u, f):
    o = bpy.data.objects[name]
    o.rotation_axis_angle[0] = math.radians(o.get("open_deg", 0.0)) * u
    o.keyframe_insert("rotation_axis_angle", index=0, frame=f)


def _cables(on, f):
    o = bpy.data.objects[CABLES]
    o.hide_render = not on
    o.keyframe_insert("hide_render", frame=f)


def roll_gantry(start, seconds, n, fps=30, from_pad=True, last=None):
    """lc17.roll_gantry's part: the MST rolling from round the rocket to its park (or kept parked), the boom stowed while
    it moves; once it's parked the boom comes down onto the rocket and its cables connect. `last`: the clip opens with
    the MST that many metres short of its park, already rolling, easing in over `seconds`. Kept parked: connected."""
    stop = start + seconds if from_pad else -1e9
    for f in range(n + 1):
        t = f / fps
        u = 1.0 if not from_pad else max(0.0, min(1.0, (t - start) / seconds))
        m = bpy.data.objects["LC12_MST"]
        m.location.x = PARK - last * (1 - u) ** 2 if last is not None else PARK * _smooth(u)
        m.keyframe_insert("location", frame=f)
        b = _smooth((t - stop - BOOM_AT) / BOOM_S)
        _turn("LC12_Boom", 1.0 - b, f)
        _cables(b >= 1.0, f)


def release(n, rel, fps=30):
    """At lift-off (`rel`: the rocket's first motion, seconds): the support pins and A-frames swing clear as it rises, the
    plugs pull and the boom tilts back to the tower."""
    for f in range(n + 1):
        t = f / fps
        for k in (1, 2):
            _turn(f"LC12_SupportArm_{k}", _smooth((t - rel) / 0.8), f)
            _turn(f"LC12_AFrame_{k}", _smooth((t - rel - 0.1) / 1.0), f)
        _turn("LC12_Boom", _smooth((t - rel - 0.2) / 2.0), f)
        _cables(t < rel + 0.2, f)
