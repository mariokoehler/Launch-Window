"""The direct-ascent craft's deployment off the Saturn V's S-IVB (`gemini-da-deployment`; saturn5.py's `LW_SAT5_TOP=da`, the
user's, 2026-12-11: the Gemini direct ascent's Earth-orbit tests on the Saturn V; shots/lunar-gemini.md): sat_lunar.py's story
(Ranger's, in the game's clip's timings): over the Earth, the S-IVB with its instrument unit falls back on its thrusters' push
and turns slowly, the craft goes on (from 1.8 s; glitch: 2.3); failure: the bolts fire and nothing parts.

    blender -b --python assets-raw/3d/scripts/gda_deploy.py -- <variant> [first last] [--still t] | --sidecars
"""
import json
import math
import os
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Quaternion, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import biosat_return  # noqa: E402
import common  # noqa: E402
import launch_clip  # noqa: E402
import ranger_space as rs  # noqa: E402
import saturn5  # noqa: E402

if os.environ.get("LW_SAT5_KIND") == "nova":            # the Nova's (nova.py): its S-IVB with the payload adapter, the craft
    import nova as saturn5  # noqa: E402,F811           # on its retrograde module
import space_fx  # noqa: E402
import style_tests  # noqa: E402

FPS = 30
smooth = launch_clip.smooth
CLIP = DRAWN = "gemini-da-deployment"
if os.environ.get("LW_SAT5_KIND") == "nova":
    CLIP, DRAWN = "gemini-da-nova-deployment", "gemini-da-deployment-stack"
CAM = ((Vector((2.0, -34.0, 5.5)), Vector((2.0, 0, 0))), (Vector((8.0, -40.0, 7.5)), Vector((7.0, 0, 0.3))))


CLEAR = 1.6     # seconds after parting before the S-IVB turns: the stages 1.6 m apart (the upper stage's engines hang 0.4 m into
#                 its adapter)


def rocket():
    """The S-IVB with its instrument unit and the craft on it, along +X, the IU's top at the origin."""
    root = saturn5.build(common.collection("sat5"))
    for k in ("s1", "s2"):                               # (the S-IC and the S-II went in the ascent)
        top = bpy.data.objects[f"sat5-{k}"]
        for o in [top] + list(top.children_recursive):
            bpy.data.objects.remove(o, do_unlink=True)
    root.matrix_world = Matrix.Rotation(math.radians(90), 4, "Y") @ Matrix.Translation((0, 0, -getattr(saturn5, "SEP", saturn5.IU[1])))
    bpy.context.view_layer.update()
    return root


def build_deploy(variant, n):
    rs.fresh()
    launch_clip.VOLUME_RANGE = (0.3, 300.0)
    globe, air = rs.space(1.8e5, (25.0, -50.0))
    biosat_return.earth_turn(globe, air, n, math.radians(0.065) * 6)
    rocket()
    cam = style_tests.camera(location=tuple(CAM[0][0]), target=tuple(CAM[0][1]), lens=30)
    cam.data.clip_start, cam.data.clip_end = 0.5, 2.0e7
    s4 = bpy.data.objects["sat5-s4"]
    st = bpy.data.objects["stack"]
    s0 = rs.unparent(st)
    c0 = s4.matrix_world.copy()
    mid = Vector((-(getattr(saturn5, "SEP", saturn5.IU[1]) - (saturn5.S4[0] + saturn5.S4_CONE + saturn5.IU[0]) / 2), 0, 0))     # the S-IVB's middle
    tumble = Vector((0.2, 1.0, 0.3)).normalized()
    for f in range(n + 1):
        t = f / FPS
        u = rs.parted(variant, t)
        back = -0.5 * u - 0.15 * u * u                    # its thrusters push the spent S-IVB back
        w = max(0.0, u - CLEAR)                           # (straight back first: it turned at once and swung through the
        #                                                   upper stage's engines; the user, 2026-12-10)
        turn = Matrix.Translation(mid) @ Quaternion(tumble, math.radians(5) * w * w / (w + 0.5)).to_matrix().to_4x4()             @ Matrix.Translation(-mid)
        rs.keyed(s4, f, Matrix.Translation((back, 0, 0)) @ turn @ c0)
        rs.keyed(st, f, Matrix.Translation((0.35 * u, 0, 0)) @ s0)
    sep = rs.SEPARATE[variant]
    space_fx.gas(common.collection("puffs"), "sep", Vector((0, 0, 0)), int(round((sep if sep is not None else rs.SEPARATE["success"]) * FPS)),
                 n, count=12 if sep is not None else 4, reach=2.2 if sep is not None else 0.8, size=0.45)   # (the failure: the
    # bolts fire, a wisp, and nothing parts)
    for f in range(n + 1):
        u = smooth((f / FPS - 0.5) / 5.0)
        rs.cam_keys(cam, f, CAM[0][0].lerp(CAM[1][0], u), CAM[0][1].lerp(CAM[1][1], u))
    rs.blur()


def write_sidecars():
    rs.CLIPS.mkdir(parents=True, exist_ok=True)
    for v in ("success", "glitch", "failure"):
        p = rs.CLIPS / f"{CLIP}-{v}.json"
        p.write_text(json.dumps(rs.deploy_sidecar(DRAWN, v), indent=1) + "\n", encoding="utf-8")
        print("wrote", p)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--sidecars" in argv:
        write_sidecars()
        return
    variant = argv[0] if argv else "success"
    sc = bpy.context.scene
    sc.render.fps = FPS
    n = int(round(rs.D(DRAWN)[variant] * FPS))
    sc.frame_start, sc.frame_end = 0, n
    build_deploy(variant, n)
    sc.frame_start, sc.frame_end = 0, n
    if "--still" in argv:
        t = float(argv[argv.index("--still") + 1])
        launch_clip.render_still(variant, t, launch_clip.FRAMES.parent / "previews" / CLIP / f"{variant}-{t:.2f}.png")
    else:
        nums = [int(a) for a in argv[1:3] if a.lstrip("-").isdigit()]
        launch_clip.render_frames(variant, *(nums + [None, None])[:2], clip=CLIP)
