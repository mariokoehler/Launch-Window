"""Luna 3 from the staging to the far side (`luna-3-deployment`, `-tpi`, `-trans-lunar-coast`, `-lunar-flyby`; the
ascent is luna2_ascent.py with `LW_CLIP=luna-3-ascent`), three variants each, as frames, timed to the drawn sidecars
(Luna 2's timings; the flyby's Pioneer 4's). Luna 2's clips (luna2_space.py) with the E-2A in place of the E-1
(`LW_LUNA_PROBE`; never on the user's Luna 2, `LW_LUNA2_MODEL`, whose fairing can't hold it). (shots/luna-3.md)
- flyby: past the Moon's far side, sunlit (it was new Moon from the Earth), the probe turning its camera's port
  to it. Glitch: its pointing drifts and the jets bring it back. Failure: it drifts and the Moon slides away.

    blender -b --python assets-raw/3d/scripts/l3_<deploy|tpi|coast|flyby>.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/luna3_space.py -- --sidecars
"""
import json
import math
import os
import sys
from pathlib import Path

os.environ["LW_PREFIX"] = "luna-3"
os.environ["LW_LUNA_PROBE"] = "e2a"
os.environ["LW_LUNA2_MODEL"] = ""

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402
import launch_clip  # noqa: E402
import luna2_space  # noqa: E402
import luna3_probe  # noqa: E402
import moon  # noqa: E402
import ranger_space as rs  # noqa: E402
import style_tests  # noqa: E402
import vostok_flight  # noqa: E402

FPS = 30
MOON_SCALE = 0.05
smooth = launch_clip.smooth
rs.SHIP = lambda col: luna3_probe.build(col)
rs.VIEW = 0.55

FB_TURN, FB_FORK, FB_JETS = (0.6, 2.4), 3.5, 4.033


def build_flyby(variant, n):
    rs.fresh()
    launch_clip.VOLUME_RANGE = (0.1, 120.0)
    rs.black_space(sun_elev=10, sun_rot=200)
    cam = style_tests.camera(location=(-5.0, -7.0, 1.6), target=(8.0, 2.5, 0.0), lens=35)
    cam.data.clip_start, cam.data.clip_end = 0.1, 5.0e6
    dist = 6.5e7 * MOON_SCALE * 0.1                   # the photographs were taken from about 65,000 km (drawn nearer)
    m = moon.build(common.collection("moonf"), Vector((dist, dist * 0.25, 0)), Vector((-1, -0.25, 0)).normalized(), turn=180.0)
    m.scale = (MOON_SCALE,) * 3
    bpy.context.view_layer.update()
    base = m.matrix_world.copy()
    p = luna3_probe.build(common.collection("luna3"))
    if bpy.data.objects.get("luna3-model-L3_Probe") is not None:    # the user's Luna 3: the porthole's leaves open as it turns
        import craft_models
        for f in range(n + 1):
            craft_models.luna3_set("luna3-model-", leaves=smooth((f / FPS - FB_TURN[0]) / (FB_TURN[1] - FB_TURN[0])), frame=f)
    toward = Vector((1, 0.25, 0)).normalized()
    pcol = common.collection("puffs")
    for f in range(n + 1):
        t = f / FPS
        slide = Vector((0, -dist * 0.05 * (t / 6.4), 0))
        if variant == "failure" and t > FB_FORK:
            slide += Vector((0, -dist * 0.35 * smooth((t - FB_FORK) / 2.5), dist * 0.1 * smooth((t - FB_FORK) / 2.5)))
        m.matrix_world = Matrix.Translation(slide) @ base
        m.keyframe_insert("location", frame=f)
        # turning its port to the Moon (from side-on), then holding it there
        aim = Vector((0, -1, 0.3)).normalized().lerp(toward, smooth((t - FB_TURN[0]) / (FB_TURN[1] - FB_TURN[0]))).normalized()
        off = 0.0
        if variant == "glitch" and t > FB_FORK:
            off = math.radians(30) * smooth((t - FB_FORK) / 0.4) * (1 - smooth((t - FB_JETS - 0.1) / 0.8))
        if variant == "failure" and t > FB_FORK:
            off = math.radians(70) * smooth((t - FB_FORK) / 2.0)
        att = Matrix.Rotation(off, 4, "Z") @ Vector((0, 0, 1)).rotation_difference(aim).to_matrix().to_4x4()
        rs.keyed(p, f, att)
        rs.cam_keys(cam, f, Vector((-5.0, -7.0, 1.6)) + Vector((0.05, 0.03, 0)) * t, Vector((8.0, 2.5, 0.0)))
    if variant != "success":
        vostok_flight.jets(pcol, "jet", Vector((0.3, 0.6, 0.2)), int(round(FB_JETS * FPS)), n, Vector((0, 1, 0)), 81)
    rs.blur(0.2)


CLIPS_OF = {"deploy": "luna-3-deployment", "tpi": "luna-3-tpi", "coast": "luna-3-trans-lunar-coast", "flyby": "luna-3-lunar-flyby"}
BUILD = {"deploy": luna2_space.build_deploy, "tpi": luna2_space.build_tpi, "coast": rs.build_coast, "flyby": build_flyby}


def write_sidecars():
    rs.CLIPS.mkdir(parents=True, exist_ok=True)
    for which, clip in CLIPS_OF.items():
        for v in ("success", "glitch", "failure"):
            p = rs.CLIPS / f"{clip}-{v}.json"
            d = rs.deploy_sidecar(clip, v) if which == "deploy" else rs.drawn(clip, v)
            p.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8")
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
