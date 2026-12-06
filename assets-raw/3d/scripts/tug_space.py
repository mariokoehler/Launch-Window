"""Gemini EOR's S-IVB tug in orbit (#119; shots/lunar-gemini.md): the S-IVB of saturn1.py's "1b-tug" kind alone, its nose cone
over the docking ring.
- **deployment** (`tug-deployment`): the bolts at 1.0 s in every variant, the nose cone pushed off at 1.8 (the fork), the ring
  bare; glitch: it holds, a second try (2.3) frees it; failure: it stays on;
- **Earth orbit** (`tug-earth-orbit`): mercury_space.py's with the tug;
- **the approach and docking** (`gemini-eor-tug-approach`, `-tug-docking`): gemini_space.py's, Gemini EOR's stack the chaser,
  the tug's ring the target;
- **the burn to the high orbit** (`gemini-eor-btm`): docked, the tug's J-2 burns (lunar_gemini_space.py's high-orbit
  injection: 1.0 to 2.6 s; glitch: cut at 1.6, relit 2.2 to 3.2; failure: the relight sputters and dies at 2.6), then lets
  go and drifts back.

    blender -b --python assets-raw/3d/scripts/tugs_<which>.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/tug_space.py -- --sidecars
"""
import json
import math
import os
import random
import sys
from pathlib import Path

os.environ["LW_SATURN"] = "1b-tug"
os.environ["LW_TITAN_TOP"] = "eor"

import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402
import exhaust  # noqa: E402
import gemini  # noqa: E402
import gemini_space as gs  # noqa: E402
import launch_clip  # noqa: E402
import lunar_gemini as lg  # noqa: E402
import lunar_gemini_space as lgs  # noqa: E402
import mercury_space as ms  # noqa: E402
import ranger_space as rs  # noqa: E402
import saturn1  # noqa: E402
import space_fx  # noqa: E402

FPS = 30
smooth = launch_clip.smooth
keyed = rs.keyed
RING = saturn1.IU[1] + 0.6 - saturn1.S4[0]                # the ring's face ahead of the tug's root (the S-IVB's aft end)
if lg.LPM_MODEL:                                          # (the user's tug: the docked nose's depth in its cone)
    RING = saturn1.IU[1] + lg.craft_models.TUG_DOCK - saturn1.S4[0]
EOR_NOSE = lg.EOR_SM[1] - gemini.EQUIP[1] + gemini.CAPSULE_AT + gemini.CAP_H    # Gemini's nose ahead of the EOR stack's root
if lg.LPM_MODEL:                                          # (the user's EOR stack: its length is the nose's)
    EOR_NOSE = lg.LENGTH["eor"]
STATE = {"cone": True}


def tug(col, name="sat1"):
    """The S-IVB alone, its root at its aft end, +Z to the ring."""
    root = saturn1.build(col, name=name)
    for o in [bpy.data.objects[f"{name}-s1-stage"]] + list(bpy.data.objects[f"{name}-s1-stage"].children_recursive):
        bpy.data.objects.remove(o, do_unlink=True)
    s4 = bpy.data.objects[f"{name}-s4-stage"]
    s4.parent = None
    holder = common.empty("tug", col)
    s4.parent = holder
    s4.location = (0, 0, -saturn1.S4[0])
    bpy.data.objects.remove(root, do_unlink=True)
    if not STATE["cone"]:
        for o in [bpy.data.objects[f"{name}-adapter"]] + list(bpy.data.objects[f"{name}-adapter"].children_recursive):
            o.hide_render = True
    return holder


def tug_craft(col, name="tug"):
    return tug(col)


def build_deploy(variant, n):
    ms.CRAFT = tug_craft
    cap, globe, air = ms.capsule_scene(2.0e5)
    keyed(cap, 0, Matrix.Rotation(math.radians(90), 4, "Y"))
    bpy.context.view_layer.update()
    cone = bpy.data.objects["sat1-adapter"]
    c0 = cone.matrix_world.copy()
    cone.parent = None
    cone.matrix_world = c0
    pcol = common.collection("puffs")
    go = {"success": 1.8, "glitch": 2.3, "failure": None}[variant]
    for f in range(n + 1):
        t = f / FPS
        u = 0.0 if go is None else max(0.0, t - go)
        mid = c0 @ Vector((0, 0, (saturn1.ADAPTER[0] + saturn1.ADAPTER[1]) / 2))      # (turned about its own middle)
        keyed(cone, f, Matrix.Translation((1.2 * u + 0.2 * u * u, 0, 0.3 * u)) @ Matrix.Translation(mid)
              @ Matrix.Rotation(math.radians(25) * u, 4, "Y") @ Matrix.Translation(-mid) @ c0)
        lg.craft_models.tug_open(min(1.0, u / 0.5), frame=f)       # (the user's tug: its nose halves swing open as they go)
    tip = Vector((saturn1.ADAPTER[0] - saturn1.S4[0], 0, 0))
    space_fx.gas(pcol, "bolts", tip, int(round(1.0 * FPS)), n, count=5, reach=0.8, size=0.25)
    if variant == "glitch":
        space_fx.gas(pcol, "bolts2", tip, int(round(2.3 * FPS)), n, count=8, reach=1.4, size=0.3)
    gs.pair_camera(Vector((14.0, -32.0, 7.0)), Vector((16.0, 0, 0.0)), n)


def build_orbit(variant, n):
    STATE["cone"] = False
    ms.CRAFT = tug_craft
    ms.CAM_SCALE = 4.2
    ms.build_orbit(variant, n)


def pair_tug(target="tug"):
    """gemini_space.pair_scene's: the tug at the origin, its ring toward -X; the EOR stack the chaser."""
    STATE["cone"] = False
    ms.CRAFT = lambda col, name="stack": lg.eor(col, common.empty("stack", col))  # noqa: E731
    cap, globe, air = ms.capsule_scene(1.6e5)
    cap = bpy.data.objects["stack"]
    tgt = tug(common.collection("tugc"))
    tgt.matrix_world = Matrix.Rotation(math.radians(-90), 4, "Y")
    bpy.context.view_layer.update()
    gemini.CAPSULE_AT, gemini.CAP_H = 0.0, EOR_NOSE - 0.2       # (gemini_space's nose: the stack's; set after the stack is built)
    return cap, tgt, -RING


def _pair_hooks():
    gs.pair_scene = pair_tug


def build_approach(variant, n):
    _pair_hooks()
    gs.build_target_approach(variant, n)


def build_docking(variant, n):
    _pair_hooks()
    gs.build_docking(variant, n)


def build_btm(variant, n):
    """Docked, the tug burning for the high orbit, then letting go."""
    _pair_hooks()
    cap, tgt, front = pair_tug()
    gs.chaser_at(cap, 0, front - EOR_NOSE)
    excol = common.collection("exhaust")
    pcol = common.collection("puffs")
    e = common.empty("j2-exit", excol, bpy.data.objects["sat1-s4-chamber0"], (0, 0, 0))
    exhaust.flame(e, excol, nozzle_r=1.0, length=9.0, name="j2-flame")
    plan = lgs.HOI[variant]
    rnd = random.Random(5)
    for f in range(n + 1):
        t = f / FPS
        on = any(a <= t < b for a, b in plan)
        k = (1.0 + 0.05 * math.sin(f * 3.1)) if on else 0.0
        if variant == "failure" and 2.2 <= t < 2.6:
            k *= 0.3 + 0.6 * rnd.random()
        rs.key_flame(e, f, k, 1.0)
    let = plan[-1][1] + 0.4
    t0 = tgt.matrix_world.copy()
    for f in range(n + 1):
        w = max(0.0, f / FPS - let)
        keyed(tgt, f, Matrix.Translation((0.5 * w + 0.12 * w * w, 0, -0.1 * w)) @ t0 @ Matrix.Rotation(math.radians(8) * w, 4, "X"))
    space_fx.gas(pcol, "let", Vector((front, 0, 0)), int(round(let * FPS)), n, count=5, reach=0.6, size=0.15)
    gs.pair_camera(Vector((front - 2.0, -36.0, 7.0)), Vector((front + 2.0, 0, 0.0)), n)


CLIPS_OF = {"deploy": "tug-deployment", "orbit": "tug-earth-orbit", "approach": "gemini-eor-tug-approach",
            "docking": "gemini-eor-tug-docking", "btm": "gemini-eor-btm"}
BUILD = {"deploy": build_deploy, "orbit": build_orbit, "approach": build_approach, "docking": build_docking, "btm": build_btm}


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
