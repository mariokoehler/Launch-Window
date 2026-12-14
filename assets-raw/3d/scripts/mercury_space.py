"""Mercury (1960-63) after the pad: `mercury-ascent`, `-deployment` (Ranger's clips with the Mercury-Redstone, or the
Mercury-Atlas for the orbital flights, `LW_ATLAS`: the escape tower jettisoned in the ascent), and the capsule's own clips:
`-suborbital-flight`, `-retrofire-hop`, `-retrofire`, `-deorbit-burn`, `-reentry-trim`, `-reentry-preparations`,
`-retrofire-jettison`, `-earth-orbit`, `-duration`, `-rendezvous` (`orbit_clip`: the capsule over the Earth, its thrusters,
its retrorockets, its retropack), `-reentry` (biosat_return's, the capsule heat shield first), `-descent-and-splashdown`
(soyuz_return's, with the capsule and its landing bag); three variants each, as frames, timed to the drawn sidecars.
(shots/mercury.md)

    blender -b --python assets-raw/3d/scripts/mq_<which>.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/mercury_space.py -- --sidecars
"""
import json
import math
import os
import sys
from pathlib import Path

os.environ.setdefault("LW_ATLAS", "redstone")

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import biosat_return  # noqa: E402
import craft_models  # noqa: E402
import common  # noqa: E402
import exhaust  # noqa: E402
import launch_clip  # noqa: E402
import mercury  # noqa: E402
import ranger_space as rs  # noqa: E402
import space_fx  # noqa: E402
import style_tests  # noqa: E402
import vostok_flight  # noqa: E402

FPS = 30
smooth = launch_clip.smooth
keyed, cam_keys, key_flame, unparent = rs.keyed, rs.cam_keys, rs.key_flame, rs.unparent

rs.SHIP = lambda col: mercury.build(col, tower=False)
rs.VIEW = 0.6
CRAFT = lambda col, name="mc": mercury.build(col, name=name, tower=False)          # noqa: E731  (vostok_extra.py: the Vostok)
JET_AT = Vector((0.3, 0.0, mercury.H_CONE + 0.3))       # a thruster's place on the craft (its x mirrored for the other side)
CAM_SCALE = 1.0                                         # the orbit clips' camera distance (a bigger craft further)
RETROS = ["mc-retro0", "mc-retro1", "mc-retro2"]        # the retrorockets' nozzles (Gemini's four)
PACK = "mc-retropack"                                   # what the retro jettison lets go (Gemini's retro section)
RETRO_SIZE = (0.06, 1.6)                                # a retro's flame: its nozzle's radius and length (the Soyuz's engine bigger)
JETTISON_SPIN = (40.0, 0.0, 0.6)   # a jettisoned part's turn (deg/s), how long after the let-go it starts, its push (m/s)
JETTISON_DIR = Vector((0, 0, -1))                       # which way (the craft's) a jettisoned part drifts: aft (the Soyuz's orbital module +Z)


def rv_craft(col, rv):
    """The capsule for the re-entry and the splashdown, on `rv`: its heat shield 1.3 m out along the rv's +Z."""
    cap = mercury.build(col, rv, tower=False)
    cap.location = (0, 0, 1.3)
    cap.rotation_euler = (math.pi, 0, 0)
    for o in [bpy.data.objects["mc-retropack"]] + list(bpy.data.objects["mc-retropack"].children_recursive):
        o.hide_render = True                                       # long gone by now
    return cap


RV_CRAFT = rv_craft
RV_TOP = mercury.HEIGHT                                 # the capsule's height above its heat shield (the chute's attachment)
SHIELD_R = mercury.R_BASE                               # the heat shield's radius (the re-entry's glowing sheath)


# --- the ascent (the tower jettisoned) and the deployment ---------------------------------------------

TOWER_OFF = 2.9            # the drawn decoupler cue: the tower's rocket pulls it away (and the Atlas drops its boosters)


def build_ascent(variant, n, shot):
    rs.build_ascent(variant, n, shot)
    if shot != "high":
        return
    tw = bpy.data.objects.get("mc-tower")
    if tw is None:
        return
    excol = common.collection("exhaust")
    bpy.context.scene.frame_set(0)
    t0 = unparent(tw)
    fl = []
    for k in range(3):
        e = common.empty(f"tower-exit{k}", excol, bpy.data.objects[f"mc-tower-nozzle{k}"], (0, 0, 0))
        exhaust.flame(e, excol, nozzle_r=0.05, length=1.2, name=f"tower-flame{k}")
        fl.append(e)
    root = bpy.data.objects["atlas"]
    sc = bpy.context.scene
    sc.frame_set(0)
    rel = root.matrix_world.inverted() @ t0
    for f in range(n + 1):
        t = f / FPS
        sc.frame_set(f)
        base = root.matrix_world @ rel
        if variant == "failure" or t < TOWER_OFF:
            keyed(tw, f, base)
            k = 0.0
        else:
            w = t - TOWER_OFF
            keyed(tw, f, base @ Matrix.Translation((0.6 * w, 0, 6.0 * w * w + 4.0 * w)) @ Matrix.Rotation(math.radians(30) * w, 4, "Y"))
            k = 1.0 if w < 1.2 else 0.0
        for e in fl:
            key_flame(e, f, k, 1.0)


def build_deploy(variant, n):
    """Ranger's deployment: the booster falls back, the capsule goes on (its tower long gone)."""
    rs.build_deploy(variant, n)
    for o in list(bpy.data.objects):                     # (Ranger's stack builds its probe on the Agena's mount: not ours, and
        if o.name.startswith("ranger"):                  # seen once the direct-ascent craft's adapter lets go; the user, 2026-12-09)
            o.hide_render = True
    tw = bpy.data.objects.get("mc-tower")
    if tw is not None:
        for o in [tw] + list(tw.children_recursive):
            o.hide_render = True


# --- the capsule in orbit (or on its arc) --------------------------------------------------------------

def capsule_scene(alt=1.6e5, over=(28.0, -60.0), night=False):
    rs.fresh()
    launch_clip.VOLUME_RANGE = (0.1, 80.0)
    globe, air = rs.space(alt, over)
    biosat_return.earth_turn(globe, air, 200, math.radians(0.065) * 6)
    cap = CRAFT(common.collection("mc"))
    return cap, globe, air


def jets_at(pcol, cap, t, f, n, side, seed):
    bpy.context.scene.frame_set(f)
    at = (cap.matrix_world @ Vector((JET_AT.x * side, JET_AT.y, JET_AT.z))).to_3d()
    d = (cap.matrix_world.to_3x3() @ Vector((side, 0, 0))).normalized()
    vostok_flight.jets(pcol, f"jet-{f:03d}-{seed}", at, f, n, d, seed)


def orbit_clip(variant, n, attitude, puffs_at, retro=None, jettison=None, extra=None, alt=1.6e5, cam=None, jettison_obj=None):
    """`attitude(variant, t)`: the capsule's rotation; `puffs_at[variant]`: when its thrusters puff; `retro`: (variant ->
    [(start, end)] per retrorocket) or None; `jettison`: variant -> the retropack's let-go time or None; `extra(cap, pcol)`:
    anything more."""
    cap, globe, air = capsule_scene(alt)
    pcol = common.collection("puffs")
    excol = common.collection("exhaust")
    flames = []
    if retro:
        for k, nm in enumerate(RETROS):
            e = common.empty(f"retro-exit{k}", excol, bpy.data.objects[nm], (0, 0, 0))
            exhaust.flame(e, excol, nozzle_r=RETRO_SIZE[0], length=RETRO_SIZE[1], name=f"retro-flame{k}")
            flames.append(e)
    rel = None
    let = jettison(variant) if jettison else None
    piv = PIVOT(cap) if PIVOT else None                  # (the user, 2026-12-09: turned about its middle, not a point behind it)
    held = attitude(variant, 0.0) @ piv if piv is not None else None
    for f in range(n + 1):
        t = f / FPS
        m = attitude(variant, t)
        keyed(cap, f, m if piv is None else Matrix.Translation(held) @ m.to_3x3().to_4x4() @ Matrix.Translation(-piv))
        if retro:
            for k, e in enumerate(flames):
                on = any(a <= t < b for a, b in retro(variant)[k])
                key_flame(e, f, (1.0 + 0.08 * math.sin(f * 3.3 + k)) if on else 0.0, 1.0)
    if let is not None:
        pack = bpy.data.objects[jettison_obj or PACK]
        sc = bpy.context.scene
        sc.frame_set(0)
        p0 = unparent(pack)
        sc.frame_set(0)
        rel = cap.matrix_world.inverted() @ p0
        lf = int(round(let * FPS))
        sc.frame_set(lf)
        let_m = cap.matrix_world @ rel
        away = (cap.matrix_world.to_3x3() @ JETTISON_DIR).normalized()
        for f in range(n + 1):
            t = f / FPS
            sc.frame_set(f)
            if f < lf:
                keyed(pack, f, cap.matrix_world @ rel)
            else:
                w = t - let
                rate, delay, push = JETTISON_SPIN
                spin = math.radians(rate) * (max(0.0, w - delay) ** 2 / (2 * 0.5) if w - delay < 0.5 else w - delay - 0.25) if delay else math.radians(rate) * w
                keyed(pack, f, Matrix.Translation(away * (push * w + 0.1 * w * w)) @ let_m @ Matrix.Rotation(spin, 4, "X"))
        space_fx.gas(pcol, "let", let_m.translation.copy(), lf, n, count=5, reach=0.4, size=0.1)
    for k, tp in enumerate(puffs_at.get(variant, [])):
        jets_at(pcol, cap, tp, int(round(tp * FPS)), n, 1 if k % 2 == 0 else -1, 41 + k)
    if extra:
        extra(cap, pcol, n)
    c0, a0 = cam or (Vector((3.0, -6.5, 1.4)) * CAM_SCALE, Vector((0.0, 0, 0.6)) * CAM_SCALE)
    camo = style_tests.camera(location=tuple(c0), target=tuple(a0), lens=32)
    camo.data.clip_start, camo.data.clip_end = 0.05, 2.0e7
    for f in range(n + 1):
        t = f / FPS
        cam_keys(camo, f, c0 + Vector((-0.04, 0.03, 0.01)) * t, a0)
    if cam is None:                    # (the chain's shared shot: launch_clip.restation moves it per clip, so cuts read as cuts)
        camo["lw_station"] = list(c0) + list(a0) + [-0.04, 0.03, 0.01, FPS]
    rs.blur(0.15)


def hold(rest, wob_from=None, tumble_from=None, drift=math.radians(18), settle=None):
    """An attitude: `rest` (a matrix), a drift from `wob_from` (the glitch's, damped by `settle`), a tumble from `tumble_from`."""
    def att(variant, t):
        m = rest.copy()
        if variant == "glitch" and wob_from is not None and t > wob_from:
            a = drift * smooth((t - wob_from) / 0.6) * (1 - smooth((t - (settle or wob_from + 1.6)) / 1.0))
            m = Matrix.Rotation(a, 4, Vector((0.3, 1, 0.2)).normalized()) @ m
        if variant == "failure" and tumble_from is not None and t > tumble_from:
            a = math.radians(55) * (t - tumble_from) * smooth((t - tumble_from) / 0.8)
            m = Matrix.Rotation(a, 4, Vector((0.4, 1, 0.3)).normalized()) @ m
        return m
    return att


NOSE_UP = Matrix.Rotation(math.radians(-90), 4, "Y")                 # +Z (the nose) along -X: the heat shield leads (+X)
RETRO_M = Matrix.Rotation(math.radians(-34), 4, "Y") @ NOSE_UP       # and pitched up 34 degrees for the retrofire


def build_suborbital(variant, n):
    orbit_clip(variant, n, hold(NOSE_UP, wob_from=3.0, tumble_from=3.0, settle=4.4),
               {"success": [1.2], "glitch": [1.2, 3.4, 4.1], "failure": [1.2, 3.7, 4.6]}, alt=1.8e5)


def _retro_burn(variant):
    """Each retrorocket's burn in turn (the last's end the drawn roar's, less a little); the glitch's last cuts out (2.3 s,
    pushing the capsule off line), relights (2.7) and burns long; the failure's all cut out at 2.6 s. (The glitch's lit as the
    success's until the fork, keycheck.py: it lit late, 1.6 s early, before 2026-11-30, as apollo_space's does.)"""
    k = len(RETROS)
    step = 0.6 / max(1, k - 1)
    last = 4.2 if k == 3 else 4.4
    out = []
    for i in range(k):
        a = 1.0 + step * i
        b = last - (k - 1 - i) * 0.5
        if variant == "glitch" and i == k - 1:
            out.append([(a, 2.3), (2.7, b + 0.6)])
            continue
        if variant == "failure":
            b = 2.6
        out.append([(a, b)])
    return out


def build_retrofire(variant, n):
    def att(v, t):
        m = RETRO_M.copy()
        if v == "glitch" and t > 2.3:
            m = Matrix.Rotation(math.radians(8) * smooth((t - 2.3) / 0.8) * (1 - smooth((t - 4.4) / 1.0)), 4, "Z") @ m   # pushed off line
        return m
    orbit_clip(variant, n, att, {}, retro=_retro_burn)


def build_deorbit(variant, n):
    """The joint flight's: turned to the retro attitude by its thrusters (0.3, 1.6 s), then the retros (2.2 s)."""
    def att(v, t):
        u = smooth((t - 0.3) / 1.6)
        return Matrix.Rotation(math.radians(140) * (1 - u), 4, "Z") @ RETRO_M
    def burn(v):
        if v == "success":
            return [[(2.2, 4.4)], [(2.5, 4.8)], [(2.8, 5.4)]]
        if v == "glitch":                                 # (the third cuts out after the fork and relights late, burning long:
            return [[(2.2, 4.4)], [(2.5, 4.8)], [(2.8, 3.4), (3.8, 6.0)]]   # lit late, 3.5 s, it parted before the fork)
        return [[(2.2, 3.8)], [(2.5, 3.8)], [(2.8, 3.8)]]
    orbit_clip(variant, n, att, {"success": [0.3, 1.6], "glitch": [0.3, 1.6], "failure": [0.3, 1.6]}, retro=burn)


def build_trim(variant, n):
    orbit_clip(variant, n, hold(RETRO_M, wob_from=2.9, tumble_from=2.6, settle=4.2),
               {"success": [1.0, 2.4], "glitch": [1.0, 2.4, 3.5], "failure": [1.0, 2.4, 3.1, 4.0]})


def build_reentry_prep(variant, n):
    def att(v, t):
        u = smooth((t - 0.8) / 1.8)
        m = Matrix.Rotation(math.radians(-34) * u, 4, "Y") @ NOSE_UP          # pitching down into the re-entry attitude
        return hold(m, wob_from=3.0, tumble_from=2.9, settle=4.6)(v, t)
    orbit_clip(variant, n, att, {"success": [0.8], "glitch": [0.8, 3.0, 3.7], "failure": [0.8, 3.3, 4.2]})


def build_jettison(variant, n):
    orbit_clip(variant, n, hold(RETRO_M), {}, jettison=lambda v: {"success": 1.15, "glitch": 2.8, "failure": None}[v])   # (1.15: no
                                                                                    # parting before the fork, keycheck.py; soyuz_space's)


def build_orbit(variant, n):
    def extra(cap, pcol, n):
        if variant == "failure":                                     # a retrorocket fires on its own: a flash, a tumble
            fb = int(round(4.433 * FPS))
            space_fx.gas(pcol, "misfire", Vector((0.0, 0.0, -0.4)), fb, n, count=10, reach=1.0, size=0.25, opacity=0.6)
    orbit_clip(variant, n, hold(NOSE_UP, wob_from=2.9, tumble_from=2.5, settle=4.4, drift=math.radians(10)), {}, extra=extra)


def build_duration(variant, n):
    def extra(cap, pcol, n):
        if variant == "failure":                                     # the cabin's pressure going: a vent of gas
            for f in range(int(round(3.2 * FPS)), n + 1, 2):
                bpy.context.scene.frame_set(f)
                at = (cap.matrix_world @ Vector((0.55, 0.0, 0.7))).to_3d()
                d = (cap.matrix_world.to_3x3() @ Vector((1, 0, 0.3))).normalized()
                vostok_flight.jets(pcol, f"leak-{f:03d}", at, f, n, d, 70 + f)
    def att(v, t):
        return NOSE_UP
    orbit_clip(variant, n, att, {}, extra=extra)
    lamp = next((o for o in bpy.data.objects if o.type == "LIGHT"), None)
    if lamp is not None and variant == "glitch":                     # the power sags: the scene's light dims and recovers
        e0 = lamp.data.energy
        for f in range(n + 1):
            t = f / FPS
            lamp.data.energy = e0 * (1 - 0.45 * smooth((t - 3.3) / 0.3) * (1 - smooth((t - 4.6) / 0.8)))
            lamp.data.keyframe_insert("energy", frame=f)


RV_SIDE = 1.5              # how far beside the first the second passes (a wider craft wider: vostok_extra.py, soyuz_space.py)
# (user, 2026-12-07: it came in fast and braked hard) the second capsule drifts in at a walking pace (RV_V0), its braking
# from the first puff (RV_BRAKE) a long ease-out, its speed falling as (1-u)^2, to a stop RV_STOP off the first; the
# clip longer to let it settle (RV_D; the drawn reveals and cues kept)
RV_V0, RV_BRAKE, RV_STOP, RV_GAP0, RV_FORK = 2.4, 1.6, 8.0, 16.5, 2.1
RV_GLITCH_STOP = 10.0      # (glitch) the burn short: it stops farther off, sooner
RV_FAIL_V = 4.5            # (failure) a jet stuck on after the fork: it speeds up past the first capsule and away
RV_D = {"success": 8.0, "glitch": 8.0, "failure": 7.0}
RV_CAM = None              # the joint flight's camera (location, aim) for a bigger craft (vostok_extra.py); None: Mercury's


def _rv_gap(variant, t):
    """The second capsule's distance ahead of the first along +X at `t`."""
    T = 3 * (RV_GAP0 - RV_V0 * RV_BRAKE - RV_STOP) / RV_V0          # the success's braking time (5.8 s): stops at RV_STOP

    def ok(t):
        if t <= RV_BRAKE:
            return RV_GAP0 - RV_V0 * t
        u = min(1.0, (t - RV_BRAKE) / T)
        return RV_GAP0 - RV_V0 * RV_BRAKE - RV_V0 * T / 3 * (1 - (1 - u) ** 3)
    if variant == "success" or t <= RV_FORK:
        return ok(t)
    g1 = ok(RV_FORK)
    v1 = RV_V0 * (1 - (RV_FORK - RV_BRAKE) / T) ** 2
    w = t - RV_FORK
    if variant == "glitch":
        Tg = 3 * (g1 - RV_GLITCH_STOP) / v1
        u = min(1.0, w / Tg)
        return g1 - v1 * Tg / 3 * (1 - (1 - u) ** 3)
    a = (RV_FAIL_V - v1) / 0.9                                    # failure: pushed up to RV_FAIL_V in 0.9 s, then coasting
    return g1 - (v1 * w + 0.5 * a * w * w if w < 0.9 else v1 * 0.9 + 0.5 * a * 0.81 + RV_FAIL_V * (w - 0.9))


def build_rendezvous(variant, n):
    """The joint flight: the second capsule drifting in and closing on the first, its thrusters braking from 1.6 s, a long
    gentle stop. Glitch: the burn short, it stops farther off. Failure: a jet sticks on, it overshoots and drifts away."""
    cap, globe, air = capsule_scene(1.6e5)
    other = CRAFT(common.collection("mc2"), name="mb")
    pcol = common.collection("puffs")
    for f in range(n + 1):
        t = f / FPS
        keyed(cap, f, NOSE_UP)
        keyed(other, f, Matrix.Translation((_rv_gap(variant, t), RV_SIDE, 0.3)) @ Matrix.Rotation(math.radians(90), 4, "Y"))
    puffs = {"success": [1.6, 2.0, 2.4, 3.4, 4.6, 5.8], "glitch": [1.6, 2.0, 2.4, 2.8], "failure": [1.6, 2.0]}[variant]
    for k, tp in enumerate(puffs):
        bpy.context.scene.frame_set(int(round(tp * FPS)))
        at = other.matrix_world.translation + Vector((-0.6, 0, 0))
        vostok_flight.jets(pcol, f"brake{k}", at, int(round(tp * FPS)), n, Vector((-1, 0, 0)), 50 + k)
    c0, a0 = (Vector(RV_CAM[0]), Vector(RV_CAM[1])) if RV_CAM else (Vector((4.0, -14.0, 3.0)), Vector((6.0, 0, 0.5)))
    camo = style_tests.camera(location=tuple(c0), target=tuple(a0), lens=32)
    camo.data.clip_start, camo.data.clip_end = 0.05, 2.0e7
    for f in range(n + 1):
        t = f / FPS
        cam_keys(camo, f, c0 + Vector((0.1, 0.05, 0.0)) * t, a0)
    rs.blur(0.15)


# --- home: re-entry and splashdown ---------------------------------------------------------------------

def capsule_rv(col):
    """The capsule wrapped as biosat_return's and soyuz_return's `rv`: its heat shield toward the empty's +Z, about 1.3 m
    out; the capsule behind (`RV_CRAFT`)."""
    rv = common.empty("mc-rv", col)
    cap = RV_CRAFT(col, rv)
    return rv, cap


def build_reentry(variant, n):
    import soyuz_return
    old_build = biosat_return.biosat.build

    def cap_only(col, name="biosat"):
        rv, cap = capsule_rv(col)
        return rv, rv

    def shell(col, rv, mat):
        r = SHIELD_R
        prof = [(0.0, -0.17), (0.5 * r, -0.14), (0.95 * r, -0.06), (1.0 * r + 0.05, 0.04)]
        sh = common.mesh_object("sheath", common.lathe(prof, 64), col, mat, rv, smooth_angle=60)
        sh.location = (0, 0, 1.3)
        sh.rotation_euler = (math.pi, 0, 0)

    old = biosat_return.SHEATH, biosat_return.FRONT
    biosat_return.biosat.build = cap_only
    biosat_return.SHEATH, biosat_return.FRONT = shell, 1.4
    try:
        biosat_return.build_reentry(variant, n)
    finally:
        biosat_return.biosat.build = old_build
        biosat_return.SHEATH, biosat_return.FRONT = old


def build_splash(variant, n, shot):
    import soyuz
    import soyuz_return
    import recovery
    old_dm, old_h = soyuz_return.descent_module, soyuz.DM_H
    old_canopy, old_vk = recovery.CANOPY, recovery.VIKING_CHUTE
    soyuz_return.descent_module = capsule_rv
    soyuz.DM_H = RV_TOP
    if RV_CRAFT is rv_craft:                                       # Mercury's own (not Gemini's or Apollo's, which borrow it)
        if craft_models.MERCURY_ON and not recovery.REAL_CHUTE:   # (the cloth main since 2026-12-14: user)
            recovery.CANOPY = "mercury"                            # the model's ring-sail main
        else:
            recovery.VIKING_CHUTE = False                          # ours: the cloth, as before the model
    try:
        soyuz_return.build_splash(variant, n, shot)
    finally:
        soyuz_return.descent_module, soyuz.DM_H = old_dm, old_h
        recovery.CANOPY, recovery.VIKING_CHUTE = old_canopy, old_vk
    sh = bpy.data.objects.get("mc-shield")
    if RV_CRAFT is rv_craft and craft_models.MERCURY_ON and sh is not None:   # the model's bag: the shield drops, the bag follows
        for f in range(n + 1):
            u = smooth((f / FPS - (soyuz_return.FILLED + 0.4)) / 0.6)
            sh.location.z = sh["rest_z"] - sh["travel_m"] * u
            sh.keyframe_insert("location", index=2, frame=f)
        gone = [bpy.data.objects[k] for k in ("mc-model-MC_AntennaCanister", "mc-model-MC_Main_Packed") if k in bpy.data.objects]
        for o in [c for g in gone for c in [g] + list(g.children_recursive)]:   # the main pulls the canister away
            for f in (0, int(round((soyuz_return.MAIN if recovery.DROGUE else soyuz_return.OPEN) * FPS))):
                o.hide_render = f > 0
                o.keyframe_insert("hide_render", frame=f)
    bag = bpy.data.objects.get("mc-bag")                           # the landing bag let down under the main (Mercury's)
    for f in range(n + 1 if bag is not None else 0):
        u = smooth((f / FPS - (soyuz_return.FILLED + 0.4)) / 0.6)
        bag.scale = (1, 1, max(0.02, u))
        bag.keyframe_insert("scale", frame=f)
        for o in [bag] + list(bag.children_recursive):
            o.hide_render = u < 0.05
            o.keyframe_insert("hide_render", frame=f)


ATLAS_CLIPS = ("orbit", "duration", "rendezvous", "prep", "deorbit", "retrofire")   # (the clips only orbital flights reach:
#  the model's Atlas capsule there; Freedom 7 on the suborbital ones (the hop, the trim) and the shared jettison, re-entry, splash)
CLIPS_OF = {"ascent": "mercury-ascent", "deploy": "mercury-deployment", "suborbital": "mercury-suborbital-flight",
            "hop": "mercury-retrofire-hop", "retrofire": "mercury-retrofire", "deorbit": "mercury-deorbit-burn",
            "trim": "mercury-reentry-trim", "prep": "mercury-reentry-preparations", "jettison": "mercury-retrofire-jettison",
            "orbit": "mercury-earth-orbit", "duration": "mercury-duration", "rendezvous": "mercury-rendezvous",
            "reentry": "mercury-reentry", "splash": "mercury-descent-and-splashdown"}
if os.environ.get("LW_ATLAS") == "mercury":                         # the Atlas's own ascent and deployment (the look's rules)
    CLIPS_OF.update({"ascent": "mercury-atlas-ascent", "deploy": "mercury-atlas-deployment"})
BUILD = {"deploy": build_deploy, "suborbital": build_suborbital, "hop": build_retrofire, "retrofire": build_retrofire,
         "deorbit": build_deorbit, "trim": build_trim, "prep": build_reentry_prep, "jettison": build_jettison, "orbit": build_orbit,
         "duration": build_duration, "rendezvous": build_rendezvous, "reentry": build_reentry}


def drawn_clip(clip):
    return clip.replace("mercury-atlas-", "mercury-")


SIDECAR_EDIT = {}          # which -> f(sidecar, variant): a clip's own timings where its builder moved the drawn ones
PIVOT = None               # f(craft root) -> the point (the root's own) orbit_clip turns it about, kept where it starts; None: the root


def write_sidecars():
    import soyuz_return
    rs.CLIPS.mkdir(parents=True, exist_ok=True)
    for which, clip in CLIPS_OF.items():
        for v in ("success", "glitch", "failure"):
            p = rs.CLIPS / f"{clip}-{v}.json"
            if which == "deploy":
                d = rs.deploy_sidecar(drawn_clip(clip), v)
            elif which == "reentry":
                d = biosat_return.reentry_sidecar(v)                   # the builders' own timings
            elif which == "splash":
                d = soyuz_return.splash_sidecar(v)
            else:
                d = rs.drawn(drawn_clip(clip), v)
                if which == "rendezvous" and BUILD.get("rendezvous") is build_rendezvous:   # (not gemini_space's own)
                    d["duration"] = RV_D[v]                            # (longer than the drawn: the gentle stop)
            if which in SIDECAR_EDIT:                                  # (a clip retimed from its drawn story: gemini_space's spacewalks)
                d = SIDECAR_EDIT[which](d, v)
            p.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8")
            print("wrote", p)


def main(which):
    import soyuz_return
    clip = CLIPS_OF[which]
    if which in ATLAS_CLIPS or os.environ.get("LW_ATLAS") == "mercury":
        mercury.VARIANT = "atlas"
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    variant = argv[0] if argv else "success"
    sc = bpy.context.scene
    sc.render.fps = FPS
    n = int(round(rs.D(drawn_clip(clip))[variant] * FPS))
    if which == "rendezvous" and BUILD.get("rendezvous") is build_rendezvous:      # (not gemini_space's own: its drawn 6 s)
        n = int(round(RV_D[variant] * FPS))
    if which == "reentry":
        n = int(round(biosat_return.RE_DURATION[variant] * FPS))
    if which == "splash":
        n = int(round(soyuz_return.SP_D[variant] * FPS))
    if which == "ascent":
        shots = rs.shots_of("ascent", variant)
    elif which == "splash":
        shots = [("high", 0), ("low", int(round(soyuz_return.CUT[variant] * FPS)))]
    else:
        shots = [("one", 0)]

    def build(shot):
        sc.frame_start, sc.frame_end = 0, n
        if which == "ascent":
            build_ascent(variant, n, shot)
        elif which == "splash":
            build_splash(variant, n, shot)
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
