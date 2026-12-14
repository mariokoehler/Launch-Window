"""Mars 2 and 3 (1971) from the climb to Mars's ground: `mars-2-ascent`, `-deployment`, `-tpi` (Luna 15's, the Proton with the
Block D, through zond5_flight's PAYLOAD_BUILD), `-earth-departure` (planets.py's), `-earth-mars-transit` (Ranger's coast),
`-mars-approach`, `-lander-detachment` (planets.py's separation), `-mars-descent` (planets.py's, the capsule under its
parachute in Mars's sky, the aeroshell dropped at the end), `-mars-landing` (with the model: the station under the
chute, the chute pulled clear, the ring's soft-landing motors braking, the station let go onto the ground),
`-mars-surface`, `-mars-rover`,
`-mars-orbit` (planets.py's); three variants each, as frames, timed to the drawn sidecars. (shots/mars-2.md)
- surface: the petals open (0.4 s), the antennas swing up (1.7 s). Glitch: one antenna stops half way. Failure: the
  antennas never move; the signal stops (Mars 3's: some 20 seconds).
- rover: the arm sets the PrOP-M down (0.3 s), it walks off on its skis (1.9 s), its tether trailing. Glitch: its skis
  work but it sits stuck. Failure: it stops.

    blender -b --python assets-raw/3d/scripts/mt2_<which>.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/mars2_space.py -- --sidecars
"""
import json
import math
import os
import sys
from pathlib import Path

os.environ["LW_PROTON"] = "ye8"            # the plain fairing
os.environ["LW_PREFIX"] = "mars-2"

import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402
import launch_clip  # noqa: E402
import luna15_space as l15  # noqa: E402
import mars2  # noqa: E402
import planets  # noqa: E402
import ranger_space as rs  # noqa: E402
import style_tests  # noqa: E402
import zond5_flight  # noqa: E402

FPS = 30
smooth = launch_clip.smooth
keyed, cam_keys = rs.keyed, rs.cam_keys


def folded(col, parent=None):
    return mars2.orbiter(col, parent)


def opened(col):
    r = mars2.orbiter(col)
    mars2.set_open(1.0)
    return r


def bare(col):
    r = mars2.orbiter(col, with_capsule=False)
    mars2.set_open(1.0)
    return r


import craft_models  # noqa: E402
M2_MODEL = craft_models.MARS2_ON
zond5_flight.PAYLOAD_BUILD = folded
if M2_MODEL:                # (the user's Mars 2 fits the Proton-K model's planetary fairing: 5.7 cm)
    zond5_flight.proton.PLAIN = "model"
l15.SHIP_ROOT = "m2"
rs.SHIP = opened
rs.VIEW = 1.6


def block_d(col):
    return planets.upper_stage(col, radius=1.85, length=5.7, name="blockd")


def capsule_down(col):
    """The capsule under its canopy (its heat shield gone, its back up)."""
    return mars2.capsule(col)


def station(col):
    return mars2.station(col)


# --- on the ground ----------------------------------------------------------------------------------

SF_PETALS, SF_ANT, SF_JAM = (0.4, 1.4), 1.7, 2.3


def ground_scene():
    rs.fresh()
    style_tests.render_settings(samples=24)
    style_tests.clear_lights()
    planets.mars_world()
    style_tests.sun(elevation=30, rotation=150, strength=3.0)
    launch_clip.VOLUME_RANGE = (0.2, 250.0)
    planets.mars_ground(common.collection("ground"))


SF_COVER = (0.0, 0.45)      # the model's cover thrown off, before the petals (alike in every variant)


def build_surface(variant, n):
    if M2_MODEL:
        return build_surface_model(variant, n)
    ground_scene()
    s = station(common.collection("m2s"))
    keyed(s, 0, Matrix())
    for f in range(n + 1):
        t = f / FPS
        pet = smooth((t - SF_PETALS[0]) / (SF_PETALS[1] - SF_PETALS[0]))
        if variant == "failure":
            ant = 0.0
        elif variant == "glitch":
            ant = 0.5 * smooth((t - SF_ANT) / (SF_JAM - SF_ANT))
        else:
            ant = smooth((t - SF_ANT) / 0.8)
        mars2.key_station(f, pet, ant)
    c0, a0 = Vector((5.7, -1.8, 1.2)), Vector((0.2, 0, 0.7))     # (round from the landing's side: a cut; user, 2026-12-07)
    cam = style_tests.camera(location=tuple(c0), target=tuple(a0), lens=32)
    cam.data.clip_start, cam.data.clip_end = 0.05, 3000.0
    for f in range(n + 1):
        t = f / FPS
        cam_keys(cam, f, c0 + Vector((-0.05, 0.04, 0.0)) * t, a0)
    rs.blur(0.2)


def build_surface_model(variant, n):
    """build_surface with the model: the cover thrown off first, then the petals, the antennas (as ours)."""
    ground_scene()
    s = station(common.collection("m2s"))
    keyed(s, 0, Matrix())
    craft_models.mars2_cover_settle()
    for f in range(n + 1):
        t = f / FPS
        pet = (t - SF_PETALS[0]) / (SF_PETALS[1] - SF_PETALS[0])
        if variant == "failure":
            ant = 0.0
        elif variant == "glitch":
            ant = 0.5 * smooth((t - SF_ANT) / (SF_JAM - SF_ANT))
        else:
            ant = (t - SF_ANT) / 0.8
        craft_models.mars2_surface(shell=(t - SF_COVER[0]) / (SF_COVER[1] - SF_COVER[0]), petals=pet, antennas=ant, frame=f)
    c0, a0 = Vector((5.7, -1.8, 1.2)), Vector((0.2, 0, 0.7))     # (round from the landing's side: a cut; user, 2026-12-07)
    cam = style_tests.camera(location=tuple(c0), target=tuple(a0), lens=32)
    cam.data.clip_start, cam.data.clip_end = 0.05, 3000.0
    for f in range(n + 1):
        t = f / FPS
        cam_keys(cam, f, c0 + Vector((-0.05, 0.04, 0.0)) * t, a0)
    rs.blur(0.2)


RV_SET, RV_WALK, RV_FORK = (0.3, 1.6), 1.9, 2.9
RV_SPEED = 0.15             # the model's PrOP-M, metres a second (sped up a lot, as ours)


def build_rover_model(variant, n):
    """build_rover with the model: the station turned so its arm faces +X (the camera's side), open, its cover beside
    it; the arm sets PrOP-M down, it walks off on its skis, its tether paying out. Glitch: its cranks turn but it sits
    stuck. Failure: it stops."""
    ground_scene()
    s = station(common.collection("m2s"))
    keyed(s, 0, Matrix.Rotation(-craft_models.M2_ARM_PHI, 4, "Z"))
    craft_models.mars2_cover_settle()
    step = craft_models._m2_gait(1.0)[0]
    for f in range(n + 1):
        t = f / FPS
        arm = (t - RV_SET[0]) / (RV_SET[1] - RV_SET[0])
        d = RV_SPEED * max(0.0, t - RV_WALK)
        turns = None
        if variant != "success" and t > RV_FORK:
            d = RV_SPEED * (RV_FORK - RV_WALK)
            if variant == "glitch":
                turns = RV_SPEED * (t - RV_WALK) / step       # (the cranks turn on, in place)
        craft_models.mars2_surface(shell=1.0, petals=1.0, antennas=1.0, arm=arm, walk_d=d, turns=turns, frame=f)
    c0, a0 = Vector((2.6, -3.6, 1.0)), Vector((1.1, 0, 0.3))
    cam = style_tests.camera(location=tuple(c0), target=tuple(a0), lens=35)
    cam.data.clip_start, cam.data.clip_end = 0.02, 3000.0
    for f in range(n + 1):
        t = f / FPS
        cam_keys(cam, f, c0 + Vector((0.02, 0.03, 0.0)) * t, a0 + Vector((0.03, 0, 0)) * t)
    rs.blur(0.2)


def build_rover(variant, n):
    if M2_MODEL:
        return build_rover_model(variant, n)
    ground_scene()
    s = station(common.collection("m2s"))
    keyed(s, 0, Matrix())
    mars2.set_petals(1.0)
    mars2.set_antennas(1.0)
    rv = mars2.rover()
    bpy.context.view_layer.update()
    r0 = rs.unparent(rv)
    tether_mat = common.material("tether", (0.1, 0.1, 0.1), roughness=0.6)
    tb = bmesh.new()
    common.beam((0, 0, 0), (1, 0, 0), 0.008, tb)
    tether = common.mesh_object("tether", tb, common.collection("tether"), tether_mat)
    start = r0.translation.copy()
    ground = Vector((1.5, 0.0, 0.02))
    x = 0.0
    for f in range(n + 1):
        t = f / FPS
        u = smooth((t - RV_SET[0]) / (RV_SET[1] - RV_SET[0]))
        arc = start.lerp(ground, u) + Vector((0, 0, 0.35 * math.sin(math.pi * u)))
        step = 0.0
        if t > RV_WALK:
            moving = variant == "success" or t < RV_FORK
            stepping = variant != "failure" or t < RV_FORK
            phase = (t - RV_WALK) * 1.2
            if moving:
                x += 0.12 / FPS * (0.5 + 0.5 * math.sin(2 * math.pi * phase))
            if stepping:
                step = 0.025 * abs(math.sin(2 * math.pi * phase))       # it hitches itself along on its skis
        at = arc + Vector((x, 0, step))
        keyed(rv, f, Matrix.Translation(at) @ r0.to_3x3().to_4x4())
        anchor = Vector((0.6, 0.0, 0.55))
        d = at + Vector((-0.12, 0, 0.05)) - anchor
        tether.matrix_world = Matrix.Translation(anchor) @ Vector((1, 0, 0)).rotation_difference(d.normalized()).to_matrix().to_4x4() \
            @ Matrix.Diagonal((d.length, 1, 1, 1))
        tether.keyframe_insert("location", frame=f)
        tether.keyframe_insert("rotation_euler", frame=f)
        tether.keyframe_insert("scale", frame=f)
    c0, a0 = Vector((2.6, -3.6, 1.0)), Vector((1.1, 0, 0.3))
    cam = style_tests.camera(location=tuple(c0), target=tuple(a0), lens=35)
    cam.data.clip_start, cam.data.clip_end = 0.02, 3000.0
    for f in range(n + 1):
        t = f / FPS
        cam_keys(cam, f, c0 + Vector((0.02, 0.03, 0.0)) * t, a0 + Vector((0.03, 0, 0)) * t)
    rs.blur(0.2)


DS_LOOK = ((14.0, -23.0, -1.5), (0.0, 0.0, 7.5))     # the model's descent: from below, the module and its big main chute
DS_SHED = 4.0               # (the model) the aeroshell let go under the open main chute: the station shows (every variant)


def build_descent(variant, n):
    """planets.build_cloud_descent with the capsule; with the model, the aeroshell falls away at DS_SHED (Mars 3's order:
    the main chute open, then the cone separated), so the descent ends on the landing's stack: the station, the ring of
    soft-landing motors over it, the chute (user, 2026-12-07)."""
    planets.build_cloud_descent(variant, n, capsule_down, chute=2.4, size=1.2, flip=True, world="mars", fork=2.7,
                                draw_chute=not M2_MODEL, look=DS_LOOK if M2_MODEL else None)
    if not M2_MODEL:
        return
    import space_fx
    sc = bpy.context.scene
    fs = int(round(DS_SHED * FPS))
    sh = bpy.data.objects["m2c-model-M2_Aeroshell"]
    carried = []                                   # the cone on the module up to the shed (it sways with it)
    for f in range(fs + 1):
        sc.frame_set(f)
        carried.append(sh.matrix_world.copy())
    sc.frame_set(fs - 1)
    prev = bpy.data.objects["m2c"].matrix_world.translation.copy()
    sc.frame_set(fs)
    v = (bpy.data.objects["m2c"].matrix_world.translation - prev) * FPS     # the module's own way (the failure's drop)
    m0 = rs.unparent(sh)                           # from the shed on its own: falling away in the world, not the module's
    axis = Vector((0.6, 1.0, 0.0)).normalized()
    loc0 = m0.translation.copy()
    for f in range(n + 1):
        if f <= fs:
            keyed(sh, f, carried[f])
            continue
        w = (f - fs) / FPS
        at = loc0 + v * w + Vector((0.15 * w, 0, -(0.4 * w + 2.2 * w * w)))
        keyed(sh, f, Matrix.Translation(at) @ m0.to_3x3().to_4x4() @ Matrix.Rotation(math.radians(28) * w * w, 4, axis))
    # (the model's own station shows from the shed: absorber down under the container, its straps on, as the landing
    # starts; the model turned it over, 2026-12-07)
    sc.frame_set(fs)
    space_fx.gas(common.collection("puffs"), "shed", sh.matrix_world.translation.copy(), fs, n, count=6, reach=0.8, size=0.2)
    _cloth(n)


def _cloth(n, touch=None):
    """The model's main swapped for the cloth (user, 2026-12-14), its riser's foot on the model's riser eye, carried in
    the canopy's own frame (so it drifts off with it)."""
    import recovery
    if not recovery.REAL_CHUTE:
        return
    import real_chute
    sc = bpy.context.scene
    chute, eye = bpy.data.objects["m2c-model-M2_Chute_Main"], bpy.data.objects["m2c-model-M2_RiserEye"]
    sc.frame_set(0)
    local = chute.matrix_world.inverted() @ eye.matrix_world.translation
    real_chute.swap([chute], n, radius=5.0, foot=lambda f: chute.matrix_world @ local, touch=touch)


# Mars 2's and 3's landing with the model (Mars 3's order, Perminov's, design.md §1.1): the station under the
# parachute-instrument module (the model's ring) and the main chute; the module's soft-landing motors lit near the ground
# (LDM_FIRE), braking; the station let go a metre up (LDM_SEP, the drawn "deploy" cue), dropping onto its foam, the ring
# withdrawn up and away by its motors with the chute still on it. Glitch: the motors quit at the fork and light again
# to withdraw the ring, a hard landing. Failure: they sputter out, the release fires but the ring hangs on, the station
# hits and tips over.
LDM_FIRE, LDM_SEP, LDM_FORK = 1.3, 2.667, 2.3
LDM_DOWN = {"success": 3.2, "glitch": 2.85, "failure": 3.05}
LDM_V, LDM_SLOW, LDM_G = 4.0, 0.5, 3.7      # (m/s) under the chute, at the fork; (m/s2) the station's fall (drawn)
LDM_ROLL, LDM_PIVOT = 65.0, (0.0, 0.6, -0.02)  # the failure tipping over (degrees) about its shoulder: the station
                                               # on the ground, the ring held clear (measured, 2026-12-07)
LDM_RING_UP = 0.57          # the module's frame's origin over the station's foot: the model's seat (STATION_IN_DM, 2026-12-07)


def build_landing_model(variant, n):
    import exhaust
    import puffs
    import random
    rs.fresh()
    style_tests.render_settings(samples=24)
    style_tests.clear_lights()
    planets.mars_world()
    style_tests.sun(elevation=35, rotation=150, strength=3.2)
    launch_clip.VOLUME_RANGE = (0.2, 250.0)
    planets.mars_ground(common.collection("ground"))
    root = craft_models.mars2_dm(common.collection("m2c"), "m2c")
    sh = bpy.data.objects["m2c-model-M2_Aeroshell"]
    st_dm = bpy.data.objects["m2c-model-M2_Station"]
    for o in list(sh.children_recursive) + [sh] + list(st_dm.children_recursive) + [st_dm]:
        bpy.data.objects.remove(o, do_unlink=True)   # (the cone dropped in the descent; the module's station swapped for
    # the surface clip's, the same station upright at the model's seat, its foot at its origin: it moves on its own)
    straps = bpy.data.objects.get("m2c-model-M2_Straps")       # the ribbons over the station, cut at the release
    if straps is not None:
        for o in [straps] + list(straps.children_recursive):
            for f, h in ((0, False), (int(round(LDM_SEP * FPS)) - 1, False), (int(round(LDM_SEP * FPS)), True)):
                o.hide_render = h
                o.keyframe_insert("hide_render", frame=f)
    root.matrix_world = Matrix.Translation((0, 0, LDM_RING_UP)) @ Matrix.Rotation(math.pi, 4, "X")   # the chute up
    bpy.context.view_layer.update()
    station = station_root = craft_models.mars2_station(common.collection("m2s"), "m2s")   # (its foot at its origin)
    ring = bpy.data.objects["m2c-model-M2_Container"]
    chute = bpy.data.objects["m2c-model-M2_Chute_Main"]
    bottom = 0.0
    parts = {o: rs.unparent(o) for o in (chute, ring)}
    parts[station_root] = Matrix()
    excol = common.collection("exhaust")
    flames = []
    for k in (1, 2, 3):
        e = common.empty(f"soft{k}", excol, bpy.data.objects[f"m2c-model-M2_Exit_Soft_{k}"], (0, 0, 0))
        exhaust.flame(e, excol, nozzle_r=0.05, length=0.9, name=f"soft-flame{k}")
        flames.append(e)
    rest = -bottom - 0.01                            # the station's foot just in the ground (the surface clip's at 0)

    def v_success(t):                               # (m/s, down) the stack, then the station alone
        if t < LDM_FIRE:
            return LDM_V
        if t < LDM_FORK:
            return LDM_V + (LDM_SLOW - LDM_V) * smooth((t - LDM_FIRE) / (LDM_FORK - LDM_FIRE))
        if t < LDM_SEP:
            return LDM_SLOW
        return LDM_SLOW + LDM_G * (t - LDM_SEP)

    def travel(t0, t1, dt=1.0 / 600):
        s, t = 0.0, t0
        while t < t1:
            s += v_success(t) * dt
            t += dt
        return s

    down_s, down_v = LDM_DOWN["success"], LDM_DOWN[variant]
    z_fork = rest + travel(LDM_FORK, down_s)
    T = down_v - LDM_FORK
    acc = 2 * (z_fork - rest - LDM_SLOW * T) / (T * T)    # glitch, failure: from the fork, falling to land at down_v

    def z_station(t):
        if t >= down_v:
            return rest
        if variant == "success" or t < LDM_FORK:
            return rest + travel(t, down_s)
        w = t - LDM_FORK
        return z_fork - LDM_SLOW * w - 0.5 * acc * w * w

    pcol = common.collection("puffs")
    dust = puffs.material("puff-mdust", density=1.4, white=(0.62, 0.42, 0.28), dark=(0.25, 0.14, 0.08), noise_scale=2.0)
    rnd = random.Random(31)
    z_sep = z_station(LDM_SEP)
    for f in range(n + 1):
        t = f / FPS
        sway = math.radians(4) * math.sin(2 * math.pi * 0.4 * t) * (1 - smooth((t - LDM_FIRE) / 0.8))
        st = Matrix.Translation((0, 0, z_station(t))) @ Matrix.Rotation(sway, 4, "X")
        if t >= down_v:
            b = t - down_v
            if variant == "glitch":
                st = Matrix.Translation((0, 0, rest + 0.22 * math.exp(-b * 3.0) * abs(math.sin(b * 7.0)))) \
                    @ Matrix.Rotation(math.radians(9) * math.exp(-b * 1.5) * math.sin(b * 5.0), 4, "X")
            elif variant == "failure":                       # tipped over onto its side
                piv = Vector(LDM_PIVOT)
                st = Matrix.Translation((0, 0, rest)) @ Matrix.Translation(piv) \
                    @ Matrix.Rotation(math.radians(-LDM_ROLL) * smooth(b / 0.7), 4, "X") @ Matrix.Translation(-piv)
        keyed(station, f, st @ parts[station])
        # the ring: with the station until LDM_SEP, then withdrawn up and off by its motors, the chute on it (failure:
        # it hangs on, the chute drifting off once down)
        if t < LDM_SEP or variant == "failure":
            rm = st
            cm = st if variant != "failure" or t < down_v else \
                Matrix.Translation((1.5 * (t - down_v), 0.5 * (t - down_v), rest)) \
                @ Matrix.Rotation(math.radians(20) * smooth((t - down_v) / 1.5), 4, "Y")
        else:
            w = t - LDM_SEP
            up = Vector((1.4 * w * w, 0.3 * w * w, z_sep + 0.3 * w + 1.6 * w * w))
            rm = Matrix.Translation(up) @ Matrix.Rotation(math.radians(35) * smooth(w / 1.0), 4, "Y")
            cm = Matrix.Translation(up) @ Matrix.Rotation(math.radians(10) * smooth(w / 1.0), 4, "Y")
        keyed(ring, f, rm @ parts[ring])
        keyed(chute, f, cm @ parts[chute])
        if variant == "success":
            on = t >= LDM_FIRE
        elif variant == "glitch":
            on = LDM_FIRE <= t < LDM_FORK or t >= LDM_SEP
        else:
            on = LDM_FIRE <= t < LDM_FORK + 0.35 and (t < LDM_FORK or rnd.random() > 0.4)
        lit = LDM_SEP if variant == "glitch" and t >= LDM_SEP else LDM_FIRE
        k = min(1.0, (t - lit) / 0.08) * (1.0 + 0.06 * math.sin(f * 3.1)) if on else 0.0
        for e in flames:
            rs.key_flame(e, f, k, 1.0)
        zr = rm.translation.z
        if on and zr < 4.0 and f % 2 == 0:                    # the motors' blast raising the dust
            s = (4.0 - zr) / 4.0
            c = Vector((rm.translation.x, rm.translation.y, 0.1))
            for j in range(3):
                a = rnd.uniform(0, 2 * math.pi)
                d = Vector((math.cos(a), math.sin(a), 0.08))
                puffs.emit(pcol, dust, f"blast-{f:03d}-{j}", f, range(f, n + 1),
                           lambda age, d=d, s=s, c=c: c + d * (5.0 * s * age),
                           lambda age: 0.25 + 0.7 * math.sqrt(min(age, 1.5) / 1.5),
                           lambda age, s=s: s * min(1.0, age / 0.05) * max(0.0, 0.45 * (1 - age / 1.6)))
    import space_fx
    fp = int(round(LDM_SEP * FPS))                    # the ribbons cut: a puff at the ring (in the failure, all that comes)
    bpy.context.scene.frame_set(fp)
    space_fx.gas(pcol, "release", ring.matrix_world.translation.copy(), fp, n, count=6, reach=0.6, size=0.15)
    fd = int(round(down_v * FPS))
    for j in range(14):                               # the station's foam meeting the ground
        a = rnd.uniform(0, 2 * math.pi)
        d = Vector((math.cos(a), math.sin(a), rnd.uniform(0.1, 0.4))).normalized()
        sp = rnd.uniform(0.6, 1.4) * (1.6 if variant != "success" else 1.0)
        puffs.emit(pcol, dust, f"touch-{j}", fd, range(fd, n + 1),
                   lambda age, d=d, sp=sp: Vector((0, 0, 0.1)) + d * sp * age,
                   lambda age: 0.15 + 0.4 * math.sqrt(min(age, 1.5) / 1.5),
                   lambda age: min(1.0, age / 0.05) * max(0.0, 0.5 * (1 - age / 2.0)))
    # the camera: from below and off, the chute over the stack (the descent's look), then down to the ground
    c0, a0 = Vector((11.0, -19.0, 1.5)), Vector((0.0, 0.0, 13.0))
    c1, a1 = Vector((4.4, -6.8, 1.3)), Vector((0.0, 0.0, 0.9))
    cam = style_tests.camera(location=tuple(c0), target=tuple(a0), lens=24)
    cam.data.clip_start, cam.data.clip_end = 0.05, 3000.0
    for f in range(n + 1):
        t = f / FPS
        u = smooth((t - 0.5) / 1.9)
        cam_keys(cam, f, c0.lerp(c1, u) + Vector((-0.06, 0.04, 0.0)) * t, a0.lerp(a1, u), 24.0 + 11.0 * u)
    rs.blur(0.2)
    _cloth(n, touch=(down_v, 0.0) if variant == "failure" else None)


LANDING = dict(down={"success": 3.2, "glitch": 2.8, "failure": 3.3}, lets={"success": 2.667, "glitch": 2.667, "failure": 2.667}, fork=2.3)

l15.CLIPS_OF.clear()
l15.CLIPS_OF.update({"ascent": "mars-2-ascent", "deploy": "mars-2-deployment", "tpi": "mars-2-tpi", "departure": "mars-2-earth-departure",
                     "transit": "mars-2-earth-mars-transit", "approach": "mars-2-mars-approach", "detach": "mars-2-lander-detachment",
                     "descent": "mars-2-mars-descent", "landing": "mars-2-mars-landing", "surface": "mars-2-mars-surface",
                     "rover": "mars-2-mars-rover", "orbit": "mars-2-mars-orbit"})
l15.BUILD.update({
    "departure": lambda v, n: planets.build_departure(v, n, folded, mars2.key_open, spin=0.0, view=1.4, opened=True),
    "transit": rs.build_coast, "approach": planets.build_mars_approach,
    "detach": lambda v, n: planets.build_separation(v, n, opened, "m2-cap", view=1.2),
    "descent": build_descent,
    "landing": build_landing_model if M2_MODEL else
    lambda v, n: planets.build_venus_landing(v, n, station, chute=1.6, size=0.8, rest=0.0, world="mars", **LANDING),
    "surface": build_surface, "rover": build_rover,
    "orbit": lambda v, n: planets.build_venus_orbit(v, n, bare, spin=0.0, planet="mars")})


def write_sidecars():
    l15.write_sidecars()


if __name__ == "__main__":
    if "--sidecars" in sys.argv:
        write_sidecars()
