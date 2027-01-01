"""The N1's head block in space (the 7K-L3's Moon flights, #144-149; shots/n1.md): from Block V's let-go to the LOK alone.
- `n1-deployment`: the head block (Block G, Block D in its shroud, the LK's shell, the LOK) off Block V, whose adapter stays;
- `n1-parking-orbit`: the same stack circling;
- `n1-tli`: Block G's NK-31 burns for the Moon;
- `n1-blok-d-separation`: at the Moon, Block G long gone: the LOK leaves Block D and the empty shell (the flights without a lander).
The timings are zond5_flight.py's, mercury_space.py's and soyuz_space.py's, those of the clips they replace. The LK rides
unseen in its closed shell, so one set of clips serves the flights with and without it.

    blender -b --python assets-raw/3d/scripts/n1_<deploy|orbit|tli|bdsep>.py -- <variant> [first last] [--still t[,t..]]
    blender -b --python assets-raw/3d/scripts/n1_space.py -- --sidecars
"""
import json
import math
import os
import sys
from pathlib import Path

os.environ["LW_SOYUZ"] = "lok"

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import biosat_return  # noqa: E402
import common  # noqa: E402
import craft_models  # noqa: E402
import earth  # noqa: E402
import eor_moon  # noqa: E402
import exhaust  # noqa: E402
import launch_clip  # noqa: E402
import mercury_space as ms  # noqa: E402
import n1  # noqa: E402
import soyuz  # noqa: E402
import soyuz_space as ss  # noqa: E402
import space_fx  # noqa: E402
import style_tests  # noqa: E402
import vostok_flight  # noqa: E402
import zond5_flight as z5  # noqa: E402

FPS = 30
smooth = launch_clip.smooth
LAY = Matrix.Rotation(math.radians(90), 4, "Y")             # the head block's +Z along +X
JOINT_V, JOINT_LOK, TIP = 5.8, 22.54, 32.6                  # above Block V's top: the adapter's rim, the shell's rim, the nose
STAGES = ("L3_BlockG", "L3_BlockG_Engine", "L3_ShellG", "L3_ShellD", "L3_BlockD", "L3_BlockD_SOZ_1", "L3_BlockD_SOZ_2",
          "L3_ShellLK", "L3_ShellLK_Hatch", "L3_Exit_BG_Main")
CLIPS = {"deploy": "n1-deployment", "orbit": "n1-parking-orbit", "tli": "n1-tli", "bdsep": "n1-blok-d-separation"}
OLD = {"deploy": "soyuz-lok-deployment", "orbit": "soyuz-lok-earth-orbit-stage", "tli": "soyuz-lok-tli",
       "bdsep": "soyuz-lok-blok-d-separation-moon"}         # whose timings they keep


def head(col, block_g=True, adapter=False):
    """The head block without its fairing: `L3_Root` (z 0 Block V's top), the LOK under its own empty `lok`."""
    want = ["L3_Root"] + [x for x in STAGES if block_g or not x.startswith(("L3_BlockG", "L3_ShellG", "L3_ShellD", "L3_Exit_BG"))]
    if adapter:
        want.append("L3_Adapter")
    for o in n1._load(n1.HEAD, lambda x: x in want):
        col.objects.link(o)
    root = bpy.data.objects["L3_Root"]
    lok = soyuz.build(col, "lok", root)[0]
    lok.matrix_basis = Matrix.Translation((0, 0, JOINT_LOK + craft_models.LOKM_AT))
    bpy.context.view_layer.update()
    return root, lok


def loose(o):
    m = o.matrix_world.copy()
    o.parent = None
    o.matrix_world = m
    return m


def build_deploy(variant, n):
    z5.fresh()
    launch_clip.VOLUME_RANGE = (1.0, 300.0)
    c0, a0 = Vector((14.0, -40.0, 5.0)), Vector((11.0, 0.0, 0.6))
    c1, a1 = Vector((10.0, -54.0, 9.0)), Vector((8.0, 0.0, -0.8))
    cam = style_tests.camera(location=tuple(c0), target=tuple(a0), lens=30)
    globe, air = z5.space(2.0e5, (5.0, 90.0))
    biosat_return.earth_turn(globe, air, n, math.radians(0.065) * 6)
    col = common.collection("n1")
    v = n1._load(n1.ROCKET, lambda x: x == "N1_Root" or x.startswith("N1_BlockV") and "Skirt" not in x)
    for o in v:
        col.objects.link(o)
    root, lok = head(common.collection("l3"), adapter=True)
    bpy.context.view_layer.update()
    stage = bpy.data.objects["N1_Root"]
    stage.matrix_world = LAY @ Matrix.Translation((0, 0, -n1.HEAD_Z))
    root.matrix_world = LAY
    bpy.context.view_layer.update()
    ad = bpy.data.objects["L3_Adapter"]
    a_m = ad.matrix_world.copy()
    ad.parent = stage
    ad.matrix_world = a_m
    bpy.context.view_layer.update()
    r0, s0 = root.matrix_world.copy(), stage.matrix_world.copy()
    pcol = common.collection("puffs")
    start = z5.DS_RETRY if variant == "glitch" else z5.DS_SEP
    for f in range(n + 1):
        t = f / FPS
        u = 0.0 if variant == "failure" else max(0.0, t - start)          # (it never parts: the bolts fire, nothing moves)
        z5.keyed(root, f, Matrix.Translation((0.9 * u, 0, 0)) @ r0)
        b = 0.0 if variant == "failure" else max(0.0, t - (start + 0.4))
        z5.keyed(stage, f, Matrix.Translation((-0.6 * b, 0, 0)) @ s0)
        k = smooth((t - 2.0) / (z5.DS_D["success"] - 2.0))
        z5.cam_keys(cam, f, c0.lerp(c1, k), a0.lerp(a1, k))
    for tt, weak in ((start, variant == "failure"),):
        for k in range(12):                                                # round the joint
            a = math.radians(30 * k + 20)
            d = Vector((0, math.cos(a), math.sin(a)))
            space_fx.gas(pcol, f"sep{tt}-{k}", Vector((JOINT_V, 0, 0)) + d * 2.7, int(round(tt * FPS)), n, count=2 if weak else 4,
                         reach=0.4 if weak else 0.9, size=0.5 if weak else 0.9, along=d, seed=k)
    z5.blur()


def build_orbit(variant, n):
    mid = 18.0
    ms.CRAFT = lambda col, name="l3": _centred(col, mid)

    def extra(cap, pcol, n):
        if variant == "failure":                                           # a tank of Block G gives way: a burst at its side
            fb = int(round(4.433 * FPS))
            bpy.context.scene.frame_set(fb)
            at = cap.matrix_world @ Vector((0, 0, 9.0 - mid)) + Vector((0, -2.9, 0.4))
            space_fx.gas(pcol, "burst", at, fb, n, count=14, reach=2.6, size=1.5, along=Vector((0, -0.6, 0.5)), opacity=0.6)
    steady = ms.hold(ms.NOSE_UP, wob_from=2.9, settle=4.4, drift=math.radians(10))

    def attitude(v, t):                                                    # (a 30 m stack: it turns slowly, faster after the burst)
        if v != "failure" or t <= 2.5:
            return steady(v, t)
        a = math.radians(13) * (t - 2.5) * smooth((t - 2.5) / 1.2) + math.radians(9) * max(0.0, t - 4.433)
        return Matrix.Rotation(a, 4, Vector((0.4, 1, 0.3)).normalized()) @ ms.NOSE_UP
    ms.orbit_clip(variant, n, attitude, {}, extra=extra, cam=(Vector((21.0, -42.0, 9.0)), Vector((0.0, 0.0, 1.5))))
    launch_clip.VOLUME_RANGE = (1.0, 300.0)


def _centred(col, mid):
    holder = common.empty("l3-mid", col)
    root, lok = head(col)
    root.parent = holder
    root.matrix_basis = Matrix.Translation((0, 0, -mid))
    bpy.context.view_layer.update()
    return holder


def build_tli(variant, n):
    z5.fresh()
    launch_clip.VOLUME_RANGE = (1.0, 300.0)
    c0, a0 = Vector((9.0, -37.0, 8.0)), Vector((12.5, 0.0, 0.0))
    cam = style_tests.camera(location=tuple(c0), target=tuple(a0), lens=30)
    globe, air = z5.space(2.0e5, (0.0, 100.0))
    biosat_return.earth_turn(globe, air, n, math.radians(0.065) * 6)
    root, lok = head(common.collection("l3"))
    root.matrix_world = LAY
    bpy.context.view_layer.update()
    excol = common.collection("exhaust")
    e = common.empty("blockg-flame", excol, bpy.data.objects["L3_Exit_BG_Main"], (0, 0, 0))
    exhaust.flame(e, excol, nozzle_r=1.0, length=17.0, name="flame-blockg")
    fired = variant != "failure"
    fire, end = z5.TL_FIRE, z5.TL_SHORT if variant == "glitch" else z5.TL_END
    r0 = root.matrix_world.copy()
    base = (globe.matrix_world.copy(), air.matrix_world.copy())
    for f in range(n + 1):
        t = f / FPS
        on = fired and fire <= t < end
        z5.key_flame(e, f, (min(1.0, (t - fire) / 0.15) * (1 + 0.05 * math.sin(f * 3.3))) if on else 0.0, 1.05)
        b = max(0.0, min(t, end) - fire) if fired else 0.0
        push = 0.5 * 3.0 * b * b + (3.0 * (end - fire) * max(0.0, t - end) if fired and t > end else 0.0)
        dx = push * 0.3
        z5.keyed(root, f, Matrix.Translation((dx, 0, 0)) @ r0)
        earth.key_moved(globe, air, Vector((0, 0, -2.0e4 * b * b)), f, base)
        z5.cam_keys(cam, f, c0 + Vector((dx * 0.8, 0, 0)), a0 + Vector((dx, 0, 0)))
    z5.blur()


def build_bdsep(variant, n):
    ms.CRAFT = lambda col, name="l3": head(col, block_g=False)[0]
    root, _, _ = eor_moon.moon_capsule_scene()
    launch_clip.VOLUME_RANGE = (1.0, 200.0)
    root.matrix_world = LAY @ Matrix.Translation((0, 0, -21.5))
    bpy.context.view_layer.update()
    lok = bpy.data.objects["soyuz"]
    s0 = loose(lok)
    r0 = root.matrix_world.copy()
    c0, a0 = Vector((3.5, -25.0, 5.0)), Vector((1.0, 0.0, -0.4))
    cam = style_tests.camera(location=tuple(c0), target=tuple(a0), lens=30)
    cam.data.clip_start, cam.data.clip_end = 0.1, 5.0e6
    pcol = common.collection("puffs")
    go = {"success": ss.DP_PART, "glitch": ss.DP_RETRY, "failure": None}[variant]
    joint = Vector((JOINT_LOK - 21.5, 0, 0))
    for f in range(n + 1):
        t = f / FPS
        u = 0.0 if go is None else max(0.0, t - go)
        ms.keyed(lok, f, Matrix.Translation((0.7 * u, 0, 0)) @ s0)
        ms.keyed(root, f, Matrix.Translation((-0.45 * u, 0, 0)) @ Matrix.Rotation(math.radians(4) * u, 4, "X") @ r0)
        ms.cam_keys(cam, f, c0 + Vector((0.2, -0.9, 0.15)) * t, a0 + Vector((0.1, 0, 0)) * t)
    for tt, weak in ((ss.DP_BOLTS, False),) + (((ss.DP_RETRY, False),) if variant == "glitch" else ()):
        for k in range(12):
            a = math.radians(30 * k + 20)
            d = Vector((0, math.cos(a), math.sin(a)))
            space_fx.gas(pcol, f"bolts{tt}-{k}", joint + d * 1.35, int(round(tt * FPS)), n, count=1 if weak else 3, reach=0.25 if weak else 0.5,
                         size=0.3 if weak else 0.5, along=d, seed=k)
    vostok_flight.blur()


BUILD = {"deploy": build_deploy, "orbit": build_orbit, "tli": build_tli, "bdsep": build_bdsep}


def sidecar(which, v):
    d = json.loads((z5.CLIPS / f"{OLD[which]}-{v}.json").read_text(encoding="utf-8"))
    if which == "bdsep" and v == "failure":                                # (it holds: nothing collides)
        for c in d["cues"]:
            if c["sound"] == "radio-collision":
                c["sound"] = "radio-separation-failed"
    return d


def main(which):
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    variant = argv[0] if argv else "success"
    clip = CLIPS[which]
    d = json.loads((z5.CLIPS / f"{clip}-{variant}.json").read_text(encoding="utf-8"))["duration"]
    sc = bpy.context.scene
    sc.render.fps = FPS
    n = int(round(d * FPS))
    sc.frame_start, sc.frame_end = 0, n
    BUILD[which](variant, n)
    sc.frame_start, sc.frame_end = 0, n
    if "--still" in argv:
        for t in argv[argv.index("--still") + 1].split(","):
            launch_clip.render_still(variant, float(t), launch_clip.FRAMES.parent / "previews" / clip / f"{variant}-{float(t):.2f}.png")
    else:
        nums = [int(a) for a in argv[1:3] if a.lstrip("-").isdigit()]
        launch_clip.render_frames(variant, *(nums + [None, None])[:2], clip=clip)


if __name__ == "__main__":
    if "--sidecars" in sys.argv:
        for w, c in CLIPS.items():
            for v in ("success", "glitch", "failure"):
                (z5.CLIPS / f"{c}-{v}.json").write_text(json.dumps(sidecar(w, v), indent=1) + "\n", encoding="utf-8")
                print("wrote", c, v)
