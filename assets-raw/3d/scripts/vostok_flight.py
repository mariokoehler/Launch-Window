"""The Vostok spacecraft's clips from orbit to the ground (`vostok-deployment`, `-earth-orbit`,
`-reentry-preparations`, `-retrofire`, `-modules-separation`, `-reentry`, `-descent-and-landing`),
three variants each, as frames. Every variant runs the same until about half a second before its
earliest reveal. (shots/vostok.md)

    blender -b --python assets-raw/3d/scripts/vostok_<deploy|orbit|orient|retro|separate|reentry|landing>.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/vostok_flight.py -- --sidecars
"""
import json
import math
import os
import random
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Quaternion, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import biosat_return  # noqa: E402
import common  # noqa: E402
import earth  # noqa: E402
import earth_orbit_clip  # noqa: E402
import exhaust  # noqa: E402
import launch_clip  # noqa: E402
import puffs  # noqa: E402
import r7  # noqa: E402
import recovery  # noqa: E402
import site1  # noqa: E402
import steppe_terrain  # noqa: E402
import space_fx  # noqa: E402
import style_tests  # noqa: E402
import vostok_ship  # noqa: E402

FPS = 30
CLIPS = earth_orbit_clip.CLIPS
VOSKHOD = bool(vostok_ship.VOSKHOD)        # LW_VOSKHOD (set by vh_*.py): the Voskhod's clips (shots/voskhod.md)
SOYUZ = os.environ.get("LW_SOYUZ", "")     # "l1" / "ok" (soyuz_space.py): the Soyuz's descent module in the landing clips
AIR_DESCENT = VOSKHOD or bool(SOYUZ)       # the descent ends in the air (the landing is its own clip)


def lander():
    """(body, base, top) for the landing clips: what comes down (its origin), its origin's height above the ground once
    down, and where the chute's lines meet above its origin. The Vostok's sphere, or the Soyuz's descent module."""
    if SOYUZ == "lk700":                                     # the LK-700's capsule (soyuz_space.py's)
        import lk700
        root = lk700.build(common.collection("soyuz"))
        cap = bpy.data.objects["lk7-capsule"]
        for nm in ("lk7-landing", "lk7-return"):
            for o in [bpy.data.objects[nm]] + list(bpy.data.objects[nm].children_recursive):
                bpy.data.objects.remove(o, do_unlink=True)
        cap.parent = None
        if lk700.craft_models.LK700_ON:
            lk700.craft_models.lk700_fold("lk7")
        return cap, 0.1, lk700.CAP_H
    if SOYUZ:
        import craft_models
        import soyuz
        on, craft_models.ZOND5_ON = craft_models.ZOND5_ON, False    # (our capsule: the Soyuz family's landings follow
        ok, craft_models.SOYUZ7K_ON = craft_models.SOYUZ7K_ON, False    # the shared re-entry's, which is ours)
        try:
            root, dm, sm, om = soyuz.build(common.collection("soyuz"), SOYUZ)
        finally:
            craft_models.ZOND5_ON = on
            craft_models.SOYUZ7K_ON = ok
        for o in [sm] + list(sm.children_recursive) + ([om] + list(om.children_recursive) if om else []):
            if o.name in bpy.data.objects:
                bpy.data.objects.remove(o, do_unlink=True)
        for o in [x for x in bpy.data.objects if x.name.startswith("soyuz-adapter")]:
            bpy.data.objects.remove(o, do_unlink=True)
        dm.parent = None
        return dm, 0.1, soyuz.DM_H
    root, sphere, module = vostok_ship.build(common.collection("vostok"))
    for o in [module] + list(module.children_recursive):
        bpy.data.objects.remove(o, do_unlink=True)
    sphere.parent = None
    return sphere, vostok_ship.SPHERE_R, vostok_ship.SPHERE_R


def _vostok_sep():
    root, sphere, module = ship(common.collection("vostok"))
    return root, sphere, module, vostok_ship.MODULE


SEP_SHIP = _vostok_sep                      # () -> (root, front, back, joint x): the modules' separation (soyuz_space.py's)
SUN = Vector((0.35, -0.45, 0.82))
smooth = launch_clip.smooth
fresh = biosat_return.fresh
earth_turn = biosat_return.earth_turn


def space(altitude, over, clouds=0.7):
    globe = earth.build(common.collection("orbit"), SUN, altitude=altitude, clouds=clouds, over=over)
    style_tests.render_settings(samples=24)
    bpy.context.scene.view_settings.exposure = -0.3
    return globe, bpy.data.objects["earth-atmosphere"]


def ship(col, along=Vector((1, 0, 0))):
    """The spacecraft alone, its axis (aft to sphere) along `along`, the module's aft end at the origin."""
    root, sphere, module = vostok_ship.build(col)
    root.matrix_world = Vector((0, 0, 1)).rotation_difference(along).to_matrix().to_4x4()
    bpy.context.view_layer.update()
    return root, sphere, module


def keyed(obj, f, m):
    obj.rotation_mode = "QUATERNION"
    obj.matrix_world = m
    obj.keyframe_insert("location", frame=f)
    obj.keyframe_insert("rotation_quaternion", frame=f)


def cam_keys(cam, f, loc, aim, lens=None):
    cam.location = loc
    cam.rotation_euler = (aim - loc).to_track_quat("-Z", "Y").to_euler()
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_euler", frame=f)
    if lens:
        cam.data.lens = lens
        cam.data.keyframe_insert("lens", frame=f)


def jets(pcol, name, at, f, n, along, seed=3):
    space_fx.gas(pcol, name, at, f, n, count=4, reach=0.9, size=0.18, along=along, seed=seed, opacity=0.45)


def blur(shutter=0.3):
    bpy.context.scene.render.use_motion_blur = True
    bpy.context.scene.render.motion_blur_shutter = shutter


# --- deployment ------------------------------------------------------------------------------------

DEP_D = {"success": 6.4, "glitch": 6.8, "failure": 6.8}
DEP_R = {"success": 2.9, "glitch": 3.2, "failure": 3.6}
DEP_CUT, DEP_PUSH, DEP_RETRY, DEP_HIT = 0.6, 2.4, 3.4, 3.5
DEP_FLANGE, DEP_TIP = 1.25, math.radians(30)     # the model's flange radius; how far it tips over the Block E's rim


def build_deploy(variant, n, shot):
    fresh()
    launch_clip.VOLUME_RANGE = (0.3, 150.0)
    cam = style_tests.camera(location=(3.5, -11.0, 1.4), target=(2.0, 0, 0.6), lens=30)
    globe, air = space(2.3e5, (55.0, 70.0))
    earth_turn(globe, air, n, math.radians(0.065) * 6)
    root = r7.build(common.collection("r7"), upper="voskhod" if VOSKHOD else "vostok")
    keep = bpy.data.objects["r7-blocke"]
    keepers = {keep} | set(keep.children_recursive)
    for o in list(bpy.data.objects):
        if o.name.startswith("r7") and o not in keepers and o is not root and o.name != "r7-core":
            bpy.data.objects.remove(o, do_unlink=True)
    for o in list(bpy.data.objects):
        if o.name.startswith("r7-vfairing") or o.name == "r7-core":
            if o.name == "r7-core":
                o.data = bpy.data.meshes.new("empty")        # the core's mesh gone, its children (the Block E) kept
            else:
                bpy.data.objects.remove(o, do_unlink=True)
    for socket, (bottom, top) in __import__("r7_fx").frost_levels():
        socket.default_value = bottom - 1.0
    for o in __import__("craft_models").molniya_tails("r7"):      # (the user's Block I: its aft segments long gone)
        o.hide_render = True
    # along +X: the Block E's top at the origin
    root.matrix_world = Matrix.Rotation(math.radians(90), 4, "Y") @ Matrix.Translation((0, 0, -r7.VOSTOK_AT))
    bpy.context.view_layer.update()
    shipo = bpy.data.objects["r7-vostok"]
    s0 = shipo.matrix_world.copy()
    shipo.parent = None
    shipo.matrix_world = s0
    excol = common.collection("exhaust")
    pcol = common.collection("puffs")
    ch = bpy.data.objects["r7-blocke-chamber"]
    ex = common.empty("blocke-exit", excol, ch, (0, 0, 0))
    exhaust.flame(ex, excol, nozzle_r=0.42, length=5.0, name="blocke-flame")
    r0 = root.matrix_world.copy()
    start = DEP_RETRY if variant == "glitch" else DEP_PUSH
    tumble = Vector((0.2, 1.0, 0.4)).normalized()
    po = bpy.data.objects.get("r7-vostok-module-model")
    chase = 0.5 * 0.9                                       # the failure's stage, running on: x = chase * b^2
    if po is not None:
        # The model's retro cone sits 1.3 m deep in the Block E's skirt, still in it when the stage runs into the ship: the
        # stage catches the flange (at DEP_HIT, from below), the ship tips over the rim about the contact, then tumbles free.
        chase = 0.45 * (DEP_HIT - start) / (DEP_HIT - start - 0.5) ** 2
        edge = po.matrix_world.translation + Vector((0.45 * (DEP_HIT - start), 0.0, -DEP_FLANGE))
        w = math.radians(70)
        tip = Matrix.Translation(edge) @ Matrix.Rotation(DEP_TIP, 4, tumble) @ Matrix.Translation(-edge)
        cm = tip @ (s0.translation + Vector((0.45 * (DEP_HIT - start) + 2.0, 0, 0)))
        kick = (w * tumble).cross(cm - edge)                # the centre's speed as it leaves the rim, kept

    def knocked(uh):
        drift = Matrix.Translation(Vector((0.45 * (DEP_HIT - start) + 0.15 * uh, 0.3 * uh, 0.4 * uh)))
        if po is None:
            c = s0.translation + Vector((2.0, 0, 0))
            return drift @ Matrix.Translation(c) @ Quaternion(tumble, math.radians(70) * uh).to_matrix().to_4x4() \
                @ Matrix.Translation(-c) @ s0
        th = w * uh
        drift = Matrix.Translation(Vector((0.15 * uh, 0.3 * uh, 0.4 * uh)))
        at = Matrix.Translation((0.45 * (DEP_HIT - start), 0, 0)) @ s0
        if th <= DEP_TIP:
            return drift @ Matrix.Translation(edge) @ Matrix.Rotation(th, 4, tumble) @ Matrix.Translation(-edge) @ at
        free = uh - DEP_TIP / w
        return drift @ Matrix.Translation(kick * free) @ Matrix.Translation(cm) @ Matrix.Rotation(th - DEP_TIP, 4, tumble) \
            @ Matrix.Translation(-cm) @ tip @ at
    for f in range(n + 1):
        t = f / FPS
        k = 1.0 if t < DEP_CUT - 0.12 else max(0.0, (DEP_CUT - t) / 0.12)
        ex.scale = (2.0, 2.0, max(k, 0.001))
        ex.keyframe_insert("scale", frame=f)
        for c in ex.children:
            c.hide_render = k < 0.01
            c.keyframe_insert("hide_render", frame=f)
        u = max(0.0, t - start)
        if variant == "failure" and t >= DEP_HIT:
            m = knocked(t - DEP_HIT)
        else:
            m = Matrix.Translation((0.45 * u, 0, 0)) @ s0
        keyed(shipo, f, m)
        b = max(0.0, t - (start + 0.5))
        back = (chase * b * b if t < DEP_HIT else chase * max(0.0, DEP_HIT - start - 0.5) ** 2 - 0.2 * (t - DEP_HIT)) \
            if variant == "failure" else -0.22 * b
        keyed(root, f, Matrix.Translation((back, 0, 0)) @ r0)
    space_fx.gas(pcol, "springs", Vector((0.0, 0, 0)), int(round(start * FPS)), n)
    if variant == "glitch":
        space_fx.gas(pcol, "springs-first", Vector((0.0, 0, 0)), int(round(DEP_PUSH * FPS)), n, count=4, seed=9)
    if variant == "failure":
        space_fx.gas(pcol, "knock", Vector((0.1, 0, 0)), int(round(DEP_HIT * FPS)), n, count=10, reach=1.2, size=0.35, seed=7)
    for f in range(n + 1):
        t = f / FPS
        u = smooth((t - 2.0) / (DEP_D["success"] - 2.0))
        cam_keys(cam, f, Vector((3.5, -11.0, 1.4)).lerp(Vector((3.0, -24.0, 4.0)), u), Vector((2.0, 0, 0.6)).lerp(Vector((1.5, 0, -0.5)), u))
    blur()


def dep_sidecar(v):
    cues = [dict(at=0.0, sound="rocket-roar", loop=True, until=DEP_CUT, fade=0.3), dict(at=0.3, sound="radio-watching"),
            dict(at=DEP_RETRY if v == "glitch" else DEP_PUSH, sound="decoupler")]
    cues.append(dict(at=DEP_R[v] + 0.05, sound={"success": "radio-payload-separation", "glitch": "radio-separation-late",
                                                "failure": "radio-collision"}[v]))
    if v == "failure":
        cues.append(dict(at=DEP_HIT, sound="decoupler"))
    return dict(duration=DEP_D[v], revealAt=DEP_R[v], cues=sorted(cues, key=lambda c: c["at"]))


# --- earth orbit -----------------------------------------------------------------------------------

ORB_D = {"success": 6.0, "glitch": 6.0, "failure": 6.5}
ORB_R = {"success": 2.1, "glitch": 3.4, "failure": 3.0}
ROLL, HEAT0, ORB_BREAK = (2.9, 4.6), 2.5, 4.433


def build_orbit(variant, n, shot):
    fresh()
    launch_clip.VOLUME_RANGE = (0.3, 150.0)
    low = variant == "failure"
    cam = style_tests.camera(location=(4.0, -7.0, 1.2), target=(1.6, 0, 0.6), lens=30)
    globe, air = space(2.5e5, (15.0, 65.0))
    earth_turn(globe, air, n, math.radians(0.065) * (14 if low else 9))
    root, sphere, module = ship(common.collection("vostok"))
    r0 = root.matrix_world.copy()
    pcol = common.collection("puffs")
    for f in range(n + 1):
        t = f / FPS
        att = Matrix()
        if variant == "glitch" and t > ROLL[0]:
            u = t - ROLL[0]
            ang = math.radians(30) * (smooth(u / 0.9) if t < ROLL[1] else smooth((ROLL[1] - ROLL[0]) / 0.9) * (1 - smooth((t - ROLL[1]) / 0.8)))
            att = Matrix.Rotation(ang, 4, "X")
        keyed(root, f, Matrix.Translation((1.6, 0, 0)) @ att @ Matrix.Translation((-1.6, 0, 0)) @ r0)
    if variant == "glitch":
        for tt, seed in ((ROLL[1] - 0.3, 21), (ROLL[1], 22), (ROLL[1] + 0.3, 23)):
            jets(pcol, f"jet{seed}", Vector((1.2, 0.0, 1.1)), int(round(tt * FPS)), n, Vector((0, 0, 1)), seed)
    if low:
        old = earth_orbit_clip.HEAT
        earth_orbit_clip.HEAT = HEAT0
        earth_orbit_clip.heating(root, [a for a in (bpy.data.objects[f"vostok-antenna{k}"] for k in range(4))
                                        if not a.hide_render], n)       # (the model's module has none)
        earth_orbit_clip.HEAT = old
        parts = [o for o in root.children_recursive if o.type == "MESH"]
        groups = {"sphere": [o for o in parts if o.name.startswith("vostok-sphere") or o.name.startswith("vostok-window")
                             or o.name in ("vostok-hatch", "vostok-whip")],
                  "module": [o for o in parts if not (o.name.startswith("vostok-sphere") or o.name.startswith("vostok-window")
                                                      or o.name in ("vostok-hatch", "vostok-whip"))]}
        space_fx.break_apart(groups, Vector((2.0, 0, 0)), int(round(ORB_BREAK * FPS)), n, common.collection("exhaust"), pcol,
                             speed=(1.5, 3.5), flash=0.2)
    for f in range(n + 1):
        t = f / FPS
        a = math.radians(-60 + 8 * t)
        cam_keys(cam, f, Vector((1.6 + 8.0 * math.cos(a), 8.0 * math.sin(a), 0.9 + 0.05 * t)), Vector((1.6, 0, 0.9)))
    blur()


def orb_sidecar(v):
    cues = []
    if v == "success":
        cues += [dict(at=0.2, sound="telemetry-blip", loop=True, until=ORB_D[v], fade=0.3), dict(at=ORB_R[v] + 0.05, sound="radio-signal-good")]
    if v == "glitch":
        cues += [dict(at=0.2, sound="telemetry-blip", loop=True, until=ORB_D[v], fade=0.3), dict(at=ORB_R[v] + 0.05, sound="radio-attitude-drift"),
                 dict(at=ROLL[1] - 0.3, sound="rcs-puff")]
    if v == "failure":
        cues += [dict(at=0.2, sound="telemetry-blip", loop=True, until=HEAT0, fade=0.3),    # (as the others till it parts)
                 dict(at=HEAT0, sound="reentry-plasma", loop=True, until=ORB_D[v], fade=0.6), dict(at=ORB_R[v] + 0.05, sound="radio-data-lost"),
                 dict(at=ORB_BREAK, sound="explosion")]
    return dict(duration=ORB_D[v], revealAt=ORB_R[v], cues=sorted(cues, key=lambda c: c["at"]))


# --- re-entry preparations (orientation) ----------------------------------------------------------

OR_D = {"success": 6.0, "glitch": 6.0, "failure": 6.5}
OR_R = {"success": 3.0, "glitch": 3.6, "failure": 3.4}
TURN, OVER = (0.8, 2.6), 2.6


def build_orient(variant, n, shot):
    fresh()
    launch_clip.VOLUME_RANGE = (0.3, 150.0)
    cam = style_tests.camera(location=(3.0, -7.5, 1.0), target=(1.5, 0, 0.6), lens=30)
    globe, air = space(2.4e5, (30.0, 10.0))
    earth_turn(globe, air, n, math.radians(0.065) * 6)
    root, sphere, module = ship(common.collection("vostok"))
    r0 = root.matrix_world.copy()
    pcol = common.collection("puffs")
    c = Vector((1.6, 0, 0))
    for f in range(n + 1):
        t = f / FPS
        ang = math.radians(180) * smooth((t - TURN[0]) / (TURN[1] - TURN[0]))      # the TDU's nozzle round to face forward
        if variant == "glitch" and t > OVER:
            ang += math.radians(25) * math.sin(min(1.0, (t - OVER) / 0.7) * math.pi) * (1 - smooth((t - OVER - 0.7) / 0.6)) \
                if t < OVER + 1.3 else 0.0
        if variant == "failure" and t > OVER:
            ang += math.radians(55) * (t - OVER)                                    # it can't stop the turn
        keyed(root, f, Matrix.Translation(c) @ Matrix.Rotation(ang, 4, "Z") @ Matrix.Translation(-c) @ r0)
    for tt, seed, side in ((TURN[0], 31, 1), (TURN[1] - 0.3, 32, -1)):
        jets(pcol, f"jet{seed}", Vector((1.0, 1.25 * side, 0.0)), int(round(tt * FPS)), n, Vector((0, side, 0)), seed)
    if variant == "glitch":
        jets(pcol, "jet-fix", Vector((1.0, -1.25, 0.0)), int(round((OVER + 0.5) * FPS)), n, Vector((0, -1, 0)), 33)
    if variant == "failure":
        for tt, seed in ((OVER + 0.4, 34), (OVER + 1.2, 35)):
            jets(pcol, f"jet{seed}", Vector((1.0, -1.25, 0.0)), int(round(tt * FPS)), n, Vector((0, -1, 0)), seed)
    for f in range(n + 1):
        t = f / FPS
        cam_keys(cam, f, Vector((3.0, -7.5, 1.0)) + Vector((0.2, -0.3, 0.05)) * t, Vector((1.5, 0, 0.6)))
    blur()


def orient_sidecar(v):
    cues = [dict(at=TURN[0], sound="rcs-puff"), dict(at=TURN[1] - 0.3, sound="rcs-puff")]
    cues.append(dict(at=OR_R[v] + 0.05, sound={"success": "radio-roger", "glitch": "radio-attitude-drift", "failure": "radio-tumbling"}[v]))
    if v == "glitch":
        cues.append(dict(at=OVER + 0.5, sound="rcs-puff"))
    if v == "failure":
        cues += [dict(at=OVER + 0.4, sound="rcs-puff"), dict(at=OVER + 1.2, sound="rcs-puff")]
    return dict(duration=OR_D[v], revealAt=OR_R[v], cues=sorted(cues, key=lambda c: c["at"]))


# --- retrofire -------------------------------------------------------------------------------------

RF_D = {"success": 6.4, "glitch": 6.4, "failure": 6.4}
RF_R = {"success": 2.6, "glitch": 3.0, "failure": 3.0}
RF_FIRE, RF_FORK = 1.0, 2.5


def build_retro(variant, n, shot):
    fresh()
    launch_clip.VOLUME_RANGE = (0.3, 150.0)
    cam = style_tests.camera(location=(-1.5, -7.0, 1.5), target=(1.0, 0, 0.2), lens=30)
    globe, air = space(2.3e5, (40.0, 30.0))
    earth_turn(globe, air, n, math.radians(0.065) * 6)
    root, sphere, module = ship(common.collection("vostok"), along=Vector((-1, 0, 0)))      # the TDU forward
    excol = common.collection("exhaust")
    noz = bpy.data.objects["vostok-tdu"]
    ex = common.empty("tdu-exit", excol, noz, (0, 0, -0.45))
    exhaust.flame(ex, excol, nozzle_r=0.28, length=4.0, name="tdu-flame")
    rnd = random.Random(4)
    for f in range(n + 1):
        t = f / FPS
        k = 0.0 if t < RF_FIRE else min(1.0, (t - RF_FIRE) / 0.1) * (1 + 0.04 * math.sin(f * 2.9))
        if variant == "glitch" and RF_FORK <= t < RF_FORK + 1.6:
            k *= 0.55 + 0.45 * rnd.random()
        if variant == "failure" and t >= RF_FORK:
            k *= max(0.0, 1 - (t - RF_FORK) / 0.25)
        ex.scale = (1.6, 1.6, max(k, 0.001))
        ex.keyframe_insert("scale", frame=f)
        for c in ex.children:
            c.hide_render = k < 0.01
            c.keyframe_insert("hide_render", frame=f)
    for f in range(n + 1):
        t = f / FPS
        cam_keys(cam, f, Vector((-1.5, -7.0, 1.5)).lerp(Vector((-3.5, -9.0, 1.2)), smooth(t / RF_D[variant])), Vector((0.0, 0, 0.2)))
    blur()


def retro_sidecar(v):
    until = RF_D[v] if v != "failure" else RF_FORK + 0.25
    cues = [dict(at=RF_FIRE, sound="rocket-roar", loop=True, until=until, fade=0.3)]
    cues.append(dict(at=RF_R[v] + 0.05, sound={"success": "radio-retro-good", "glitch": "radio-retro-glitch", "failure": "radio-burn-short"}[v]))
    return dict(duration=RF_D[v], revealAt=RF_R[v], cues=sorted(cues, key=lambda c: c["at"]))


# --- modules separation ----------------------------------------------------------------------------

MS_D = {"success": 5.6, "glitch": 5.6, "failure": 6.4}
MS_R = {"success": 1.8, "glitch": 3.6, "failure": 3.8}
MS_SEP, MS_PART = 1.3, 3.4
STRAP_OPEN = (0.7, math.radians(80))         # the released straps: how long they take to swing open, and how far


def build_separate(variant, n, shot):
    fresh()
    launch_clip.VOLUME_RANGE = (0.3, 150.0)
    cam = style_tests.camera(location=(2.5, -8.0, 1.6), target=(2.0, 0, 0.3), lens=30)
    globe, air = space(1.6e5, (10.0, 70.0))
    earth_turn(globe, air, n, math.radians(0.065) * 6)
    root, sphere, module, jx = SEP_SHIP()
    bpy.context.view_layer.update()
    s0 = sphere.matrix_world.copy()
    m0 = module.matrix_world.copy()
    sphere.parent = None
    sphere.matrix_world = s0
    module.parent = None
    module.matrix_world = m0
    pcol = common.collection("puffs")
    cable = None
    if variant == "glitch":
        cable = bpy.data.objects.new("cable-bundle", bpy.data.meshes.new("cable-bundle"))
        b = bmesh.new()
        common.beam((0, 0, 0), (0, 0, 1.0), 0.05, b)
        b.to_mesh(cable.data)
        b.free()
        cable.data.materials.append(common.material("cable", (0.05, 0.05, 0.05), roughness=0.6))
        common.collection("vostok", clear=False).objects.link(cable)
    joint = Vector((jx, 0, 0))
    tumble = Vector((0.2, 0.4, 1.0)).normalized()
    for f in range(n + 1):
        t = f / FPS
        u = max(0.0, t - MS_SEP)
        if variant == "success":
            ds, dm = Vector((0.6 * u, 0.1 * u, 0)), Vector((-0.3 * u, -0.05 * u, 0))
            keyed(sphere, f, Matrix.Translation(ds) @ s0)
            keyed(module, f, Matrix.Translation(dm) @ m0)
            continue
        together = variant == "failure" or t < MS_PART
        if together:
            sep = min(u, 0.4) * (1.0 if variant == "glitch" else 0.0)       # they move apart as far as the cable lets them
            ang = math.radians(50) * max(0.0, u - 0.3) * (1 if u > 0.3 else 0)
            rot = Matrix.Translation(joint) @ Matrix.Rotation(ang, 4, tumble) @ Matrix.Translation(-joint)
            keyed(sphere, f, rot @ Matrix.Translation((sep, 0, 0)) @ s0)
            keyed(module, f, rot @ m0)
            if cable is not None:
                a = (rot @ Matrix.Translation((sep, 0, 0)) @ Vector((jx + 0.05, 0.4, 0.0))).to_3d()
                b_ = (rot @ Vector((jx - 0.05, 0.4, 0.0))).to_3d()
                d = a - b_
                cable.matrix_world = Matrix.Translation(b_) @ Vector((0, 0, 1)).rotation_difference(d.normalized() if d.length > 1e-4 else Vector((0, 0, 1))).to_matrix().to_4x4() \
                    @ Matrix.Diagonal((1, 1, max(d.length, 0.01), 1))
                for p in ("location", "rotation_euler", "scale"):
                    cable.keyframe_insert(p, frame=f)
                cable.hide_render = t < MS_SEP
                cable.keyframe_insert("hide_render", frame=f)
        else:
            up = t - MS_PART
            angp = math.radians(50) * (MS_PART - MS_SEP - 0.3)
            rot = Matrix.Translation(joint) @ Matrix.Rotation(angp + math.radians(30) * up, 4, tumble) @ Matrix.Translation(-joint)
            keyed(sphere, f, Matrix.Translation((0.7 * up, 0.15 * up, 0)) @ rot @ Matrix.Translation((0.4, 0, 0)) @ s0)
            keyed(module, f, Matrix.Translation((-0.35 * up, -0.1 * up, 0)) @ rot @ m0)
            if cable is not None:
                cable.hide_render = True
                cable.keyframe_insert("hide_render", frame=f)
    straps = [o for o in (bpy.data.objects.get(f"vostok-strap{k}") for k in range(4)) if o is not None]
    for f in range(n + 1):                                  # the straps, released, spring open and clear the sphere (they stay
        t = f / FPS                                         # on the module); where the release fails they hold
        u = 0.0 if variant == "failure" else smooth((t - MS_SEP) / STRAP_OPEN[0])
        for s in straps:
            s.rotation_euler.x = STRAP_OPEN[1] * u
            s.keyframe_insert("rotation_euler", index=0, frame=f)
    space_fx.gas(pcol, "straps", joint + Vector((0, 0, 0)), int(round(MS_SEP * FPS)), n, count=8, reach=1.0, size=0.25)
    shift = Vector((jx - vostok_ship.MODULE, 0, 0))          # (framed on the joint: a longer craft's is further along)
    back = 1.0 if jx < 4.0 else 1.7
    for f in range(n + 1):
        t = f / FPS
        cam_keys(cam, f, shift + Vector((0.5, 0, 0)) * (back - 1) + Vector((0.5, -8.0 * back, 1.6 * back)) + Vector((2.0, 0, 0))
                 + Vector((0.15, -0.3, 0.05)) * t, shift + Vector((2.0, 0, 0.3)))
    blur()


BK_OFF = 0.6                         # the Voskhod's backup solid retro: let go off the sphere's crown (every variant), unused:
#                                      the parachutes' hatch is under it *(its fate unconfirmed)*


def backup_off(n):
    """The backup retro (`<ship>-backup`) let go off the sphere's crown at BK_OFF, drifting away and turning, a puff."""
    bk = next(o for o in bpy.data.objects if o.name.endswith("-backup") and o.type == "EMPTY")
    sc = bpy.context.scene
    sc.frame_set(0)
    bpy.context.view_layer.update()
    b0 = bk.matrix_world.copy()
    bk.parent = None
    bk.matrix_world = b0
    out = (b0.to_3x3() @ Vector((0, 0, 1))).normalized()
    for f in range(n + 1):
        w = max(0.0, f / FPS - BK_OFF)
        keyed(bk, f, Matrix.Translation(out * (0.45 * w + 0.04 * w * w)) @ b0 @ Matrix.Rotation(math.radians(20) * w, 4, "X"))
    space_fx.gas(common.collection("puffs"), "backup-off", b0.translation.copy(), int(round(BK_OFF * FPS)), n, count=6, reach=0.5,
                 size=0.12)


def separate_sidecar(v):
    cues = [dict(at=MS_SEP, sound="decoupler")] + ([dict(at=BK_OFF, sound="decoupler")] if VOSKHOD else [])
    cues.append(dict(at=MS_R[v] + 0.05, sound={"success": "radio-separation-good", "glitch": "radio-separation-late",
                                               "failure": "radio-separation-failed"}[v]))
    if v == "glitch":
        cues.append(dict(at=MS_PART, sound="decoupler"))
    if v == "failure":
        cues.append(dict(at=4.5, sound="reentry-plasma", loop=True, until=MS_D[v], fade=0.5))
    return dict(duration=MS_D[v], revealAt=MS_R[v], cues=sorted(cues, key=lambda c: c["at"]))


# --- re-entry --------------------------------------------------------------------------------------

def build_reentry(variant, n, shot):
    """biosat_return's re-entry with the Vostok's sphere in place of the re-entry vehicle."""
    old_build = biosat_return.biosat.build

    def sphere_only(col, name="biosat"):
        root, sphere, module = vostok_ship.build(col)
        for o in [module] + list(module.children_recursive):
            bpy.data.objects.remove(o, do_unlink=True)
        rv = sphere
        rv.name = f"{name}-rv"
        return root, rv

    def shell(col, rv, mat):
        # the sphere's leading half glowing: a cap a little outside its skin
        r = vostok_ship.SPHERE_R + 0.06
        prof = [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in range(-10, 91, 10)]
        prof = [(max(x, 0.0), z) for x, z in prof]
        common.mesh_object("sheath", common.lathe(prof, 48), col, mat, rv, smooth_angle=60)

    biosat_return.biosat.build = sphere_only
    biosat_return.SHEATH, biosat_return.FRONT = shell, vostok_ship.SPHERE_R + 0.1
    try:
        biosat_return.build_reentry(variant, n)
    finally:
        biosat_return.biosat.build = old_build
    # further off: the sphere is twice the re-entry vehicle's size
    cam = bpy.context.scene.camera
    for fc in puffs._fcurves(cam):
        for kp in fc.keyframe_points:
            if fc.data_path == "location":
                kp.co.y *= 1.7


# --- descent and landing --------------------------------------------------------------------------

LD_D = {"success": 6.4, "glitch": 6.4, "failure": 6.4}
LD_R = {"success": 2.4, "glitch": 3.4, "failure": 2.6}
LD_DROGUE, LD_MAIN, LD_LATE = 0.5, 1.9, 3.0
LD_CUT = 3.1
LD_LAND = {"success": 5.6, "glitch": 4.85, "failure": 3.9}
if AIR_DESCENT:                             # its descent ends in the air (the landing is its own clip), but a failed main's
    LD_LAND = {"success": 7.4, "glitch": 7.0, "failure": 3.9}


def _ld_speed(variant, t):
    if t < LD_DROGUE:
        return 55.0
    if t < LD_MAIN:
        return 30.0
    if variant == "success":
        return 7.0
    if variant == "glitch":
        return 26.0 if t < LD_LATE else 10.0
    return 32.0


def _ld_fall(variant, t, z0):
    z, tt, step = z0, 0.0, 1 / 120
    while tt < t:
        z -= _ld_speed(variant, tt) * step
        tt += step
    return z


def build_landing(variant, n, shot):
    fresh()
    sc = bpy.context.scene
    launch_clip.VOLUME_RANGE = (1.0, 1500.0)
    import bmesh
    if steppe_terrain.MODEL:                              # the user's steppe (approved 2026-12-07), landing at the origin
        steppe_terrain.build()
    else:
        col = common.collection("steppe")
        m = site1._materials()
        g = bmesh.new()
        bmesh.ops.create_grid(g, x_segments=1, y_segments=1, size=40000)
        common.mesh_object("steppe-ground", g, col, m["steppe"])
    style_tests.look_clean()
    o = bpy.data.objects.get("lox-vent")
    if o:
        bpy.data.objects.remove(o, do_unlink=True)
    sphere, BASE, TOP = lander()
    hatch = bpy.data.objects.get("vostok-hatch")
    chutes = common.collection("chutes")
    drogue_root, drogue = recovery.parachute(chutes, "drogue", 1.2, colors=((0.95, 0.4, 0.08), (0.95, 0.95, 0.9)))
    main_root, main, sim = recovery.cloth_canopy(chutes, "main", 5.5)       # cloth (the rigid dome looked like a toy: user)
    lines = bpy.data.objects["main-lines"]
    land_t = LD_LAND[variant]
    z_land = _ld_fall(variant, land_t, 0.0)
    z0 = -z_land + BASE                                    # the fall ends with the sphere's bottom on the ground
    cam = style_tests.camera(location=(18.0, -30.0, z0), target=(0, 0, z0), lens=30)
    cam.data.clip_end = 40000
    rnd = random.Random(8)
    landed = None
    for f in range(n + 1):
        t = f / FPS
        z = _ld_fall(variant, min(t, land_t), z0)
        pos = Vector((0.0, 0.0, max(z, BASE)))
        tip = 0.0
        if t >= land_t:
            u = t - land_t
            if variant == "success":
                tip = math.radians(35) * smooth(u / 0.6)
            elif variant == "glitch":
                pos += Vector((2.4 * (1 - math.exp(-u / 0.5)), 0, 0.5 * math.exp(-u * 3) * abs(math.sin(u * 8))))
                tip = math.radians(160) * (1 - math.exp(-u / 0.5))
            else:
                pos.z = BASE - 0.6 * smooth(u / 0.1)          # buried a little in the hit
        sway = math.radians(5) * math.sin(t * 2.1) if t < land_t else 0.0
        keyed(sphere, f, Matrix.Translation(pos) @ Matrix.Rotation(sway + tip, 4, "Y"))
        top = pos + Vector((0, 0, TOP))
        dk = smooth((t - LD_DROGUE) / 0.3) * (1 - smooth((t - LD_MAIN) / 0.3))
        drogue_root.location = top
        drogue.scale = (max(dk, 0.01),) * 2 + (1.0,)
        drogue_root.keyframe_insert("location", frame=f)
        drogue.keyframe_insert("scale", frame=f)
        for obj in [drogue_root] + list(drogue_root.children_recursive):
            obj.hide_render = not (recovery.DROGUE and LD_DROGUE <= t < LD_MAIN + 0.3)
            obj.keyframe_insert("hide_render", frame=f)
        if t < LD_MAIN:
            fill = 0.0
        elif variant == "failure":
            fill = 0.12 + 0.04 * math.sin(f * 1.7)
        elif variant == "glitch" and t < LD_LATE:
            fill = 0.2 + 0.2 * smooth((t - 2.3) / 0.6)
        else:
            fill = 0.2 + 0.8 * smooth((t - (LD_LATE if variant == "glitch" else LD_MAIN + 0.15)) / 0.6)
        if t >= land_t:
            fill = max(0.05, fill * (1 - smooth((t - land_t) / 1.0)))     # the canopy collapses on the ground
            main_root.location = top if recovery.REAL_CHUTE else \
                top + Vector((4.0 * smooth((t - land_t) / 1.0), 0, -6.0 * smooth((t - land_t) / 1.0)))   # (the cloth lies down itself)
        else:
            main_root.location = top
        hem = recovery.key_fill(sim, f, fill)
        lines.scale = (hem, hem, 1.0)
        lines.keyframe_insert("scale", frame=f)
        main_root.keyframe_insert("location", frame=f)
        for obj in [main_root] + list(main_root.children_recursive):
            obj.hide_render = t < LD_MAIN
            obj.keyframe_insert("hide_render", frame=f)
    if land_t * FPS <= n:
        import real_chute
        real_chute.ground(sim, land_t, 0.0)                # (the cloth lies down on the steppe)
    # the hatch cover blown off as the drogue comes out
    if hatch is None:                                      # (the Soyuz's: no hatch to blow; an empty takes its keys)
        hatch = common.empty("no-hatch", common.collection("chutes", clear=False))
    hatch.parent = None
    hatch.rotation_mode = "QUATERNION"
    sc.frame_set(0)
    for f in range(n + 1):
        t = f / FPS
        bpy.context.view_layer.update()
        if t < LD_DROGUE or VOSKHOD:                         # (the Voskhod's crew stayed aboard: no hatch blown)
            hm = sphere.matrix_world @ Matrix.Translation(Vector((-0.6, -0.55, 0.58)).normalized() * 1.14) @ \
                Vector((0, 0, 1)).rotation_difference(Vector((-0.6, -0.55, 0.58)).normalized()).to_matrix().to_4x4()
        else:
            u = t - LD_DROGUE
            hm = Matrix.Translation(Vector((-8.0 * u, -6.0 * u, 20.0 * u - 4.9 * u * u))) @ Matrix.Rotation(u * 9.0, 4, Vector((1, 1, 0)).normalized()) @ hm0
        if t < LD_DROGUE:
            hm0 = hm.copy()
        keyed(hatch, f, hm)
    # dust where it lands
    dust = puffs.material("puff-dust", density=3.0, white=(0.55, 0.48, 0.36), dark=(0.3, 0.26, 0.2))
    fl = int(round(land_t * FPS))
    big = {"success": 1.0, "glitch": 1.4, "failure": 2.2}[variant]
    for j in range(16 if fl <= n else 0):                    # (none if it lands after the clip: the Voskhod's descent)
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(0.0, 0.5))).normalized()
        puffs.emit(common.collection("puffs"), dust, f"dust-{j}", fl, range(fl, n + 1),
                   lambda age, d=d: Vector((0, 0, 0.4)) + d * (3.5 * big * (1 - math.exp(-age / 0.3))) + Vector((0.5, 0.2, 0.5)) * age,
                   lambda age: big * (0.5 + 1.5 * math.sqrt(min(age, 2.0) / 2.0)),
                   lambda age: min(1.0, age / 0.04) * max(0.0, 0.8 * (1 - age / 2.5)))
    for f in range(n + 1):
        t = f / FPS
        sc.frame_set(f)
        target = sphere.matrix_world.translation.copy()
        if t < LD_CUT:
            loc = Vector((18.0, -30.0, target.z + 4.0))
            aim = target + Vector((0, 0, 6.0))
        else:
            loc = Vector((26.0, -38.0, 2.2))
            aim = Vector((0.0, 0.0, max(min(target.z, 30.0), 1.0) * 0.55 + 2.0))
        cam_keys(cam, f, loc, aim, 30.0)
    for fc in puffs._fcurves(cam):
        for kp in fc.keyframe_points:
            kp.interpolation = "CONSTANT"
    recovery.preroll(n)                                    # the cloth's cache, every frame
    blur(0.4)


def landing_sidecar(v):
    cues = [dict(at=LD_R[v] + 0.05, sound={"success": "radio-main-good", "glitch": "radio-chute-partial", "failure": "radio-main-chute-failed"}[v])]
    if v == "success":
        cues.append(dict(at=LD_LAND[v] + 0.4, sound="radio-landed-good"))
    if v == "glitch":
        cues.append(dict(at=LD_LAND[v], sound="radio-hard-landing"))
    if v == "failure":
        cues.append(dict(at=LD_LAND[v], sound="explosion-debris"))
    cues = [c for c in cues if c["at"] < LD_D[v]]              # (the Voskhod's descent ends in the air)
    return dict(duration=LD_D[v], revealAt=LD_R[v], cues=sorted(cues, key=lambda c: c["at"]))


# --- the Voskhod's soft landing and recovery --------------------------------------------------------

SOFT_D = {"success": 6.0, "glitch": 6.0, "failure": 6.0}
SOFT_FALL, SOFT_DOWN = 7.0, 1.1                              # metres a second under the main; the touch (the drawn reveal 1.2)
SOFT_FIRE = {"success": 1.0, "glitch": 0.8, "failure": None}  # the braking rocket in the lines; the glitch's fires high
SOFT_GUST, SOFT_TEAR = 0.75, 0.8
SOFT_HELI = __import__("approach").SOFT_HELI                 # the helicopter shows (its cue moved there: approach.RETIME)
SOFT_HELI_FROM, SOFT_HELI_AT = (-320.0, -40.0, 75.0), (-22.0, 16.0, 10.0)   # the helicopter's way in, in the camera's view: far
#                                                           off, slowing all the way, just arriving at the clip's end (the
#                                                           user's, 2026-12-13: it swooped in from -160 m in 2.4 s)
SOFT_TOUCH = {"success": SOFT_DOWN, "glitch": SOFT_DOWN,
              "failure": SOFT_TEAR + (-SOFT_FALL + math.sqrt(SOFT_FALL ** 2 + 4 * 4.9 * SOFT_FALL * (SOFT_DOWN - SOFT_TEAR))) / 9.8}


def _soft_z(variant, t):
    """The sphere's base above the ground: the same in every variant until the glitch's early rocket and the failure's tear
    (0.8 s; the earliest reveal 1.2)."""
    z = SOFT_FALL * (SOFT_DOWN - t)
    if variant == "success" and t > SOFT_FIRE["success"]:      # the rocket brakes the last of it
        fire = SOFT_FIRE["success"]
        z = SOFT_FALL * (SOFT_DOWN - fire) * (1 - smooth((t - fire) / (SOFT_DOWN - fire)))
    if variant == "failure" and t > SOFT_TEAR:                 # torn loose: it falls, faster and faster
        u = t - SOFT_TEAR
        z = SOFT_FALL * (SOFT_DOWN - SOFT_TEAR) - SOFT_FALL * u - 4.9 * u * u
    return max(0.0, z)


SOFT_LAY = math.radians(88)        # how far the landed canopy lies over (about its lines' foot on the sphere)


def build_soft(variant, n, shot):
    """Under the full main, the steppe coming up; the braking rocket in the lines fires just before the touch (1.1 s) and it
    settles; the recovery helicopter comes in (2.4). Glitch: a gust swings it (0.75), the rocket fires high (0.8), it comes
    down hard (1.1) and tips onto its side. Failure: the gust, the main tears loose (0.8), it falls and hits (1.05): dust,
    and it lies dented. (touchdown.jsx's story on the drawn reveals.)"""
    from gemini_space import helicopter
    fresh()
    sc = bpy.context.scene
    launch_clip.VOLUME_RANGE = (1.0, 1500.0)
    import bmesh
    if steppe_terrain.MODEL:                              # the user's steppe (approved 2026-12-07), landing at the origin
        steppe_terrain.build()
    else:
        col = common.collection("steppe")
        m = site1._materials()
        g = bmesh.new()
        bmesh.ops.create_grid(g, x_segments=1, y_segments=1, size=40000)
        common.mesh_object("steppe-ground", g, col, m["steppe"])
    style_tests.look_clean()
    o = bpy.data.objects.get("lox-vent")
    if o:
        bpy.data.objects.remove(o, do_unlink=True)
    sphere, R, TOP = lander()
    chutes = common.collection("chutes")
    main_root, main, sim = recovery.cloth_canopy(chutes, "main", 5.5)
    lines = bpy.data.objects["main-lines"]
    pcol = common.collection("puffs")
    touch = SOFT_TOUCH[variant]
    for f in range(n + 1):
        t = f / FPS
        z = _soft_z(variant, t)
        pos = Vector((0.0, 0.0, z + R))
        sway = math.radians(3) * math.sin(t * 2.1)
        if variant != "success" and t > SOFT_GUST:
            sway += math.radians(16) * smooth((t - SOFT_GUST) / 0.5) * math.sin(2.4 * (t - SOFT_GUST) + 0.4)
        tip = 0.0
        if t >= touch:
            u = t - touch
            sway = 0.0
            if variant == "glitch":
                pos += Vector((1.2 * (1 - math.exp(-u / 0.4)), 0, 0))
                tip = math.radians(95) * (1 - math.exp(-u / 0.35))
            elif variant == "failure":
                pos.z = R - 0.35 * smooth(u / 0.08)
                tip = math.radians(25) * smooth(u / 0.15)
            else:
                tip = math.radians(6) * smooth(u / 0.5)
        ms_ = Matrix.Translation(pos) @ Matrix.Rotation(sway + tip, 4, "Y")
        keyed(sphere, f, ms_)
        top = pos + Vector((0, 0, TOP + 0.9))
        fill = 1.0
        lay = 0.0
        if variant == "failure" and t > SOFT_TEAR:
            u = t - SOFT_TEAR
            main_root.location = (Vector((0, 0, _soft_z(variant, SOFT_TEAR) + R + TOP + 0.9)) + Vector((3.0 * u, 1.0 * u, 2.0 * u)))
            fill = max(0.3, 1.0 - 0.5 * u)
        elif t >= touch:                                  # down: its lines still on the sphere, the canopy collapses and lies
            u = t - touch                                 # over downwind (+X) onto the ground (the user, 2026-12-09: it stood)
            k = smooth(u / 1.8)                           # (its lines' foot down beside the sphere: they lie slack on the ground)
            main_root.location = (ms_ @ Vector((0, 0, TOP + 0.9))).lerp(Vector((pos.x + 1.2, pos.y, 0.6)), 0.0 if recovery.REAL_CHUTE else k)
            fill = max(0.05, 1.0 - smooth(u / 1.2))
            lay = SOFT_LAY * k
        else:
            main_root.location = top
        main_root.rotation_euler = (0.0, lay, 0.0)
        main_root.keyframe_insert("rotation_euler", frame=f)
        hem = recovery.key_fill(sim, f, fill)
        lines.scale = (hem, hem, 1.0)
        lines.keyframe_insert("scale", frame=f)
        main_root.keyframe_insert("location", frame=f)
    fire = SOFT_FIRE[variant]
    if variant != "failure" and touch * FPS <= n:
        import real_chute
        real_chute.ground(sim, touch, 0.0)                 # (the cloth lies down on the steppe)
    fire_mat = puffs.material("puff-fire", density=4.0, white=(0.2, 0.18, 0.16), dark=(0.04, 0.035, 0.03), heat=9.0, heat_color=(1.0, 0.45, 0.1))
    dust = puffs.material("puff-dust", density=3.0, white=(0.55, 0.48, 0.36), dark=(0.3, 0.26, 0.2))
    rnd = random.Random(12)
    if fire is not None:                                     # the braking rocket's flash under the base, kicking up dust
        ff = int(round(fire * FPS))
        base_z = _soft_z(variant, fire)
        for j in range(8):
            d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), -1.0)).normalized()
            puffs.emit(pcol, fire_mat, f"brake-{j}", ff, range(ff, n + 1),
                       lambda age, d=d: Vector((0, 0, base_z)) + d * 1.2 * (1 - math.exp(-age / 0.08)),
                       lambda age: 0.5 + 1.0 * min(age, 0.2) / 0.2, lambda age: max(0.0, 1.0 - age / 0.35))
    fl = int(round(touch * FPS))
    big = {"success": 0.9, "glitch": 1.3, "failure": 2.0}[variant]
    for j in range(16):
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(0.0, 0.5))).normalized()
        puffs.emit(pcol, dust, f"dust-{j}", fl, range(fl, n + 1),
                   lambda age, d=d: Vector((0, 0, 0.4)) + d * (3.5 * big * (1 - math.exp(-age / 0.3))) + Vector((0.5, 0.2, 0.5)) * age,
                   lambda age: big * (0.5 + 1.5 * math.sqrt(min(age, 2.0) / 2.0)),
                   lambda age: min(1.0, age / 0.04) * max(0.0, 0.8 * (1 - age / 2.5)))
    heli = helicopter(common.collection("heli"), kind="mi4")
    for f in range(n + 1):
        t = f / FPS
        span = n / FPS - SOFT_HELI
        glide = lambda x: 1 - (1 - min(1.0, max(0.0, x))) ** 2           # (slowing all the way in)
        u = glide((t - SOFT_HELI) / span)
        du = glide((t - SOFT_HELI + 0.1) / span) - u                    # (in from the frame's left, behind the capsule; it
        keyed(heli, f, Matrix.Translation(Vector(SOFT_HELI_FROM).lerp(Vector(SOFT_HELI_AT), u)   # slows, turns to face it,
                                          + Vector((0, 0, 0.4 * math.sin(t * 1.7))))          # its nose down while it flies)
              @ Matrix.Rotation(math.radians(15.0 - 51.0 * u), 4, "Z") @ Matrix.Rotation(min(0.14, 1.2 * du), 4, "Y"))
        heli.hide_render = t < SOFT_HELI - 0.05
        heli.keyframe_insert("hide_render", frame=f)
        for c in heli.children_recursive:
            c.hide_render = t < SOFT_HELI - 0.05
            c.keyframe_insert("hide_render", frame=f)
    # (from round toward +X, lower: the descent ends on a low shot from about where this stood, so the cut read as a
    # stutter; the user, 2026-12-07)
    cam = style_tests.camera(location=(17.0, -9.0, 1.2), target=(0, 0, 5.0), lens=28)
    cam.data.clip_end = 40000
    for f in range(n + 1):
        t = f / FPS
        cam_keys(cam, f, Vector((17.0, -9.0, 1.2)) + Vector((-0.2, 0.3, 0.0)) * t, Vector((0, 0, 4.5 - 1.2 * smooth(t / 3.0))), 28.0)
    recovery.preroll(n)
    blur(0.4)


def soft_sidecar(v):
    return __import__("ranger_space").drawn("voskhod-landing-and-recovery", v)


# --- entry -----------------------------------------------------------------------------------------

CLIPS_OF = {"deploy": ("vostok-deployment", DEP_D, dep_sidecar, build_deploy),
            "orbit": ("vostok-earth-orbit", ORB_D, orb_sidecar, build_orbit),
            "orient": ("vostok-reentry-preparations", OR_D, orient_sidecar, build_orient),
            "retro": ("vostok-retrofire", RF_D, retro_sidecar, build_retro),
            "separate": ("vostok-modules-separation", MS_D, separate_sidecar, build_separate),
            "reentry": ("vostok-reentry", biosat_return.RE_DURATION, biosat_return.reentry_sidecar, build_reentry),
            "landing": ("vostok-descent-and-landing", LD_D, landing_sidecar, build_landing)}
if VOSKHOD:                                 # the Voskhod's: the same clips by its names, its descent in the air, its soft landing
    CLIPS_OF = {k: (c.replace("vostok-", "voskhod-").replace("descent-and-landing", "descent"), d, sc, b)
                for k, (c, d, sc, b) in CLIPS_OF.items()}
    CLIPS_OF["soft"] = ("voskhod-landing-and-recovery", SOFT_D, soft_sidecar, build_soft)
CLIPS_OF_ALL = dict(CLIPS_OF)               # (with the soft landing, for soyuz_space.py)
CLIPS_OF_ALL.setdefault("soft", ("voskhod-landing-and-recovery", SOFT_D, soft_sidecar, build_soft))


def write_sidecars():
    CLIPS.mkdir(parents=True, exist_ok=True)
    for which, (clip, durations, sidecar, _) in CLIPS_OF.items():
        for v in ("success", "glitch", "failure"):
            p = CLIPS / f"{clip}-{v}.json"
            p.write_text(json.dumps(sidecar(v), indent=1) + "\n", encoding="utf-8")
            print("wrote", p)


def main(which):
    clip, durations, sidecar, build = CLIPS_OF[which]
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    variant = argv[0] if argv else "success"
    sc = bpy.context.scene
    sc.render.fps = FPS
    n = int(round(durations[variant] * FPS))
    sc.frame_start, sc.frame_end = 0, n
    build(variant, n, "one")
    sc.frame_start, sc.frame_end = 0, n
    if VOSKHOD and which == "reentry":                                     # (the user's Voskhod: its sphere chars as it comes in)
        import craft_models
        craft_models.voskhod_char(0.0, 0)
        craft_models.voskhod_char(1.0, int(n * 0.7))
    elif VOSKHOD and which in ("landing", "soft"):
        __import__("craft_models").voskhod_char(1.0)
    if VOSKHOD and which == "separate":                                  # its backup retro lets go first (the user, 2026-12-09:
        backup_off(n)                                                    # it vanished at the cut)
    if VOSKHOD and which in ("reentry", "landing", "soft"):              # its backup retro gone by then *(its fate unconfirmed)*
        for o in bpy.data.objects:
            if "-backup" in o.name:
                o.hide_render = True
                if o.animation_data:
                    o.animation_data_clear()
    if "--still" in argv:
        t = float(argv[argv.index("--still") + 1])
        launch_clip.render_still(variant, t, launch_clip.FRAMES.parent / "previews" / clip / f"{variant}-{t:.2f}.png")
    else:
        nums = [int(a) for a in argv[1:3] if a.lstrip("-").isdigit()]
        launch_clip.render_frames(variant, *(nums + [None, None])[:2], clip=clip)


if __name__ == "__main__":
    if "--sidecars" in sys.argv:
        write_sidecars()
