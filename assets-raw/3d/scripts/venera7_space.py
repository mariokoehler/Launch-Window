"""Venera 7 (August 1970, the first signal from another planet's surface) from the climb to the ground: `venera-7-ascent`
(the Sputnik's ascent with the 8K78 Molniya: sputnik_ascent.py, `LW_R7_UPPER=molniya`), `-deployment`, `-tpi` (Luna 2's
clips, luna2_space.py, with the Molniya: the Block I off the core, then the Block L's burn out of parking orbit),
`-earth-departure`, `-earth-venus-transit`, `-venus-approach`, `-probe-release`, `-venus-entry`, `-bus-entry`,
`-probe-landing` (planets.py's); three variants each, as frames, timed to the drawn sidecars (the ascent its own).
(shots/venera-7.md) With the user's Venera 7 (craft_models.VENERA7_ON): its adapter stays on the Block L in the
departure, the straps swing open before the lander goes, the lander chars through the entry, and lands under its own
canopy (torn where the variants part, as the real one's was), its damper crushing and the dust settling on it.

    blender -b --python assets-raw/3d/scripts/v7_<which>.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/venera7_space.py -- --sidecars
"""
import json
import os
import sys
from pathlib import Path

os.environ["LW_R7_PROBE"] = "venera-7"
PREFIX = os.environ.setdefault("LW_PREFIX", "venera-7")

import bpy  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import craft_models  # noqa: E402
import luna2_space  # noqa: E402
import planets  # noqa: E402
import r7  # noqa: E402
import ranger_space as rs  # noqa: E402
import venera  # noqa: E402

KIND = "venera-7"


def folded(col, parent=None):
    r = venera.build(col, parent, kind=KIND, flip=False)
    ad = bpy.data.objects.get("vn-model-V7_AdapterRoot")
    st = bpy.data.objects.get("blockl")
    if parent is None and ad is not None and st is not None:      # (the departure: the adapter stays on the Block L)
        ad.parent = st
        ad.matrix_parent_inverse.identity()
        ad.matrix_basis = craft_models.Matrix()
    return r


def opened(col):
    r = venera.build(col, kind=KIND)
    venera.set_open(1.0)
    return r


def lander(col):
    if craft_models.VENERA7_ON:
        r = craft_models.venera7_lander(col, "vl", "entry")
        g = V7_ENTRY["glow"]                                       # (the ablator chars through the glow)
        craft_models.venera7_char(r, 0.0, int(round(g[0] * planets.FPS)))
        craft_models.venera7_char(r, 1.0, int(round(g[2] * planets.FPS)))
        return r
    return venera.lander(col, kind=KIND)


def landed(col):
    if craft_models.VENERA7_ON:
        return craft_models.venera7_lander(col, "vl", "landing")
    return venera.lander(col, kind=KIND)


def bus_only(col):
    """The bus without its lander, its lander end (+Z) leading into the air."""
    r = opened(col)
    if craft_models.VENERA7_ON:
        la = bpy.data.objects["vn-lander"]
        for o in [la] + list(la.children_recursive):
            bpy.data.objects.remove(o, do_unlink=True)
        return r
    for o in [bpy.data.objects["vn-lander"]] + list(bpy.data.objects["vn-lander"].children_recursive) + [bpy.data.objects["vn-truss"]]:
        o.hide_render = True
    return r


def block_l(col):
    if r7.MOLNIYA:                                  # (the user's Molniya's Block L)
        return craft_models.molniya_blockl(col)
    return planets.upper_stage(col, radius=r7.BLOCKL, length=3.0, name="blockl")


rs.SHIP = opened
rs.VIEW = 1.2
luna2_space.WHIPS = False
luna2_space.CONE_BASE = craft_models.MO_FAIR_HINGE[1] if r7.MOLNIYA else r7.MFAIRING[0]   # (where the halves hinge)


def _deploy(v, n):
    luna2_space.STACK_UPPER = "molniya"
    luna2_space.build_deploy(v, n)


def _tpi(v, n):
    luna2_space.STACK_UPPER = "molniya-l"
    luna2_space.build_tpi(v, n)


V7_ENTRY = dict(glow=(0.8, 1.8, 3.6, 4.467), osc=2.95, brk=3.433, damp=4.0)
V7_BUS = dict(glow=(1.367, 2.2, 3.6, 4.433), osc=1.65, brk=3.933, damp=3.3, breaks=("success", "glitch", "failure"))
BUS_FRONT = craft_models.V7_BUS_FRONT if craft_models.VENERA7_ON else 3.4
PUSH, LATE = 0.6, 1.8                                              # (planets.build_probe_release's)


def _release(v, n):
    planets.build_probe_release(v, n, opened, "vn-lander", push=PUSH, late=LATE)
    if craft_models.VENERA7_ON and v != "failure":                # (the straps swing open as the bang comes)
        f0 = int(round((PUSH - 0.3) * planets.FPS))
        craft_models.venera7_straps(0.0, "vn", f0)
        craft_models.venera7_straps(1.0, "vn", f0 + 9)


def _landing(v, n):
    model = craft_models.VENERA7_ON
    planets.build_venus_landing(v, n, landed, chute=1.0, size=0.6, rest=0.47,     # (its foot 1 cm in the ground at z 0)
                                canopy=(lambda col: craft_models.venera7_canopy("vl")) if model else None)
    if not model:
        return
    fps = planets.FPS
    if v != "success":                                             # (the canopy tears where the variants part)
        kb = bpy.data.objects["vl-model-V7_Chute"].data.shape_keys.key_blocks["Torn"]
        f0 = int(round(planets.LD_FORK * fps))
        kb.value = 0.0
        kb.keyframe_insert("value", frame=f0)
        kb.value = 1.0
        kb.keyframe_insert("value", frame=f0 + 12)
    fd = int(round(planets.LD_DOWN[v] * fps))
    la = bpy.data.objects["vl-model-V7_Lander"]
    kb = la.data.shape_keys.key_blocks["DamperCrushed"]
    kb.value = 0.0
    kb.keyframe_insert("value", frame=fd - 1)
    kb.value = 1.0 if v != "success" else 0.6
    kb.keyframe_insert("value", frame=fd + 3)
    root = bpy.data.objects["vl"]
    craft_models.venera7_char(root, 0.0, fd, key="dust")
    craft_models.venera7_char(root, 0.7, fd + int(1.5 * fps), key="dust")

CLIPS_OF = {"deploy": f"{PREFIX}-deployment", "tpi": f"{PREFIX}-tpi", "departure": f"{PREFIX}-earth-departure",
            "evt": f"{PREFIX}-earth-venus-transit", "approach": f"{PREFIX}-venus-approach", "release": f"{PREFIX}-probe-release",
            "entry": f"{PREFIX}-venus-entry", "bus_entry": f"{PREFIX}-bus-entry", "landing": f"{PREFIX}-probe-landing"}
luna2_space.CLIPS_OF.clear()
luna2_space.CLIPS_OF.update(CLIPS_OF)
luna2_space.BUILD.update({
    "deploy": _deploy, "tpi": _tpi,
    "departure": lambda v, n: planets.build_departure(v, n, folded, venera.key_open, spin=0.0, opened=True),
    "evt": rs.build_coast,
    "approach": planets.build_venus_approach,
    "release": _release,
    "entry": lambda v, n: planets.build_venus_entry(v, n, lander, 0.5, 0.5, view=0.8, **V7_ENTRY),
    "bus_entry": lambda v, n: planets.build_venus_entry(v, n, bus_only, 0.7, BUS_FRONT, view=1.4, **V7_BUS),
    "landing": _landing})


def write_sidecars():
    rs.CLIPS.mkdir(parents=True, exist_ok=True)
    for which, clip in CLIPS_OF.items():
        for v in ("success", "glitch", "failure"):
            p = rs.CLIPS / f"{clip}-{v}.json"
            d = rs.deploy_sidecar(clip, v) if which == "deploy" else rs.drawn(clip, v)
            p.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8")
            print("wrote", p)


if __name__ == "__main__":
    if "--sidecars" in sys.argv:
        write_sidecars()
