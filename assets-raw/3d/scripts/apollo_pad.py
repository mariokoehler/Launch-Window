"""Apollo's pad clips at LC-39 (`apollo-launch-preparations`, `-countdown`, `-launch`): pegasus_pad.py's (the Saturn I at LC-37) with
the Saturn V (saturn5.py) and LC-39's mobile launcher (lc39.py) in their place through stand-ins that answer to the same names,
the cameras drawn back for a rocket twice as tall (shots/apollo.md). No frost is drawn on the Saturn V yet *(it frosted
heavily)*; the swing arms are the tower's five highest; the vents and the skin's vapour at the Saturn V's radii.

    blender -b --python assets-raw/3d/scripts/ap_<prep|countdown|launch>.py -- <variant> [first last] [--still t] | --sidecars
"""
import os
import sys
import types
from pathlib import Path

os.environ.setdefault("LW_SAT_PREFIX", "apollo")      # ("gemini-da": the direct ascent's tests, saturn5.TOP)
os.environ["LW_PAD"] = "lc39"

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402
import exhaust  # noqa: E402
import lc39  # noqa: E402
import lc39_model  # noqa: E402
import pegasus_pad as pp  # noqa: E402
import sat1_fx  # noqa: E402
import saturn5  # noqa: E402

S = 2.0                                                   # the cameras' scale (111 m against the Saturn I's 57)
if os.environ.get("LW_SAT5_KIND") == "nova":              # the Nova (nova.py, saturn5's interface): about 127 m with its craft,
    import nova as saturn5  # noqa: E402,F811             # LC-39A's arms and masts held clear of its wider stages
    lc39_model.REST.update(saturn5.LC39_CLEAR_DEG)
    S = 2.3

sat5 = types.SimpleNamespace(
    build=lambda col: saturn5.build(col, name="sat1"),
    lox_levels=lambda: [],
    first_stage_exits=lambda: [o for o in bpy.data.objects if o.name.startswith("sat1-f1-")],
    s4_exits=lambda: [bpy.data.objects["sat1-s4-j2"]],
    TANKS=(3.0, saturn5.S1[1] - 2.0), S4=(saturn5.S4[0] + saturn5.S4_CONE, saturn5.S4[1]), S1_TOP=saturn5.S1[1], CG=40.0, CM=saturn5.CM,
)


def _lc39_build(col):
    if lc39_model.MODEL:                                  # the user's LC-39A (lc39_model.py)
        lift = lc39_model.build(col)
    else:
        lc39.build(col)
        lift = lc39.DECK
    common.empty("lc37-service", col)                     # (no service structure at the pad: it rolled away hours before)
    return lift


pad = types.SimpleNamespace(
    build=_lc39_build,
    roll_service=lambda *a, **k: None,
    arms=lambda: [bpy.data.objects[f"lc39-arm{k}"] for k in (4, 5, 6, 7, 8)],
    COLLIDERS=lc39_model.COLLIDERS if lc39_model.MODEL else lc39.COLLIDERS,
    MODEL=lc39_model.MODEL, lc37_model=lc39_model,        # (pegasus_pad's launch: the hold-downs, masts and low arms let go)
)

for mod in (sat1_fx, pp):
    mod.saturn1 = sat5
    mod.lc37 = pad


def _flames(col, length=14.0):
    out = []
    for obj in sat5.first_stage_exits():
        e = common.empty(f"{obj.name}-exit", col, obj, (0, 0, 0))
        exhaust.flame(e, col, nozzle_r=1.8, length=length * 1.8, name=f"flame-{obj.name}")
        out.append(e)
    return out


sat1_fx.flames = _flames
if S != 2.0:                                              # (the Nova's first stage, wider than the launcher's opening, starts its
    sat1_fx.SHY = {"s1": ("LC39_LauncherBase",)}           # fall in the deck: met, it was thrown out at 300 m/s)
sat1_fx.GROUPS = (("tail", ("f1-", "fairing", "fin"), 30000),
                  ("s1", ("s1-body", "s1-roll", "s1-inter", "s1-top"), 60000),
                  ("s2", ("s2-body", "s2-aft", "j2-"), 30000),
                  ("s4", ("s4-cone", "s4-body", "s4-roll", "apm", "s4-j2", "iu"), 15000),
                  ("nose", ("sla", "lm", "sm", "quad", "sps", "cm", "les", "gd", "gm"), 8000))   # (gd, gm: the direct-ascent craft)


def _scaled(shot):
    loc, aim, lens = shot
    return (loc * S, aim * S, lens)


pp.WIDE = _scaled(pp.WIDE)
pp.PREP_PATH = [_scaled(s) for s in pp.PREP_PATH]
pp.LEAK_AT = Vector((-11.0, -1.0, lc39.DECK + 20.0))     # an S-IC arm's fitting *(placed by eye)*
Z_ARMS = lc39.DECK + sum(lc39.ARMS[4:]) / 5               # the five highest swing arms (lc39.ARMS[4:]), and the S-IVB's vents
Z_VENT = lc39.DECK + saturn5.S4[1] - 1.5
pp.ARMS_SHOT = ((Vector((22.0, -46.0, Z_ARMS - 4.0)), Vector((-8.0, 0.0, Z_ARMS)), 30.0),
                (Vector((23.0, -47.0, Z_ARMS - 3.5)), Vector((-8.0, 0.0, Z_ARMS + 0.5)), 32.0))
pp.VENT_SHOT = ((Vector((26.0, -36.0, Z_VENT + 3.0)), Vector((2.0, -2.0, Z_VENT)), 40.0),
                (Vector((26.5, -36.6, Z_VENT + 3.4)), Vector((2.0, -2.0, Z_VENT + 0.2)), 42.0))


def _vent_points(rest):
    """The S-IVB's vents near its top, two on the S-IC's oxygen tank (sat1_fx's, at the Saturn V's radii)."""
    import math
    pts = []
    r4, r1, z1 = getattr(saturn5, "R4", 3.3) + 0.1, getattr(saturn5, "R1", 5.05) + 0.1, saturn5.S1[1] * 0.714
    for a, r, z, size in ((math.radians(-60), r4, saturn5.S4[1] - 1.5, 1.6), (math.radians(120), r4, saturn5.S4[1] - 1.5, 1.6),
                          (math.radians(-100), r1, z1, 1.2), (math.radians(10), r1, z1, 1.2)):
        out = Vector((math.cos(a), math.sin(a), 0.0))
        pts.append((rest @ Vector((r * math.cos(a), r * math.sin(a), z)), (rest.to_3x3() @ out).normalized(), size))
    return pts


sat1_fx.vent_points = _vent_points
_skin = sat1_fx.skin_vapour


def _skin_vapour(rest, col, mat, n, level, toward, fps=30, seed=21, name="sat1-skin"):
    """sat1_fx's skin vapour off the S-IVB (6.6 m across, not the S-IV's 5.5): its emitter scaled out."""
    from mathutils import Matrix
    k = (getattr(saturn5, "R4", 3.3) + 0.05) / 2.78
    return _skin(rest @ Matrix.Scale(k, 4, Vector((1, 0, 0))) @ Matrix.Scale(k, 4, Vector((0, 1, 0))),
                 col, mat, n, level, toward, fps, seed, name)


sat1_fx.skin_vapour = _skin_vapour
if lc39_model.MODEL:                                      # the user's LC-39A: the rocket lower (on the launcher's mounts)
    _DZ = Vector((0.0, 0.0, lc39_model.LIFT - lc39.DECK))
    _up = lambda s: (s[0] + _DZ, s[1] + _DZ, s[2])
    pp.WIDE = _up(pp.WIDE)
    pp.PREP_PATH = [_up(s) for s in pp.PREP_PATH]
    pp.ARMS_SHOT = tuple(_up(s) for s in pp.ARMS_SHOT)
    pp.VENT_SHOT = tuple(_up(s) for s in pp.VENT_SHOT)
    pp.LEAK_AT = pp.LEAK_AT + _DZ
pp.WIDE_SHOT = (pp.WIDE, pp.WIDE)


def main(which):
    if "--sidecars" in sys.argv:
        pp.write_sidecars()
        return
    pp.main({"prep": pp.PREP, "countdown": pp.COUNT, "launch": pp.LAUNCH}[which])
