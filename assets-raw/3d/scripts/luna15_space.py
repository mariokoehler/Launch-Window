"""Luna 15 (and the other Ye-8-5 sample returners through `PREFIX`) from the climb to the capsule's landing:
`luna-15-ascent`, `-deployment`, `-tpi`, `-trans-lunar-coast`, `-lunar-approach`, `luna-landing-sampler`, `luna-sampler`,
`luna-liftoff`, `luna-15-trans-earth-coast`, `-earth-approach`, `-descent-and-landing`; three variants each, as frames,
timed to the drawn sidecars (kept as they are, the ascent's Zond 5's own). The Proton with a plain fairing
(proton.py's `LW_PROTON`). (shots/luna-15.md)

    blender -b --python assets-raw/3d/scripts/l15_<which>.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/luna15_space.py -- --sidecars
"""
import json
import math
import os
import random
import sys
from pathlib import Path

os.environ["LW_PROTON"] = "ye8"            # before anything imports proton

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import biosat_return  # noqa: E402
import craft_models  # noqa: E402
import common  # noqa: E402
import earth  # noqa: E402
import exhaust  # noqa: E402
import launch_clip  # noqa: E402
import lunar_ground  # noqa: E402
import proton  # noqa: E402
import puffs  # noqa: E402
import ranger_space as rs  # noqa: E402
import recovery  # noqa: E402
import site1  # noqa: E402
import steppe_terrain  # noqa: E402
import space_fx  # noqa: E402
import style_tests  # noqa: E402
import vostok_flight  # noqa: E402
import ye8  # noqa: E402
import zond5_flight  # noqa: E402

FPS = 30
PREFIX = os.environ.get("LW_PREFIX", "luna-15")
if PREFIX in ("luna-15", "luna-17") and ye8.MODEL:   # (the user's Luna 15 and 17 fit its planetary fairing: 8.8, 7.9 cm)
    zond5_flight.proton.PLAIN = "model"
smooth = launch_clip.smooth
keyed, cam_keys, key_flame, unparent = rs.keyed, rs.cam_keys, rs.key_flame, rs.unparent


def lander(col):
    return ye8.build(col)


def ascent_stage(col):
    """The ascent stage alone (with the capsule), its base at the origin, +Z forward."""
    root = ye8.build(col)
    asc = bpy.data.objects["ye8-asc"]
    m = unparent(asc)
    for o in [root, bpy.data.objects["ye8-desc"]] + list(bpy.data.objects["ye8-desc"].children_recursive):
        bpy.data.objects.remove(o, do_unlink=True)
    asc.matrix_world = Matrix.Translation(-m.translation) @ m
    return asc


rs.SHIP = lander
SHIP_ROOT = "ye8"        # the probe the TPI lets go (venera_space.py sets its own)


# --- deployment and TPI: the Block D with the lander --------------------------------------------------

def stack():
    """The Proton's third stage, the Block D and the fairing with the lander inside, along +X, the joint at the origin."""
    root, _ = zond5_flight.stack()
    for o in bpy.data.objects:                      # hidden, not deleted: the second stage is the third's parent
        if o.type == "MESH" and (o.name.startswith("proton-s1") or o.name.startswith("proton-s2")):
            o.hide_render = True
    root.matrix_world = Matrix.Rotation(math.radians(90), 4, "Y") @ Matrix.Translation((0, 0, -proton.BLOCKD[0]))
    bpy.context.view_layer.update()
    return root


def blockd_flame(col):
    ch = bpy.data.objects["proton-blockd-chamber"]
    e = common.empty("blockd-exit", col, ch, (0, 0, 0))
    exhaust.flame(e, col, nozzle_r=0.45, length=5.0, name="blockd-flame")
    return e


TUMBLE_AFTER = 2.1      # (s, after parting) the model's Block D out of the adapter: 0.4 u + 0.95 u^2 > craft_models.PK_CLEAR


def build_deploy(variant, n):
    rs.fresh()
    launch_clip.VOLUME_RANGE = (0.3, 200.0)
    globe, air = rs.space(1.9e5, (8.0, 75.0))
    biosat_return.earth_turn(globe, air, n, math.radians(0.065) * 6)
    cam = style_tests.camera(location=(2.0, -20.0, 3.5), target=(3.0, 0, 0.0), lens=30)
    cam.data.clip_start, cam.data.clip_end = 0.5, 2.0e7
    stack()
    s3 = bpy.data.objects["proton-s3"]
    bd = bpy.data.objects["proton-blockd"]
    b0 = unparent(bd)
    c0 = s3.matrix_world.copy()
    excol = common.collection("exhaust")
    pcol = common.collection("puffs")
    e = blockd_flame(excol)
    sep = rs.SEPARATE[variant]
    tumble = Vector((0.2, 1.0, 0.3)).normalized()
    for f in range(n + 1):
        t = f / FPS
        lit = sep is not None and t >= sep
        key_flame(e, f, (min(1.0, (t - sep) / 0.15) * (1 + 0.05 * math.sin(f * 3.3))) if lit else 0.0, 1.6)
        u = rs.parted(variant, t)
        back = -0.4 * u - 0.5 * u * u
        pivot = Vector((-3.0, 0, 0))
        w = u if not proton.MODEL else max(0.0, u - TUMBLE_AFTER)   # (the model's Block D starts 4.5 m deep in the adapter)
        keyed(s3, f, Matrix.Translation((back, 0, 0)) @ Matrix.Translation(pivot)
              @ Matrix.Rotation(math.radians(6) * w, 4, tumble) @ Matrix.Translation(-pivot) @ c0)
        keyed(bd, f, Matrix.Translation((0.45 * u * u, 0, 0)) @ b0)
    bpy.context.scene.frame_set(0)
    for k, h in enumerate([bpy.data.objects["proton-fairing-a"], bpy.data.objects["proton-fairing-b"]]):
        h0 = h.matrix_basis.copy()
        side = 1 if k == 0 else -1
        base_z = proton.FAIRING[0] - proton.BLOCKD[0]
        h.rotation_mode = "QUATERNION"
        for f in range(n + 1):
            u = max(0.0, f / FPS - rs.DP_SHROUD)
            d = Vector(h["open_dir"])
            h.matrix_basis = Matrix.Translation(d * (1.0 * u + 0.7 * u * u) + Vector((0, 0, 0.3 * u))) @ Matrix.Translation((0, 0, base_z)) \
                @ zond5_flight.half_tip(h, math.radians(70) * min(1.0, u / 0.8) + math.radians(25) * u) \
                @ Matrix.Translation((0, 0, -base_z)) @ h0
            h.keyframe_insert("location", frame=f)
            h.keyframe_insert("rotation_quaternion", frame=f)
    space_fx.gas(pcol, "sep", Vector((0.2, 0, 0)), int(round((sep if sep is not None else rs.SEPARATE["success"]) * FPS)), n,
                 count=10 if sep is not None else 4, reach=1.6 if sep is not None else 0.6, size=0.4)
    for f in range(n + 1):
        bpy.context.scene.frame_set(f)
        dx = bd.matrix_world.translation.x - b0.translation.x
        cam_keys(cam, f, Vector((2.0 + 0.6 * dx, -20.0, 3.5)), Vector((3.0 + 0.8 * dx, 0, 0.0)))
    rs.blur()


TP_FIRE, TP_SHORT, TP_END, TP_LET, TP_SPRING = 1.5, 2.9, 3.8, 4.4, 1.0


def build_tpi(variant, n):
    rs.fresh()
    launch_clip.VOLUME_RANGE = (0.3, 200.0)
    globe, air = rs.space(2.5e5, (5.0, 100.0))
    biosat_return.earth_turn(globe, air, n, math.radians(0.065) * 6)
    cam = style_tests.camera(location=(1.0, -16.0, 3.0), target=(4.0, 0, 0.0), lens=30)
    cam.data.clip_start, cam.data.clip_end = 0.5, 2.0e7
    root = stack()
    for o in bpy.data.objects:
        if o.type == "MESH" and (o.name.startswith("proton-s3") or o.name.startswith("proton-fairing")):
            o.hide_render = True
    excol = common.collection("exhaust")
    pcol = common.collection("puffs")
    e = blockd_flame(excol)
    fired = variant != "failure"
    end = TP_SHORT if variant == "glitch" else TP_END
    r0 = root.matrix_world.copy()
    bpy.context.view_layer.update()
    base = (globe.matrix_world.copy(), air.matrix_world.copy())
    for f in range(n + 1):
        t = f / FPS
        on = fired and TP_FIRE <= t < end
        key_flame(e, f, (min(1.0, (t - TP_FIRE) / 0.1) * (1 + 0.05 * math.sin(f * 3.3))) if on else 0.0, 1.8)
        b = max(0.0, min(t, end) - TP_FIRE) if fired else 0.0
        push = 0.5 * 2.5 * b * b + (2.5 * (end - TP_FIRE) * max(0.0, t - end) if fired and t > end else 0.0)
        keyed(root, f, Matrix.Translation((push * 0.3, 0, 0)) @ r0)
        earth.key_moved(globe, air, Vector((0, 0, -1.2e4 * b * b)), f, base)
    lp = bpy.data.objects[SHIP_ROOT]
    if fired:
        sc = bpy.context.scene
        sc.frame_set(0)
        rel = r0.inverted() @ unparent(lp)
        v_stack = 0.3 * 2.5 * (end - TP_FIRE)
        fl = int(round(TP_LET * FPS))
        let_m = None
        for f in range(n + 1):
            t = f / FPS
            sc.frame_set(f)
            if f < fl:
                m = root.matrix_world @ rel
                let_m = m
            else:
                m = Matrix.Translation(((v_stack + TP_SPRING) * (t - (fl - 1) / FPS), 0, 0)) @ let_m
            keyed(lp, f, m)
        space_fx.gas(pcol, "let", let_m.translation, fl, n, count=6, reach=0.6, size=0.15)
    x0 = r0.translation.x
    for f in range(n + 1):
        bpy.context.scene.frame_set(f)
        dx = root.matrix_world.translation.x - x0
        cam_keys(cam, f, Vector((1.0 + dx * 0.9, -16.0, 3.0)), Vector((4.0 + dx * 0.95 + 1.5 * smooth((f / FPS - TP_LET) / 1.5), 0, 0.0)))
    rs.blur()


# --- on the Moon: landing, drilling, lifting off ---------------------------------------------------

SITE = "luna"                                                # the landing site (lunar_scan.SITES; luna17_space.py's: "lunokhod")


def site(relief=0.0004):
    rs.black_space(sun_elev=16, sun_rot=140, below="moon", surface=True)   # low, from the cameras' side (+X, -Y)
    lunar_ground.build(common.collection("ground"), radius=8000.0, seed=5, relief=relief, site=SITE)
    best = None
    for i in range(-6, 7):
        for j in range(-6, 7):
            x, y = i * 1.5, j * 1.5
            hs = [lunar_ground.height(x + ye8.LEG_R * math.cos(ye8.PAD_A0 + k * math.pi / 2),
                                      y + ye8.LEG_R * math.sin(ye8.PAD_A0 + k * math.pi / 2)) for k in range(4)]
            spread = max(hs) - min(hs)
            if best is None or spread < best[0]:
                best = (spread, Vector((x, y, sum(hs) / 4)))
            if spread < 0.15:
                return Vector((x, y, sum(hs) / 4))
    return best[1]


def dust_mat():
    return puffs.material("puff-dust", density=1.6, white=(0.2, 0.19, 0.18), dark=(0.09, 0.085, 0.08), noise_scale=2.0)


def ground_dust(pcol, mat, at, f, n, name, count=18, speed=(1.5, 4.0), big=1.0, seed=3):
    rnd = random.Random(seed)
    for j in range(count):
        a = rnd.uniform(0, 2 * math.pi)
        d = Vector((math.cos(a), math.sin(a), rnd.uniform(0.15, 0.5))).normalized()
        v = rnd.uniform(*speed) * big
        puffs.emit(pcol, mat, f"{name}-{j}", f, range(f, n + 1),
                   lambda age, d=d, v=v: at + d * v * age + Vector((0, 0, -0.81 * age * age)),
                   lambda age: (0.25 + 0.5 * math.sqrt(min(age, 1.2) / 1.2)) * big,
                   lambda age: min(1.0, age / 0.04) * max(0.0, 0.55 * (1 - age / 1.6)))


LD_TOUCH, LD_FORK, LD_CRASH = 2.4, 1.7, 2.2


def build_landing(variant, n):
    """Down on the main engine. Success: it touches at 2.4 s. Glitch: the thrust falters at 1.7 s and it lands
    hard, bouncing a little and settling askew. Failure: the engine cuts at 1.7 s and it hits at 2.2 s (Luna 15)."""
    rs.fresh()
    sc = bpy.context.scene
    launch_clip.VOLUME_RANGE = (0.5, 200.0)
    spot = site()
    lp = lander(common.collection("ye8"))
    excol = common.collection("exhaust")
    pcol = common.collection("puffs")
    e = common.empty("ye8-exit", excol, bpy.data.objects["ye8-engine"], (0, 0, 0))
    exhaust.flame(e, excol, nozzle_r=craft_models.L15_MAIN_R if ye8.MODEL else 0.28, length=2.6, name="ye8-flame")
    dust = dust_mat()
    A, B = 5.0, 12.0                  # the glitch's and the failure's path to the fork (their falls and the crash at 2.2 s fit it)
    SA, SB, SP = 1.2, 15.8, 2.3       # the success's: SA(1-u) + SB(1-u)^SP, from 17 m slowing to 0.5 m/s as it touches (the
    #                                   old path met the ground at 2 m/s, abrupt: user, 2026-12-07; Surveyor's fix)
    z_fork = A * (1 - LD_FORK / LD_TOUCH) + B * (1 - LD_FORK / LD_TOUCH) ** 2
    v_fork = (A + 2 * B * (1 - LD_FORK / LD_TOUCH)) / LD_TOUCH
    rnd = random.Random(15)
    fc = int(round(LD_CRASH * FPS))
    for f in range(n + 1):
        t = f / FPS
        att = Matrix()
        if variant == "failure" and t >= LD_FORK:
            w = t - LD_FORK
            z = max(0.0, z_fork - v_fork * w - 0.81 * w * w)
        elif variant == "glitch" and t >= LD_FORK:
            w = t - LD_FORK
            touch = LD_FORK + 0.5
            if t < touch:
                z = max(0.0, z_fork * (1 - w / 0.5) ** 1.2)
            else:
                b = t - touch
                z = 0.35 * math.exp(-b * 2.5) * abs(math.sin(b * 6.0))
                att = Matrix.Rotation(math.radians(6) * smooth(b / 0.5), 4, "X")
        elif variant == "success":
            u = min(t, LD_TOUCH) / LD_TOUCH
            z = SA * (1 - u) + SB * (1 - u) ** SP
        else:
            u = min(t, LD_TOUCH) / LD_TOUCH
            z = A * (1 - u) + B * (1 - u) ** 2
        keyed(lp, f, Matrix.Translation(spot + Vector((0, 0, z))) @ att)
        if variant == "failure" and f >= fc:
            for o in [lp] + list(lp.children_recursive):
                o.hide_render = True
                o.keyframe_insert("hide_render", frame=f)
        elif variant == "failure":
            for o in [lp] + list(lp.children_recursive):
                o.hide_render = False
                o.keyframe_insert("hide_render", frame=f)
        on = t < (LD_TOUCH - 0.1) and not (variant == "failure" and t >= LD_FORK)
        k = 1.0 if on else 0.0
        if variant == "glitch" and t >= LD_FORK:
            k = (0.5 + 0.3 * math.sin(f * 2.0)) if t < LD_FORK + 0.45 else 0.0          # it falters
        key_flame(e, f, k * (1.0 + 0.05 * math.sin(f * 2.7)), 1.0)
        if k > 0.1 and z < 6.0 and f % 2 == 0:
            for j in range(3):
                a = rnd.uniform(0, 2 * math.pi)
                d = Vector((math.cos(a), math.sin(a), 0.08))
                s = (6.0 - z) / 6.0
                puffs.emit(pcol, dust, f"blast-{f:03d}-{j}", f, range(f, n + 1),
                           lambda age, d=d, s=s: spot + Vector((0, 0, 0.1)) + d * (9.0 * s * age),
                           lambda age: 0.3 + 0.9 * math.sqrt(min(age, 1.5) / 1.5),
                           lambda age, s=s: s * min(1.0, age / 0.05) * max(0.0, 0.5 * (1 - age / 1.3)))
    if variant == "failure":
        # the crash: a flash, the tanks burst, dust and pieces thrown out
        fire = puffs.material("puff-fire", density=4.0, white=(0.25, 0.15, 0.1), dark=(0.06, 0.035, 0.03), heat=9.0,
                              heat_color=(1.0, 0.55, 0.2))
        for j in range(12):
            d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(0.0, 1.0))).normalized()
            puffs.emit(pcol, fire, f"crash-{j}", fc, range(fc, n + 1),
                       lambda age, d=d: spot + Vector((0, 0, 0.8)) + d * (3.0 * (1 - math.exp(-age / 0.1))),
                       lambda age: 0.8 + 2.0 * math.sqrt(min(age, 0.5) / 0.5),
                       lambda age: max(0.0, 1.0 - age / 0.6), None, lambda age: max(0.0, 1.0 - age / 0.4))
        ground_dust(pcol, dust, spot, fc, n, "crash-dust", count=30, speed=(3.0, 9.0), big=1.6)
        bits = common.collection("bits")
        mat = bpy.data.materials.get("ye8-green") or bpy.data.objects["ye8-desc"].active_material
        for j in range(10):
            b = common.mesh_object(f"bit{j}", common.box((rnd.uniform(0.2, 0.6), rnd.uniform(0.2, 0.5), 0.05), (0, 0, 0)), bits, mat)
            d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(0.4, 1.2))).normalized() * rnd.uniform(3.0, 7.0)
            axis = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized()
            for f in range(n + 1):
                w = max(0.0, (f - fc) / FPS)
                p = spot + Vector((0, 0, 0.8)) + d * w + Vector((0, 0, -0.81 * w * w))
                p.z = max(p.z, spot.z + 0.05)
                keyed(b, f, Matrix.Translation(p) @ Matrix.Rotation(3.0 * w, 4, axis))
                b.hide_render = f < fc
                b.keyframe_insert("hide_render", frame=f)
    else:
        ground_dust(pcol, dust, spot, int(round((LD_TOUCH if variant == "success" else LD_FORK + 0.5) * FPS)), n, "touch",
                    big=1.0 if variant == "success" else 1.4)
    cam = style_tests.camera(location=tuple(spot + Vector((14.0, -20.0, 3.0))), target=tuple(spot + Vector((0, 0, 6.0))), lens=35)
    cam.data.clip_start, cam.data.clip_end = 0.2, 1.0e5
    for f in range(n + 1):
        t = f / FPS
        u = min(t, LD_TOUCH) / LD_TOUCH
        hz = SA * (1 - u) + SB * (1 - u) ** SP              # the camera follows the success's path in every variant
        cam_keys(cam, f, spot + Vector((14.0, -20.0, 3.0)) + Vector((-0.4, 0.6, 0.0)) * t, spot + Vector((0, 0, 1.6 + 0.7 * hz)))
    rs.blur(0.3)


SA_DOWN, SA_DRILL, SA_UP = (0.4, 1.8), (1.9, 3.8), (3.9, 4.6)
SA_JAM, SA_FREE, SA_STOP = 3.0, 4.2, 2.9


def build_sampler(variant, n):
    """The drill arm swings down, drills, and lifts its core up over the capsule. Glitch: the drill jams and
    frees itself (the arm comes up late). Failure: it all stops part way (the probe silent)."""
    rs.fresh()
    launch_clip.VOLUME_RANGE = (0.2, 120.0)
    spot = site()
    lp = lander(common.collection("ye8"))
    keyed(lp, 0, Matrix.Translation(spot))
    pcol = common.collection("puffs")
    dust = dust_mat()
    drill = bpy.data.objects["ye8-drill"]
    drill.rotation_mode = "ZYX"                        # spin about its own axis first, then the tilt
    late = SA_FREE - SA_JAM if variant == "glitch" else 0.0
    rnd = random.Random(9)
    spin = bored = 0.0
    for f in range(n + 1):
        t = f / FPS
        if variant == "failure" and t >= SA_STOP:
            t = SA_STOP                                        # frozen where it was
        if t < SA_DOWN[1]:
            arm = smooth((t - SA_DOWN[0]) / (SA_DOWN[1] - SA_DOWN[0]))
        elif t < SA_UP[0] + late:
            arm = 1.0
        else:
            arm = 1.0 - smooth((t - SA_UP[0] - late) / (SA_UP[1] - SA_UP[0]))
        ye8.key_arm(f, arm)
        drilling = SA_DRILL[0] <= t < SA_DRILL[1] + late and not (variant == "glitch" and SA_JAM <= t < SA_FREE)
        if variant == "failure" and f / FPS >= SA_STOP:
            drilling = False
        spin += (2 * math.pi * 3.0 / FPS) if drilling else 0.0
        if ye8.MODEL:                                  # the model's bit: it spins and travels into the ground
            bored = min(bored + (1.0 / ((SA_DRILL[1] - SA_DRILL[0]) * FPS) if drilling else 0.0), 1.0)
            craft_models.luna15_bit(bored * arm, spin, key=f)
        else:
            drill.rotation_euler.z = spin
            drill.keyframe_insert("rotation_euler", frame=f)
        if drilling and f % 3 == 0:
            sc_ = bpy.context.scene
            sc_.frame_set(f)
            at = craft_models.luna15_tip() if ye8.MODEL else (drill.matrix_world @ Vector((0, 0, 0.7))).to_3d()
            for j in range(2):
                d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(0.3, 1.0))).normalized()
                puffs.emit(pcol, dust, f"drill-{f:03d}-{j}", f, range(f, n + 1),
                           lambda age, d=d, at=at: at + d * (0.6 * age) + Vector((0, 0, -0.81 * age * age)),
                           lambda age: 0.05 + 0.15 * math.sqrt(min(age, 1.0)),
                           lambda age: min(1.0, age / 0.05) * max(0.0, 0.6 * (1 - age / 1.0)))
    cam = style_tests.camera(location=tuple(spot + Vector((10.0, -7.5, 2.8))), target=tuple(spot + Vector((1.2, 0, 1.4))), lens=35)
    cam.data.clip_start, cam.data.clip_end = 0.1, 1.0e5
    for f in range(n + 1):
        t = f / FPS
        cam_keys(cam, f, spot + Vector((10.0, -7.5, 2.8)) + Vector((-0.05, 0.08, 0.02)) * t, spot + Vector((1.2, 0, 1.4)))
    rs.blur(0.2)


LO_IGNITE, LO_LATE, LO_BURST = 1.3, 2.3, 2.133


def build_liftoff(variant, n):
    """The ascent stage lights and climbs off the descent stage. Glitch: it lights a second late. Failure: it
    lights, climbs, and bursts."""
    rs.fresh()
    sc = bpy.context.scene
    launch_clip.VOLUME_RANGE = (0.3, 300.0)
    spot = site()
    lp = lander(common.collection("ye8"))
    keyed(lp, 0, Matrix.Translation(spot))
    if ye8.MODEL:
        craft_models.luna15_clear()                    # (the arm swung out, clear of the rising return rocket)
    else:
        ye8.set_arm(0.0)
    asc = bpy.data.objects["ye8-asc"]
    bpy.context.view_layer.update()
    a0 = unparent(asc)
    excol = common.collection("exhaust")
    pcol = common.collection("puffs")
    e = common.empty("asc-exit", excol, bpy.data.objects["ye8-asc-engine"], (0, 0, 0))
    exhaust.flame(e, excol, nozzle_r=craft_models.L15_ASC_R if ye8.MODEL else 0.12, length=1.6, name="asc-flame")
    lit = LO_LATE if variant == "glitch" else LO_IGNITE
    fb = int(round(LO_BURST * FPS))
    for f in range(n + 1):
        t = f / FPS
        w = max(0.0, t - lit - 0.15)
        burst = variant == "failure" and f >= fb
        key_flame(e, f, 0.0 if t < lit or burst else min(1.0, (t - lit) / 0.1) * (1 + 0.06 * math.sin(f * 3.1)), 1.0)
        keyed(asc, f, Matrix.Translation((0, 0, 0.5 * 3.5 * w * w)) @ a0)
    if variant == "failure":
        meshes = [o for o in asc.children_recursive if o.type == "MESH"]
        groups = {o.name: [o] for o in meshes}
        sc.frame_set(fb)
        space_fx.break_apart(groups, asc.matrix_world.translation.copy(), fb, n, excol, pcol, speed=(3.0, 7.0), flash=0.25)
    blast = dust_mat()
    ground_dust(pcol, blast, spot + Vector((0, 0, ye8.ASC_Z)), int(round(lit * FPS)), n, "lift", count=14, speed=(1.0, 3.0), big=0.8)
    cam = style_tests.camera(location=tuple(spot + Vector((12.0, -16.0, 1.5))), target=tuple(spot + Vector((0, 0, 3.0))), lens=32)
    cam.data.clip_start, cam.data.clip_end = 0.2, 1.0e5
    for f in range(n + 1):
        t = f / FPS
        w = max(0.0, t - LO_IGNITE - 0.15)                    # the camera follows the success's climb in every variant
        cam_keys(cam, f, spot + Vector((12.0, -16.0, 1.5)), spot + Vector((0, 0, 3.0 + 0.7 * 0.5 * 3.5 * w * w)))
    rs.blur(0.3)


# --- home: the Earth approach and the capsule's descent -----------------------------------------------

EA_SEP, EA_FORK, EA_JETS = 1.0, 2.2, 2.633
EA_CAM = ((-3.1, -11.2, 2.7), (1.0, 0.0, -2.6))   # from the side, looking down as before: the capsule drifting off across the upper third, the
#                                                  Earth's limb below (was close and looking down: the capsule at the top
#                                                  edge, user, 2026-12-07); the aim drifts after the capsule


def build_earth_approach(variant, n):
    """The capsule let go of the ascent stage, the Earth growing ahead. Glitch: a correction (the jets). Failure:
    too shallow: the Earth slides away (it skips out)."""
    rs.fresh()
    launch_clip.VOLUME_RANGE = (0.1, 200.0)
    cam = style_tests.camera(location=EA_CAM[0], target=EA_CAM[1], lens=32)
    globe, air = rs.space(4.0e6, (-20.0, 60.0))
    cam.data.clip_start, cam.data.clip_end = 0.1, 1.0e5
    asc = ascent_stage(common.collection("asc"))
    asc.matrix_world = Matrix.Rotation(math.radians(90), 4, "Y") @ asc.matrix_world
    bpy.context.view_layer.update()
    cap = bpy.data.objects["ye8-capsule"]
    c0 = unparent(cap)
    a0 = asc.matrix_world.copy()
    pcol = common.collection("puffs")
    for f in range(n + 1):
        t = f / FPS
        u = max(0.0, t - EA_SEP)
        keyed(asc, f, Matrix.Translation((-0.35 * u, 0.05 * u, 0)) @ a0 @ Matrix.Rotation(math.radians(6) * u, 4, "X"))
        keyed(cap, f, Matrix.Translation((0.25 * u, 0, 0)) @ c0)
    space_fx.gas(pcol, "sep", c0.translation, int(round(EA_SEP * FPS)), n, count=6, reach=0.4, size=0.08)
    if variant != "success":
        vostok_flight.jets(pcol, "jet", a0.translation + Vector((0, 0.5, 0.2)), int(round(EA_JETS * FPS)), n, Vector((0, 1, 0)), 71)
    bpy.context.view_layer.update()
    base = (globe.matrix_world.copy(), air.matrix_world.copy())
    for f in range(n + 1):
        t = f / FPS
        k = 1.0 - 0.06 * t                                    # nearer the Earth
        slide = Vector()
        if variant == "failure" and t > EA_FORK:
            slide = Vector((0, base[0].translation.length * 0.25 * smooth((t - EA_FORK) / 2.5), 0))
        if variant == "glitch" and t > EA_FORK:
            slide = Vector((0, base[0].translation.length * 0.06 * smooth((t - EA_FORK) / 0.5) * (1 - smooth((t - EA_JETS - 0.2) / 0.9)), 0))
        earth.key_moved(globe, air, base[0].translation * (k - 1.0) + slide, f, base)
        cam_keys(cam, f, Vector(EA_CAM[0]) + Vector((0.08, 0.02, 0)) * t, Vector(EA_CAM[1]) + Vector((0.12, 0, 0)) * max(0.0, t - EA_SEP))
    rs.blur(0.2)


DS_MAIN, DS_FULL = 1.9, 2.5
DS_LAND = {"success": 5.6, "glitch": 4.85, "failure": 3.9}


def build_descent(variant, n):
    """The capsule (0.5 m) under its parachute over the steppe. Glitch: the canopy fills only part way and it
    lands hard. Failure: the canopy streams and never fills; it hits the ground."""
    rs.fresh()
    sc = bpy.context.scene
    launch_clip.VOLUME_RANGE = (1.0, 1500.0)
    import bmesh
    if steppe_terrain.MODEL:                              # the user's steppe (approved 2026-12-07), landing at the origin
        steppe_terrain.build()
    else:
        col = common.collection("steppe")
        m = site1._materials()
        g = bmesh.new()
        bmesh.ops.create_grid(g, x_segments=1, y_segments=1, size=3.0e5)
        common.mesh_object("steppe-ground", g, col, m["steppe"])
    style_tests.look_clean()
    o = bpy.data.objects.get("lox-vent")
    if o:
        bpy.data.objects.remove(o, do_unlink=True)
    capr = common.empty("capsule", common.collection("cap"))
    sb = bmesh.new()
    bmesh.ops.create_uvsphere(sb, u_segments=32, v_segments=16, radius=0.25)
    common.mesh_object("capsule-shell", sb, common.collection("cap", clear=False),
                       common.material("cap-shell", (0.35, 0.28, 0.2), roughness=0.75), capr, smooth_angle=60)
    chutes = common.collection("chutes")
    main_root, main, sim = recovery.cloth_canopy(chutes, "main", 2.4)
    lines = bpy.data.objects["main-lines"]
    pcol = common.collection("puffs")
    land = DS_LAND[variant]

    def speed(t):
        if t < DS_MAIN:
            return 25.0
        full = {"success": 6.0, "glitch": 11.0, "failure": 22.0}[variant]
        return 25.0 + (full - 25.0) * smooth((t - DS_MAIN) / 0.8)

    def height(t):
        z, tt = 0.0, t
        step = 1 / 120
        while tt < land:
            z += speed(tt) * step
            tt += step
        return z

    for f in range(n + 1):
        t = f / FPS
        z = max(0.25, height(t)) if t < land else 0.25
        sway = math.radians(6) * math.sin(t * 2.0) if t < land else 0.0
        keyed(capr, f, Matrix.Translation((0, 0, z)) @ Matrix.Rotation(sway, 4, "Y"))
        fill = 0.0 if t < DS_MAIN else {"success": 1.0, "glitch": 0.45, "failure": 0.1}[variant] * smooth((t - DS_MAIN) / (DS_FULL - DS_MAIN))
        if variant == "failure" and t >= DS_MAIN:
            fill = 0.1 + 0.04 * math.sin(f * 1.7)
        if t >= land:
            fill = max(0.04, fill * (1 - smooth((t - land) / 1.0)))
            main_root.location = Vector((0, 0, 0.5)) if recovery.REAL_CHUTE else \
                Vector((2.0 * smooth((t - land) / 1.0), 0, 0.5 + 4.0 * (1 - smooth((t - land) / 1.0))))   # (the cloth lies down itself)
        else:
            main_root.location = Vector((0, 0, z + 0.25))
        hem = recovery.key_fill(sim, f, fill)
        lines.scale = (hem, hem, 1.0)
        lines.keyframe_insert("scale", frame=f)
        main_root.keyframe_insert("location", frame=f)
        for ob in [main_root] + list(main_root.children_recursive):
            ob.hide_render = t < DS_MAIN
            ob.keyframe_insert("hide_render", frame=f)
    if land * FPS <= n:
        import real_chute
        real_chute.ground(sim, land, 0.0)                  # (the cloth lies down on the ground)
    dust = puffs.material("puff-dust", density=3.0, white=(0.55, 0.48, 0.36), dark=(0.3, 0.26, 0.2))
    fl = int(round(land * FPS))
    big = {"success": 0.5, "glitch": 0.9, "failure": 1.3}[variant]
    rnd = random.Random(8)
    for j in range(12):
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(0.0, 0.5))).normalized()
        puffs.emit(pcol, dust, f"dust-{j}", fl, range(fl, n + 1),
                   lambda age, d=d: Vector((0, 0, 0.2)) + d * (1.5 * big * (1 - math.exp(-age / 0.3))) + Vector((0.3, 0.1, 0.3)) * age,
                   lambda age: big * (0.3 + 0.8 * math.sqrt(min(age, 2.0) / 2.0)),
                   lambda age: min(1.0, age / 0.04) * max(0.0, 0.8 * (1 - age / 2.5)))
    cam = style_tests.camera(location=(9.0, -14.0, 2.0), target=(0, 0, 4.0), lens=32)
    cam.data.clip_end = 40000
    for f in range(n + 1):
        t = f / FPS
        zs = max(0.25, height(t))                               # (the variant's own fall: the frame keeps the capsule)
        aim = Vector((0, 0, min(zs, 18.0) * 0.8 + 1.0))
        cam_keys(cam, f, Vector((9.0, -14.0, 2.0 + 0.5 * min(zs, 18.0))), aim)
    recovery.preroll(n)
    rs.blur(0.4)


# --- entry -------------------------------------------------------------------------------------------

CLIPS_OF = {"ascent": f"{PREFIX}-ascent", "deploy": f"{PREFIX}-deployment", "tpi": f"{PREFIX}-tpi",
            "coast": f"{PREFIX}-trans-lunar-coast", "approach": f"{PREFIX}-lunar-approach", "landing": "luna-landing-sampler",
            "sampler": "luna-sampler", "liftoff": "luna-liftoff", "tec": f"{PREFIX}-trans-earth-coast",
            "earth": f"{PREFIX}-earth-approach", "descent": f"{PREFIX}-descent-and-landing"}
BUILD = {"deploy": build_deploy, "tpi": build_tpi, "coast": rs.build_coast, "approach": rs.build_approach, "landing": build_landing,
         "sampler": build_sampler, "liftoff": build_liftoff, "tec": rs.build_coast, "earth": build_earth_approach,
         "descent": build_descent}


def durations(which):
    if which == "ascent":
        return zond5_flight.A_D
    return rs.D(CLIPS_OF[which])


def write_sidecars():
    rs.CLIPS.mkdir(parents=True, exist_ok=True)
    for which, clip in CLIPS_OF.items():
        for v in ("success", "glitch", "failure"):
            p = rs.CLIPS / f"{clip}-{v}.json"
            if which == "ascent":
                d = zond5_flight.ascent_sidecar(v)
            elif which == "deploy":
                d = rs.deploy_sidecar(clip, v)
            else:
                d = rs.drawn(clip, v)
            p.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8")
            print("wrote", p)


def main(which):
    clip = CLIPS_OF[which]
    if which == "tec":
        rs.SHIP = ascent_stage
    craft_models.L15_POSE = {"coast": "cruise", "approach": "cruise"}.get(which)    # (the model: legs out, drop tanks on)
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    variant = argv[0] if argv else "success"
    sc = bpy.context.scene
    sc.render.fps = FPS
    n = int(round(durations(which)[variant] * FPS))
    shots = [("ground", 0), ("high", int(round(zond5_flight.A_CUT * FPS)))] if which == "ascent" else [("one", 0)]

    def build(shot):
        sc.frame_start, sc.frame_end = 0, n
        if which == "ascent":
            zond5_flight.build_ascent(variant, n, shot)
        else:
            BUILD[which](variant, n)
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


if __name__ == "__main__":
    if "--sidecars" in sys.argv:
        write_sidecars()
