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

import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Matrix, Quaternion, Vector  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402
import gemini_space as gs  # noqa: E402
import launch_clip  # noqa: E402
import lunar_gemini as lg  # noqa: E402
import lunar_gemini_space as lgs  # noqa: E402
import lunar_trip as lt  # noqa: E402
import mercury_space as ms  # noqa: E402
import ranger_space as rs  # noqa: E402
import recovery  # noqa: E402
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
    saturn5.craft_models.apollo_hga("sat5", deployed=True)     # (the user's CSM: its antenna out, the SLA gone)
    return holder


def cm_rv(col, rv):
    """The command module for the re-entry, on `rv`: its heat shield 1.3 m out along the rv's +Z (mercury_space's RV_CRAFT)."""
    white = common.material("apcm-white", (0.84, 0.84, 0.82), roughness=0.4, metallic=0.3)
    shield = common.material("apcm-shield", (0.35, 0.27, 0.2), roughness=0.75)
    h = saturn5.CM[1] - saturn5.CM[0]
    cm = common.empty("apcm", col, rv)
    cm.location = (0, 0, 1.3)
    cm.rotation_euler = (math.pi, 0, 0)
    if saturn5.craft_models.APOLLO_CSM_ON:                     # (the user's command module, charred)
        saturn5.craft_models.apollo_cm(col, cm)
        return cm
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


# --- transposition, docking and extraction: the CSM turns round and pulls the LM out of the S-IVB --------

CSM_MID = (saturn5.SM[0] + saturn5.CM[1]) / 2 - STACK_AT   # the CSM's middle, along the stack (+X in these clips)
CSM_HALF = (saturn5.CM[1] - saturn5.SM[0]) / 2
LM_TOP = saturn5.SLA[0] + 0.6 + 4.9 - STACK_AT             # the LM's docking tunnel, folded in the adapter (saturn5.lm's 4.9)
DOCKED_OFF = LM_TOP - (CSM_MID - CSM_HALF)                  # the CSM's shift, turned round, nose on the LM's tunnel
PANELS_OPEN = math.radians(45)                             # the adapter's panels swing out on their hinges, then are thrown off
PANELS_OFF = 0.35                                          # (from Apollo 8 on, at the CSM's separation: SP-4029; Apollo 7's stayed
                                                           #  hinged at 45 deg, and every flight with an LM threw them off)


def td_scene(n):
    """The S-IVB, its adapter and the LM along +X over the Earth, the CSM loose (keyed by the clip through `csm_at`)."""
    ms.CRAFT = lambda col, name="apstack": stack(col)
    cap, globe, air = ms.capsule_scene(1.6e5)
    keyed(cap, 0, Matrix.Rotation(math.radians(90), 4, "Y"))
    bpy.context.view_layer.update()
    csm_o = bpy.data.objects["sat5-csm"]
    m0 = csm_o.matrix_world.copy()
    csm_o.parent = None
    csm_o.matrix_world = m0
    c0 = Vector((CSM_MID, 0.0, 0.0))

    def csm_at(f, off, turn, side=0.0):
        keyed(csm_o, f, Matrix.Translation((off, side, 0.0)) @ Matrix.Translation(c0) @ Matrix.Rotation(turn, 4, "Y")
              @ Matrix.Translation(-c0) @ m0)
    return cap, csm_o, csm_at


def open_panels(n, t0, t1, gone=False):
    """The adapter's four panels swing out (t0 to t1) and, past PANELS_OFF into the swing, come off their hinges and drift
    away outward and aft, turning slowly. `gone`: thrown off before the clip (the docking, the extraction)."""
    for k in range(4):
        pnl = bpy.data.objects[f"sat5-sla-panel{k}"]
        a = pnl.get("az", k * math.pi / 2 + math.pi / 4)  # (the model's panels: on their own azimuths)
        axis = Vector((-math.sin(a), math.cos(a), 0.0))
        out = Vector((math.cos(a), math.sin(a), 0.0))
        pnl.rotation_mode = "QUATERNION"
        l0 = pnl.location.copy()
        if gone:
            for o in [pnl] + list(pnl.children_recursive):
                o.hide_render = True
            continue
        off = t0 + PANELS_OFF * (t1 - t0)
        for f in range(n + 1):
            t = f / FPS
            u = launch_clip.smooth((t - t0) / (t1 - t0)) if t1 > t0 else 1.0
            w = max(0.0, t - off)
            pnl.rotation_quaternion = Quaternion(axis, PANELS_OPEN * u + math.radians(25) * w)
            pnl.location = l0 + out * (1.6 * w) + Vector((0, 0, -0.5 * w))
            pnl.keyframe_insert("rotation_quaternion", frame=f)
            pnl.keyframe_insert("location", frame=f)


def build_deploy_csm(variant, n):
    """The CSM leaving the S-IVB in orbit (Apollo 7's, with no LM: the adapter's panels open and stay hinged at 45 deg, as on
    that flight). The bolts and the panels at 1.0 s in every variant; the success parts at the fork (1.8 s); glitch: it holds,
    a second try (2.3) frees it; failure: it holds."""
    cap, csm_o, csm_at = td_scene(n)
    bpy.data.objects["sat5-lm"].hide_render = True
    for o in bpy.data.objects["sat5-lm"].children_recursive:
        o.hide_render = True
    for k in range(4):                                    # (hinged open, and left there)
        pnl = bpy.data.objects[f"sat5-sla-panel{k}"]
        a = pnl.get("az", k * math.pi / 2 + math.pi / 4)
        pnl.rotation_mode = "QUATERNION"
        for f in range(n + 1):
            u = launch_clip.smooth((f / FPS - 1.0) / 1.0)
            pnl.rotation_quaternion = Quaternion(Vector((-math.sin(a), math.cos(a), 0.0)), PANELS_OPEN * u)
            pnl.keyframe_insert("rotation_quaternion", frame=f)
    go = {"success": 1.8, "glitch": 2.3, "failure": None}[variant]
    for f in range(n + 1):
        u = 0.0 if go is None else max(0.0, f / FPS - go)
        csm_at(f, 2.0 * u + 0.5 * u * u, 0.0)
    pcol = common.collection("puffs")
    space_fx.gas(pcol, "bolts", Vector((LM_TOP + 3.0, 0, 0)), int(round(1.0 * FPS)), n, count=8, reach=2.5, size=0.6)
    if variant == "glitch":
        space_fx.gas(pcol, "bolts2", Vector((LM_TOP + 3.0, 0, 0)), int(round(2.3 * FPS)), n, count=8, reach=3.0, size=0.8)
    gs.pair_camera(Vector((26.0, -48.0, 11.0)), Vector((26.0, 0, 0.0)), n)


def _lm_payload(variant):
    """Apollo 5's: no CSM, a nose cap on the adapter, the LM inside."""
    csm_o = bpy.data.objects["sat5-csm"]
    for o in [csm_o] + list(csm_o.children_recursive):
        o.hide_render = True
    white = common.material("ap5-cap", (0.84, 0.84, 0.82), roughness=0.5)
    top = saturn5.SLA[1] - STACK_AT
    cap = common.mesh_object("ap5-nosecap", common.lathe([(0.0, top), (saturn5.RSM, top), (1.3, top + 1.2), (0.5, top + 2.2), (0.0, top + 2.4)],
                                                         64), common.collection("ap5"), white, bpy.data.objects["apstack"], smooth_angle=30)
    return cap


def build_insertion(variant, n, lm=False):
    """The S-IVB's burn into orbit with its payload (the CSM; Apollo 5's LM under a nose cap): gemini_space.py's docked-burn
    story, lit at 1.0 s; glitch: it cuts out early (2.6 s); failure: it sputters, a burst at its engine (3.27 s), and quits."""
    import gemini_space
    ms.CRAFT = lambda col, name="apstack": stack(col)
    cap, ga = lgs.scene(1.6e5)
    keyed(cap, 0, lgs.SIDE)
    if lm:
        _lm_payload(variant)
    else:
        for o in [bpy.data.objects["sat5-lm"]] + list(bpy.data.objects["sat5-lm"].children_recursive):
            o.hide_render = True
    fl = lgs.burn_flames(common.collection("exhaust"), ["sat5-s4-j2"], size=2.0)
    pcol = common.collection("puffs")
    rnd = random.Random(11)
    end = 4.6 if variant == "success" else (gemini_space.IN_CUT if variant == "glitch" else gemini_space.IN_BANG)
    for f in range(n + 1):
        t = f / FPS
        on = gemini_space.IN_FIRE <= t < end
        k = min(1.0, (t - gemini_space.IN_FIRE) / 0.12) * (1 + 0.05 * math.sin(f * 3.1)) if on else 0.0
        if variant == "failure" and t > 2.5 and on:
            k *= 0.4 + 0.6 * rnd.random()
        for e in fl:
            rs.key_flame(e, f, k, 1.0)
    if variant == "failure":
        space_fx.gas(pcol, "bang", Vector((-1.5, 0, 0)), int(round(gemini_space.IN_BANG * FPS)), n, count=10, reach=3.0, size=0.8)
    gs.pair_camera(Vector((12.0, -48.0, 12.0)), Vector((14.0, 0, 0.0)), n)


def build_lm_deploy(variant, n):
    """Apollo 5's LM leaving the adapter: the nose cap and the panels thrown off (1.0 s, every variant), the LM drawn out on
    its springs at the fork (1.8 s); glitch: it holds, a second try (2.3) frees it; failure: it holds."""
    cap, csm_o, csm_at = td_scene(n)
    for o in [csm_o] + list(csm_o.children_recursive):
        o.hide_render = True
    nose = _lm_payload(variant)
    bpy.context.view_layer.update()                      # (its place on the adapter: read before, it came in from off the frame)
    n0 = nose.matrix_world.copy()
    mid = Vector((0, 0, saturn5.SLA[1] - STACK_AT + 1.0))
    nose.parent = None
    nose.matrix_world = n0
    open_panels(n, 0.8, 1.8)
    lm_o = bpy.data.objects["sat5-lm"]
    bpy.context.view_layer.update()
    l0 = lm_o.matrix_world.copy()
    lm_o.parent = None
    lm_o.matrix_world = l0
    go = {"success": 1.8, "glitch": 2.3, "failure": None}[variant]
    for f in range(n + 1):
        t = f / FPS
        w = max(0.0, t - 1.0)
        keyed(nose, f, Matrix.Translation((3.0 * w, 0, 0.6 * w)) @ n0 @ Matrix.Translation(mid) @ Matrix.Rotation(math.radians(30) * w, 4, "Y")
              @ Matrix.Translation(-mid))                 # (turning about its own middle: about the stack's root it swung wide)
        u = 0.0 if go is None else max(0.0, t - go)
        keyed(lm_o, f, Matrix.Translation((1.2 * u + 0.2 * u * u, 0, 0)) @ l0)
    pcol = common.collection("puffs")
    space_fx.gas(pcol, "sla-pyros", Vector((LM_TOP + 2.0, 0, 0)), int(round(1.0 * FPS)), n, count=10, reach=3.0, size=0.7)
    if variant == "glitch":
        space_fx.gas(pcol, "springs2", Vector((LM_TOP - 4.0, 0, 0)), int(round(2.3 * FPS)), n, count=6, reach=1.5, size=0.35)
    gs.pair_camera(Vector((LM_TOP + 2.0, -36.0, 10.0)), Vector((LM_TOP, 0, 0.0)), n)


TP_SEP, TP_TURN = 0.4, (1.0, 3.0)


def build_transposition(variant, n):
    """The CSM lets go of the adapter (0.4 s), the panels swing out and are thrown off, it draws ahead and turns round (1.0 to 3.0 s) to face
    the LM. Glitch: the turn overshoots and is brought back (to 4.6 s). Failure: the turn won't stop: it keeps turning,
    drifting off."""
    import approach
    cap, csm_o, csm_at = td_scene(n)
    open_panels(n, TP_SEP, TP_SEP + 1.0)
    pcol = common.collection("puffs")
    a, b = TP_TURN
    story = lambda t: approach.slowed_story("apollo-transposition", variant, t)   # (its turn played slower: approach.SLOWED)
    for f in range(n + 1):
        t = story(f / FPS)
        off = 14.0 * launch_clip.smooth((t - TP_SEP) / 2.4)
        turn = math.pi * launch_clip.smooth((t - a) / (b - a))
        side = 0.0
        if variant == "glitch" and t > 2.5:
            turn += math.radians(32) * math.sin(math.pi * min(1.0, (t - 2.5) / 2.1))
        if variant == "failure" and t > 2.5:
            rate = math.pi * 1.5 / (b - a) * 0.25                  # (the smoothstep's slope at 2.5 s)
            turn = math.pi * launch_clip.smooth((2.5 - a) / (b - a)) + rate * (t - 2.5) * (1 + 0.3 * (t - 2.5))
            side = -0.6 * (t - 2.5) ** 2
        csm_at(f, off, turn, side)
    space_fx.gas(pcol, "sla-pyros", Vector((LM_TOP + 3.0, 0, 0)), int(round(TP_SEP * FPS)), n, count=10, reach=3.0, size=0.7)
    for k, tp in enumerate([1.0] + ([3.1, 4.2] if variant == "glitch" else [2.9, 3.6] if variant == "failure" else [2.9])):
        tp = approach.slowed_new("apollo-transposition", variant, tp)
        bpy.context.scene.frame_set(int(round(tp * FPS)))
        at = csm_o.matrix_world @ Vector((0, 0, saturn5.SM[0] + 2.0))
        space_fx.gas(pcol, f"rcs{k}", at.to_3d(), int(round(tp * FPS)), n, count=4, reach=1.2, size=0.25)
    gs.pair_camera(Vector((30.0, -62.0, 14.0)), Vector((30.0, 0, 0.0)), n)


def build_dock_sivb(variant, n):
    """Turned round, the CSM closes on the LM's tunnel in the opened adapter (contact 3.6 s: approach.py's crawl). Glitch: it
    bounces off and goes in again. Failure: contact, then it backs away (the docking aborted)."""
    import approach
    cap, csm_o, csm_at = td_scene(n)
    open_panels(n, 0.0, 0.0, gone=True)
    pcol = common.collection("puffs")
    for f in range(n + 1):
        t = f / FPS
        csm_at(f, DOCKED_OFF + approach.dk_gap(variant, t), math.pi)
    gs.pair_camera(Vector((LM_TOP + 4.0, -30.0, 9.0)), Vector((LM_TOP + 2.0, 0, 0.0)), n)


EX_PULL, EX_RETRY, EX_BREAK = 0.75, 1.9, 2.6


def build_extraction(variant, n):
    """Docked to the LM, the CSM draws it out of the adapter (springs from 0.75 s). Glitch: the LM holds (a jerk), the second
    pull (1.9) frees it. Failure: it holds twice, and the CSM's latches give (2.6): it comes away alone."""
    cap, csm_o, csm_at = td_scene(n)
    open_panels(n, 0.0, 0.0, gone=True)
    lm_o = bpy.data.objects["sat5-lm"]
    bpy.context.view_layer.update()
    l0 = lm_o.matrix_world.copy()
    lm_o.parent = None
    lm_o.matrix_world = l0
    pcol = common.collection("puffs")
    go = {"success": EX_PULL, "glitch": EX_RETRY, "failure": None}[variant]
    for f in range(n + 1):
        t = f / FPS
        jerk = 0.0
        for tj in ([EX_PULL] if variant != "success" else []) + ([EX_RETRY + 0.2] if variant == "failure" else []):
            if tj < t < tj + 0.5:
                jerk = 0.25 * math.sin(math.pi * (t - tj) / 0.5)
        out = 0.0 if go is None or t < go else 0.9 * (t - go) + 0.15 * (t - go) ** 2
        csm_off = DOCKED_OFF + out + jerk
        if variant == "failure" and t > EX_BREAK:
            csm_off += 0.8 * (t - EX_BREAK) + 0.2 * (t - EX_BREAK) ** 2
        csm_at(f, csm_off, math.pi)
        keyed(lm_o, f, Matrix.Translation((out, 0, 0)) @ l0)
    for k, tp in enumerate([EX_PULL] + ([EX_RETRY] if variant != "success" else []) + ([EX_BREAK] if variant == "failure" else [])):
        space_fx.gas(pcol, f"springs{k}", Vector((LM_TOP - 4.0, 0, 0)), int(round(tp * FPS)), n, count=6, reach=1.5, size=0.35)
    gs.pair_camera(Vector((LM_TOP + 3.0, -34.0, 10.0)), Vector((LM_TOP + 1.0, 0, 0.0)), n)


# --- home: the descent under three mains, the splashdown and the recovery ------------------------------

MAIN_COLLAPSE = 2.9                                       # the glitch: one of the three mains folds up (as on Apollo 15)


def _three_mains(variant, n):
    """soyuz_return's one main made Apollo's cluster of three: the canopy and its lines copied twice, the three splayed 34 deg
    about the riser's foot (46 with the Viking canopy). Glitch: the third streams from MAIN_COLLAPSE (the other two bring it down, faster)."""
    root = bpy.data.objects["main"]
    kids = list(root.children)
    col = root.users_collection[0]

    def clone(o, parent):
        c = o.copy()
        col.objects.link(c)
        c.parent = parent
        for ch in o.children:
            clone(ch, c)
        return c

    for k in range(3):
        piv = common.empty(f"main-pivot{k}", col, root)
        splay = 46 if recovery.VIKING_CHUTE else 34        # (the Viking canopy is fuller than the cloth: kept apart)
        piv.rotation_euler = (math.radians(splay), 0, math.radians(120 * k + 30))
        if k == 0:
            for c in kids:
                c.parent = piv
            continue
        for c in kids:
            clone(c, piv)
        if k == 2 and variant == "glitch":
            for f in range(n + 1):
                u = launch_clip.smooth((f / FPS - MAIN_COLLAPSE) / 0.5)
                piv.scale = (1 - 0.85 * u, 1 - 0.85 * u, 1 - 0.2 * u)
                piv.keyframe_insert("scale", frame=f)


def build_descent(variant, n, shot):
    import soyuz_return
    old_fill = soyuz_return._fill
    if variant == "glitch":                                # (all three fill; then one folds: _three_mains)
        soyuz_return._fill = lambda v, t, f: old_fill("success", t, f)
    real = recovery.REAL_CHUTE                             # the cloth cluster (real_chute): three canopies of their own
    recovery.TRIPLE = real
    try:
        if real and variant == "glitch":                   # (one loses its air: its own cloth folds up)
            import real_chute
            old_preroll = recovery.preroll

            def preroll(n_):
                real_chute.collapse(bpy.data.objects["main-sim0"], 2, MAIN_COLLAPSE)
                old_preroll(n_)
            recovery.preroll = preroll
        ms.build_splash(variant, n, shot)
    finally:
        soyuz_return._fill = old_fill
        recovery.TRIPLE = False
        if real and variant == "glitch":
            recovery.preroll = old_preroll
    if not real:
        _three_mains(variant, n)


RC_D = {"success": 6.0, "glitch": 6.0, "failure": 6.0}
RC_R = {"success": 1.2, "glitch": 1.8, "failure": 1.8}
SPLASH = {"success": 2.433, "glitch": 2.633, "failure": 2.233}   # the game's splash cues (the drawn sidecars)
RC_Z0, RC_V0, RC_FORK = 22.0, 9.0, 0.7                    # down from above the frame under the mains (9 m/s), alike to 0.7 s
RC_TURN, RC_BAGS = 2.9, 3.9                               # glitch: it rolls apex down (Stable 2), the bags right it
RC_SINK = 2.5


def build_recovery(variant, n):
    """The command module comes down on its risers (the mains above the frame) and splashes at the game's cue (SPLASH), a
    helicopter over it (alike to 0.7 s; the failure comes down faster, the glitch slower). Success: it floats upright, the
    helicopter comes lower. Glitch: it turns over apex down (Stable 2, as several Apollo crews landed), the three uprighting
    bags fill and right it. Failure: it lists, takes water and settles low, awash."""
    import gemini_space
    import recovery
    import style_tests
    rs.fresh()
    launch_clip.VOLUME_RANGE = (1.0, 2000.0)
    col = common.collection("recovery")
    recovery.ocean(col)
    style_tests.look_clean()
    o = bpy.data.objects.get("lox-vent")
    if o:
        bpy.data.objects.remove(o, do_unlink=True)
    ccol = common.collection("cm")
    cap = common.empty("apcm-float", ccol)
    rv = common.empty("apcm-rv", ccol, cap)
    rv.rotation_euler = (math.pi, 0, 0)                   # the shield down (at z = -1.3), the apex up
    cm_rv(ccol, rv)
    h = saturn5.CM[1] - saturn5.CM[0]
    apex = Vector((0, 0, h - 1.3))
    bag_mat = common.material("apcm-bag", (0.92, 0.9, 0.84), roughness=0.6)
    bags = []
    for k in range(3):
        a = math.radians(120 * k)
        b = bmesh.new()
        bmesh.ops.create_uvsphere(b, u_segments=24, v_segments=12, radius=0.75)
        bg = common.mesh_object(f"apcm-bag{k}", b, ccol, bag_mat, cap, smooth_angle=60)
        bg.location = apex + Vector((0.55 * math.cos(a), 0.55 * math.sin(a), 0.3))
        bags.append(bg)
    mbags = []
    if saturn5.craft_models.APOLLO_CSM_ON:                     # (the model's own bags fill as ours did: ours gone)
        for bg in bags:
            bpy.data.objects.remove(bg, do_unlink=True)
        bags = []
        mbags = [bpy.data.objects[f"apcm-model-AP_UprightBag_{k}"].data.shape_keys.key_blocks["deploy"] for k in (1, 2, 3)]
    heli = gemini_space.helicopter(common.collection("heli"))
    rb = bmesh.new()                                      # the risers up to the mains, out of the frame
    for k in range(3):
        a = math.radians(120 * k + 30)
        common.beam(apex, apex + Vector((5.0 * math.cos(a), 5.0 * math.sin(a), 30.0)), 0.03, rb)
    risers = common.mesh_object("apcm-risers", rb, ccol, common.material("riser", (0.9, 0.9, 0.86), roughness=0.7), cap)
    sp = SPLASH[variant]
    v = (RC_Z0 - RC_V0 * RC_FORK - 0.2) / (sp - RC_FORK)
    import puffs
    import random
    pcol = common.collection("puffs")
    spray = puffs.material("puff-spray", density=4.0, white=(0.95, 0.97, 1.0))
    rnd = random.Random(5)
    big = {"success": 1.0, "glitch": 0.9, "failure": 1.4}[variant]
    fs = int(round(sp * FPS))
    for j in range(30):
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(0.4, 2.2))).normalized()
        sv = rnd.uniform(4.0, 9.0) * big
        puffs.emit(pcol, spray, f"splash-{j}", fs, range(fs, n + 1),
                   lambda age, d=d, sv=sv: Vector((d.x * 1.8, d.y * 1.8, 0.2)) + Vector((d.x * sv * 0.5, d.y * sv * 0.5, d.z * sv)) * age
                   + Vector((0, 0, -4.9 * age * age)),
                   lambda age: (0.3 + 0.8 * math.sqrt(min(age, 1.0))) * big,
                   lambda age: min(1.0, age / 0.03) * max(0.0, 0.55 * (1 - age / 1.1)))
    for f in range(n + 1):
        t = f / FPS
        bob = 0.12 * math.sin(2 * math.pi * 0.35 * t) * launch_clip.smooth((t - sp) / 0.4)
        lean = (math.radians(12) + math.radians(3) * math.sin(2 * math.pi * 0.3 * t)) * launch_clip.smooth((t - sp) / 0.8)
        if t < RC_FORK:
            z = RC_Z0 - RC_V0 * t
        elif t < sp:
            z = RC_Z0 - RC_V0 * RC_FORK - v * (t - RC_FORK)
        else:                                             # in, a dip and back up to float
            u = t - sp
            z = 0.2 - 0.9 * math.exp(-u * 2.2) * math.sin(u * 5.0) + bob
        risers.hide_render = t > sp + 0.3                 # (the mains cut away on the water)
        risers.keyframe_insert("hide_render", frame=f)
        roll = 0.0
        fill = 0.0
        if variant == "glitch":
            roll = math.radians(170) * launch_clip.smooth((t - RC_TURN) / 1.0)
            fill = launch_clip.smooth((t - RC_BAGS) / 0.9)
            roll -= math.radians(170) * launch_clip.smooth((t - RC_BAGS - 0.6) / 1.6)
            z -= 0.9 * math.sin(max(roll, 0.0) / 2)
        if variant == "failure" and t > RC_SINK:
            w = t - RC_SINK
            z -= 1.3 * launch_clip.smooth(w / 3.0)
            lean += math.radians(30) * launch_clip.smooth(w / 2.0)
        keyed(cap, f, Matrix.Translation((0, 0, z)) @ Matrix.Rotation(lean + roll, 4, "Y"))
        for bg in bags:
            bg.scale = (max(fill, 0.02),) * 3
            bg.keyframe_insert("scale", frame=f)
            bg.hide_render = fill < 0.03
            bg.keyframe_insert("hide_render", frame=f)
        for kb in mbags:
            kb.value = fill
            kb.keyframe_insert("value", frame=f)
        down = 2.5 * launch_clip.smooth((t - RC_R["success"]) / 3.0) if variant == "success" else 0.0
        hover = Vector((-16.0, 16.0, 10.0 - down + 0.4 * math.sin(2 * math.pi * 0.25 * t)))
        keyed(heli, f, Matrix.Translation(hover) @ Matrix.Rotation(math.radians(6) * math.sin(2 * math.pi * 0.2 * t), 4, "X"))
    c0, a0 = Vector((15.0, -19.0, 4.5)), Vector((-1.5, 0.0, 3.2))
    camo = style_tests.camera(location=tuple(c0), target=tuple(a0), lens=32)
    camo.data.clip_end = 40000
    for f in range(n + 1):
        gemini_space.cam_keys(camo, f, c0 + Vector((-0.3, 0.2, 0.0)) * (f / FPS), a0)
    rs.blur(0.2)


def recovery_sidecar(v):
    cues = [dict(at=RC_R[v] + 0.05, sound={"success": "radio-recovery-good", "glitch": "radio-recovery-list",
                                            "failure": "radio-capsule-sinking"}[v])]
    return dict(duration=RC_D[v], revealAt=RC_R[v], cues=cues)


def _csm_ms(build):
    """Mercury's orbit builders (the same drawn timings) with the CSM as the craft, its service module's engine the retro."""
    def run(v, n):
        ms.CRAFT = lambda col, name="apcsm": csm(col)
        ms.CAM_SCALE = 2.6
        ms.RETROS = ["sat5-sps"]
        ms.RETRO_SIZE = (0.95, 6.0)                       # (the SPS's bell and flame, not a retrorocket's)
        ms._retro_burn = lambda variant: [{"success": [(1.0, 4.4)], "glitch": [(1.0, 2.3), (2.7, 4.6)],
                                           "failure": [(1.0, 2.6)]}[variant]]   # (one engine: lit alike, then it parts)
        build(v, n)
    return run


CLIPS_OF = {"deploy": "apollo-deployment-stack", "orbit": "apollo-earth-orbit-stack", "tli": "apollo-tli", "tlc": "apollo-tlc-csm",
            "approach": "apollo-lunar-approach-csm", "flyby": "apollo-lunar-flyby", "tec": "apollo-tec", "loi": "apollo-loi-csm",
            "lorbit": "apollo-lunar-orbit-csm", "tei": "apollo-tei", "prep": "apollo-reentry-preparations", "reentry": "apollo-reentry",
            "descent": "apollo-descent", "recovery": "apollo-splashdown-and-recovery",
            "transposition": "apollo-transposition", "dock_sivb": "apollo-docking-sivb", "extraction": "apollo-extraction",
            "suborbital": "apollo-suborbital-flight", "retrofire": "apollo-retrofire", "trim": "apollo-reentry-trim",
            "deploy_csm": "apollo-deployment", "csm_orbit": "apollo-earth-orbit", "insertion": "apollo-insertion",
            "lm_insertion": "apollo-lm-insertion", "lm_deploy": "apollo-lm-deployment", "duration1": "apollo-duration-level-i", "duration2": "apollo-duration-level-ii"}
BUILD = {"deploy": build_deploy, "orbit": build_orbit, "tli": build_tli, "tlc": lambda v, n: zf.build_coast(v, n),
         "approach": rs.build_approach, "flyby": zf.build_flyby, "tec": lambda v, n: zf.build_coast(v, n, home=True),
         "loi": lambda v, n: lt.build_moon_burn(v, n, "loi"), "lorbit": lt.build_moon_orbit, "tei": lambda v, n: lt.build_moon_burn(v, n, "tei"),
         "prep": build_reentry_prep, "reentry": ms.build_reentry, "recovery": build_recovery,
         "transposition": build_transposition, "dock_sivb": build_dock_sivb, "extraction": build_extraction,
         "suborbital": _csm_ms(ms.build_suborbital), "retrofire": _csm_ms(ms.build_retrofire), "trim": _csm_ms(ms.build_trim),
         "deploy_csm": build_deploy_csm, "csm_orbit": _csm_ms(ms.build_orbit), "insertion": build_insertion,
         "lm_insertion": lambda v, n: build_insertion(v, n, lm=True), "lm_deploy": build_lm_deploy, "duration1": _csm_ms(ms.build_duration), "duration2": _csm_ms(ms.build_duration)}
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
    if which == "descent":                                # (two shots, as Mercury's: high under the chutes, low at the splash)
        import soyuz_return
        n = int(round(rs.D(clip)[variant] * FPS))          # (the drawn timing: it ends under the mains; the splash is the
        shots = [("high", 0)]                             #  recovery clip's, at the game's splash cue)

        def build(shot):
            sc.frame_start, sc.frame_end = 0, n
            build_descent(variant, n, shot)
            sc.frame_start, sc.frame_end = 0, n
        if "--still" in argv:
            t = float(argv[argv.index("--still") + 1])
            build([s for s, f0 in shots if f0 <= int(round(t * FPS))][-1])
            launch_clip.render_still(variant, t, launch_clip.FRAMES.parent / "previews" / clip / f"{variant}-{t:.2f}.png")
            return
        nums = [int(a) for a in argv[1:3] if a.lstrip("-").isdigit()]
        first = nums[0] if nums else 0
        last = nums[1] if len(nums) > 1 else n
        for i, (shot, f0) in enumerate(shots):
            f1 = shots[i + 1][1] - 1 if i + 1 < len(shots) else n
            lo, hi = max(first, f0), min(last, f1)
            if lo <= hi:
                build(shot)
                launch_clip.render_frames(variant, lo, hi, clip=clip)
        return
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
