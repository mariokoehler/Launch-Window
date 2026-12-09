"""Zond 5 from the climb to the Moon and back (`soyuz-l1-ascent`, `-deployment-stack`, `-tli`, `-tlc`,
`-lunar-flyby`, `-tec`), three variants each, as frames. (shots/zond-5.md)

    blender -b --python assets-raw/3d/scripts/zond5_<ascent|deploy|tli|tlc|flyby|tec>.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/zond5_flight.py -- --sidecars
"""
import json
import math
import os
import random
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Quaternion, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ascent_clip  # noqa: E402
import biosat_return  # noqa: E402
import common  # noqa: E402
import earth  # noqa: E402
import exhaust  # noqa: E402
import launch_clip  # noqa: E402
import moon  # noqa: E402
import proton  # noqa: E402
import proton_pad  # noqa: E402
import puffs  # noqa: E402
import site81  # noqa: E402
import soyuz  # noqa: E402
import space_fx  # noqa: E402
import sputnik_ascent  # noqa: E402
import style_tests  # noqa: E402
import vostok_flight  # noqa: E402

FPS = 30
CLIPS = biosat_return.CLIPS
SUN = Vector((0.35, -0.5, 0.78))
smooth = launch_clip.smooth
keyed, cam_keys, fresh, blur = vostok_flight.keyed, vostok_flight.cam_keys, biosat_return.fresh, vostok_flight.blur
MOON_SCALE = 0.05


def space(altitude, over, clouds=0.7):
    globe = earth.build(common.collection("orbit"), SUN, altitude=altitude, clouds=clouds, over=over)
    style_tests.render_settings(samples=24)
    bpy.context.scene.view_settings.exposure = -0.3
    return globe, bpy.data.objects["earth-atmosphere"]


PAYLOAD_BUILD = None     # (col, parent) -> root: another probe on the Block D under the plain fairing (the Veneras', venera_space.py)


def stack(with_ship=True):
    """The Proton (its stages) with the L1 on the Block D."""
    root = proton.build(common.collection("proton"))
    ship = None
    if with_ship and proton.PAYLOAD == "l1":                 # (the LOK's deployment: LW_SOYUZ "lok", soyuz_space.py)
        import craft_models
        pose, craft_models.Z5_POSE = craft_models.Z5_POSE, "launch"     # (Zond 5's model folded, its cone on)
        try:
            ship = soyuz.build(common.collection("soyuz"), os.environ.get("LW_SOYUZ", "l1"), bpy.data.objects["proton-payload"])
        finally:
            craft_models.Z5_POSE = pose
        if os.environ.get("LW_SOYUZ") == "lok":               # its root is its service module's aft end, its engine unit below:
            ship[0].location.z += craft_models.LOKM_AT if craft_models.L3LK_ON else soyuz.LOK_UNIT   # (on the ring, not 1.58 m
            #                                                    into the Block D's truss; the user, 2026-12-09)
    elif with_ship and PAYLOAD_BUILD is not None:
        ship = PAYLOAD_BUILD(common.collection("probe"), bpy.data.objects["proton-payload"])
    elif with_ship:                                  # a Luna under the fairing (LW_PROTON)
        import ye8
        ship = ye8.build(common.collection("ye8"), bpy.data.objects["proton-payload"])
    return root, ship


def half_tip(h, angle):
    """A fairing half's swing, its top outward along its `open_dir` (proton.build): about Y for ours (+-X), about X for the
    model's (+-Y)."""
    d = h.get("open_dir", (1.0, 0.0, 0.0))
    return Matrix.Rotation(d[0] * angle, 4, "Y") if d[0] else Matrix.Rotation(-d[1] * angle, 4, "X")


def flame_on(col, obj_name, r, length, name):
    e = common.empty(f"{name}-exit", col, bpy.data.objects[obj_name], (0, 0, 0))
    exhaust.flame(e, col, nozzle_r=r, length=length, name=name)
    return e


def key_flame(e, f, k, width=1.0):
    e.scale = (width, width, max(k, 0.001))
    e.keyframe_insert("scale", frame=f)
    for c in e.children:
        c.hide_render = k < 0.01
        c.keyframe_insert("hide_render", frame=f)


# --- ascent -------------------------------------------------------------------------------------

A_D = {"success": 7.0, "glitch": 7.2, "failure": 7.2}
A_R = {"success": 5.0, "glitch": 5.2, "failure": 4.9}
A_CUT, A_LIGHT, A_SEP, A_LATE, A_FAIR, A_BREAK = 2.6, 4.4, 4.6, 0.6, 5.2, 4.8    # the light 0.5 s before the first reveal (4.9 s)
A_AXIS = Vector((math.cos(math.radians(26)), 0.0, math.sin(math.radians(26))))


def build_ascent(variant, n, shot):
    fresh()
    sc = bpy.context.scene
    excol = common.collection("exhaust")
    pcol = common.collection("puffs")
    if shot == "ground":
        launch_clip.VOLUME_RANGE = (25.0, 140.0)
        site81.build(common.collection("site81"))
        root, _ = stack(with_ship=False)
        style_tests.look_clean()
        o = bpy.data.objects.get("lox-vent")
        if o:
            bpy.data.objects.remove(o, do_unlink=True)
        cam = style_tests.camera(location=tuple(ascent_clip.GROUND_CAM), target=tuple(ascent_clip.path(0)), lens=400)
        cam.data.clip_end = 40000
        exits = proton_pad.flames(excol, length=26.0)
        for e in exits:
            e.scale = (1.6, 1.6, 1.0)
        for f in range(n + 1):
            t = f / FPS
            at = ascent_clip.path(t)
            root.matrix_world = Matrix.Translation(at) @ Matrix.Rotation(ascent_clip.pitch(t), 4, "Y")
            root.keyframe_insert("location", frame=f)
            root.keyframe_insert("rotation_euler", frame=f)
            lag = ascent_clip.path(max(0.0, t - 0.15)) + Vector((0, 0, 26))
            cam.rotation_euler = (lag - ascent_clip.GROUND_CAM).to_track_quat("-Z", "Y").to_euler()
            cam.keyframe_insert("rotation_euler", frame=f)
        ascent_clip.trail(excol, n)
        sc.render.use_motion_blur = True
        return
    launch_clip.VOLUME_RANGE = (1.0, 300.0)
    root, _ = stack()
    for o in bpy.data.objects:                   # the panels and dish stay stowed until orbit
        if o.name.startswith("soyuz-panel") or o.name.startswith("soyuz-dish"):
            o.hide_render = True
    cam = style_tests.camera(location=(-12.0, -70.0, 12.0), target=(8.0, 0, 4.0), lens=30)
    space(9.0e4, (10.0, 80.0))
    rest = Matrix.Translation(-A_AXIS * 25.0) @ sputnik_ascent.upright(A_AXIS)
    root.matrix_world = rest
    bpy.context.view_layer.update()
    s1, s2 = bpy.data.objects["proton-s1"], bpy.data.objects["proton-s2"]
    halves = [bpy.data.objects["proton-fairing-a"], bpy.data.objects["proton-fairing-b"]]
    sas = bpy.data.objects.get("proton-sas")          # (none on a Luna's plain fairing)
    e1 = proton_pad.flames(excol, length=26.0)
    lit = A_LIGHT + (A_LATE if variant == "glitch" else 0.0)
    e2 = [flame_on(excol, "proton-s2-body", 0.9, 14.0, "s2-flame")]
    for e in e2:
        e.location = (0, 0, -0.2)
    fb = int(round(A_BREAK * FPS))
    for f in range(n + 1):
        t = f / FPS
        k1 = 1.0 if t < A_LIGHT - 0.1 else max(0.0, (A_LIGHT + 0.05 - t) / 0.15)
        for e in e1:
            key_flame(e, f, k1, 2.4)
        k2 = 0.0 if t < lit else min(1.0, (t - lit) / 0.15)
        if variant == "failure" and f >= fb:
            k2 = 0.0
        for e in e2:
            key_flame(e, f, k2, 1.8)
    s1.rotation_mode = s2.rotation_mode = "QUATERNION"
    tumble = Vector((0.2, 1.0, 0.3)).normalized()
    for f in range(n + 1):
        t = f / FPS
        u = max(0.0, t - (A_SEP if variant != "glitch" else lit + 0.3))
        if variant == "failure":
            u = min(u, 0.1)
        s1.matrix_basis = Matrix.Translation((0, 0, -0.5 * 10.0 * u * u)) @ Matrix.Rotation(math.radians(5) * u, 4, tumble)
        s1.keyframe_insert("location", frame=f)
        s1.keyframe_insert("rotation_quaternion", frame=f)
        w = max(0.0, t - lit) if variant != "failure" else 0.0
        wob = Matrix()
        if variant == "glitch" and t > lit:
            wob = Matrix.Rotation(math.radians(3.0) * math.exp(-(t - lit) / 0.8) * math.sin(2 * math.pi * 1.2 * (t - lit)), 4, "X")
        s2.matrix_basis = Matrix.Translation((0, 0, proton.S2[0] + 0.5 * 4.0 * w * w)) @ wob
        s2.keyframe_insert("location", frame=f)
        s2.keyframe_insert("rotation_quaternion", frame=f)
    # the fairing and its tower off together (read at frame 0: the stages' keys end far up the axis)
    sc.frame_set(0)
    bpy.context.view_layer.update()
    for k, h in enumerate(halves + ([sas] if sas else [])):
        sc.frame_set(0)                              # (each read at frame 0: the loop below leaves the scene later on)
        bpy.context.view_layer.update()
        h0 = h.matrix_world.copy()
        h.parent = None
        h.matrix_world = h0
        h.rotation_mode = "QUATERNION"
        side = rest.to_3x3() @ (Vector(h["open_dir"]) if k < 2 else Vector((0, 0, 1)))
        for f in range(n + 1):
            t = f / FPS
            u = max(0.0, t - A_FAIR) if variant != "failure" else 0.0
            if f < int(round(A_FAIR * FPS)):
                sc.frame_set(f)
            keyed(h, f, Matrix.Translation(side * (1.8 if k < 2 else 6.0) * u + A_AXIS * 0.5 * 4.0 * max(0.0, t - lit) ** 2 * (1 if variant != "failure" else 0)) @ h0
                  @ (half_tip(h, math.radians(50) * u) if k < 2 else Matrix.Rotation(0.0, 4, "Y")))
    space_fx.gas(pcol, "hot-staging", rest @ Vector((0, 0, proton.S2[0])), int(round(lit * FPS)), n, count=12, reach=4.0, size=1.0, opacity=0.4)
    if variant == "failure":
        meshes = [o for o in root.children_recursive if o.type == "MESH"]
        groups = {"s1": [o for o in meshes if o.name.startswith("proton-s1")],
                  "s2": [o for o in meshes if o.name.startswith("proton-s2")],
                  "top": [o for o in meshes if not (o.name.startswith("proton-s1") or o.name.startswith("proton-s2"))]}
        space_fx.break_apart(groups, rest @ Vector((0, 0, proton.S2[0])), fb, n, excol, pcol, speed=(4.0, 8.0), flash=1.2)
    for f in range(n + 1):
        t = f / FPS
        u = smooth((t - A_CUT) / (A_D["success"] - A_CUT))
        cam_keys(cam, f, Vector((-12.0, -70.0, 12.0)) + Vector((6.0, 4.0, 2.0)) * u,
                 Vector((8.0, 0, 4.0)) + Vector((8.0, 0, 3.0)) * smooth((t - lit) / 2.0))
    for owner in (cam, cam.data):
        for fc in puffs._fcurves(owner):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"
    sc.render.use_motion_blur = True


def ascent_sidecar(v):
    lit = A_LIGHT + (A_LATE if v == "glitch" else 0.0)
    cues = [dict(at=0.0, sound="rocket-roar", loop=True, until=A_LIGHT, fade=0.25), dict(at=0.3, sound="radio-max-q"),
            dict(at=A_SEP, sound="decoupler")]
    if v != "failure":
        cues += [dict(at=lit, sound="rocket-roar", loop=True, until=A_D[v], fade=0.6), dict(at=A_FAIR, sound="decoupler")]
    else:
        cues.append(dict(at=A_BREAK, sound="explosion-debris"))
    cues.append(dict(at=A_R[v] + 0.05, sound={"success": "radio-staging", "glitch": "radio-second-stage-late", "failure": "radio-tumbling"}[v]))
    return dict(duration=A_D[v], revealAt=A_R[v], cues=sorted(cues, key=lambda c: c["at"]))


# --- the stack in parking orbit, the TLI -----------------------------------------------------------

def orbit_stack():
    """The Block D with the L1, along +X, the Block D's base at the origin; the third stage behind it."""
    root, ship = stack()
    for o in list(bpy.data.objects):
        if o.name.startswith("proton-s1") or o.name.startswith("proton-s2-") or o.name.startswith("proton-fairing") \
                or o.name.startswith("proton-sas"):
            bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.objects["proton-payload"].rotation_euler.z = 0.0     # (turned with the model's L1 fairing: back, the fairing gone)
    root.matrix_world = Matrix.Rotation(math.radians(90), 4, "Y") @ Matrix.Translation((0, 0, -proton.BLOCKD[0]))
    bpy.context.view_layer.update()
    for p in (soyuz.panels() if "soyuz-panel1" in bpy.data.objects else []):
        p.rotation_euler.y = 0.0
    if "soyuz-sm-model" in bpy.data.objects:            # Zond 5's model: unfolded, its cone gone, as on its own
        import craft_models
        craft_models.zond5_set("soyuz", 1.0)
        craft_models.zond5_drop_cone("soyuz")
    return root


DS_D = {"success": 6.4, "glitch": 6.8, "failure": 6.8}
DS_R = {"success": 2.9, "glitch": 3.2, "failure": 3.6}
DS_SEP, DS_RETRY, DS_HIT = 2.4, 3.4, 3.5


def build_deploy(variant, n):
    fresh()
    launch_clip.VOLUME_RANGE = (0.3, 200.0)
    cam = style_tests.camera(location=(4.0, -16.0, 2.0), target=(3.0, 0, 0.4), lens=30)
    globe, air = space(2.0e5, (5.0, 90.0))
    biosat_return.earth_turn(globe, air, n, math.radians(0.065) * 6)
    root = orbit_stack()
    bd = bpy.data.objects["proton-blockd"]
    s3 = bpy.data.objects["proton-s3"]
    bpy.context.view_layer.update()
    b0 = bd.matrix_world.copy()
    bd.parent = None
    bd.matrix_world = b0
    pcol = common.collection("puffs")
    s30 = s3.matrix_world.copy()
    start = DS_RETRY if variant == "glitch" else DS_SEP
    tumble = Vector((0.2, 1.0, 0.4)).normalized()
    for f in range(n + 1):
        t = f / FPS
        # the failure never parts: the bolts fire and nothing moves (user, 2026-11-29: no collisions)
        u = 0.0 if variant == "failure" else max(0.0, t - start)
        keyed(bd, f, Matrix.Translation((0.45 * u, 0, 0)) @ b0)
        b = 0.0 if variant == "failure" else max(0.0, t - (start + 0.5))
        keyed(s3, f, Matrix.Translation((-0.22 * b, 0, 0)) @ s30)
    space_fx.gas(pcol, "sep", Vector((0.0, 0, 0)), int(round(start * FPS)), n, count=8 if variant != "failure" else 3,
                 reach=1.6 if variant != "failure" else 0.5, size=0.4)
    lift = 1.6 if os.environ.get("LW_SOYUZ") == "lok" else 0.0    # (the LOK, longer, on the ring: the camera along with it)
    for f in range(n + 1):
        t = f / FPS
        u = smooth((t - 2.0) / (DS_D["success"] - 2.0))
        cam_keys(cam, f, Vector((4.0 + lift, -16.0, 2.0)).lerp(Vector((3.0 + lift, -30.0, 5.0)), u),
                 Vector((3.0 + lift, 0, 0.4)).lerp(Vector((2.0 + lift, 0, -0.6)), u))
    blur()


def deploy_sidecar(v):
    cues = [dict(at=0.2, sound="radio-watching"), dict(at=DS_RETRY if v == "glitch" else DS_SEP, sound="decoupler")]
    cues.append(dict(at=DS_R[v] + 0.05, sound={"success": "radio-payload-separation", "glitch": "radio-separation-late",
                                               "failure": "radio-separation-failed"}[v]))
    return dict(duration=DS_D[v], revealAt=DS_R[v], cues=sorted(cues, key=lambda c: c["at"]))


TL_D = {"success": 6.4, "glitch": 6.4, "failure": 6.4}
TL_R = {"success": 2.0, "glitch": 3.2, "failure": 3.0}
TL_FIRE, TL_SHORT, TL_END, TL_LET = 1.5, 2.7, 4.4, 4.8


def build_tli(variant, n):
    fresh()
    launch_clip.VOLUME_RANGE = (0.3, 200.0)
    cam = style_tests.camera(location=(-4.0, -14.0, 3.0), target=(3.0, 0, 0.0), lens=30)
    globe, air = space(2.0e5, (0.0, 100.0))
    biosat_return.earth_turn(globe, air, n, math.radians(0.065) * 6)
    root = orbit_stack()
    for o in list(bpy.data.objects):
        if o.name.startswith("proton-s3") and o.type == "MESH":      # the empty stays: the Block D hangs from it
            bpy.data.objects.remove(o, do_unlink=True)
    excol = common.collection("exhaust")
    pcol = common.collection("puffs")
    e = flame_on(excol, "proton-blockd-chamber", 0.45, 6.0, "blockd-flame")
    fired = variant != "failure"
    end = TL_SHORT if variant == "glitch" else TL_END
    r0 = root.matrix_world.copy()
    for f in range(n + 1):
        t = f / FPS
        on = fired and TL_FIRE <= t < end
        key_flame(e, f, (min(1.0, (t - TL_FIRE) / 0.1) * (1 + 0.05 * math.sin(f * 3.3))) if on else 0.0, 1.8)
        b = max(0.0, min(t, end) - TL_FIRE) if fired else 0.0
        push = 0.5 * 3.0 * b * b + (3.0 * (end - TL_FIRE) * max(0.0, t - end) if fired and t > end else 0.0)
        keyed(root, f, Matrix.Translation((push * 0.3, 0, 0)) @ r0)
    # the Earth falls away (the camera rides with the stack: the globe sinks)
    base_g, base_a = globe.matrix_world.copy(), air.matrix_world.copy()
    bpy.context.view_layer.update()
    base_g, base_a = globe.matrix_world.copy(), air.matrix_world.copy()
    for f in range(n + 1):
        t = f / FPS
        b = max(0.0, min(t, end) - TL_FIRE) if fired else 0.0
        drop = 2.0e4 * b * b if fired else 0.0
        earth.key_moved(globe, air, Vector((0, 0, -drop)), f, (base_g, base_a))
    x0 = r0.translation.x
    for f in range(n + 1):
        bpy.context.scene.frame_set(f)
        dx = root.matrix_world.translation.x - x0
        cam_keys(cam, f, Vector((-4.0 + dx * 0.9, -14.0, 3.0)), Vector((3.0 + dx, 0, 0.0)))
    blur()


def tli_sidecar(v):
    cues = [dict(at=TL_FIRE, sound="rocket-roar", loop=True, until=TL_SHORT if v == "glitch" else TL_END, fade=0.3)] if v != "failure" \
        else [dict(at=TL_FIRE, sound="hold-click")]
    cues.append(dict(at=TL_R[v] + 0.05, sound={"success": "radio-tli-good", "glitch": "radio-burn-short", "failure": "radio-burn-failed"}[v]))
    return dict(duration=TL_D[v], revealAt=TL_R[v], cues=sorted(cues, key=lambda c: c["at"]))


# --- coasts and the flyby ---------------------------------------------------------------------------

CO_D = {"success": 6.4, "glitch": 6.4, "failure": 6.4}
CO_R = {"success": 2.4, "glitch": 3.6, "failure": 3.4}
CO_FORK = 2.9
CO_CAM, CO_AIM = Vector((3.0, -4.5, 10.0)), Vector((1.5, 0.3, -3.0))     # steeply down: the Earth behind the ship


def lone_ship(col):
    root, dm, sm, om = soyuz.build(col, "l1")
    root.matrix_world = Matrix.Rotation(math.radians(90), 4, "Y")
    bpy.context.view_layer.update()
    return root


def build_coast(variant, n, home=False):
    fresh()
    launch_clip.VOLUME_RANGE = (0.3, 200.0)
    cam = style_tests.camera(location=CO_CAM, target=CO_AIM, lens=30)
    globe, air = space(1.2e7 if not home else 0.9e7, (0.0, 60.0 if not home else 75.0))
    cam.data.clip_start, cam.data.clip_end = 0.5, 1.0e5             # (the globe is drawn shrunk: earth.FAR)
    ship = lone_ship(common.collection("soyuz"))
    r0 = ship.matrix_world.copy()
    pcol = common.collection("puffs")
    for f in range(n + 1):
        t = f / FPS
        att = Matrix()
        if variant != "success" and t > CO_FORK:
            ang = math.radians(25) * smooth((t - CO_FORK) / 1.0)
            if variant == "glitch":
                ang *= 1 - smooth((t - CO_FORK - 1.4) / 0.8)
            att = Matrix.Rotation(ang, 4, Vector((0.2, 0.3, 1.0)).normalized())
        keyed(ship, f, Matrix.Translation((1.5, 0, 0)) @ att @ Matrix.Translation((-1.5, 0, 0)) @ r0)
    for tt, seed in ((CO_FORK + 0.15, 41), (CO_FORK + 1.4, 42)):
        if variant == "glitch" or (variant == "failure" and seed == 41):
            vostok_flight.jets(pcol, f"jet{seed}", Vector((1.0, 1.4, 0.0)), int(round(tt * FPS)), n, Vector((0, 1, 0)), seed)
    base_g, base_a = globe.matrix_world.copy(), air.matrix_world.copy()
    bpy.context.view_layer.update()
    base_g, base_a = globe.matrix_world.copy(), air.matrix_world.copy()
    for f in range(n + 1):
        k = 1.0 + (0.05 if not home else -0.05) * f / FPS
        earth.key_moved(globe, air, base_g.translation * (k - 1.0), f, (base_g, base_a))
    for f in range(n + 1):
        t = f / FPS
        cam_keys(cam, f, CO_CAM + Vector((0.05, -0.06, 0.03)) * t, CO_AIM)
    blur()


def coast_sidecar(v, home=False):
    cues = [dict(at=0.3, sound="telemetry-blip", loop=True, until=CO_D[v] if v != "failure" else CO_R[v], fade=0.4)]
    if v != "success":
        cues.append(dict(at=CO_FORK + 0.15, sound="rcs-puff"))
    cues.append(dict(at=CO_R[v] + 0.05, sound={"success": "radio-coast-good", "glitch": "radio-problem", "failure": "radio-off-trajectory"}[v]))
    return dict(duration=CO_D[v], revealAt=CO_R[v], cues=sorted(cues, key=lambda c: c["at"]))


FB_D = {"success": 6.4, "glitch": 6.4, "failure": 6.4}
FB_R = {"success": 3.6, "glitch": 4.4, "failure": 4.4}
FB_FORK = 3.9
FB_RATE = 1.4                                   # degrees a second, both the surface's and the Earth's climb
FB_CAM, FB_AIM = Vector((2.5, -6.0, 7.0)), Vector((0.5, 4.0, -7.3))   # 55 degrees down, toward the limb


def build_flyby(variant, n):
    """Low over the far side: the Moon a great grey curve below, the Earth rising over its edge."""
    fresh()
    sc = bpy.context.scene
    launch_clip.VOLUME_RANGE = (0.3, 200.0)
    cam = style_tests.camera(location=tuple(FB_CAM), target=tuple(FB_AIM), lens=28)
    cam.data.clip_start, cam.data.clip_end = 0.5, 5.0e6
    style_tests.render_settings(samples=24)
    style_tests.clear_lights()
    w = bpy.data.worlds.get("lw-space") or bpy.data.worlds.new("lw-space")
    sc.world = w
    w.use_nodes = True
    bg = next(nd for nd in w.node_tree.nodes if nd.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.0, 0.0, 0.0, 1)
    style_tests.sun(elevation=20, rotation=230, strength=4.0)
    sc.view_settings.exposure = -0.3
    h = 1.95e6 * MOON_SCALE
    m = moon.build(common.collection("moonf"), Vector((0, 0, -(moon.R * MOON_SCALE + h))), Vector((0, 0, 1)), turn=180.0)
    m.scale = (MOON_SCALE,) * 3
    bpy.context.view_layer.update()
    base = m.matrix_world.copy()
    # the Earth far off, rising over the limb: a small blue-white disc, drawn near and small too
    e_dist = 3.8e8 * MOON_SCALE * 0.1
    eg = bpy.data.objects.new("earth-far", bpy.data.meshes.new("earth-far"))
    import bmesh
    b = bmesh.new()
    bmesh.ops.create_uvsphere(b, u_segments=48, v_segments=24, radius=6.371e6 * MOON_SCALE * 0.1)
    b.to_mesh(eg.data)
    b.free()
    for p in eg.data.polygons:
        p.use_smooth = True
    eg.data.materials.append(common.material("earth-far", (0.25, 0.4, 0.7), roughness=0.6))
    common.collection("moonf", clear=False).objects.link(eg)
    ship = lone_ship(common.collection("soyuz"))
    r0 = ship.matrix_world.copy()
    pcol = common.collection("puffs")
    far = 0.5 if variant == "failure" else 0.0
    c = base.translation.copy()
    for f in range(n + 1):
        t = f / FPS
        # the Moon's surface streams beneath toward -y (exaggerated); the Earth climbs over the limb (dip 67 to 58 degrees)
        spin = Matrix.Translation(c) @ Matrix.Rotation(math.radians(FB_RATE) * t, 4, "X") @ Matrix.Translation(-c)
        lift = Vector((0, 0, -h * 1.5 * far * smooth((t - FB_FORK) / 2.0)))
        m.matrix_world = Matrix.Translation(lift) @ spin @ base
        m.keyframe_insert("location", frame=f)
        m.keyframe_insert("rotation_euler", frame=f)
        dip = math.radians(67.0 - FB_RATE * t)
        eg.location = Vector((0.12, math.cos(dip), -math.sin(dip))).normalized() * e_dist
        eg.keyframe_insert("location", frame=f)
        keyed(ship, f, r0)
    if variant == "glitch":
        vostok_flight.jets(pcol, "jet-fb", Vector((1.0, 1.4, 0.0)), int(round(FB_FORK * FPS)), n, Vector((0, 1, 0)), 51)
    for f in range(n + 1):
        t = f / FPS
        cam_keys(cam, f, FB_CAM + Vector((0.08, 0.04, 0)) * t, FB_AIM)
    blur()


def flyby_sidecar(v):
    cues = [dict(at=0.3, sound="telemetry-blip", loop=True, until=FB_D[v] if v != "failure" else FB_R[v], fade=0.4)]
    if v == "glitch":
        cues.append(dict(at=FB_FORK + 0.1, sound="rcs-puff"))
    cues.append(dict(at=FB_R[v] + 0.05, sound={"success": "radio-flyby-good", "glitch": "radio-course-corrected",
                                               "failure": "radio-off-trajectory"}[v]))
    return dict(duration=FB_D[v], revealAt=FB_R[v], cues=sorted(cues, key=lambda c: c["at"]))


# --- entry ---------------------------------------------------------------------------------------

CLIPS_OF = {"ascent": ("soyuz-l1-ascent", A_D, ascent_sidecar),
            "deploy": (os.environ["LW_PREFIX"] + "-deployment" if os.environ.get("LW_PREFIX") else "soyuz-l1-deployment-stack", DS_D,
                       deploy_sidecar),
            "tli": ("soyuz-l1-tli", TL_D, tli_sidecar),
            "tlc": ("soyuz-l1-tlc", CO_D, coast_sidecar),
            "flyby": ("soyuz-l1-lunar-flyby", FB_D, flyby_sidecar),
            "tec": ("soyuz-l1-tec", CO_D, lambda v: coast_sidecar(v, home=True))}


def build(which, variant, n, shot):
    if which == "ascent":
        return build_ascent(variant, n, shot)
    if which == "deploy":
        return build_deploy(variant, n)
    if which == "tli":
        return build_tli(variant, n)
    if which in ("tlc", "tec"):
        return build_coast(variant, n, home=which == "tec")
    return build_flyby(variant, n)


def write_sidecars():
    CLIPS.mkdir(parents=True, exist_ok=True)
    for which, (clip, d, sidecar) in CLIPS_OF.items():
        for v in ("success", "glitch", "failure"):
            p = CLIPS / f"{clip}-{v}.json"
            p.write_text(json.dumps(sidecar(v), indent=1) + "\n", encoding="utf-8")
            print("wrote", p)


def main(which):
    clip, durations, _ = CLIPS_OF[which]
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    variant = argv[0] if argv else "success"
    sc = bpy.context.scene
    sc.render.fps = FPS
    n = int(round(durations[variant] * FPS))
    shots = [("ground", 0), ("high", int(round(A_CUT * FPS)))] if which == "ascent" else [("one", 0)]
    if "--still" in argv:
        t = float(argv[argv.index("--still") + 1])
        shot = [s for s, f0 in shots if f0 <= int(round(t * FPS))][-1]
        sc.frame_start, sc.frame_end = 0, n
        build(which, variant, n, shot)
        sc.frame_start, sc.frame_end = 0, n
        launch_clip.render_still(variant, t, launch_clip.FRAMES.parent / "previews" / clip / f"{variant}-{t:.2f}.png")
        return
    nums = [int(a) for a in argv[1:3] if a.lstrip("-").isdigit()]
    first = nums[0] if nums else 0
    last = nums[1] if len(nums) > 1 else n
    for i, (shot, f0) in enumerate(shots):
        f1 = shots[i + 1][1] - 1 if i + 1 < len(shots) else n
        lo, hi = max(first, f0), min(last, f1)
        if lo > hi:
            continue
        sc.frame_start, sc.frame_end = 0, n
        build(which, variant, n, shot)
        sc.frame_start, sc.frame_end = 0, n
        launch_clip.render_frames(variant, lo, hi, clip=clip)


if __name__ == "__main__":
    if "--sidecars" in sys.argv:
        write_sidecars()
