"""Biosatellite in orbit and coming home: `biosatellite-earth-orbit`, `-advanced-experiments-earth-orbit`,
`-deorbit-burn`, `-reentry`, `-descent-and-splashdown`, three variants each, as frames.

    blender -b --python assets-raw/3d/scripts/biosat_<orbit|advanced|deorbit|reentry|descent>.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/biosat_return.py -- --sidecars

(shots/biosatellite.md)
- Earth orbit: the spacecraft over the sunlit Earth; cut to a tracking station (Explorer's stands in).
  Glitch: the station loses it and hunts. Failure: the orbit decays: a glow, a streak.
- Advanced experiments: `advanced_clip.py`'s sunrise over the night side with Biosatellite.
- De-orbit burn: springs push the re-entry vehicle off the adapter; its jets pitch it nose-down; the
  retro-rocket on its heat shield fires, a short hard burn, and it falls away behind; the spent motor
  is thrown off. Glitch: it wobbles through the burn. Failure (Biosatellite 1's): the retro-rocket
  never fires; it waits, and drifts on in orbit. With the user's model (biosat.MODEL) the stack flies
  end for end: the adapter ahead, the vehicle's base towards it, so the A-45 in the thrust cone on its
  base fires forward past the adapter (the press kit's order); the burnt-out cone is thrown off its base.
- Re-entry: heat shield first into the upper air, a glow building to a sheath, a trail; it fades,
  the clouds come up. Glitch: it oscillates, the glow spilling up its side. Failure: the oscillation
  grows, it goes sideways and breaks up.
- Descent: high over the Pacific under the drogue, then the main; an aircraft trailing its catch
  rig sweeps in and snatches the canopy (Biosatellite 2's mid-air recovery), the capsule hauled away
  behind it. Glitch: the main fills late, the aircraft misses its pass; cut, low over the sea: the
  capsule splashes down and floats. Failure: the main never fills; cut: it hits the sea and sinks.
"""
import json
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Quaternion, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import advanced_clip  # noqa: E402
import biosat  # noqa: E402
import common  # noqa: E402
import earth  # noqa: E402
import earth_orbit_clip  # noqa: E402
import exhaust  # noqa: E402
import launch_clip  # noqa: E402
import puffs  # noqa: E402
import recovery  # noqa: E402
import space_fx  # noqa: E402
import style_tests  # noqa: E402

FPS = 30
CLIPS = earth_orbit_clip.CLIPS
P = "biosatellite"
SUN = Vector((0.35, -0.45, 0.82))


def smooth(x):
    return launch_clip.smooth(x)


def fresh():
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)


def space(altitude, over, clouds=0.7):
    globe = earth.build(common.collection("orbit"), SUN, altitude=altitude, clouds=clouds, over=over)
    style_tests.render_settings(samples=24)
    bpy.context.scene.view_settings.exposure = -0.3
    return globe, bpy.data.objects["earth-atmosphere"]


def earth_turn(globe, air, n, rate):
    bpy.context.view_layer.update()          # the globe's matrix is stale until then (it read as the origin)
    base_g, base_a = globe.matrix_world.copy(), air.matrix_world.copy()
    centre = globe.matrix_world.translation.copy()
    for f in range(n + 1):
        tr = Matrix.Translation(centre) @ Matrix.Rotation(-rate * f / FPS, 4, "Y") @ Matrix.Translation(-centre)
        for o, b in ((globe, base_g), (air, base_a)):
            o.matrix_world = tr @ b
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("rotation_euler", frame=f)


def keyed_spin(obj, n, rate=math.radians(14), axis=Vector((0.3, 0.2, 1.0)), about=None):
    """Turns `obj` about `axis` through the world's origin, or through the point `about`."""
    base = obj.matrix_world.copy()
    obj.rotation_mode = "QUATERNION"
    c = Vector((0, 0, 0)) if about is None else Vector(about)
    for f in range(n + 1):
        obj.matrix_world = Matrix.Translation(c) @ Matrix.Rotation(rate * f / FPS, 4, axis.normalized()) @ Matrix.Translation(-c) @ base
        obj.keyframe_insert("location", frame=f)
        obj.keyframe_insert("rotation_quaternion", frame=f)


# --- earth orbit ---------------------------------------------------------------------------------

def build_orbit(variant, n, shot):
    fresh()
    if shot == "station":
        launch_clip.VOLUME_RANGE = (5.0, 6000.0)
        return earth_orbit_clip.build_station(variant, n)
    launch_clip.VOLUME_RANGE = (0.3, 120.0)
    low = variant == "failure"
    cam = style_tests.camera(location=(2.2, -4.2, 1.0), target=(0.0, 0, 0.2), lens=30)
    globe, air = space(1.3e5 if low else 3.0e5, (12.0, -45.0))
    earth_turn(globe, air, n, math.radians(0.065) * (14.0 if low else 9.0))
    root, rv = biosat.build(common.collection("sat"))
    root.matrix_world = Matrix.Translation((0, 0, -0.9)) @ Matrix.Rotation(math.radians(90), 4, "Y") @ Matrix.Translation((0, 0, -1.0))
    keyed_spin(root, n)
    if low:         # (the model's whips are its adapter's mesh: they stay)
        earth_orbit_clip.heating(root, [] if biosat.MODEL else [bpy.data.objects[f"biosat-whip{k}"] for k in range(4)], n)
    for f in range(n + 1):
        t = f / FPS
        a = math.radians(-62 + 9 * t)
        cam.location = Vector((4.6 * math.cos(a), 4.6 * math.sin(a), 0.5 + 0.06 * t))
        # on the craft (it sat half out of frame at the bottom, aimed 1.5 m above it: user, 2026-11-29)
        cam.rotation_euler = (Vector((0.1, 0, -0.6)) - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
    bpy.context.scene.render.use_motion_blur = True
    bpy.context.scene.render.motion_blur_shutter = 0.3
    return cam


# --- advanced experiments -------------------------------------------------------------------------

ADV_DURATION = {"success": 6.4, "glitch": 7.2, "failure": 6.8}
ADV_REVEAL = {"success": 2.6, "glitch": 3.6, "failure": 3.6}


def build_advanced(variant, n):
    fresh()
    launch_clip.VOLUME_RANGE = (0.3, 120.0)
    advanced_clip.DURATION = ADV_DURATION
    explorer = advanced_clip.build(variant)
    for o in [explorer] + list(explorer.children_recursive):
        bpy.data.objects.remove(o, do_unlink=True)
    root, rv = biosat.build(common.collection("sat"))
    turn = Matrix.Rotation(math.radians(255), 4, "Z") if biosat.MODEL else Matrix()     # (the model's: its heat shield
    root.matrix_world = Matrix.Translation((2.4, 0.6, 0.1)) @ turn @ Matrix.Rotation(math.radians(90), 4, "Y")  # towards
    # the camera, turning broadside about its own middle; end on, its adapter's dark base read as a hole)
    keyed_spin(root, n, rate=math.radians(10), about=(root.matrix_world @ Vector((0, 0, 1.0))) if biosat.MODEL else None)
    return bpy.context.scene.camera


def adv_sidecar(variant):
    return dict(advanced_clip.sidecar(variant), duration=ADV_DURATION[variant], revealAt=ADV_REVEAL[variant])


# --- de-orbit burn -------------------------------------------------------------------------------

DO_DURATION = {"success": 7.6, "glitch": 7.6, "failure": 7.6}
DO_REVEAL = {"success": 3.8, "glitch": 4.2, "failure": 4.2}
SEP, TURN, FIRE, BURN, DROP = 0.3, (0.8, 2.6), 3.3, 1.4, 5.0     # FIRE: the variants part


def build_deorbit(variant, n):
    fresh()
    launch_clip.VOLUME_RANGE = (0.3, 120.0)
    cam = style_tests.camera(location=(1.0, -5.0, 1.0), target=(0.2, 0, 0), lens=32)
    globe, air = space(2.9e5, (22.0, -150.0))
    earth_turn(globe, air, n, math.radians(0.065) * 6)
    root, rv = biosat.build(common.collection("sat"))
    exit_z, forward = biosat.RETRO_EXIT
    flip = 1 if forward else -1         # +1: the heat shield (and its retro) ahead along +X; -1: the vehicle's base ahead
    root.matrix_world = Matrix.Rotation(math.radians(90) * flip, 4, "Y") @ Matrix.Translation((0, 0, -biosat.ADAPTER[1]))
    bpy.context.view_layer.update()
    rv0 = rv.matrix_world.copy()
    rv.parent = None
    rv.matrix_world = rv0
    rv.rotation_mode = root.rotation_mode = "QUATERNION"
    r0 = root.matrix_world.copy()
    excol = common.collection("exhaust")
    pcol = common.collection("puffs")
    retro = bpy.data.objects["biosat-retro"]
    ex = common.empty("retro-exit", excol, retro, (0, 0, exit_z - retro.location.z))
    if forward:
        ex.rotation_euler = (math.radians(180), 0, 0)   # the flame out ahead of the shield (the motor faces forward)
    exhaust.flame(ex, excol, nozzle_r=0.09, length=2.4, name="retro-flame")
    fired = variant != "failure"
    for f in range(n + 1):
        t = f / FPS
        k = 0.0
        if fired and FIRE <= t < FIRE + BURN:
            k = min(1.0, (t - FIRE) / 0.08) * (1 + 0.08 * math.sin(f * 3.1))
        ex.scale = (1.6, 1.6, max(k, 0.001))
        ex.keyframe_insert("scale", frame=f)
        for c in ex.children:
            c.hide_render = k < 0.01
            c.keyframe_insert("hide_render", frame=f)
    pitch_axis = Vector((0, 1, 0))
    for f in range(n + 1):
        t = f / FPS
        u = max(0.0, t - SEP)
        root.matrix_world = Matrix.Translation((-0.25 * u * flip, 0.55 * u, 0.3 * u)) @ r0     # the adapter, left behind,
        # drifts aside and up out of the capsule's way (after the burn the capsule falls back past it)
        root.keyframe_insert("location", frame=f)
        root.keyframe_insert("rotation_quaternion", frame=f)
        pitch = math.radians(15) * smooth((t - TURN[0]) / (TURN[1] - TURN[0]))      # its retro attitude: the
        # (the model's, end for end: the flame forward and a little down, under the adapter drifting up and aside)
        # motor's thrust forward and a little up, slowing it and pushing it down (35 degrees looked odd: user)
        wob = 0.0
        if variant == "glitch" and t > FIRE:
            wob = math.radians(9) * math.sin(2 * math.pi * 1.6 * (t - FIRE)) * min(1.0, (t - FIRE) / 0.4) * math.exp(-max(0.0, t - FIRE - BURN) / 0.8)
        # the burn slows it: in this frame it falls back and down
        b = 0.0 if not fired or t < FIRE else (min(t, FIRE + BURN) - FIRE)
        dv = 0.5 * 6.0 * b * b + (6.0 * BURN * max(0.0, t - FIRE - BURN) if fired and t > FIRE + BURN else 0.0)
        pos = Vector((0.12 * u * flip - dv * 0.95, 0, -dv * 0.3))
        att = Quaternion(pitch_axis, pitch + wob).to_matrix().to_4x4()
        c = rv0.translation
        rv.matrix_world = Matrix.Translation(pos) @ Matrix.Translation(c) @ att @ Matrix.Translation(-c) @ rv0
        rv.keyframe_insert("location", frame=f)
        rv.keyframe_insert("rotation_quaternion", frame=f)
    # the spent motor thrown off
    if fired:
        # released at DROP: it keeps the capsule's speed, a spring adds a little ahead, and it tumbles about
        # its own middle, drifting away in a straight line (it circled the capsule as its child: user)
        sc = bpy.context.scene
        local = retro.matrix_parent_inverse @ retro.matrix_basis      # (not matrix_local: Blender works that out from
        retro.parent = None                                           # the world matrices, stale here: the retro sat 30 m off)
        retro.rotation_mode = "QUATERNION"
        fd = int(round(DROP * FPS))
        sc.frame_set(fd)
        m_drop = rv.matrix_world @ local
        sc.frame_set(fd + 1)
        v = ((rv.matrix_world @ local).translation - m_drop.translation) * FPS + m_drop.to_3x3() @ Vector((0, 0, 0.7 * flip))
        mid = Vector((0, 0, 0.25 * flip))
        tumble = Vector((1.0, 0.3, 0.0)).normalized()
        for f in range(n + 1):
            if f < fd:
                sc.frame_set(f)
                m = rv.matrix_world @ local
            else:
                u = (f - fd) / FPS
                m = Matrix.Translation(v * u) @ m_drop @ Matrix.Translation(mid) \
                    @ Matrix.Rotation(math.radians(90) * u, 4, tumble) @ Matrix.Translation(-mid)
            retro.matrix_world = m
            retro.keyframe_insert("location", frame=f)
            retro.keyframe_insert("rotation_quaternion", frame=f)
    space_fx.gas(pcol, "sep", Vector((0.0, 0, 0)), int(round(SEP * FPS)), n, count=8, reach=1.0, size=0.25)
    for tt, seed in ((TURN[0], 11), (TURN[1] - 0.2, 12)):
        space_fx.gas(pcol, f"jet{seed}", Vector((0.2, 0.4, 0.0)), int(round(tt * FPS)), n, count=4, reach=0.8, size=0.15,
                     along=Vector((0, 1, 0.3)), seed=seed, opacity=0.4)
    if variant == "failure":
        space_fx.gas(pcol, "igniter", Vector((1.0, 0, -0.5)) if forward else Vector((0.4, 0, 0.1)), int(round(FIRE * FPS)), n,
                     count=3, reach=0.4, size=0.1, seed=13, opacity=0.25)
    for f in range(n + 1):
        t = f / FPS
        bpy.context.scene.frame_set(f)
        target = rv.matrix_world.translation
        aim = Vector((0.2, 0, 0)).lerp(target, smooth((t - FIRE) / 1.0))
        cam.location = Vector((1.0, -5.0, 0.2)).lerp(Vector((-2.0, -9.0, 0.4)), smooth((t - FIRE) / 2.5))
        aim = aim + Vector((0, 0, 0.25))
        cam.rotation_euler = (aim - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
    bpy.context.scene.render.use_motion_blur = True
    bpy.context.scene.render.motion_blur_shutter = 0.3
    return cam


def deorbit_sidecar(variant):
    cues = [dict(at=SEP, sound="rcs-puff"), dict(at=TURN[1] - 0.2, sound="rcs-puff")]
    cues.append(dict(at=FIRE, sound="rocket-roar", loop=True, until=FIRE + BURN, fade=0.2) if variant != "failure"
                else dict(at=FIRE, sound="hold-click"))
    cues.append(dict(at=DO_REVEAL[variant] + 0.05, sound={"success": "radio-retro-good", "glitch": "radio-retro-glitch",
                                                         "failure": "radio-burn-failed"}[variant]))
    cues.sort(key=lambda c: c["at"])
    return dict(duration=DO_DURATION[variant], revealAt=DO_REVEAL[variant], cues=cues)


# --- re-entry ------------------------------------------------------------------------------------

RE_DURATION = {"success": 6.4, "glitch": 6.4, "failure": 6.4}
RE_REVEAL = {"success": 4.0, "glitch": 4.4, "failure": 3.4}
GLOW = (0.8, 2.2, 3.4, 4.6)       # starts, peak from, peak to, gone
OSC = (2.9, 4.3)          # the variants part at its start
BREAK_RE = 3.433
FRONT = 0.95              # how far ahead of the vehicle's origin its leading face is (the plasma's start)
SHEATH = None             # another vehicle's glowing shell: a function (col, rv, material) -> object


def _sheath(col, rv):
    """A glowing shell over the heat shield: the shock layer's light (emission, keyed)."""
    mat = bpy.data.materials.get("sheath") or bpy.data.materials.new("sheath")
    mat.use_nodes = True
    try:
        mat.surface_render_method = "BLENDED"
    except (AttributeError, TypeError):
        pass
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (1.0, 0.33, 0.06, 1)
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.4
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    nt.links.new(lw.outputs["Facing"], mul.inputs[0])
    strength = nt.nodes.new("ShaderNodeValue")
    strength.name = "sheath_strength"
    strength.outputs[0].default_value = 0.0
    nt.links.new(strength.outputs[0], mul.inputs[1])
    nt.links.new(mul.outputs[0], em.inputs["Strength"])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    add = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(tr.outputs[0], add.inputs[0])
    nt.links.new(em.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], out.inputs["Surface"])
    top = biosat.RV_LEN
    if SHEATH is not None:
        SHEATH(col, rv, mat)
    else:
        dome = common.lathe([(0.56, top - 0.3), (0.6, top - 0.1), (0.45, top + 0.08), (0.2, top + 0.16), (0.0, top + 0.18)], 32)
        common.mesh_object("sheath", dome, col, mat, rv, smooth_angle=60)
    return strength.outputs[0]


def build_reentry(variant, n):
    fresh()
    launch_clip.VOLUME_RANGE = (0.3, 150.0)
    cam = style_tests.camera(location=(2.6, -5.5, 0.4), target=(0.0, 0, 0.0), lens=32)
    globe, air = space(9.0e4, (18.0, -160.0), clouds=0.8)
    earth_turn(globe, air, n, math.radians(0.065) * 4)
    root, rv = biosat.build(common.collection("sat"))
    for o in list(bpy.data.objects):
        if o.name.startswith("biosat-adapter") or o.name.startswith("biosat-whip") or o.name.startswith("biosat-retro"):
            bpy.data.objects.remove(o, do_unlink=True)
    rv.parent = None
    # heat shield forward and down into the air: +Z of the vehicle along its way (+X, 25 deg down)
    way = Vector((math.cos(math.radians(-25)), 0, math.sin(math.radians(-25))))
    base = Vector((0, 0, 1)).rotation_difference(way).to_matrix().to_4x4() @ Matrix.Translation((0, 0, -0.5))
    rv.rotation_mode = "QUATERNION"
    pcol = common.collection("puffs")
    excol = common.collection("exhaust")
    sheath = _sheath(excol, rv)
    plasma = puffs.material("puff-plasma", density=3.0, white=(0.9, 0.5, 0.25), dark=(0.2, 0.1, 0.06),
                            heat=10.0, heat_color=(1.0, 0.45, 0.12))
    light = bpy.data.lights.new("plasma-light", "POINT")
    light.color = (1.0, 0.5, 0.2)
    lo = bpy.data.objects.new("plasma-light", light)
    excol.objects.link(lo)
    rnd = random.Random(12)
    fb = int(round(BREAK_RE * FPS))
    for f in range(n + 1):
        t = f / FPS
        g = smooth((t - GLOW[0]) / (GLOW[1] - GLOW[0])) * (1 - smooth((t - GLOW[2]) / (GLOW[3] - GLOW[2])))
        osc = 0.0
        if variant in ("glitch", "failure") and t > OSC[0]:
            amp = math.radians(14) * smooth((t - OSC[0]) / 0.4)
            if variant == "glitch":
                amp *= 1 - smooth((t - (OSC[1] - 0.5)) / 0.5)
            else:
                amp = math.radians(14 + 50 * smooth((t - 3.05) / 0.35))
            osc = amp * math.sin(2 * math.pi * 1.8 * (t - OSC[0]))
        att = Quaternion(Vector((0, 1, 0)), osc).to_matrix().to_4x4()
        rv.matrix_world = att @ base
        rv.keyframe_insert("location", frame=f)
        rv.keyframe_insert("rotation_quaternion", frame=f)
        sheath.default_value = 3.0 * g * (0.85 + 0.3 * rnd.random()) if (variant != "failure" or f < fb) else 0.0
        sheath.keyframe_insert("default_value", frame=f)
        lo.location = way * 0.9
        light.energy = 900 * g if (variant != "failure" or f < fb) else 0.0
        light.keyframe_insert("energy", frame=f)
        if g < 0.05 or (variant == "failure" and f >= fb):
            continue
        for j in range(1 + int(3 * g)):
            side = Vector((0, rnd.uniform(-0.5, 0.5), rnd.uniform(-0.5, 0.5)))
            if osc:
                side += Vector((0, 0, 0.6 * math.sin(osc)))
            at = way * FRONT + side * 0.6 * FRONT
            puffs.emit(pcol, plasma, f"plasma-{f:03d}-{j}", f, range(f, n + 1),
                       lambda age, at=at: at - way * (12.0 * age),
                       lambda age, g=g: 0.08 + (0.18 + 0.3 * g) * math.sqrt(min(age, 0.5) / 0.5),
                       lambda age, g=g: min(1.0, age / 0.02) * max(0.0, (0.2 + 0.4 * g) * (1 - age / 0.5)),
                       None, lambda age, g=g: max(0.0, g * (1.0 - age / 0.45)))
    if variant == "failure":
        cap = bpy.data.objects.get("biosat-capsule-model")     # the model's vehicle is one mesh: cut in three across its
        if cap is not None:                                     # axis, so it comes apart (not there: Mercury's, Vostok's and
            import craft_models                                 # Soyuz's capsules, built in biosat.build's place)
            craft_models.split(cap, (0.28, 0.56), [f"biosat-capsule-model-{k}" for k in ("aft", "mid", "nose")])
        parts = [o for o in rv.children_recursive if o.type == "MESH" and o.name != "sheath"]
        groups = {o.name: [o] for o in parts}
        space_fx.break_apart(groups, Vector((0, 0, 0)), fb, n, excol, pcol, speed=(2.0, 5.0), flash=0.08)
    for f in range(n + 1):
        t = f / FPS
        cam.location = Vector((3.4, -7.5, -0.6)) + Vector((0.3, 0.2, 0.05)) * t + Vector((0.02, 0, 0.02)) * math.sin(f * 1.3) * smooth((t - 1.5) / 1.0)
        cam.rotation_euler = (Vector((0.0, 0, -0.7)) - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
    bpy.context.scene.render.use_motion_blur = True
    bpy.context.scene.render.motion_blur_shutter = 0.3
    return cam


def reentry_sidecar(variant):
    cues = [dict(at=0.4, sound="radio-blackout"), dict(at=GLOW[0], sound="reentry-plasma", loop=True,
                                                         until=GLOW[3] if variant != "failure" else BREAK_RE, fade=0.6)]
    if variant == "glitch":
        cues.append(dict(at=RE_REVEAL["glitch"] + 0.05, sound="radio-oscillations"))
    if variant == "failure":
        cues.append(dict(at=BREAK_RE, sound="explosion"))
        cues.append(dict(at=4.0, sound="radio-no-acquisition"))
    if variant == "success":
        cues.append(dict(at=RE_REVEAL["success"] + 0.05, sound="radio-entry-good"))
    cues.sort(key=lambda c: c["at"])
    return dict(duration=RE_DURATION[variant], revealAt=RE_REVEAL[variant], cues=cues)


# --- descent and recovery --------------------------------------------------------------------------

DS_DURATION = {"success": 6.6, "glitch": 6.6, "failure": 6.4}
DS_REVEAL = {"success": 2.4, "glitch": 3.4, "failure": 2.6}
DROGUE, MAIN, FILL_LATE, CATCH, MISS = 0.6, 1.9, 3.0, 4.0, 3.7     # MAIN: the variants part
LOW_CUT = {"glitch": 4.3, "failure": 3.1}
SPLASH = {"glitch": 4.9, "failure": 3.63}
HIGH_Z = 3000.0


def _speed(variant, t):
    if t < DROGUE:
        return 60.0
    if t < MAIN:
        return 35.0
    if variant == "success":
        return 7.0
    if variant == "glitch":
        return 30.0 if t < FILL_LATE else 9.0
    return 34.0


def _fall(variant, t, z0=HIGH_Z):
    z, step = z0, 1 / 120
    tt = 0.0
    while tt < t:
        z -= _speed(variant, tt) * step
        tt += step
    return z


def _chutes(col):
    drogue_root, drogue = recovery.parachute(col, "drogue", 1.2, colors=((0.95, 0.4, 0.08), (0.95, 0.95, 0.9)))
    main_root, main = recovery.parachute(col, "main", 5.5)
    return drogue_root, drogue, main_root, main


def build_descent(variant, n, shot):
    fresh()
    sc = bpy.context.scene
    launch_clip.VOLUME_RANGE = (1.0, 2000.0)
    col = common.collection("recovery")
    recovery.ocean(col)
    style_tests.look_clean()
    o = bpy.data.objects.get("lox-vent")
    if o:
        bpy.data.objects.remove(o, do_unlink=True)
    root, rv = biosat.build(common.collection("sat"))
    for o in list(bpy.data.objects):
        if o.name.startswith("biosat-adapter") or o.name.startswith("biosat-whip") or o.name.startswith("biosat-retro"):
            bpy.data.objects.remove(o, do_unlink=True)
    rv.parent = None
    rv.rotation_mode = "QUATERNION"
    drogue_root, drogue = recovery.parachute(col, "drogue", 1.2, colors=((0.95, 0.4, 0.08), (0.95, 0.95, 0.9)))
    main_root, main, sim = recovery.cloth_canopy(col, "main", 5.5)          # cloth (the rigid dome looked like a toy: user)
    cam = style_tests.camera(location=(14.0, -30.0, HIGH_Z + 2.0), target=(0, 0, HIGH_Z), lens=30)
    cam.data.clip_end = 40000
    plane = recovery.aircraft(col) if shot == "high" else None
    rnd = random.Random(3)
    fc = int(round(CATCH * FPS))
    caught_at = None
    for f in range(n + 1):
        t = f / FPS
        z = _fall(variant, t)
        if shot == "low":
            z = z - (_fall(variant, SPLASH[variant]) - 1.0)        # the sea at z = 0, the splash on time
        sway = math.radians(6) * math.sin(t * 2.2)
        pos = Vector((0.0, 0.0, max(z, -6.0) if shot == "low" else z))
        floating = shot == "low" and t >= SPLASH[variant]
        if floating:
            u = t - SPLASH[variant]
            if variant == "glitch":
                pos.z = -0.35 + 0.25 * math.sin(u * 3.0) * math.exp(-u * 0.6) + 0.06 * math.sin(u * 1.3)
            else:
                pos.z = -0.6 - 1.8 * u                       # it sinks
        att = Quaternion(Vector((1, 0, 0)), sway).to_matrix().to_4x4()
        # heat shield down: the vehicle's +Z (its shield) towards the sea
        m = Matrix.Translation(pos) @ att @ Matrix.Rotation(math.radians(180), 4, "X") @ Matrix.Translation((0, 0, -0.5))
        if shot == "high" and variant == "success" and f >= fc:
            if caught_at is None:
                caught_at = pos.copy()
            u = t - CATCH
            pos = caught_at + Vector((55.0 * u, 0, 8.0 * u * u + 3.0 * u))
            m = Matrix.Translation(pos) @ Matrix.Rotation(math.radians(60) * smooth(u / 0.6), 4, "Y") \
                @ Matrix.Rotation(math.radians(180), 4, "X") @ Matrix.Translation((0, 0, -0.5))
        rv.matrix_world = m
        rv.keyframe_insert("location", frame=f)
        rv.keyframe_insert("rotation_quaternion", frame=f)
        # the chutes: the drogue out and pulling, then the main; their roots on the capsule's back
        top = (m @ Vector((0, 0, -0.5))).to_3d()
        drogue_on = recovery.DROGUE and DROGUE <= t < MAIN + 0.3
        dk = smooth((t - DROGUE) / 0.3) * (1 - smooth((t - MAIN) / 0.3))
        drogue_root.location = top
        drogue.scale = (max(dk, 0.01),) * 2 + (1.0,)
        drogue_root.hide_render = not drogue_on
        for obj in [drogue_root] + list(drogue_root.children_recursive):
            obj.hide_render = not drogue_on
            obj.keyframe_insert("hide_render", frame=f)
        drogue_root.keyframe_insert("location", frame=f)
        drogue.keyframe_insert("scale", frame=f)
        # the main: streaming, then filling (late in the glitch, never in the failure)
        if t < MAIN:
            fill, length = 0.0, 0.0
        elif variant == "failure":
            fill, length = 0.12 + 0.04 * math.sin(f * 1.7), 1.0
        elif variant == "glitch" and t < FILL_LATE:
            fill, length = 0.18 + 0.25 * smooth((t - 2.0) / 0.8) + 0.05 * math.sin(f * 1.9), 1.0
        else:
            start = FILL_LATE if variant == "glitch" else MAIN + 0.15
            fill, length = 0.2 + 0.8 * smooth((t - start) / 0.6), 1.0
        main_on = length > 0 and not (floating and variant == "failure")
        if floating and variant == "glitch":
            fill = max(0.05, fill * (1 - smooth((t - SPLASH[variant]) / 1.2)))
        stretch = 1.0 + 0.8 * (1 - fill)
        if shot == "high" and variant == "success" and f >= fc:
            fill = max(0.05, 1 - smooth((t - CATCH) / 0.4))       # snagged and collapsing
        main_root.location = top
        hem = recovery.key_fill(sim, f, fill)                                   # the cloth opens as far as `fill`
        main.scale = (1.0, 1.0, 1.0)
        mtilt = Vector((0, 0, 1))
        if shot == "high" and variant == "success" and f >= fc:
            mtilt = Vector((-1.0, 0, 0.5)).normalized()
        main_root.rotation_euler = Vector((0, 0, 1)).rotation_difference(mtilt).to_euler()
        main_root.keyframe_insert("location", frame=f)
        main_root.keyframe_insert("rotation_euler", frame=f)
        main.keyframe_insert("scale", frame=f)
        lines = bpy.data.objects["main-lines"]                  # the rigging meets the canopy's hem as it fills or collapses
        lines.scale = (hem, hem, 1.0)
        lines.keyframe_insert("scale", frame=f)
        for obj in [main_root] + list(main_root.children_recursive):
            obj.hide_render = not main_on
            obj.keyframe_insert("hide_render", frame=f)
    if shot == "low" and variant != "failure":
        import real_chute
        real_chute.ground(sim, SPLASH[variant], 0.0)          # (the cloth lies down on the sea)
    if plane is not None:
        # the pass: the catch loop meets the canopy's top at CATCH (or passes beside it: the miss)
        bpy.context.scene.frame_set(fc)
        canopy_top = main_root.matrix_world @ Vector((0, 0, 1.3 * 5.5 + 2.6))
        rig = Vector((-23.0, 0.0, -7.0))
        offset = Vector((0, 0, 0)) if variant == "success" else Vector((0, 16.0, 4.0))
        when = CATCH if variant == "success" else MISS
        for f in range(n + 1):
            t = f / FPS
            plane.location = canopy_top - rig + offset + Vector((55.0 * (t - when), 0, (8.0 * (t - when) ** 2 + 3.0 * (t - when)) if t > when and variant == "success" else 0.0))
            plane.keyframe_insert("location", frame=f)
            vis = variant != "failure"
            plane.hide_render = not vis
            plane.keyframe_insert("hide_render", frame=f)
            for c in plane.children_recursive:
                c.hide_render = not vis
                c.keyframe_insert("hide_render", frame=f)
    if shot == "low":
        fs = int(round(SPLASH[variant] * FPS))
        spray = puffs.material("puff-spray", density=4.0, white=(0.95, 0.97, 1.0))
        big = 2.2 if variant == "failure" else 1.0
        for j in range(18):
            d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(0.6, 1.8))).normalized()
            puffs.emit(common.collection("puffs"), spray, f"splash-{j}", fs, range(fs, n + 1),
                       lambda age, d=d: Vector((0, 0, 0.2)) + d * (4.0 * big * (1 - math.exp(-age / 0.25))) + Vector((0, 0, -4.0 * age * age)),
                       lambda age: (0.4 + 1.2 * math.sqrt(min(age, 1.0))) * big,
                       lambda age: min(1.0, age / 0.03) * max(0.0, 0.8 * (1 - age / 1.4)))
    # cameras: high, beside the descent, following it; low, near the water
    for f in range(n + 1):
        t = f / FPS
        bpy.context.scene.frame_set(f)
        target = rv.matrix_world.translation.copy()
        if shot == "high":
            hold = target if not (variant == "success" and t > CATCH) else None
            # looking down past the horizon: the sea's edge (the far clip) stays out of the frame
            loc = Vector((14.0, -30.0, 0.0)) + Vector((0, 0, _fall(variant, min(t, CATCH if variant == "success" else t)) + 20.0))
            if hold is None:
                aim = target + Vector((-6.0, 0, 3.0))
            else:
                aim = target + Vector((0, 0, 3.0))
        else:
            loc = Vector((10.0, -26.0, 3.0))
            aim = Vector((0.0, 0.0, max(target.z, 0.0) * 0.6 + 2.0))
        cam.location = loc
        cam.rotation_euler = (aim - loc).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = 30.0
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        cam.data.keyframe_insert("lens", frame=f)
    recovery.preroll(n)                                                         # the cloth's cache, every frame
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.4
    return cam


def descent_sidecar(variant):
    cues = []
    if variant == "success":
        cues += [dict(at=DS_REVEAL["success"] + 0.05, sound="radio-main-good"), dict(at=CATCH, sound="decoupler"),
                 dict(at=CATCH + 0.5, sound="radio-recovery-good")]
    if variant == "glitch":
        cues += [dict(at=DS_REVEAL["glitch"] + 0.05, sound="radio-chute-partial"), dict(at=SPLASH["glitch"], sound="splash")]
    if variant == "failure":
        cues += [dict(at=DS_REVEAL["failure"] + 0.05, sound="radio-main-chute-failed"), dict(at=SPLASH["failure"], sound="splash"),
                 dict(at=SPLASH["failure"] + 1.2, sound="radio-capsule-sinking")]
    cues.sort(key=lambda c: c["at"])
    return dict(duration=DS_DURATION[variant], revealAt=DS_REVEAL[variant], cues=cues)


# --- entry ---------------------------------------------------------------------------------------

CLIP_OF = {"orbit": f"{P}-earth-orbit", "advanced": f"{P}-advanced-experiments-earth-orbit", "deorbit": f"{P}-deorbit-burn",
           "reentry": f"{P}-reentry", "descent": f"{P}-descent-and-splashdown"}


def durations(which):
    return {"orbit": earth_orbit_clip.DURATION, "advanced": ADV_DURATION, "deorbit": DO_DURATION, "reentry": RE_DURATION,
            "descent": DS_DURATION}[which]


def cuts(which, variant):
    """(shot, first frame) in order."""
    if which == "orbit":
        return [("orbit", 0), ("station", int(round(earth_orbit_clip.CUT[variant] * FPS)))]
    if which == "descent":
        return [("high", 0)] + ([("low", int(round(LOW_CUT[variant] * FPS)))] if variant in LOW_CUT else [])
    return [("one", 0)]


def build(which, variant, shot, n):
    if which == "orbit":
        return build_orbit(variant, n, shot)
    if which == "advanced":
        return build_advanced(variant, n)
    if which == "deorbit":
        return build_deorbit(variant, n)
    if which == "reentry":
        return build_reentry(variant, n)
    return build_descent(variant, n, shot)


def write_sidecars():
    CLIPS.mkdir(parents=True, exist_ok=True)
    for v in ("success", "glitch", "failure"):
        for which, d in (("orbit", earth_orbit_clip.sidecar(v)), ("advanced", adv_sidecar(v)), ("deorbit", deorbit_sidecar(v)),
                         ("reentry", reentry_sidecar(v)), ("descent", descent_sidecar(v))):
            p = CLIPS / f"{CLIP_OF[which]}-{v}.json"
            p.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8")
            print("wrote", p)


def main(which):
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    variant = argv[0] if argv else "success"
    sc = bpy.context.scene
    sc.render.fps = FPS
    n = int(round(durations(which)[variant] * FPS))
    clip = CLIP_OF[which]
    shots = cuts(which, variant)
    if "--still" in argv:
        t = float(argv[argv.index("--still") + 1])
        f = int(round(t * FPS))
        shot = [s for s, f0 in shots if f0 <= f][-1]
        sc.frame_start, sc.frame_end = 0, n
        build(which, variant, shot, n)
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
        build(which, variant, shot, n)
        sc.frame_start, sc.frame_end = 0, n
        launch_clip.render_frames(variant, lo, hi, clip=clip)


if __name__ == "__main__":
    if "--sidecars" in sys.argv:
        write_sidecars()
