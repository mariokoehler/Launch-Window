"""The lunar module's tests in Earth orbit (#159, #160; shots/apollo.md), through lk_space.py's builders (the LK's tests: the
same drawn timings) with saturn5.py's LM in the LK's place:
- **the engine tests** (`apollo-lm-engine-test`, Apollo 5's; `apollo-lander-engine-test`, Apollo 9's): the descent engine's
  burn (the LK's Blok E story; the LM has no backup engine: the backups' flames are drawn at nothing);
- **the staging** (`apollo-lm-staging`, `apollo-lander-staging`): the ascent stage lifts off the descent stage on its own
  engine (Apollo 5's "fire in the hole");
- **the ascent engine's test** (`apollo-lm-ascent-test`): the ascent stage alone, its engine burning (the engine test's story);
- **in orbit** (`apollo-lm-earth-orbit`, `-earth-orbit-asc`): the LM (or its ascent stage) in Earth orbit.

    blender -b --python assets-raw/3d/scripts/alm_<which>.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/apollo_lm.py -- --sidecars
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy  # noqa: E402

import common  # noqa: E402
import launch_clip  # noqa: E402
import lk  # noqa: E402
import lk_space  # noqa: E402
import mercury_space as ms  # noqa: E402
import ranger_space as rs  # noqa: E402
import saturn5  # noqa: E402

FPS = 30
ASC_AT = 1.7                                              # (saturn5.lm's ascent stage seat)
if saturn5.craft_models.APOLLO_LM_ON:                     # (the user's LM: its interstage plane)
    ASC_AT = saturn5.craft_models.LM_ASC_AT
MODE = {"main": "descent", "ascent_only": False}


def lm_as_lk(col, name="lk"):
    """saturn5's LM named as the LK: `lk-lpu` its descent stage, `lk-asc` its ascent stage, `lk-main` the engine the clip
    burns (MODE["main"]), `lk-backup0/1` stand-ins at it, drawn at nothing (the LM had no backup engine)."""
    root = saturn5.lm(col, name="lm")
    bpy.data.objects["lm-descent"].name = "lk-lpu"
    bpy.data.objects["lm-ascent"].name = "lk-asc"
    main = bpy.data.objects["lm-descent-engine" if MODE["main"] == "descent" else "lm-ascent-engine"]
    main.name = "lk-main"
    for k in range(2):
        b = common.empty(f"lk-backup{k}", col, main)
        b.scale = (0.001,) * 3
    if MODE["ascent_only"]:
        for o in [bpy.data.objects["lk-lpu"]] + list(bpy.data.objects["lk-lpu"].children_recursive):
            o.hide_render = True
    return root


lk_space.craft = lm_as_lk
ms.CRAFT = lm_as_lk
lk.H_LPU = ASC_AT                                         # (the pyros between the stages, lk_space's staging)


def _with(main, ascent_only, build):
    def run(v, n):
        MODE["main"], MODE["ascent_only"] = main, ascent_only
        ms.CRAFT = lm_as_lk
        build(v, n)
    return run


CLIPS_OF = {"engine": "apollo-lm-engine-test", "engine9": "apollo-lander-engine-test", "staging": "apollo-lm-staging",
            "staging9": "apollo-lander-staging", "ascent_test": "apollo-lm-ascent-test", "orbit": "apollo-lm-earth-orbit",
            "orbit_asc": "apollo-lm-earth-orbit-asc"}
BUILD = {"engine": _with("descent", False, lk_space.build_engine_test), "engine9": _with("descent", False, lk_space.build_engine_test),
         "staging": _with("ascent", False, lk_space.build_staging), "staging9": _with("ascent", False, lk_space.build_staging),
         "ascent_test": _with("ascent", True, lk_space.build_engine_test), "orbit": _with("descent", False, ms.build_orbit),
         "orbit_asc": _with("ascent", True, ms.build_orbit)}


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
