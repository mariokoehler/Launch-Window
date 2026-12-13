"""The Soviet landers on the Moon (#149, #154; shots/lk.md), through da_moon.py's stories (the direct-ascent Gemini's: the same
drawn timings) and apollo_moon.py's moonwalk and samples, the lander by `LW_LANDER`:
- `lk`: the LK on its legs (`lk-powered-descent`, `-lunar-landing`, `-flag`, `-samples`, `-lunar-liftoff`): its landing unit the
  landing module, its cabin and Blok E the ascent module; the Blok E both lands and lifts off (as on the LK);
- `lk700`: the LK-700 (`lk-700-powered-descent` and on, `-moonwalk`, `-lunar-ascent`): its landing stage the landing module, the
  return stage and the capsule on it the ascent module (from the user's art).

    blender -b --python assets-raw/3d/scripts/lm_<kind>_<which>.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/lander_moon.py -- --sidecars      (for the LW_LANDER given)
"""
import json
import os
import sys
from pathlib import Path

KIND = os.environ.setdefault("LW_LANDER", "lk")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import apollo_moon  # noqa: E402  (its moonwalk and samples; it hooks da_moon to the LM, re-hooked below)
import common  # noqa: E402
import da_moon  # noqa: E402
import launch_clip  # noqa: E402
import lunar_gemini as lg  # noqa: E402
import lunar_trip as lt  # noqa: E402
import ranger_space as rs  # noqa: E402

FPS = 30
PREFIX = {"lk": "lk", "lk700": "lk-700"}[KIND]


def _reparent(o, parent):
    m = o.matrix_world.copy()
    o.parent = parent
    o.matrix_world = m


def lander_named(col, ascent_only=False):
    """The lander, its parts named as da_moon's craft (gd-landing, gd-ascent, gd-engine, gd-asc-engine; `gm` on the ascent)."""
    if KIND == "lk":
        import lk
        root = lk.build(col, name="lk", legs=True)
        bpy.data.objects["lk-lpu"].name = "gd-landing"
        bpy.data.objects["lk-asc"].name = "gd-ascent"
        main = bpy.data.objects["lk-main"]
        main.name = "gd-engine"
        common.empty("gd-asc-engine", col, main)          # (the Blok E lands and lifts off)
    else:
        import lk700
        root = lk700.build(col, name="lk7", lunar=True)
        bpy.context.view_layer.update()
        asc = common.empty("gd-ascent", col, root)
        for nm in ("lk7-return", "lk7-capsule"):
            _reparent(bpy.data.objects[nm], asc)
        bpy.data.objects["lk7-landing"].name = "gd-landing"
        bpy.data.objects["lk7-engine"].name = "gd-engine"
        bpy.data.objects["lk7-return-engine"].name = "gd-asc-engine"
    common.empty("gm", col, bpy.data.objects["gd-ascent"])
    if ascent_only:
        land = bpy.data.objects["gd-landing"]
        for o in [land] + list(land.children_recursive):
            o.hide_render = True
    return root


def _foot():
    col = common.collection("probe")
    r = lander_named(col)
    bpy.context.view_layer.update()
    land = bpy.data.objects["gd-landing"]
    low = min((o.matrix_world @ v.co).z for o in [land] + list(land.children_recursive) if o.type == "MESH"
              and (KIND != "lk700" or not o.hide_render) for v in o.data.vertices)   # (the pads' own points: the tilted legs'
    #                                                   boxes reach lower, and it stood that high above the ground; the user's, 2026-12-13)
    hi = bpy.data.objects["gd-ascent"].matrix_world.translation.z
    for o in [r] + list(r.children_recursive):
        bpy.data.objects.remove(o, do_unlink=True)
    return -low, hi


def craft_root(col):
    return lander_named(col, ascent_only=lt.ALONE == "da-asc")


lt.craft_root = craft_root
rs.SHIP = craft_root
da_moon.legged = lander_named
import astronaut  # noqa: E402
da_moon.CREW_SUIT = astronaut.SOVIET_MOON_SUIT             # (the cosmonauts in the user's Krechet-94: the flag, the samples and
apollo_moon.CREW_SUIT = astronaut.SOVIET_MOON_SUIT         # the moonwalk; apollo_moon's own clips had them in its A7L)
da_moon.SITE = "lk700" if KIND == "lk700" else "lk"
apollo_moon.lm_named = lander_named                       # (the moonwalk's and the samples' lander behind the figure)
lg.ENGINES["da-legs"] = ["gd-engine"]
lg.ENGINES["da-asc"] = ["gd-asc-engine"]
lg.LENGTH["da-legs"] = 9.0 if KIND == "lk700" else 7.0
lg.LENGTH["da-asc"] = 16.0 if KIND == "lk700" else 5.0              # (the LK-700's ascent module rides high above its root)
da_moon.DESCENT_VIEW = 12.0 if KIND == "lk700" else 9.0


def _lander(build, alone):
    def run(v, n):
        foot, asc_at = _foot()
        da_moon.FOOT = foot
        apollo_moon.PAD_BOTTOM = foot
        lg.LAND_H = asc_at
        lt.ALONE = alone
        build(v, n)
    return run


ALL = {"descent": ("powered-descent", _lander(da_moon.build_descent, "da-legs")),
       "landing": ("lunar-landing", _lander(da_moon.build_landing, "da-legs")),
       "flag": ("flag", _lander(da_moon.build_flag, "da-legs")),
       "samples": ("samples", _lander(apollo_moon.build_samples, "da-legs")),
       "liftoff": ("lunar-liftoff", _lander(da_moon.build_liftoff, "da-legs")),
       "moonwalk": ("moonwalk", _lander(apollo_moon.build_moonwalk, "da-legs")),
       "ascent": ("lunar-ascent", _lander(da_moon.build_ascent, "da-asc"))}
WHICH = {"lk": ["descent", "landing", "flag", "samples", "liftoff"],
         "lk700": ["descent", "landing", "flag", "samples", "moonwalk", "liftoff", "ascent"]}[KIND]
CLIPS_OF = {w: f"{PREFIX}-{ALL[w][0]}" for w in WHICH}


def write_sidecars():
    rs.CLIPS.mkdir(parents=True, exist_ok=True)
    for which, clip in CLIPS_OF.items():
        for v in ("success", "glitch", "failure"):
            (rs.CLIPS / f"{clip}-{v}.json").write_text(json.dumps(rs.drawn(clip, v), indent=1) + "\n", encoding="utf-8")
            print("wrote", clip, v)


def main(which):
    clip = CLIPS_OF[which]
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    variant = argv[0] if argv else "success"
    sc = bpy.context.scene
    sc.render.fps = FPS
    n = int(round(rs.D(clip)[variant] * FPS))
    sc.frame_start, sc.frame_end = 0, n
    ALL[which][1](variant, n)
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
