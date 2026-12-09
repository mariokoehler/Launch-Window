"""The LK's uncrewed Earth-orbit test (Kosmos 379's T2K; shots/lk.md), after the pad (lkp_*.py):
- **insertion** (`lk-insertion`): the Block I's last burn with the LK on it, the fairing gone (1.6 to 2.4 s); glitch: it cuts
  out at 1.95 and relights at 2.7, to 3.3; failure: the relight only sputters (2.7 to 2.85), a burst at 3.27;
- **deployment** (`lk-deployment`): the bolts at 1.0 s in every variant, the LK parts at 1.8 (the fork); glitch: they hold, a second try (2.3)
  parts it; failure: it never parts;
- **Earth orbit** (`lk-earth-orbit`): mercury_space.py's with the LK;
- **engine test** (`lk-engine-test`): the Blok E lights at 0.8, its main nozzle and the backup's two together, the backup
  shutting down at 1.4; it burns to 3.4, the lander climbing; glitch: the main nozzle sputters (0.95) while the backup
  carries it, steady from 1.6; failure: the same, and both go out at 1.6;
- **staging** (`lk-staging`): the Blok E lights at 0.8 and the ascent stage climbs off the landing unit, which drifts
  and turns; glitch: it sputters (0.95) and lights properly at 1.6; failure: the same, and the stages don't part: the stack
  tumbles and the engine stops at 2.8;
- **high orbit** (`lk-high-orbit`): the ascent stage alone far out (Kosmos 379's apogee reached about 14,000 km);
  glitch: its attitude drifts and is caught (3.4); failure: a slow tumble.

    blender -b --python assets-raw/3d/scripts/lks_<which>.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/lk_space.py -- --sidecars
"""
import json
import math
import os
import random
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402
import exhaust  # noqa: E402
import launch_clip  # noqa: E402
import lk  # noqa: E402
import mercury_space as ms  # noqa: E402
import r7  # noqa: E402
import ranger_space as rs  # noqa: E402
import space_fx  # noqa: E402
import style_tests  # noqa: E402

FPS = 30
smooth = launch_clip.smooth
keyed = rs.keyed
STAGE = {"lpu": True}


def craft(col, name="lk"):
    root = lk.build(col, name=name)
    if not STAGE["lpu"]:
        for o in [bpy.data.objects[f"{name}-lpu"]] + list(bpy.data.objects[f"{name}-lpu"].children_recursive):
            o.hide_render = True
    return root


ms.CRAFT = craft
ms.CAM_SCALE = 1.9
ms.JET_AT = Vector((1.25, 0.0, lk.H_LPU + lk.H_E + 0.6))
SIDE = Matrix.Rotation(math.radians(90), 4, "Y")        # +Z (up the lander) along +X


def blocki(col):
    """The Block I alone (2.66 m across, about 6.7 m), its top at the origin, its engine aft (-Z)."""
    m = common.material("bi-grey", (0.72, 0.72, 0.7), roughness=0.45, metallic=0.3)
    nz = common.material("bi-nozzle", (0.08, 0.06, 0.05), roughness=0.4, metallic=0.9)
    root = common.empty("blocki", col)
    common.mesh_object("blocki-body", common.lathe([(0.0, -6.7), (1.18, -6.7), (1.33, -6.3), (1.33, 0.0), (0.0, 0.0)], 64), col, m, root,
                       smooth_angle=30)
    ch = common.mesh_object("blocki-chamber", r7._chamber(0.42, 0.9), col, nz, root, smooth_angle=50)
    ch.location = (0, 0, -6.7)
    import craft_models
    if os.environ.get("LW_SOYUZ") == "ok" and craft_models.SOYUZ7K_ON:     # (the 7K-OK's clips: the user's 11A511's Block I)
        craft_models.soyuz_blocki(root)
    elif os.environ.get("LW_SOYUZ", "") in ("", "lok") and craft_models.L3LK_ON:   # (the LK's clips, and the LK with the LOK docked
        #                                                    (lk_crew.py; its placeholder until 2026-12-09): R7-Molniya's Block I, the Soyuz-L's adapter)
        craft_models.lk_blocki(root)
    return root


def stack_scene(n):
    cap, globe, air = ms.capsule_scene(2.0e5)
    bi = blocki(common.collection("blocki"))
    keyed(cap, 0, SIDE @ Matrix.Translation((0, 0, 0.3)))
    keyed(bi, 0, SIDE.copy())
    return cap, bi


def flame(excol, obj, r, length, name):
    e = common.empty(f"{name}-exit", excol, obj, (0, 0, 0))
    exhaust.flame(e, excol, nozzle_r=r, length=length, name=name)
    return e


STACK_CAM = [Vector((-2.0, -17.0, 4.0)), Vector((-1.0, 0, 0))]      # (lk_crew.py's longer stack draws it back)


def stack_camera(n):
    c0, a0 = STACK_CAM
    camo = style_tests.camera(location=tuple(c0), target=tuple(a0), lens=32)
    camo.data.clip_start, camo.data.clip_end = 0.05, 2.0e7
    for f in range(n + 1):
        rs.cam_keys(camo, f, c0 + Vector((0.1, 0.05, 0.0)) * (f / FPS), a0)
    rs.blur(0.15)


def build_insertion(variant, n):
    cap, bi = stack_scene(n)
    excol = common.collection("exhaust")
    pcol = common.collection("puffs")
    e = flame(excol, bpy.data.objects["blocki-chamber"], 0.42, 6.0, "bi-flame")
    plan = {"success": [(1.6, 2.4)], "glitch": [(1.6, 1.95), (2.7, 3.3)], "failure": [(1.6, 1.95), (2.7, 2.85)]}[variant]
    rnd = random.Random(4)
    for f in range(n + 1):
        t = f / FPS
        on = any(a <= t < b for a, b in plan)
        k = (1.0 + 0.05 * math.sin(f * 3.1)) if on else 0.0
        if variant == "failure" and t >= 2.7:
            k *= 0.3 + 0.5 * rnd.random()
        rs.key_flame(e, f, k, 1.0)
    if variant == "failure":
        space_fx.gas(pcol, "burst", Vector((-6.9, 0, 0)), int(round(3.267 * FPS)), n, count=10, reach=1.6, size=0.4, opacity=0.6)
    stack_camera(n)


DP_BOLTS, DP_PART, DP_RETRY = 1.0, 1.8, 2.3       # the bolts fire in every variant; the success parts at the fork (1.8 s)


def build_deploy(variant, n):
    cap, bi = stack_scene(n)
    pcol = common.collection("puffs")
    go = {"success": DP_PART, "glitch": DP_RETRY, "failure": None}[variant]
    for f in range(n + 1):
        t = f / FPS
        u = 0.0 if go is None else max(0.0, t - go)
        keyed(cap, f, Matrix.Translation((0.5 * u, 0, 0)) @ SIDE @ Matrix.Translation((0, 0, 0.3)))
        keyed(bi, f, Matrix.Translation((-0.2 * u, 0, 0)) @ SIDE @ Matrix.Rotation(math.radians(5) * u, 4, "X"))
    JOINT = Vector((0.15, 0, 0))
    space_fx.gas(pcol, "bolts", JOINT, int(round(DP_BOLTS * FPS)), n, count=5, reach=0.8, size=0.25)   # every variant alike
    if variant == "glitch":
        space_fx.gas(pcol, "bolts2", JOINT, int(round(DP_RETRY * FPS)), n, count=8, reach=1.4, size=0.3)
    stack_camera(n)


def lander_scene(n):
    cap, globe, air = ms.capsule_scene(2.0e5)
    keyed(cap, 0, Matrix())                               # upright, the Earth below
    return cap


def lander_camera(n, follow=None, back=None, shift=None):
    """`follow(t)`: how far up to aim; `back(t)`: how far to draw back (both stages in view); `shift(t)`: a sideways move of
    both the camera and its aim."""
    c0, a0 = Vector((9.0, -13.0, 3.5)), Vector((0.0, 0.0, 2.6))
    camo = style_tests.camera(location=tuple(c0), target=tuple(a0), lens=32)
    camo.data.clip_start, camo.data.clip_end = 0.05, 2.0e7
    away = (c0 - a0).normalized()
    for f in range(n + 1):
        t = f / FPS
        up = Vector((0, 0, follow(t))) if follow else Vector()
        out = away * (back(t) if back else 0.0)
        s = shift(t) if shift else Vector()
        rs.cam_keys(camo, f, c0 + up * 0.6 + out + s + Vector((0.05, 0.05, 0.0)) * t, a0 + up * 0.8 + s)
    rs.blur(0.15)


def build_engine_test(variant, n):
    """The Blok E's burn with the landing unit on (the hover and touchdown stood in for)."""
    cap = lander_scene(n)
    excol = common.collection("exhaust")
    main = flame(excol, bpy.data.objects["lk-main"], 0.32, 5.0, "lk-flame-main")
    backs = [flame(excol, bpy.data.objects[f"lk-backup{k}"], 0.16, 3.0, f"lk-flame-b{k}") for k in range(2)]
    rnd = random.Random(8)
    height = [0.0]
    v = 0.0
    hs = []
    for f in range(n + 1):
        t = f / FPS
        km = 1.0 if 0.8 <= t < 3.4 else 0.0
        kb = 1.0 if 0.8 <= t < 1.4 else 0.0
        if variant != "success" and t >= 0.95:
            km = (0.2 + 0.6 * rnd.random()) if t < 1.6 else (1.0 if variant == "glitch" and t < 3.4 else 0.0)
            kb = 1.0 if t < (2.2 if variant == "glitch" else 1.6) else 0.0
        rs.key_flame(main, f, km * (1 + 0.04 * math.sin(f * 2.7)), 1.0)
        for b in backs:
            rs.key_flame(b, f, kb, 1.0)
        v += (2.0 * km + 0.6 * kb) / FPS
        height[0] += v / FPS
        hs.append(height[0])
        keyed(cap, f, Matrix.Translation((0, 0, height[0])))
    lander_camera(n, lambda t: hs[min(int(round(t * FPS)), n)])


def build_staging(variant, n):
    """The ascent stage lifts off the landing unit (the lift-off from the Moon stood in for)."""
    cap = lander_scene(n)
    excol = common.collection("exhaust")
    pcol = common.collection("puffs")
    asc = bpy.data.objects["lk-asc"]
    lpu = bpy.data.objects["lk-lpu"]
    bpy.context.view_layer.update()
    a0, l0 = asc.matrix_world.copy(), lpu.matrix_world.copy()
    for o in (asc, lpu):
        m = o.matrix_world.copy()
        o.parent = None
        o.matrix_world = m
    main = flame(excol, bpy.data.objects["lk-main"], 0.32, 4.0, "lk-flame-main")
    rnd = random.Random(9)
    lit = 0.9 if variant == "success" else 1.6           # (the stages part at the fork, a tenth after the flame: keycheck.py)
    climb = 0.0
    v = 0.0
    climbs = []
    tumble = Vector((0.4, 1.0, 0.2)).normalized()
    for f in range(n + 1):
        t = f / FPS
        k = 1.0 if t >= 0.8 else 0.0
        if variant != "success" and 0.95 <= t < 1.6:
            k = 0.2 + 0.6 * rnd.random()
        if variant == "failure" and t >= 2.8:
            k = 0.0
        rs.key_flame(main, f, k * (1 + 0.04 * math.sin(f * 2.9)), 1.0)
        if variant != "failure":
            if t >= lit:
                v += 2.0 / FPS
                climb += v / FPS
            keyed(asc, f, Matrix.Translation((0, 0, climb)) @ a0)
            climbs.append(climb)
            w = max(0.0, t - lit)
            keyed(lpu, f, Matrix.Translation((0.1 * w, 0, -0.25 * w)) @ l0 @ Matrix.Rotation(math.radians(10) * w, 4, "X"))
        else:                                             # pushed together, the stack tumbles
            w = max(0.0, t - 1.6)
            spin = Matrix.Translation((0, 0, 2.0)) @ Matrix.Rotation(math.radians(35) * w * w, 4, tumble) @ Matrix.Translation((0, 0, -2.0))
            keyed(asc, f, spin @ a0)
            keyed(lpu, f, spin @ l0)
    space_fx.gas(pcol, "pyros", Vector((0, 0, lk.H_LPU)), int(round(lit * FPS)), n, count=6, reach=1.0, size=0.25)
    at = (lambda t: climbs[min(int(round(t * FPS)), n)]) if climbs else (lambda t: 0.0)
    lander_camera(n, lambda t: 0.5 * at(t), lambda t: 1.6 * at(t))           # (half way up, drawn back: both stages in view)


def build_high_orbit(variant, n):
    STAGE["lpu"] = False
    s = ms.CAM_SCALE
    ms.orbit_clip(variant, n, ms.hold(SIDE @ Matrix.Rotation(math.radians(-20), 4, "X"), wob_from=2.0, tumble_from=2.0, settle=3.4,
                                      drift=math.radians(25)),
                  {"glitch": [3.4, 3.6]}, alt=9.0e6, cam=(Vector((2.0, -4.0, 8.0)) * s, Vector((0.0, 0.0, 0.0))))


CLIPS_OF = {"insertion": "lk-insertion", "deploy": "lk-deployment", "orbit": "lk-earth-orbit", "engine": "lk-engine-test",
            "staging": "lk-staging", "high": "lk-high-orbit"}
BUILD = {"insertion": build_insertion, "deploy": build_deploy, "orbit": ms.build_orbit, "engine": build_engine_test,
         "staging": build_staging, "high": build_high_orbit}


def write_sidecars():
    rs.CLIPS.mkdir(parents=True, exist_ok=True)
    for which, clip in CLIPS_OF.items():
        for v in ("success", "glitch", "failure"):
            p = rs.CLIPS / f"{clip}-{v}.json"
            p.write_text(json.dumps(rs.drawn(clip, v), indent=1) + "\n", encoding="utf-8")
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
