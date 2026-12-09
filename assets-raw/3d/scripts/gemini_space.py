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
import random
import sys
from pathlib import Path

os.environ.setdefault("LW_ATLAS", "gemini")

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
import space_fx  # noqa: E402
import style_tests  # noqa: E402
import vostok_flight  # noqa: E402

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

def helicopter(col, name="heli", kind="seaking", era=0):
    """A Sea King-like recovery helicopter: a boat hull, the rotor drawn as a translucent disc, the tail and its rotor.
    With the user's models (craft_models.heli_model): `kind` "seaking" (`era` 0 Apollo, 1 Gemini) or "mi4"."""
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
    import craft_models
    if craft_models.HELI_ON and kind:
        craft_models.heli_model(root, name, kind, era)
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
    heli = helicopter(common.collection("heli"), era=1)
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


# --- two craft: the rendezvous, the approach to the Agena, the docking, the docked burn ----------------

AGENA_POSE = "orbit"     # (the user's Agena target's pose: craft_models.gatv)


def pair_scene(target="agena"):
    """The target at the origin (the Agena, its docking cone toward -X; or a second Gemini, its nose toward -X), the chaser
    (a Gemini, nose toward +X) placed by the clip."""
    cap, globe, air = ms.capsule_scene(1.6e5)
    if target == "agena":
        tgt = gemini.agena_target(common.collection("tv"), pose=AGENA_POSE)
        tgt.matrix_world = Matrix.Rotation(math.radians(-90), 4, "Y")          # its +Z (the cone) along -X
        front = -7.25
    else:
        tgt = gemini.build(common.collection("gb"), name="gb")
        tgt.matrix_world = Matrix.Rotation(math.radians(-90), 4, "Y")
        front = -(gemini.CAPSULE_AT + gemini.CAP_H)
    bpy.context.view_layer.update()
    return cap, tgt, front


NOSE_X = Matrix.Rotation(math.radians(90), 4, "Y") @ Matrix.Rotation(math.pi, 4, "Z")   # its nose along +X, its hatches up


def chaser_at(cap, f, x, y=0.0, z=0.0, att=None):
    keyed(cap, f, Matrix.Translation((x, y, z)) @ (att or Matrix()) @ NOSE_X)


def pair_camera(at, aim, n, drift=Vector((0.05, 0.04, 0.0))):
    camo = style_tests.camera(location=tuple(at), target=tuple(aim), lens=32)
    camo.data.clip_start, camo.data.clip_end = 0.05, 2.0e7
    for f in range(n + 1):
        cam_keys(camo, f, at + drift * (f / FPS), aim)
    rs.blur(0.15)


def puff(pcol, cap, f, n, toward, seed):
    """A thruster puff from the Gemini's adapter, `toward` (world) the way the gas goes."""
    bpy.context.scene.frame_set(f)
    at = (cap.matrix_world @ Vector((0.0, 1.3 if seed % 2 else -1.3, 1.0))).to_3d()
    vostok_flight.jets(pcol, f"pf-{f:03d}-{seed}", at, f, n, toward.normalized(), seed)


def build_rv_approach(variant, n):
    """The chaser's burn closing on the other Gemini (200 m to 30 m, drawn nearer). Glitch: the burn short, it stops
    farther off. Failure: it drifts away."""
    import approach                                                     # (slowly in: approach.py, the user's 2026-12-09)
    cap, tgt, front = pair_scene("gemini")
    pcol = common.collection("puffs")
    for f in range(n + 1):
        t = f / FPS
        chaser_at(cap, f, front - approach.rv_gap(variant, t, 15.0), 2.0, 0.5)
    for k, tp in enumerate(approach.RV_PUFFS[variant]):                 # (braking: the gas forward)
        puff(pcol, cap, int(round(tp * FPS)), n, Vector((1, 0, 0)), 60 + k)
    pair_camera(Vector((-30.0, -34.0, 8.0)), Vector((-18.0, 0, 0)), n)


def build_rendezvous(variant, n):
    """Station keeping 10 m off the other Gemini, its thrusters puffing (0.2, 1.4 s). Glitch: it drifts and is brought back
    (3.0 s). Failure: it drifts off and is lost."""
    cap, tgt, front = pair_scene("gemini")
    pcol = common.collection("puffs")
    for f in range(n + 1):
        t = f / FPS
        y = 2.0 + 0.2 * math.sin(2 * math.pi * 0.2 * t)
        x = front - 10.0
        if variant == "glitch" and t > 1.9:
            y += 2.5 * smooth((t - 1.9) / 1.0) * (1 - smooth((t - 3.0) / 1.2))
        if variant == "failure" and t > 1.9:
            y += 1.2 * (t - 1.9) ** 2
            x -= 0.8 * (t - 1.9) ** 2
        chaser_at(cap, f, x, y, 0.5)
    times = [0.2, 1.4] + ([3.0] if variant != "success" else [])
    for k, tp in enumerate(times):
        puff(pcol, cap, int(round(tp * FPS)), n, Vector((0, 1 if k % 2 else -1, 0)), 70 + k)
    pair_camera(Vector((front - 6.0, -22.0, 6.0)), Vector((front - 4.0, 2.0, 0.5)), n)


def build_target_approach(variant, n):
    """Closing on the Agena (40 m to 6 m), braking. Glitch: closing too fast, a hard brake (2.4 s) stops it short. Failure:
    it can't brake: it slides past the Agena."""
    global AGENA_POSE
    AGENA_POSE = "approach"
    cap, tgt, front = pair_scene("agena")
    pcol = common.collection("puffs")
    import approach                                            # (slowly in, braking from the first puff: approach.py)
    nose = gemini.CAPSULE_AT + gemini.CAP_H + 0.2              # (the gap is the nose's: a longer chaser ends as far off)
    for f in range(n + 1):
        t = f / FPS
        gap = approach.ta_gap(variant, t, 6.0)
        y = 2.5 * smooth((t - approach.TA_FORK) / 1.0) if variant == "failure" else 0.0
        chaser_at(cap, f, front - nose - gap, y, 0.0)
    for k, (tp, way) in enumerate(approach.TA_PUFFS[variant]):
        puff(pcol, cap, int(round(tp * FPS)), n, Vector((way, 0, 0)), 80 + k)
    pair_camera(Vector((front - 12.0, -24.0, 6.0)), Vector((front - 6.0, 0, 0.0)), n)


def build_docking(variant, n):
    """Nose into the Agena's docking cone (contact 3.6 s, docked 3.8 s). Glitch: it bounces off and goes in again, the
    latches at 5.2 s. Failure: contact, then it backs away (the docking aborted)."""
    import craft_models
    global AGENA_POSE
    AGENA_POSE = "approach"
    cap, tgt, front = pair_scene("agena")
    pcol = common.collection("puffs")
    import approach                                      # (at a docking crawl, contact at 3.0 s: approach.py)
    nose = gemini.CAPSULE_AT + gemini.CAP_H + 0.2
    for f in range(n + 1):
        t = f / FPS
        gap = approach.dk_gap(variant, t)
        chaser_at(cap, f, front - nose - gap, 0.0, 0.0)
        craft_models.gatv_dock(f, gap, approach.dk_latched(variant, t))     # (the user's Agena target: nothing without it)
    for k, tp in enumerate(approach.DK_PUFFS[variant]):
        puff(pcol, cap, int(round(tp * FPS)), n, Vector((-1 if k == 0 else 1, 0, 0)), 90 + k)
    pair_camera(Vector((front - 4.0, -14.0, 3.5)), Vector((front - 2.0, 0, 0.0)), n)


IN_FIRE, IN_CUT, IN_BANG = 1.0, 2.6, 3.267


def build_insertion(variant, n):
    """Docked to the Agena, its engine raising the orbit (lit 1.0 s). Glitch: it cuts out early (2.6 s). Failure: it
    sputters, a burst at its engine (3.27 s), and quits."""
    import exhaust
    global AGENA_POSE
    AGENA_POSE = "docked"
    cap, tgt, front = pair_scene("agena")
    nose = gemini.CAPSULE_AT + gemini.CAP_H + 0.2
    chaser_at(cap, 0, front - nose)
    excol = common.collection("exhaust")
    pcol = common.collection("puffs")
    e = common.empty("tv-exit", excol, bpy.data.objects["tv-engine"], (0, 0, 0))
    exhaust.flame(e, excol, nozzle_r=0.4, length=6.0, name="tv-flame")
    rnd = random.Random(11)
    for f in range(n + 1):
        t = f / FPS
        end = 4.6 if variant == "success" else (IN_CUT if variant == "glitch" else IN_BANG)
        on = IN_FIRE <= t < end
        k = min(1.0, (t - IN_FIRE) / 0.12) * (1 + 0.05 * math.sin(f * 3.1)) if on else 0.0
        if variant == "failure" and t > 2.5 and on:
            k *= 0.4 + 0.6 * rnd.random()
        rs.key_flame(e, f, k, 1.0)
    if variant == "failure":
        fb = int(round(IN_BANG * FPS))
        space_fx.gas(pcol, "bang", Vector((0.8, 0, 0)), fb, n, count=12, reach=1.6, size=0.35, opacity=0.7)
    pair_camera(Vector((-2.0, -24.0, 5.0)), Vector((front * 0.5, 0, 0.0)), n)


# --- the spacewalks ----------------------------------------------------------------------------------

def eva_scene(docked=False):
    """The Gemini (nose along +X), the Agena docked on its nose if `docked`; the camera's aim the hatches."""
    if docked:
        global AGENA_POSE
        AGENA_POSE = "docked"
        cap, tgt, front = pair_scene("agena")
        nose = gemini.CAPSULE_AT + gemini.CAP_H + 0.2
        chaser_at(cap, 0, front - nose)
    else:
        cap, globe, air = ms.capsule_scene(1.6e5)
        keyed(cap, 0, NOSE_X)
    bpy.context.view_layer.update()
    return cap


def hatch_at(k, name="gm"):
    bpy.context.view_layer.update()
    h = bpy.data.objects[f"{name}-hatch{k}"]
    return h.matrix_world.translation.copy()


def tether(col, name="tether"):
    mat = common.material("tether", (0.85, 0.82, 0.6), roughness=0.6)
    b = bmesh.new()
    common.beam((0, 0, 0), (1, 0, 0), 0.02, b)
    return common.mesh_object(name, b, col, mat)


def key_tether(t_obj, f, a, b):
    d = b - a
    t_obj.matrix_world = Matrix.Translation(a) @ Vector((1, 0, 0)).rotation_difference(d.normalized() if d.length > 1e-6 else Vector((1, 0, 0))) \
        .to_matrix().to_4x4() @ Matrix.Diagonal((max(d.length, 0.01), 1, 1, 1))
    t_obj.keyframe_insert("location", frame=f)
    t_obj.keyframe_insert("rotation_euler", frame=f)
    t_obj.keyframe_insert("scale", frame=f)


UP = Vector((0, 0, 1))                       # out of the hatches (the Gemini lies along X, its hatches up)


def walker(name="eva"):
    import astronaut
    return astronaut.build(common.collection(name), name=name, suit="gemini")


def key_walker(w, f, at, face=0.0, tumble=0.0, mode="float", t=0.0, name="eva"):
    import astronaut
    keyed(w, f, Matrix.Translation(at) @ Matrix.Rotation(face, 4, "Z") @ Matrix.Rotation(tumble, 4, Vector((1, 0.3, 0.2)).normalized())
          @ Matrix.Rotation(math.radians(-15), 4, "Y"))
    astronaut.pose(name, f, t, mode)


def eva_camera(cap_at, n, offset=Vector((4.5, -8.5, 3.8)), aim_off=Vector((3.4, 0.0, 1.4))):     # (the hatches 3-4 m along)
    pair_camera(cap_at + offset, cap_at + aim_off, n, drift=Vector((-0.05, 0.04, 0.0)))


def stand(hatch, u):
    """Standing up in the hatch: from below its sill (hidden in the cabin, u=0) to the waist out (u=1)."""
    return hatch + UP * (-1.2 + 1.3 * u)


SETUP_OUT = 1.0            # (the user, 2026-12-09) the setup: the hatch open by 0.9 s, the walker rising from 1.0 s
SETUP_FROM, SETUP_TO = -0.85, 0.80     # its waist below the sill: the helmet at it (deeper, the feet poked out under the hull), then the soles at it by the end
SETUP_EASE = 0.5           # only its start eased (from rest): then a steady drift up, never braked


def setup_rise(t, end):
    """The waist's height over the sill: a steady float up, the soles reaching the sill as the clip ends."""
    span = end - SETUP_OUT - SETUP_EASE / 2                         # (the ease-in's lost half: distance = v * span)
    v = (SETUP_TO - SETUP_FROM) / span
    w = t - SETUP_OUT
    if w <= 0:
        return SETUP_FROM
    if w < SETUP_EASE:
        return SETUP_FROM + v * w * w / (2 * SETUP_EASE)
    return SETUP_FROM + v * (w - SETUP_EASE / 2)


def build_eva_setup(variant, n):
    """Out of the hatch: it opens (0.3 to 0.9 s), the walker floats slowly up out of it from 1.0 s, its feet just leaving
    the sill as the clip ends (the user, 2026-12-09: no shooting out and stopping). Glitch: stuck at the waist (2.9),
    struggling. Failure: it sinks back in (3.2) and the hatch closes (4.0)."""
    cap = eva_scene()
    h = hatch_at(0)
    w = walker()
    end = n / FPS
    for f in range(n + 1):
        t = f / FPS
        gemini.key_hatch(0, f, smooth((t - 0.3) / 0.6))
        z = setup_rise(t, rs.D("gemini-eva-setup")["success"])         # (every variant on the success's pace until it forks)
        if variant == "glitch" and t > 2.9:                          # it sticks, struggling
            z = setup_rise(2.9, rs.D("gemini-eva-setup")["success"]) + 0.12 * math.sin(2 * math.pi * 1.5 * (t - 2.9))
        if variant == "failure" and t > 3.2:                         # back in, the hatch shut behind
            z0 = setup_rise(3.2, rs.D("gemini-eva-setup")["success"])
            z = z0 + (SETUP_FROM - z0) * smooth((t - 3.2) / 0.8)
            if t > 4.0:
                gemini.key_hatch(0, f, 1 - smooth((t - 4.0) / 0.6))
        key_walker(w, f, h + UP * z, face=math.radians(90), mode="climb", t=t)
        for o in [w] + list(w.children_recursive):
            o.hide_render = t < SETUP_OUT or (variant == "failure" and t > 4.0)
            o.keyframe_insert("hide_render", frame=f)
    eva_camera(cap.matrix_world.translation, n)


EP_GAP, EP_AT = 15.0, (2.0, 0.5)     # the pair's spacewalk: the two as the closing in left them (its chaser's root 15 m off


def build_eva_pair(variant, n):         # the target's nose, 2 m aside, 0.5 m up)
    """One walker out of each Gemini, nose to nose as the closing in left them (the user, 2026-12-09: two out of one capsule
    read wrong after it), the chaser's first (its hatch from 0.3 s), the target's 0.9 s later. Glitch: the first tumbles on
    its line. Failure: both go back in."""
    cap, tgt, front = pair_scene("gemini")
    chaser_at(cap, 0, front - EP_GAP, *EP_AT)
    bpy.context.view_layer.update()
    tcol = common.collection("tether")
    objs = []
    for i, (craft_name, way, face) in enumerate((("gm", -1.0, 90.0), ("gb", 1.0, -90.0))):
        k = min((0, 1), key=lambda j: hatch_at(j, craft_name).y)       # (the hatch on the camera's side)
        nm = ("eva", "evb")[i]
        objs.append((nm, i, k, craft_name, way, math.radians(face), hatch_at(k, craft_name), walker(nm), tether(tcol, f"tether-{nm}")))
    fork = 2.2
    for f in range(n + 1):
        t = f / FPS
        for nm, i, k, craft_name, way, face, h, w, tt in objs:
            gemini.key_hatch(k, f, smooth((t - (0.3 + 0.9 * i)) / 0.6), name=craft_name)
            t0 = 0.8 + 0.9 * i
            u = smooth((t - t0) / 1.6)
            out = UP * (1.0 + 2.2 * u) + Vector((0.8 * way * u, -0.8 * u, 0))        # up, back along its own craft
            tumble = 0.0
            if variant == "glitch" and t > fork and i == 0:
                tumble = math.radians(160) * smooth((t - fork) / 1.5) * (1 - 0.5 * smooth((t - fork - 2.0) / 1.5))
                out += Vector((-0.6, -0.8, 0.4)) * smooth((t - fork) / 1.0)
            if variant == "failure" and t > fork + 0.3:
                out = out.lerp(UP * (-1.1), smooth((t - fork - 0.3) / 1.6))
            at = h + out
            key_walker(w, f, at, face=face, tumble=tumble, mode="float", t=t, name=nm)
            hidden = t < t0 + 0.05 or (variant == "failure" and t > fork + 1.9)
            for o in [w] + list(w.children_recursive) + [tt]:
                o.hide_render = hidden
                o.keyframe_insert("hide_render", frame=f)
            key_tether(tt, f, h, at + Vector((0, 0, 0.3)))
    a, b = objs[0][6], objs[1][6]
    mid = (a + b) / 2 + UP * 1.6
    span = (a - b).length
    pair_camera(mid + Vector((0.0, -(0.95 * span + 9.0), 3.5)), mid, n, drift=Vector((-0.05, 0.04, 0.0)))


def build_eva_out(variant, n, docked=False, start_out=False, pair=False):
    """Out of the hatch on the umbilical, floating clear. Glitch: it tumbles on the line. Failure: back in. (`pair`: one out
    of each of two Geminis, build_eva_pair.)"""
    if pair:
        return build_eva_pair(variant, n)
    cap = eva_scene(docked)
    h0 = hatch_at(0)
    tcol = common.collection("tether")
    walkers = [("eva", 0, h0)]
    if pair:
        walkers.append(("evb", 1, hatch_at(1)))
    objs = [(nm, k, h, walker(nm), tether(tcol, f"tether-{nm}")) for nm, k, h in walkers]
    fork = {"out": 2.1, "pair": 2.2, "docked": 0.7}["docked" if start_out else ("pair" if pair else "out")]
    for f in range(n + 1):
        t = f / FPS
        for i, (nm, k, h, w, tt) in enumerate(objs):
            if not start_out:
                gemini.key_hatch(k, f, smooth((t - (0.3 + 0.9 * i)) / 0.6))
            t0 = (0.0 if start_out else 0.8 + 0.9 * i)
            u = 1.0 if start_out else smooth((t - t0) / 1.6)
            out = UP * (1.0 + 2.2 * u) + Vector((-0.8 * u, (-1.2 if i == 0 else 1.2) * u, 0))
            if start_out:                                            # hand over hand toward the Agena along the stack
                out = UP * 1.4 + Vector((1.2 * smooth(t / 3.0), -0.6, 0))
            tumble = 0.0
            if variant == "glitch" and t > fork and i == 0:
                tumble = math.radians(160) * smooth((t - fork) / 1.5) * (1 - 0.5 * smooth((t - fork - 2.0) / 1.5))
                out += Vector((-0.6, -0.8, 0.4)) * smooth((t - fork) / 1.0)
            if variant == "failure" and t > fork + 0.3:
                out = out.lerp(UP * (-1.1), smooth((t - fork - 0.3) / 1.6))
            at = h + out
            key_walker(w, f, at, face=math.radians(90), tumble=tumble, mode="float", t=t, name=nm)
            hidden = (not start_out) and (t < t0 + 0.05 or (variant == "failure" and t > fork + 1.9))
            for o in [w] + list(w.children_recursive) + [tt]:
                o.hide_render = hidden
                o.keyframe_insert("hide_render", frame=f)
            key_tether(tt, f, h, at + Vector((0, 0, 0.3)))
    eva_camera(cap.matrix_world.translation, n, offset=Vector((5.0, -10.0, 4.5)), aim_off=Vector((3.0, 0.0, 2.2)))


WORK_DRIFT = Vector((0.25, 0.0, 0.0))   # the experiments' slow drift right, toward the hatch the teardown has it at (m/s)
WORK_PACE = 0.5                          # its working loop at half speed (the user, 2026-12-09)


def build_eva_work(variant, n, docked=False, photo=False):
    """At work outside (by the adapter; or, docked, standing in the hatch with a camera). Glitch: it drifts off on the line
    and pulls back. Failure: its tool (camera) floats away."""
    cap = eva_scene(docked)
    h = hatch_at(0)
    gemini.set_hatch(0, 1.0)
    bpy.data.objects["gm-hatch0"].keyframe_insert("rotation_euler", frame=0)
    w = walker()
    tt = tether(common.collection("tether"))
    tool = common.mesh_object("tool", common.box((0.18, 0.12, 0.14), (0, 0, 0)), common.collection("tool"),
                              common.material("tool", (0.2, 0.2, 0.2), roughness=0.4))
    fork = 1.9 if photo else 1.1
    for f in range(n + 1):
        t = f / FPS
        base = stand(h, 1.0) if photo else h + Vector((-2.4, -1.4, 2.0)) + WORK_DRIFT * t   # (the user, 2026-12-09: up off the
        at = base.copy()                                                                     # adapter, drifting toward the hatch)
        if variant == "glitch" and t > fork:
            at += Vector((-0.6, -1.5, 0.8)) * smooth((t - fork) / 1.0) * (1 - smooth((t - fork - 1.6) / 1.4))
        key_walker(w, f, at, face=math.radians(90 if photo else 30), mode="work", t=t * (1.0 if photo else WORK_PACE))
        key_tether(tt, f, h, at + Vector((0, 0, 0.3)))
        hand = at + Vector((0.45, 0.0, 0.35))
        if variant == "failure" and t > fork + 0.2:
            w_ = t - fork - 0.2
            hand += Vector((0.5, -0.7, 0.3)) * w_
        keyed(tool, f, Matrix.Translation(hand) @ Matrix.Rotation(1.5 * max(0.0, t - fork - 0.2) if variant == "failure" else 0.0, 4, "X"))
    eva_camera(cap.matrix_world.translation, n, offset=Vector((3.0, -8.5, 4.0)), aim_off=Vector((1.6, 0.0, 1.6)))


TEAR_IN, TEAR_SHUT = 1.5, 1.5           # the teardown: down into the cabin over 1.5 s (was 0.5), the hatch from 1.5 s (was 0.5)
TEAR_SHIFT = TEAR_SHUT - 0.5             # the later events and cues move by this; the clip's lengths stay (its quiet end shorter)


def _retime(d, moves):
    """A drawn sidecar retimed: each (old, new) moves the reveal and the cues at `old` (within 0.06 s) to `new`."""
    def mv(x):
        for a, b in moves:
            if abs(x - a) < 0.06:
                return round(b + (x - a), 3)
        return x
    d = dict(d)
    if "revealAt" in d:
        d["revealAt"] = mv(d["revealAt"])
    d["cues"] = [dict(c, at=mv(c["at"])) for c in d.get("cues", [])]
    return d


def _setup_sidecar(d, v):           # the walker out at SETUP_OUT, not 2.633 (the deploy cue with it)
    return _retime(d, [(2.633, SETUP_OUT)])


def _teardown_sidecar(d, v):        # the servo with the hatch, the reveal and its radio after it, all TEAR_SHIFT later
    moves = [(0.5, TEAR_SHUT)] + [(x, x + TEAR_SHIFT) for x in (d.get("revealAt"),) if x is not None] + \
            [(c["at"], c["at"] + TEAR_SHIFT) for c in d.get("cues", []) if c["sound"].startswith("radio")]
    return _retime(d, moves)


def build_eva_teardown(variant, n):
    """Back in (the user, 2026-12-09: slower, over TEAR_IN), the hatch closing after (TEAR_SHUT, 0.8 s). Glitch: it jams
    half way, then closes. Failure: it won't close."""
    cap = eva_scene()
    h = hatch_at(0)
    w = walker()
    for f in range(n + 1):
        t = f / FPS
        u = 1.0 - smooth(t / TEAR_IN)
        key_walker(w, f, stand(h, 0.7 * u), face=math.radians(90), mode="climb", t=t)
        for o in [w] + list(w.children_recursive):
            o.hide_render = u < 0.05
            o.keyframe_insert("hide_render", frame=f)
        c = smooth((t - TEAR_SHUT) / 0.8)
        if variant == "glitch":                                       # it jams half shut, then closes
            c = min(c, 0.5) if t < 2.6 + TEAR_SHIFT else 0.5 + 0.5 * smooth((t - 2.6 - TEAR_SHIFT) / 0.8)
        if variant == "failure":
            c = min(c, 0.5)
        gemini.key_hatch(0, f, 1 - c)
    eva_camera(cap.matrix_world.translation, n)


def build_eva_standup(variant, n):
    """Docked: the hatch open (0.3 s), standing up in it. Glitch: the hatch stiff (it opens again at 1.4 s), slowly up.
    Failure: it can't stand up."""
    cap = eva_scene(docked=True)
    h = hatch_at(0)
    w = walker()
    for f in range(n + 1):
        t = f / FPS
        o_ = smooth((t - 0.3) / 0.5)
        if variant == "glitch":                                       # it sticks half open, then opens again (1.4 s)
            o_ = min(o_, 0.5) if t < 1.4 else 0.5 + 0.5 * smooth((t - 1.4) / 0.5)
        gemini.key_hatch(0, f, o_)
        u = smooth((t - 0.55) / 0.5)
        if variant == "glitch":
            u = smooth((t - 1.6) / 0.8)
        if variant == "failure":
            u = 0.3 * smooth((t - 0.55) / 0.5)
        key_walker(w, f, stand(h, u), face=math.radians(90), mode="climb", t=t)
        for o in [w] + list(w.children_recursive):
            o.hide_render = u < 0.02
            o.keyframe_insert("hide_render", frame=f)
    eva_camera(cap.matrix_world.translation, n, offset=Vector((4.5, -8.5, 3.8)), aim_off=Vector((3.8, 0.0, 1.4)))


CLIPS_OF = {"ascent": "gemini-ascent", "deploy": "gemini-deployment", "suborbital": "gemini-suborbital-flight", "orbit": "gemini-earth-orbit",
            "duration": "gemini-duration-level-ii", "trim": "gemini-reentry-trim", "prep": "gemini-reentry-preparations",
            "retrofire": "gemini-retrofire", "jettison": "gemini-retrofire-jettison", "reentry": "gemini-reentry",
            "splash": "gemini-descent-and-splashdown", "recovery": "gemini-recovery",
            "rv_approach": "gemini-rendezvous-target-approach", "rendezvous": "gemini-rendezvous", "target": "gemini-target-approach",
            "docking": "gemini-docking", "insertion": "gemini-insertion",
            "eva_setup": "gemini-eva-setup", "eva_experiments": "gemini-eva-experiments", "eva_teardown": "gemini-eva-teardown",
            "eva_out": "gemini-eva-out", "eva_pair": "gemini-eva-pair", "eva_standup": "gemini-eva-standup-docked",
            "eva_out_docked": "gemini-eva-out-docked", "eva_photo": "gemini-eva-photo-docked"}
ms.CLIPS_OF.clear()
ms.CLIPS_OF.update(CLIPS_OF)
ms.SIDECAR_EDIT.update({"eva_setup": _setup_sidecar, "eva_teardown": _teardown_sidecar})
ms.BUILD.update({"suborbital": ms.build_suborbital, "orbit": ms.build_orbit, "duration": ms.build_duration, "trim": build_trim,
                 "prep": build_reentry_prep, "retrofire": ms.build_retrofire, "jettison": ms.build_jettison, "recovery": build_recovery,
                 "rv_approach": build_rv_approach, "rendezvous": build_rendezvous, "target": build_target_approach,
                 "docking": build_docking, "insertion": build_insertion,
                 "eva_setup": build_eva_setup, "eva_experiments": build_eva_work, "eva_teardown": build_eva_teardown,
                 "eva_out": build_eva_out, "eva_pair": lambda v, n: build_eva_out(v, n, pair=True), "eva_standup": build_eva_standup,
                 "eva_out_docked": lambda v, n: build_eva_out(v, n, docked=True, start_out=True),
                 "eva_photo": lambda v, n: build_eva_work(v, n, docked=True, photo=True)})


def main(which):
    STAGE["equipment"] = which not in ("retrofire", "jettison")
    ms.main(which)


if __name__ == "__main__":
    if "--sidecars" in sys.argv:
        ms.write_sidecars()
