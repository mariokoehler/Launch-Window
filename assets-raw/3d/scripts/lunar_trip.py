"""The lunar Gemini proposals' flights to the Moon (#120-126; shots/lunar-gemini.md), through builders that already fly a craft
there, their timings the same as the drawn ones:
- **the trans-lunar injection** (`<prefix>-tli`): lunar_gemini_space.py's high-orbit injection (the same drawn timings: the burn
  1.0 to 2.6 s; the heat-shield stack's Transtage lets go after);
- **the coasts** (`-tlc`, `-tec`) and **the flyby** (`-lunar-flyby`): Zond 5's (zond5_flight.py, its `lone_ship` the craft);
- **the lunar approach** (`-lunar-approach`): Ranger's (ranger_space.py, its `SHIP` the craft);
- **the Earth approach** (`gemini-earth-approach`, `-lpm-earth-approach`, `-da-earth-approach`): the Earth big ahead, the craft
  turning heat shield first and letting its adapter (and module) go (Gemini's equipment-section timing).
`LW_TITAN_TOP` picks the stack; after the injection the heat-shield test's Gemini flies alone.

    blender -b --python assets-raw/3d/scripts/lt_<top>_<which>.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/lunar_trip.py -- --sidecars      (for the LW_TITAN_TOP given)
"""
import json
import math
import os
import sys
from pathlib import Path

TOP = os.environ.setdefault("LW_TITAN_TOP", "gemini-transtage")

import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402
import gemini  # noqa: E402
import gemini_space as gs  # noqa: E402
import launch_clip  # noqa: E402
import lunar_gemini as lg  # noqa: E402
import lunar_gemini_space as lgs  # noqa: E402
import mercury_space as ms  # noqa: E402
import ranger_space as rs  # noqa: E402
import zond5_flight as zf  # noqa: E402

FPS = 30
PREFIX = {"gemini-transtage": "gemini", "transtage": "transtage", "lpm": "gemini-lpm", "da": "gemini-da"}[TOP]
ALONE = "gemini" if TOP == "gemini-transtage" else TOP          # what flies on after the injection


def craft_root(col):
    if ALONE == "gemini":
        return gemini.build(col)
    return lg.stack(ALONE, col)


def lone(col):
    root = craft_root(col)
    root.matrix_world = Matrix.Rotation(math.radians(90), 4, "Y")
    bpy.context.view_layer.update()
    return root


zf.lone_ship = lone
rs.SHIP = craft_root
rs.VIEW = {"gemini": 1.6, "transtage": 1.6, "lpm": 2.2, "da": 2.2}[ALONE]


def build_earth_approach(variant, n):
    """Heat shield first, the Earth big ahead; the adapter (and the module behind it) let go."""
    def craft(col, name="gm"):
        root = craft_root(col)
        if ALONE == "lpm":                               # the adapter rides with the module (they go together)
            eq, mod = bpy.data.objects["gm-equipment"], bpy.data.objects["lpm"]
            bpy.context.view_layer.update()
            m = eq.matrix_world.copy()
            eq.parent = mod
            eq.matrix_world = m
        return root
    ms.CRAFT = craft
    drop = {"gemini": "gm-equipment", "lpm": "lpm", "da": "gd-landing"}.get(ALONE, "gm-equipment")
    if ALONE == "da":
        lgs._gd_modules_together()

    def att(v, t):
        u = launch_clip.smooth((t - 0.8) / 1.8)
        m = Matrix.Rotation(math.radians(-34) * u, 4, "Y") @ ms.NOSE_UP
        return ms.hold(m, wob_from=3.0, tumble_from=2.9, settle=4.6)(v, t)

    ms.orbit_clip(variant, n, att, {"success": [0.8], "glitch": [0.8, 3.0, 3.7], "failure": [0.8, 3.3, 4.2]},
                  jettison=lambda v: {"success": 2.9, "glitch": 3.9, "failure": None}[v], jettison_obj=drop, alt=4.0e6,
                  cam=lgs.FAR_CAM())                       # (steeply down: the Earth's big disc behind it)


CLIPS = {"tli": (f"{PREFIX}-tli" if TOP != "gemini-transtage" else "gemini-transtage-tli"),
         "tlc": f"{PREFIX}-tlc", "approach": f"{PREFIX}-lunar-approach", "flyby": f"{PREFIX}-lunar-flyby",
         "tec": f"{PREFIX}-tec", "earth": f"{PREFIX}-earth-approach"}
WHICH = {"gemini-transtage": ["tli", "tlc", "approach", "flyby", "tec", "earth"],
         "transtage": ["tli", "tlc", "approach", "flyby"],
         "lpm": ["tli", "tlc", "flyby", "tec", "earth"],
         "da": ["tli", "tlc", "approach", "flyby", "tec", "earth"]}[TOP]
BUILD = {"tli": lgs.build_hoi, "tlc": lambda v, n: zf.build_coast(v, n), "tec": lambda v, n: zf.build_coast(v, n, home=True),
         "approach": rs.build_approach, "flyby": zf.build_flyby, "earth": build_earth_approach}
SIDECAR = {"tlc": zf.coast_sidecar, "tec": lambda v: zf.coast_sidecar(v, home=True), "flyby": zf.flyby_sidecar}
DURATION = {"tlc": zf.CO_D, "tec": zf.CO_D, "flyby": zf.FB_D}


def write_sidecars():
    rs.CLIPS.mkdir(parents=True, exist_ok=True)
    for which in WHICH:
        clip = CLIPS[which]
        for v in ("success", "glitch", "failure"):
            p = rs.CLIPS / f"{clip}-{v}.json"
            d = SIDECAR[which](v) if which in SIDECAR else rs.drawn(clip, v)
            p.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8")
            print("wrote", p)


def main(which):
    clip = CLIPS[which]
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    variant = argv[0] if argv else "success"
    sc = bpy.context.scene
    sc.render.fps = FPS
    n = int(round((DURATION[which][variant] if which in DURATION else rs.D(clip)[variant]) * FPS))
    sc.frame_start, sc.frame_end = 0, n
    if which == "tli" and TOP == "gemini-transtage":
        lgs.ALONE["craft"] = TOP
    BUILD[which](variant, n)
    sc.frame_start, sc.frame_end = 0, n
    if "--still" in argv:
        t = float(argv[argv.index("--still") + 1])
        launch_clip.render_still(variant, t, launch_clip.FRAMES.parent / "previews" / clip / f"{variant}-{t:.2f}.png")
    else:
        nums = [int(a) for a in argv[1:3] if a.lstrip("-").isdigit()]
        launch_clip.render_frames(variant, *(nums + [None, None])[:2], clip=clip)


if __name__ == "__main__":
    if "--sidecars" in sys.argv:
        write_sidecars()
