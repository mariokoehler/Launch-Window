"""Gemini (1964-66) after the pad: `gemini-ascent`, `-deployment` (Ranger's with the Gemini-Titan II: atlas.py's "gemini" kind),
and the spacecraft's clips through mercury_space.py's hooks (the same drawn timings): `-suborbital-flight`, `-earth-orbit`,
`-duration-level-ii`, `-reentry-trim`, `-reentry-preparations` (with the equipment section let go, 3.6 s), `-retrofire` (four
retrorockets), `-retrofire-jettison` (the retro section), `-reentry`, `-descent-and-splashdown`; and its own `-recovery`: the
capsule afloat in its flotation collar, a helicopter over it. Glitch: it lists. Failure: it sinks. (shots/gemini.md)

    blender -b --python assets-raw/3d/scripts/gx_<which>.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/gemini_space.py -- --sidecars
"""
import json
import math
import os
import sys
from pathlib import Path

os.environ["LW_ATLAS"] = "gemini"

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402
import gemini  # noqa: E402
import launch_clip  # noqa: E402
import mercury_space as ms  # noqa: E402
import ranger_space as rs  # noqa: E402
import recovery  # noqa: E402
import style_tests  # noqa: E402

FPS = 30
smooth = launch_clip.smooth
keyed, cam_keys = rs.keyed, rs.cam_keys
STAGE = {"equipment": True}            # whether the equipment section is still on (it goes before the retrofire)


def craft(col, name="gm"):
    root = gemini.build(col, name=name)
    if not STAGE["equipment"]:
        for o in [bpy.data.objects[f"{name}-equipment"]] + list(bpy.data.objects[f"{name}-equipment"].children_recursive):
            o.hide_render = True
    return root


def rv_craft(col, rv):
    root = gemini.build(col, rv)
    root.location = (0, 0, 1.3 + gemini.CAPSULE_AT)
    root.rotation_euler = (math.pi, 0, 0)
    for nm in ("gm-equipment", "gm-retro"):
        for o in [bpy.data.objects[nm]] + list(bpy.data.objects[nm].children_recursive):
            o.hide_render = True
    return root


rs.SHIP = lambda col: gemini.build(col)
rs.VIEW = 0.9
ms.CRAFT = craft
ms.JET_AT = Vector((1.3, 0.0, 1.0))
ms.CAM_SCALE = 1.8
ms.RETROS = [f"gm-retro{k}" for k in range(4)]
ms.PACK = "gm-retro"
ms.RV_CRAFT = rv_craft
ms.RV_TOP = gemini.CAP_H
ms.SHIELD_R = 1.15

EQUIP_OFF = {"success": 3.6, "glitch": 4.6, "failure": None}


def build_trim(variant, n):
    ms.orbit_clip(variant, n, ms.hold(ms.RETRO_M, wob_from=2.9, tumble_from=2.6, settle=4.2),
                  {"success": [1.0, 2.4], "glitch": [1.0, 2.4, 3.5], "failure": [1.0, 2.4, 3.1, 4.0]},
                  jettison=lambda v: EQUIP_OFF[v], jettison_obj="gm-equipment")


def build_reentry_prep(variant, n):
    def att(v, t):
        u = smooth((t - 0.8) / 1.8)
        m = Matrix.Rotation(math.radians(-34) * u, 4, "Y") @ ms.NOSE_UP
        return ms.hold(m, wob_from=3.0, tumble_from=2.9, settle=4.6)(v, t)
    ms.orbit_clip(variant, n, att, {"success": [0.8], "glitch": [0.8, 3.0, 3.7], "failure": [0.8, 3.3, 4.2]},
                  jettison=lambda v: EQUIP_OFF[v], jettison_obj="gm-equipment")


# --- the recovery ------------------------------------------------------------------------------------

def helicopter(col, name="heli"):
    """A Sea King-like recovery helicopter: a boat hull, the rotor drawn as a translucent disc, the tail and its rotor."""
    grey = common.material(f"{name}-grey", (0.42, 0.44, 0.46), roughness=0.5, metallic=0.3)
    dark = common.material(f"{name}-dark", (0.1, 0.1, 0.1), roughness=0.5)
    disc = common.material(f"{name}-disc", (0.15, 0.15, 0.15), roughness=0.5)
    b = next(nd for nd in disc.node_tree.nodes if nd.type == "BSDF_PRINCIPLED")
    b.inputs["Alpha"].default_value = 0.18
    try:
        disc.surface_render_method = "DITHERED"
    except (AttributeError, TypeError):
        pass
    root = common.empty(name, col)
    import x15
    body = x15._body([(0.0, 8.0), (1.3, 6.5), (1.6, 3.0), (1.5, -2.0), (0.6, -6.0), (0.3, -10.0), (0.0, -10.2)], 24)
    o = common.mesh_object(f"{name}-body", body, col, grey, root, smooth_angle=30)
    o.scale = (1, 0.85, 1)
    r = bmesh.new()
    bmesh.ops.create_cone(r, cap_ends=True, segments=48, radius1=9.5, radius2=9.5, depth=0.05)
    common.mesh_object(f"{name}-rotor", r, col, disc, root).location = (0.5, 0, 2.3)
    common.mesh_object(f"{name}-mast", common.box((0.6, 0.6, 0.8), (0.5, 0, 1.8)), col, dark, root)
    tr = bmesh.new()
    bmesh.ops.create_cone(tr, cap_ends=True, segments=24, radius1=1.6, radius2=1.6, depth=0.04)
    t = common.mesh_object(f"{name}-tailrotor", tr, col, disc, root)
    t.location = (-10.0, 0.3, 1.0)
    t.rotation_euler = (math.radians(90), 0, 0)
    common.mesh_object(f"{name}-fin", common.prism([(-8.5, 0.3), (-10.2, 0.3), (-10.4, 2.0), (-9.6, 2.0)], 0.15), col, grey, root)
    return root


RC_LIST, RC_SINK = 2.5, 2.9


def build_recovery(variant, n):
    rs.fresh()
    launch_clip.VOLUME_RANGE = (1.0, 2000.0)
    col = common.collection("recovery")
    recovery.ocean(col)
    style_tests.look_clean()
    o = bpy.data.objects.get("lox-vent")
    if o:
        bpy.data.objects.remove(o, do_unlink=True)
    gcol = common.collection("gm")                                 # (once: a second call empties it)
    cap = gemini.capsule_only(gcol)
    common.mesh_object("collar", common.lathe([(1.2, 2.2), (1.45, 2.3), (1.5, 2.6), (1.2, 2.7)], 48), gcol,
                       common.material("collar", (0.95, 0.5, 0.1), roughness=0.6), cap)
    heli = helicopter(common.collection("heli"))
    for f in range(n + 1):
        t = f / FPS
        bob = 0.15 * math.sin(2 * math.pi * 0.35 * t)
        tilt = math.radians(25) + math.radians(4) * math.sin(2 * math.pi * 0.3 * t)          # it floats leaning, its nose up
        z = -2.4 + bob
        if variant == "glitch" and t > RC_LIST:
            tilt += math.radians(30) * smooth((t - RC_LIST) / 1.2)
        if variant == "failure" and t > RC_SINK:
            w = t - RC_SINK
            z -= 1.1 * w * w
            tilt += math.radians(40) * smooth(w / 2.0)
        keyed(cap, f, Matrix.Translation((0, 0, z)) @ Matrix.Rotation(tilt, 4, "Y"))
        hover = Vector((-4.0, 2.0, 18.0 + 0.4 * math.sin(2 * math.pi * 0.25 * t)))
        keyed(heli, f, Matrix.Translation(hover) @ Matrix.Rotation(math.radians(6) * math.sin(2 * math.pi * 0.2 * t), 4, "X"))
    c0, a0 = Vector((34.0, -46.0, 8.0)), Vector((-1.0, 0.0, 9.5))
    camo = style_tests.camera(location=tuple(c0), target=tuple(a0), lens=32)
    camo.data.clip_end = 40000
    for f in range(n + 1):
        t = f / FPS
        cam_keys(camo, f, c0 + Vector((-0.3, 0.2, 0.0)) * t, a0)
    rs.blur(0.2)


CLIPS_OF = {"ascent": "gemini-ascent", "deploy": "gemini-deployment", "suborbital": "gemini-suborbital-flight", "orbit": "gemini-earth-orbit",
            "duration": "gemini-duration-level-ii", "trim": "gemini-reentry-trim", "prep": "gemini-reentry-preparations",
            "retrofire": "gemini-retrofire", "jettison": "gemini-retrofire-jettison", "reentry": "gemini-reentry",
            "splash": "gemini-descent-and-splashdown", "recovery": "gemini-recovery"}
ms.CLIPS_OF.clear()
ms.CLIPS_OF.update(CLIPS_OF)
ms.BUILD.update({"suborbital": ms.build_suborbital, "orbit": ms.build_orbit, "duration": ms.build_duration, "trim": build_trim,
                 "prep": build_reentry_prep, "retrofire": ms.build_retrofire, "jettison": ms.build_jettison, "recovery": build_recovery})


def main(which):
    STAGE["equipment"] = which not in ("retrofire", "jettison")
    ms.main(which)


if __name__ == "__main__":
    if "--sidecars" in sys.argv:
        ms.write_sidecars()
