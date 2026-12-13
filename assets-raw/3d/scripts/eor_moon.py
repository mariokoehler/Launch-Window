"""Gemini EOR at the Moon (#138, #140, #141; shots/lunar-gemini.md), through builders that fit, the drawn timings the same:
- **in lunar orbit** (`gemini-eor-transfer-out-moon`, `-transfer-back-moon`, `langley-deployment-moon`, `langley-docking-moon`,
  `langley-cast-off-moon`): eor_space.py's stories with the Moon below in the Earth's place (lunar_trip.py's Moon);
- **the trunk let go on the way home** (`gemini-eor-modules-separation-moon`): eor_space.py's, over the Earth, the bay empty
  (the lander left at the Moon);
- **Langley on the Moon** (`langley-powered-descent`, `-lunar-landing`, `-flag`, `-lunar-liftoff`, `-lunar-ascent`): da_moon.py's
  stories with the Langley lander in the craft's place. It is one stage: it lifts off whole, nothing left behind
  *(as the one-man lander was drawn)*.

    blender -b --python assets-raw/3d/scripts/eom_<which>.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/eor_moon.py -- --sidecars
"""
import json
import math
import os
import sys
from pathlib import Path

os.environ["LW_TITAN_TOP"] = "eor"
sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import common  # noqa: E402
import da_moon  # noqa: E402

da_moon.SITE = "eor"
import eor_space  # noqa: E402
import launch_clip  # noqa: E402
import lunar_gemini as lg  # noqa: E402
import lunar_trip as lt  # noqa: E402
import mercury_space as ms  # noqa: E402
import ranger_space as rs  # noqa: E402

FPS = 30
_earth_scene = ms.capsule_scene


def moon_capsule_scene(alt=1.6e5, over=None, night=False):
    """mercury_space's capsule_scene with the Moon below (lunar_trip.moon_scene's Moon, turning); no globe or air."""
    import moon
    rs.fresh()
    launch_clip.VOLUME_RANGE = (0.1, 80.0)
    rs.black_space(sun_elev=25, sun_rot=210, below="moon")
    h = 1.2e5 * rs.MOON_SCALE
    c = Vector((0, 0, -(moon.R * rs.MOON_SCALE + h)))
    m = moon.build(common.collection("moono"), c, Vector((0, 0, 1)), turn=20.0)
    m.scale = (rs.MOON_SCALE,) * 3
    bpy.context.view_layer.update()
    base = m.matrix_world.copy()
    for f in range(201):
        m.matrix_world = Matrix.Translation(c) @ Matrix.Rotation(math.radians(-1.6) * f / FPS, 4, "Y") @ Matrix.Translation(-c) @ base
        m.keyframe_insert("location", frame=f)
        m.keyframe_insert("rotation_euler", frame=f)
    cap = ms.CRAFT(common.collection("mc"))
    return cap, None, None


def langley_named(col, ascent_only=False):
    """lunar_gemini's Langley lander, named as da_moon's craft: `gd-ascent` holds all of it (one stage), `gd-landing` an empty
    left on the ground, `gd-engine` and `gd-asc-engine` its one engine; `gm` an empty on it."""
    root = common.empty("ll-craft", col)
    ll = lg.langley(col, root)
    asc = common.empty("gd-ascent", col, root)
    ll.parent = asc
    common.empty("gd-landing", col, root)
    eng = bpy.data.objects["ll-engine"]
    eng.name = "gd-engine"
    common.empty("gd-asc-engine", col, eng)
    common.empty("gm", col, asc)
    return root


def _foot():
    col = common.collection("probe")
    r = langley_named(col)
    bpy.context.view_layer.update()
    low = min((o.matrix_world @ v.co).z for o in r.children_recursive if o.type == "MESH" for v in o.data.vertices)   # (the
    #   pads' own points: the tilted legs' boxes reached 0.19 m lower, and it stood that high above the ground; the user's, 2026-12-13)
    for o in [r] + list(r.children_recursive):
        bpy.data.objects.remove(o, do_unlink=True)
    return -low


def craft_root(col):
    return langley_named(col)


lt.craft_root = craft_root
rs.SHIP = craft_root
da_moon.legged = langley_named
lg.ENGINES["da-legs"] = ["gd-engine"]
lg.ENGINES["da-asc"] = ["gd-engine"]
lg.LENGTH["da-legs"] = 4.5
lg.LENGTH["da-asc"] = 4.5
lg.LAND_H = 0.3
da_moon.DESCENT_VIEW = 7.0                                # (Langley is small: the descent's camera nearer)


def _on_moon(which):
    def run(v, n):
        ms.capsule_scene = moon_capsule_scene
        try:
            eor_space.BUILD[which](v, n)
        finally:
            ms.capsule_scene = _earth_scene
    return run


def _lander(build, alone):
    def run(v, n):
        da_moon.FOOT = _foot()
        lt.ALONE = alone
        build(v, n)
    return run


def _sep_home(v, n):
    eor_space.STATE["lander"] = False
    eor_space.STATE["retro"] = False                      # (the way home: the reentry comes next, no retrofire)
    eor_space.BUILD["sep"](v, n)


CLIPS_OF = {"to_ll": "gemini-eor-transfer-out-moon", "from_ll": "gemini-eor-transfer-back-moon", "ll_out": "langley-deployment-moon",
            "ll_dock": "langley-docking-moon", "ll_castoff": "langley-cast-off-moon", "sep": "gemini-eor-modules-separation-moon",
            "descent": "langley-powered-descent", "landing": "langley-lunar-landing", "flag": "langley-flag",
            "liftoff": "langley-lunar-liftoff", "ascent": "langley-lunar-ascent"}
BUILD = {w: _on_moon(w) for w in ("to_ll", "from_ll", "ll_out", "ll_dock", "ll_castoff")}
BUILD.update({"sep": _sep_home, "descent": _lander(da_moon.build_descent, "da-legs"), "landing": _lander(da_moon.build_landing, "da-legs"),
              "flag": _lander(da_moon.build_flag, "da-legs"), "liftoff": _lander(da_moon.build_liftoff, "da-legs"),
              "ascent": _lander(da_moon.build_ascent, "da-asc")})


def write_sidecars():
    rs.CLIPS.mkdir(parents=True, exist_ok=True)
    for which, clip in CLIPS_OF.items():
        for v in ("success", "glitch", "failure"):
            p = rs.CLIPS / f"{clip}-{v}.json"
            p.write_text(json.dumps(eor_space.sidecar(clip, v), indent=1) + "\n", encoding="utf-8")
            print("wrote", p)


def main(which):
    clip = CLIPS_OF[which]
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    variant = argv[0] if argv else "success"
    sc = bpy.context.scene
    sc.render.fps = FPS
    n = int(round(rs.D(clip)[variant] * FPS))
    sc.frame_start, sc.frame_end = 0, n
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
