"""The lunar Gemini stacks' deployment off the three-stage Saturn IB's S-IVB (shots/lunar-gemini.md, 13):
`gemini-lpm-saturn-deployment` (saturn1.py's "1b-lpm": the Centaur with the propulsion module and Gemini) and
`transtage-saturn-deployment` ("1b-transtage": the Transtage, its shroud gone in the ascent). Ranger's story
(ranger_space.build_deploy) in the game's clips' timings (`gemini-lpm-deployment`, `transtage-deployment`): over the Earth,
the S-IVB with its instrument unit and adapter falls back on its thrusters' push and turns slowly, the stack goes on (from
1.8 s; glitch: 2.3); failure: the bolts fire and nothing parts. `gemini-eor-deployment` ("1b-eor": Gemini EOR's stack on
the Saturn IB, the user's, 2026-12-11) the same; with `LW_SAT_INSERTION`, `gemini-eor-insertion`: the scene with nothing
parting, the S-IVB's J-2 burning the stack into orbit (lunar_gemini_space.py's insertion on the Titan's core, its timings).

    blender -b --python assets-raw/3d/scripts/<glsat|ttsat>_deploy.py -- <variant> [first last] [--still t] | --sidecars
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
import saturn1  # noqa: E402
import space_fx  # noqa: E402
import style_tests  # noqa: E402

FPS = 30
smooth = launch_clip.smooth
INSERTION = bool(os.environ.get("LW_SAT_INSERTION"))
CLIP = {"1b-lpm": "gemini-lpm-saturn-deployment", "1b-transtage": "transtage-saturn-deployment",
        "1b-eor": "gemini-eor-insertion" if INSERTION else "gemini-eor-deployment"}[saturn1.KIND]
DRAWN = {"1b-lpm": "gemini-lpm-deployment", "1b-transtage": "transtage-deployment",
         "1b-eor": CLIP}[saturn1.KIND]   # (the game's: its timings)
CAM = {"1b-lpm": ((Vector((2.0, -30.0, 5.0)), Vector((2.0, 0, 0))), (Vector((7.0, -35.0, 7.0)), Vector((6.0, 0, 0.3)))),
       "1b-eor": ((Vector((1.0, -24.0, 4.5)), Vector((1.0, 0, 0))), (Vector((5.0, -28.0, 6.0)), Vector((4.5, 0, 0.3)))),
       "1b-transtage": ((Vector((0.0, -21.0, 4.0)), Vector((0.0, 0, 0))), (Vector((4.0, -25.0, 5.5)), Vector((3.0, 0, 0.2))))}[saturn1.KIND]


CLEAR = 1.6     # seconds after parting before the S-IVB turns: the stages 1.6 m apart (the upper stage's engines hang 0.4 m into
#                 its adapter)


def rocket():
    """The S-IVB (its instrument unit and adapter) with the stack on it, along +X, the adapter's top at the origin."""
    root = saturn1.build(common.collection("sat1"))
    for o in [bpy.data.objects["sat1-s1-stage"]] + list(bpy.data.objects["sat1-s1-stage"].children_recursive):
        bpy.data.objects.remove(o, do_unlink=True)
    for half in ("a", "b"):                              # (the shroud went in the ascent)
        h = bpy.data.objects.get(f"sat1-fairing-{half}")
        if h is not None:
            for o in [h] + list(h.children_recursive):
                bpy.data.objects.remove(o, do_unlink=True)
    root.matrix_world = Matrix.Rotation(math.radians(90), 4, "Y") @ Matrix.Translation((0, 0, -saturn1.ADAPTER[1]))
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
    s4 = bpy.data.objects["sat1-s4-stage"]
    st = bpy.data.objects["stack"]
    s0 = rs.unparent(st)
    c0 = s4.matrix_world.copy()
    mid = Vector((-(saturn1.ADAPTER[1] - (saturn1.S4[0] + saturn1.S4[1]) / 2), 0, 0))     # the S-IVB's middle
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


def build_insertion(variant, n):
    """The stack still on the S-IVB, its J-2 burning it into orbit (lit 1.0 s; glitch: cut at 2.6; failure: it sputters and
    a burst at 3.27): the deployment's scene with nothing parting, the camera drawn back to show the stage's flame."""
    import exhaust
    import gemini_space as gs
    import random
    sep = dict(rs.SEPARATE)
    rs.SEPARATE.update({k: 1.0e3 for k in sep})           # (never, within the clip)
    gas = space_fx.gas
    space_fx.gas = lambda pcol, name, at, f0, n_, *a, **k: None if f0 > n_ else gas(pcol, name, at, f0, n_, *a, **k)
    try:
        build_deploy(variant, n)
    finally:
        rs.SEPARATE.update(sep)
        space_fx.gas = gas
    excol = common.collection("exhaust")
    j2 = bpy.data.objects["sat1-s4-chamber0"]
    e = common.empty("ins-exit", excol, j2, (0, 0, 0))
    exhaust.flame(e, excol, nozzle_r=0.6, length=9.0, name="ins-flame")
    rnd = random.Random(11)
    end = 4.6 if variant == "success" else (gs.IN_CUT if variant == "glitch" else gs.IN_BANG)
    for f in range(n + 1):
        t = f / FPS
        on = gs.IN_FIRE <= t < end
        k = min(1.0, (t - gs.IN_FIRE) / 0.12) * (1 + 0.05 * math.sin(f * 3.1)) if on else 0.0
        if variant == "failure" and t > 2.5 and on:
            k *= 0.4 + 0.6 * rnd.random()
        rs.key_flame(e, f, k, 1.0)
    bpy.context.scene.frame_set(0)
    bpy.context.view_layer.update()
    at = j2.matrix_world.to_translation()
    if variant == "failure":
        space_fx.gas(common.collection("puffs"), "bang", at, int(round(gs.IN_BANG * FPS)), n, count=12, reach=2.4, size=0.5,
                     opacity=0.7)
    cam = bpy.context.scene.camera
    cam.animation_data_clear()
    nose, tail = 12.0, at.x - 10.0
    mid, span = (nose + tail) / 2, nose - tail
    for f in range(n + 1):
        u = smooth((f / FPS - 0.3) / 5.5)
        rs.cam_keys(cam, f, Vector((mid - 0.08 * span + 0.10 * span * u, -0.8 * span, 0.2 * span)),
                    Vector((mid + 0.04 * span * u, 0, 0.0)))


def write_sidecars():
    if INSERTION:                                        # (the insertion's sidecars are lunar_gemini_space's, its timings kept)
        return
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
    (build_insertion if INSERTION else build_deploy)(variant, n)
    sc.frame_start, sc.frame_end = 0, n
    if "--still" in argv:
        t = float(argv[argv.index("--still") + 1])
        launch_clip.render_still(variant, t, launch_clip.FRAMES.parent / "previews" / CLIP / f"{variant}-{t:.2f}.png")
    else:
        nums = [int(a) for a in argv[1:3] if a.lstrip("-").isdigit()]
        launch_clip.render_frames(variant, *(nums + [None, None])[:2], clip=CLIP)
