"""Apollo's pad clips at LC-39 (`apollo-launch-preparations`, `-countdown`, `-launch`): pegasus_pad.py's (the Saturn I at LC-37) with
the Saturn V (saturn5.py) and LC-39's mobile launcher (lc39.py) in their place through stand-ins that answer to the same names,
the cameras drawn back for a rocket twice as tall (shots/apollo.md). No frost is drawn on the Saturn V yet *(it frosted
heavily)*; the swing arms are the tower's five highest.

    blender -b --python assets-raw/3d/scripts/ap_<prep|countdown|launch>.py -- <variant> [first last] [--still t] | --sidecars
"""
import os
import sys
import types
from pathlib import Path

os.environ["LW_SAT_PREFIX"] = "apollo"

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402
import exhaust  # noqa: E402
import lc39  # noqa: E402
import pegasus_pad as pp  # noqa: E402
import sat1_fx  # noqa: E402
import saturn5  # noqa: E402

S = 2.0                                                   # the cameras' scale (111 m against the Saturn I's 57)

sat5 = types.SimpleNamespace(
    build=lambda col: saturn5.build(col, name="sat1"),
    lox_levels=lambda: [],
    first_stage_exits=lambda: [o for o in bpy.data.objects if o.name.startswith("sat1-f1-")],
    s4_exits=lambda: [bpy.data.objects["sat1-s4-j2"]],
    TANKS=(3.0, 40.0), S4=(saturn5.S4[0] + saturn5.S4_CONE, saturn5.S4[1]), S1_TOP=saturn5.S1[1], CG=40.0, CM=saturn5.CM,
)


def _lc39_build(col):
    lc39.build(col)
    common.empty("lc37-service", col)                     # (no service structure at the pad: it rolled away hours before)
    return lc39.DECK


pad = types.SimpleNamespace(
    build=_lc39_build,
    roll_service=lambda *a, **k: None,
    arms=lambda: [bpy.data.objects[f"lc39-arm{k}"] for k in (4, 5, 6, 7, 8)],
    COLLIDERS=lc39.COLLIDERS,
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
sat1_fx.GROUPS = (("tail", ("f1-", "fairing", "fin"), 30000),
                  ("s1", ("s1-body", "s1-roll", "s1-inter", "s1-top"), 60000),
                  ("s2", ("s2-body", "s2-aft", "j2-"), 30000),
                  ("s4", ("s4-cone", "s4-body", "s4-roll", "apm", "s4-j2", "iu"), 15000),
                  ("nose", ("sla", "lm", "sm", "quad", "sps", "cm", "les"), 8000))


def _scaled(shot):
    loc, aim, lens = shot
    return (loc * S, aim * S, lens)


pp.WIDE = _scaled(pp.WIDE)
pp.PREP_PATH = [_scaled(s) for s in pp.PREP_PATH]
pp.LEAK_AT = Vector((-11.0, -1.0, lc39.DECK + 20.0))     # an S-IC arm's fitting *(placed by eye)*
pp.ARMS_SHOT = tuple(_scaled(s) for s in pp.ARMS_SHOT)
pp.VENT_SHOT = tuple(_scaled(s) for s in pp.VENT_SHOT)
pp.WIDE_SHOT = (pp.WIDE, pp.WIDE)


def main(which):
    if "--sidecars" in sys.argv:
        pp.write_sidecars()
        return
    pp.main({"prep": pp.PREP, "countdown": pp.COUNT, "launch": pp.LAUNCH}[which])
