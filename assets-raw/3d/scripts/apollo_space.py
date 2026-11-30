"""Apollo's uncrewed flights after the ascent (#131, #133; shots/apollo.md), through lunar_trip.py's builders (the same drawn
timings) with Apollo's craft (saturn5.py's):
- **the stack off the S-II** (`apollo-deployment-stack`): the bolts at 1.0 s in every variant, the S-II falling back from 1.8
  (glitch: a second try at 2.3; failure: it holds);
- **the stack in Earth orbit** (`apollo-earth-orbit-stack`): the S-IVB with the adapter and the CSM, mercury_space.py's orbit;
- **the trans-lunar injection** (`apollo-tli`): the S-IVB's J-2 (1.0 to 2.6 s; glitch: cut at 1.6, relit 2.2 to 3.2; failure:
  the relight sputters and dies at 2.6);
- **the CSM alone** to the Moon and back (`-tlc-csm`, `-lunar-approach-csm`, `-lunar-flyby`, `-tec`), into lunar orbit and out
  (`-loi-csm`, `-lunar-orbit-csm`, `-tei`): Zond 5's, Ranger's and Lunar Orbiter's scenes;
- **the reentry preparations** (`apollo-reentry-preparations`): the command module turns and lets the service module go
  (Gemini's equipment-section timing, 3.6 s; glitch 4.6; failure: it holds).

    blender -b --python assets-raw/3d/scripts/aps_<which>.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/apollo_space.py -- --sidecars
"""
import json
import math
import os
import random
import sys
from pathlib import Path

os.environ.setdefault("LW_TITAN_TOP", "da")             # (lunar_trip.py's own default craft, replaced below)

import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402
import gemini_space as gs  # noqa: E402
import launch_clip  # noqa: E402
import lunar_gemini as lg  # noqa: E402
import lunar_gemini_space as lgs  # noqa: E402
import lunar_trip as lt  # noqa: E402
import mercury_space as ms  # noqa: E402
import ranger_space as rs  # noqa: E402
import saturn5  # noqa: E402
import space_fx  # noqa: E402
import zond5_flight as zf  # noqa: E402

FPS = 30
keyed = rs.keyed
STACK_AT = saturn5.S4[0]                                  # the S-IVB's foot, where the stack's root goes


def _regroup(root, keep, at, name):
    holder = common.empty(name, root.users_collection[0])
    bpy.context.view_layer.update()
    for nm in keep:
        o = bpy.data.objects[nm]
        m = o.matrix_world.copy()
        o.parent = holder
        o.matrix_world = Matrix.Translation((0, 0, -at)) @ m
    for o in [root] + list(root.children_recursive):
        if o.name in bpy.data.objects and o.name not in keep and not any(o.name == k or o in bpy.data.objects[k].children_recursive
                                                                          for k in keep):
            bpy.data.objects.remove(o, do_unlink=True)
    return holder


def stack(col, name="apstack", with_s2=False):
    """The S-IVB, the instrument unit, the adapter (the LM inside) and the CSM, its root at the S-IVB's foot, +Z forward."""
    root = saturn5.build(col)
    keep = ["sat5-s4", "sat5-sla", "sat5-csm"] + (["sat5-s2"] if with_s2 else [])
    bpy.data.objects["sat5-les"].hide_render = True
    for o in bpy.data.objects["sat5-les"].children_recursive:
        o.hide_render = True
    return _regroup(root, keep, STACK_AT, name)


def csm(col, name="apcsm"):
    """The CSM alone, its root at the service module's foot; `apcsm-sm` the service module (with its engine and quads)."""
    root = saturn5.build(col, with_lm=False)
    holder = _regroup(root, ["sat5-csm"], saturn5.SM[0], name)
    for o in [bpy.data.objects["sat5-les"]] + list(bpy.data.objects["sat5-les"].children_recursive):
        o.hide_render = True
    sm = common.empty(f"{name}-sm", col, holder)
    bpy.context.view_layer.update()                      # (the parts' world matrices are stale after the regroup)
    for nm in ["sat5-sm", "sat5-sps"] + [f"sat5-quad{k}" for k in range(4)]:
        o = bpy.data.objects[nm]
        m = o.matrix_world.copy()
        o.parent = sm
        o.matrix_world = m
    return holder


def cm_rv(col, rv):
    """The command module for the re-entry, on `rv`: its heat shield 1.3 m out along the rv's +Z (mercury_space's RV_CRAFT)."""
    white = common.material("apcm-white", (0.84, 0.84, 0.82), roughness=0.4, metallic=0.3)
    shield = common.material("apcm-shield", (0.35, 0.27, 0.2), roughness=0.75)
    h = saturn5.CM[1] - saturn5.CM[0]
    cm = common.empty("apcm", col, rv)
    common.mesh_object("apcm-body", common.lathe([(0.0, 0.0), (saturn5.RSM, 0.0), (saturn5.RSM - 0.05, 0.3), (0.45, h), (0.0, h)], 96), col,
                       white, cm, smooth_angle=30)
    common.mesh_object("apcm-shield", common.lathe([(0.0, -0.18), (1.2, -0.12), (saturn5.RSM, 0.0), (0.0, 0.0)], 96), col, shield, cm,
                       smooth_angle=40)
    cm.location = (0, 0, 1.3)
    cm.rotation_euler = (math.pi, 0, 0)
    return cm


ms.RV_CRAFT = cm_rv
ms.RV_TOP = saturn5.CM[1] - saturn5.CM[0]
ms.SHIELD_R = saturn5.RSM

lg.ENGINES["apollo-csm"] = ["sat5-sps"]
lg.LENGTH["apollo-csm"] = 11.0
lt.ALONE = "apollo-csm"
lt.craft_root = lambda col: csm(col)
rs.SHIP = lt.craft_root
rs.VIEW = 2.2


def build_deploy(variant, n):
    ms.CRAFT = lambda col, name="apstack": stack(col, with_s2=True)
    ms.CAM_SCALE = 6.0
    cap, globe, air = ms.capsule_scene(1.6e5)
    keyed(cap, 0, Matrix.Rotation(math.radians(90), 4, "Y"))
    bpy.context.view_layer.update()
    s2 = bpy.data.objects["sat5-s2"]
    m0 = s2.matrix_world.copy()
    s2.parent = None
    s2.matrix_world = m0
    pcol = common.collection("puffs")
    go = {"success": 1.8, "glitch": 2.3, "failure": None}[variant]
    for f in range(n + 1):
        u = 0.0 if go is None else max(0.0, f / FPS - go)
        keyed(s2, f, Matrix.Translation((-(1.2 * u + 0.3 * u * u), 0, -0.2 * u)) @ m0)
    space_fx.gas(pcol, "bolts", Vector((0, 0, 0)), int(round(1.0 * FPS)), n, count=6, reach=2.0, size=0.6)
    if variant == "glitch":
        space_fx.gas(pcol, "bolts2", Vector((0, 0, 0)), int(round(2.3 * FPS)), n, count=8, reach=3.0, size=0.8)
    gs.pair_camera(Vector((6.0, -60.0, 14.0)), Vector((6.0, 0, 0)), n)


def build_orbit(variant, n):
    ms.CRAFT = lambda col, name="apstack": stack(col)
    ms.CAM_SCALE = 6.0
    ms.build_orbit(variant, n)


def build_tli(variant, n):
    ms.CRAFT = lambda col, name="apstack": stack(col)
    cap, ga = lgs.scene(1.6e5)
    keyed(cap, 0, lgs.SIDE)
    excol = common.collection("exhaust")
    fl = lgs.burn_flames(excol, ["sat5-s4-j2"], size=2.0)
    rnd = random.Random(5)
    for f in range(n + 1):
        t = f / FPS
        on = any(a <= t < b for a, b in lgs.HOI[variant])
        k = (1.0 + 0.05 * math.sin(f * 3.1)) if on else 0.0
        if variant == "failure" and 2.2 <= t < 2.6:
            k *= 0.3 + 0.6 * rnd.random()
        for e in fl:
            rs.key_flame(e, f, k, 1.0)
    gs.pair_camera(Vector((10.0, -55.0, 14.0)), Vector((12.0, 0, 0.0)), n)


def build_reentry_prep(variant, n):
    ms.CRAFT = lambda col, name="apcsm": csm(col)
    ms.CAM_SCALE = 2.6

    def att(v, t):
        u = launch_clip.smooth((t - 0.8) / 1.8)
        m = Matrix.Rotation(math.radians(-34) * u, 4, "Y") @ ms.NOSE_UP
        return ms.hold(m, wob_from=3.0, tumble_from=2.9, settle=4.6)(v, t)
    ms.orbit_clip(variant, n, att, {"success": [0.8], "glitch": [0.8, 3.0, 3.7], "failure": [0.8, 3.3, 4.2]},
                  jettison=lambda v: gs.EQUIP_OFF[v], jettison_obj="apcsm-sm")


CLIPS_OF = {"deploy": "apollo-deployment-stack", "orbit": "apollo-earth-orbit-stack", "tli": "apollo-tli", "tlc": "apollo-tlc-csm",
            "approach": "apollo-lunar-approach-csm", "flyby": "apollo-lunar-flyby", "tec": "apollo-tec", "loi": "apollo-loi-csm",
            "lorbit": "apollo-lunar-orbit-csm", "tei": "apollo-tei", "prep": "apollo-reentry-preparations", "reentry": "apollo-reentry"}
BUILD = {"deploy": build_deploy, "orbit": build_orbit, "tli": build_tli, "tlc": lambda v, n: zf.build_coast(v, n),
         "approach": rs.build_approach, "flyby": zf.build_flyby, "tec": lambda v, n: zf.build_coast(v, n, home=True),
         "loi": lambda v, n: lt.build_moon_burn(v, n, "loi"), "lorbit": lt.build_moon_orbit, "tei": lambda v, n: lt.build_moon_burn(v, n, "tei"),
         "prep": build_reentry_prep, "reentry": ms.build_reentry}
SIDECAR = {"tlc": zf.coast_sidecar, "tec": lambda v: zf.coast_sidecar(v, home=True), "flyby": zf.flyby_sidecar}
DURATION = {"tlc": zf.CO_D, "tec": zf.CO_D, "flyby": zf.FB_D}


def write_sidecars():
    rs.CLIPS.mkdir(parents=True, exist_ok=True)
    for which, clip in CLIPS_OF.items():
        for v in ("success", "glitch", "failure"):
            p = rs.CLIPS / f"{clip}-{v}.json"
            d = SIDECAR[which](v) if which in SIDECAR else (__import__("biosat_return").reentry_sidecar(v) if which == "reentry"
                                                             else rs.drawn(clip, v))
            p.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8")
            print("wrote", p)


def main(which):
    clip = CLIPS_OF[which]
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    variant = argv[0] if argv else "success"
    sc = bpy.context.scene
    sc.render.fps = FPS
    n = int(round((DURATION[which][variant] if which in DURATION else rs.D(clip)[variant]) * FPS))
    if which == "reentry":                                # (biosat_return's own timing)
        n = int(round(__import__("biosat_return").RE_DURATION[variant] * FPS))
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
