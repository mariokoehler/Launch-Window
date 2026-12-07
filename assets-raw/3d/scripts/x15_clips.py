"""The X-15's flights (1959-68): `air-takeoff`, `air-cruise`, `air-drop` (the NB-52 carrying it), `rocket-climb`, `x15-peak`,
`x15-fast`, `x15-descent`, `runway-landing` (Rogers Dry Lake); three variants each, as frames, timed to the drawn sidecars
(kept as they are). Daylight. (shots/x-15.md)
- takeoff: the NB-52 rolling down the lakebed's runway, the X-15 under its right wing; it lifts off (1.5-2.0 s). Glitch:
  a long roll, off late (3.2 s). Failure: it brakes and stops (the flight scrubbed).
- cruise: high over the desert, the X-15 venting. Glitch: a burst of vapour and a wobble. Failure: the NB-52 banks away
  for home, the X-15 still on it.
- drop: let go (1.1 s), it falls clear and its engine lights. Glitch: let go late (2.1 s). Failure: it hangs on.
- climb: climbing steeply on its engine, the Earth curving below. Glitch: the engine runs rough. Failure: it quits, the
  nose sinks.
- peak: over the top in the black, its thrusters holding it. Glitch: it drifts and the thrusters fight it. Failure: it
  tumbles.
- fast: flat out, its nose and leading edges glowing. Glitch: a hot spot on the lower fin. Failure: the engine quits
  early, the glow fading.
- descent: coming down nose high; the lower fin dropped (3.6 s). Glitch: it oscillates, the fin late. Failure: it breaks
  up (2.93 s).
- landing: gliding in onto the lakebed, the skids, then the nose wheel. Glitch: a hard landing, a bounce. Failure: the
  nose gear gives, it slews and rolls over.
`LW_PLANE=e154` flies the OKB-MiG E-154 (e154.py) from a Tu-95 over a steppe airfield instead (`e154-takeoff` ... `e154-fast`;
its descent's late event its gear coming down, not a fin dropped). (shots/mig-e-154.md)

    blender -b --python assets-raw/3d/scripts/x15_<which>.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/x15_clips.py -- --sidecars
"""
import json
import math
import os
import random
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402
import edwards  # noqa: E402
import steppe_terrain  # noqa: E402
import exhaust  # noqa: E402
import launch_clip  # noqa: E402
import planets  # noqa: E402
import puffs  # noqa: E402
import ranger_space as rs  # noqa: E402
import space_fx  # noqa: E402
import style_tests  # noqa: E402
import vostok_flight  # noqa: E402
import x15  # noqa: E402

FPS = 30
PLANE = os.environ.get("LW_PLANE", "x15")       # "e154": the OKB-MiG E-154 from its Tu-95 over the steppe (e154.py)
if PLANE == "e154":
    import e154  # noqa: E402
    ROCKETPLANE, CARRIER, GROUND = e154.e154, e154.tu95, "steppe"
else:
    ROCKETPLANE, CARRIER, GROUND = x15.x15, x15.b52, "lakebed"
import craft_models  # noqa: E402
X15_MODEL = PLANE == "x15" and craft_models.X15_ON     # the user's X-15 and NB-52 (`LW_X15_MODEL=` for ours)
E154_MODEL = PLANE == "e154" and craft_models.E154_ON  # the user's E-154 and Tu-95K (`LW_E154_MODEL=` for ours)
if X15_MODEL:
    ROCKETPLANE, CARRIER = craft_models.x15, craft_models.b52
if E154_MODEL:
    ROCKETPLANE, CARRIER = craft_models.e154, craft_models.tu95
smooth = launch_clip.smooth
keyed, cam_keys, key_flame, unparent = rs.keyed, rs.cam_keys, rs.key_flame, rs.unparent


def pitch(a):
    """Nose up by `a` radians (+X forward, +Z up)."""
    return Matrix.Rotation(-a, 4, "Y")


def ground_scene(runway="lakebed"):
    """The ground: the X-15's Edwards (`runway` "concrete": the main runway, the NB-52's take-off; the lakebed's painted
    one for the landing), or the E-154's steppe airfield."""
    rs.fresh()
    style_tests.look_clean()
    o = bpy.data.objects.get("lox-vent")
    if o:
        bpy.data.objects.remove(o, do_unlink=True)
    launch_clip.VOLUME_RANGE = (5.0, 3000.0)
    if GROUND == "steppe" and steppe_terrain.MODEL:              # the user's steppe (2026-12-07) with the airfield's runway
        steppe_terrain.build()                                    # (the takeoff rolls from -320 m, the landing to +175 m)
        steppe_terrain.airfield(common.collection("edwards"), 500.0, y0=edwards.RUNWAY_Y)
    else:
        edwards.build(common.collection("edwards"), kind=GROUND, runway=runway)


def sky_scene():
    """High over the desert (13 km): the clean look's sky, the desert floor far below."""
    rs.fresh()
    style_tests.look_clean()
    o = bpy.data.objects.get("lox-vent")
    if o:
        bpy.data.objects.remove(o, do_unlink=True)
    launch_clip.VOLUME_RANGE = (5.0, 60000.0)
    floor = edwards.build(common.collection("edwards"), size=4.0e6, kind=GROUND)     # out past the horizon (the cameras see 5,000 km)
    for x in [floor] + [b for b in bpy.data.objects if b.name.startswith("runway")]:
        x.location.z -= 13000.0
    bpy.data.objects["hills"].hide_render = True                    # (from 13 km they'd stand as a ring on the horizon)
    floor.data.materials[0].node_tree.nodes["Noise Texture"].inputs["Scale"].default_value = 0.00002


HS_VEIL = 0.2               # (30-90 km, user 2026-12-07) the air's blue veil over the ground, thicker than from orbit (0.08)
HS_BAND = (0.55, 0.72, 1.0)  # the sky's colour along the horizon, seen from inside the air
HS_ZENITH = (0.006, 0.016, 0.05)


def high_scene(alt, over=(35.0, -117.9)):
    """Inside the upper air (30-90 km): the Earth (earth.build) with a thicker blue veil, and the sky the camera sees
    blue along the horizon and dark overhead (`air_sky`), instead of orbit's black (the orbit look's glowing shell is
    drawn for a camera outside it and shows nothing from inside: the Earth read as a brown plain under black)."""
    rs.fresh()
    launch_clip.VOLUME_RANGE = (0.5, 300.0)
    veil = os.environ.get("LW_EARTH_VEIL")
    os.environ["LW_EARTH_VEIL"] = str(HS_VEIL)
    try:
        out = rs.space(alt, over)
    finally:
        if veil is None:
            os.environ.pop("LW_EARTH_VEIL", None)
        else:
            os.environ["LW_EARTH_VEIL"] = veil
    air_sky(alt)
    return out


def air_sky(alt):
    """The camera's sky from `alt` metres up: a pale blue band hugging the horizon (it lies below level, by the dip
    acos(R / (R + alt))), fading upward over a few degrees into a dark blue that thins to black with height. Only the
    camera's rays: what the surfaces see stays earth.sky's (the Earth below them)."""
    import earth
    world = bpy.context.scene.world
    nt = world.node_tree
    mix = next(nd for nd in nt.nodes if nd.type == "MIX_SHADER")
    thin = math.exp(-max(0.0, alt - 3.0e4) / 1.4e4)            # the air's thickness above the camera, 1 at 30 km
    dip = math.sin(math.acos(earth.R / (earth.R + alt)))
    geo = nt.nodes.new("ShaderNodeNewGeometry")                  # (the incoming vector points back at the camera)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Incoming"], sep.inputs[0])
    up = nt.nodes.new("ShaderNodeMath")                          # the ray's height over the horizon: -incoming.z + dip
    up.operation = "MULTIPLY_ADD"
    nt.links.new(sep.outputs["Z"], up.inputs[0])
    up.inputs[1].default_value = -1.0
    up.inputs[2].default_value = dip
    over = nt.nodes.new("ShaderNodeMath")
    over.operation = "MAXIMUM"
    nt.links.new(up.outputs[0], over.inputs[0])
    over.inputs[1].default_value = 0.0
    width = 0.03 + 0.045 * thin                                  # the band's height (sine), wider in thicker air
    k = nt.nodes.new("ShaderNodeMath")
    k.operation = "DIVIDE"
    nt.links.new(over.outputs[0], k.inputs[0])
    k.inputs[1].default_value = -width
    band = nt.nodes.new("ShaderNodeMath")
    band.operation = "EXPONENT"
    nt.links.new(k.outputs[0], band.inputs[0])
    col = nt.nodes.new("ShaderNodeMix")
    col.data_type = "RGBA"
    nt.links.new(band.outputs[0], col.inputs["Factor"])
    z = 0.2 + 0.8 * thin
    col.inputs[6].default_value = (HS_ZENITH[0] * z, HS_ZENITH[1] * z, HS_ZENITH[2] * z, 1)
    col.inputs[7].default_value = (*HS_BAND, 1)
    bg = nt.nodes.new("ShaderNodeBackground")
    nt.links.new(col.outputs[2], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 0.7 + 0.7 * thin
    nt.links.new(bg.outputs[0], mix.inputs[2])                   # (the camera's rays: in place of black space)


def carrier(col, gear_down=True):
    b = CARRIER(col)
    if X15_MODEL and not gear_down:                    # (the models' carriers fly with their gear up)
        craft_models.b52_gear(1.0)
    if E154_MODEL and not gear_down:
        craft_models.tu95_gear(1.0)
    x = ROCKETPLANE(col, bpy.data.objects["b52-pylon"])
    x.location = (0, 0, -1.0 if PLANE == "x15" else -0.7)
    bpy.data.objects["x15-gear"].hide_render = True
    for c in bpy.data.objects["x15-gear"].children_recursive:
        c.hide_render = True
    return b, x


def lone(col, gear=False):
    x = ROCKETPLANE(col)
    if X15_MODEL and gear:
        craft_models.x15_landed()
    if E154_MODEL and gear:
        craft_models.e154_gear(1.0)
    if not gear:
        for c in [bpy.data.objects["x15-gear"]] + list(bpy.data.objects["x15-gear"].children_recursive):
            c.hide_render = True
    return x


def x15_flame(col, length=9.0):
    """The rocket's flame (the E-154's four: the first returned, the others keyed with it by `key_rocket`)."""
    e = common.empty("x15-exit", col, bpy.data.objects["x15-nozzle"], (0, 0, 0))
    exhaust.flame(e, col, nozzle_r=0.45 if PLANE == "x15" else 0.26, length=length if PLANE == "x15" else length * 0.7, name="x15-flame")
    if PLANE == "e154":
        _EXTRA.clear()
        for k in range(1, 4):
            ek = common.empty(f"x15-exit{k}", col, bpy.data.objects[f"x15-nozzle{k}"], (0, 0, 0))
            exhaust.flame(ek, col, nozzle_r=0.26, length=length * 0.7, name=f"x15-flame{k}")
            _EXTRA.append(ek)
    return e


_EXTRA = []


def key_rocket(e, f, k, width=1.0):
    key_flame(e, f, k, width)
    for ek in _EXTRA:
        key_flame(ek, f, k, width)


def smoke_mat():
    return puffs.material("puff-jsmoke", density=1.2, white=(0.35, 0.33, 0.3), dark=(0.12, 0.11, 0.1), noise_scale=1.0)


def engine_smoke(pcol, mat, root, f, n, rnd, strength=1.0):
    """The NB-52's J57s' dark trails: a puff from each pod's tail now and then, left behind in the air."""
    for o in bpy.data.objects:
        if o.name.startswith("b52-engine") and rnd.random() < 0.25 * strength:
            at = (o.matrix_world @ Vector((-2.8, 0, 0))).to_3d()
            puffs.emit(pcol, mat, f"js-{o.name}-{f:03d}", f, range(f, min(n, f + 45) + 1),
                       lambda age, at=at: at + Vector((0, 0, 0.3 * age)),
                       lambda age: 0.4 + 1.8 * math.sqrt(min(age, 1.5) / 1.5),
                       lambda age: min(1.0, age / 0.1) * max(0.0, 0.35 * (1 - age / 1.5)))


# --- takeoff ------------------------------------------------------------------------------------------

TK_ROT, TK_LATE, TK_BRAKE = (1.5, 2.0), 3.2, 1.6
# the rotation, about the rearmost wheels (local x, z; measured on the models, 2026-12-07): the NB-52 lifts off nearly
# level (its wing is set at 6 degrees), its tail 10.9 degrees from the ground about its rear trucks; the Tu-95K's limit
# is 9.3 degrees about its bogies. Turning 7 degrees about the NB-52's middle (14 m ahead of its rear trucks) struck its
# tail 1.4 m into the runway.
TK_NOSE, TK_PIVOT, TK_TURN = ((3.0, (-14.26, -2.9), 1.2) if X15_MODEL else (6.0, (0.42, -2.9), 0.9) if E154_MODEL
                              else (7.0, (0.0, 0.0), 0.5))


def build_takeoff(variant, n):
    ground_scene("concrete")
    b, x = carrier(common.collection("b52"))
    pcol = common.collection("puffs")
    sm = smoke_mat()
    rnd = random.Random(52)
    pv = Vector((TK_PIVOT[0], 0.0, TK_PIVOT[1]))
    z0 = 2.9
    pos, v = -320.0, 30.0
    cam_x = None
    for f in range(n + 1):
        t = f / FPS
        a = 25.0
        if variant == "failure" and t > TK_BRAKE:
            a = -22.0 * smooth((t - TK_BRAKE) / 0.4)
        v = max(0.0, v + a / FPS) if f else v
        pos += v / FPS if f else 0.0
        lift_at = TK_ROT[0] if variant == "success" else TK_LATE - 0.5
        nose, z = 0.0, z0
        if variant != "failure" and t > lift_at:
            u = t - lift_at
            nose = math.radians(TK_NOSE) * smooth(u / TK_TURN)
            z = z0 + 4.0 * max(0.0, u - 0.4) ** 2
        keyed(b, f, Matrix.Translation((pos, edwards.RUNWAY_Y, z)) @ Matrix.Translation(pv) @ pitch(nose) @ Matrix.Translation(-pv))
        if v > 1.0 and f % 2 == 0:
            engine_smoke(pcol, sm, b, f, n, rnd, strength=min(1.0, a / 25.0) if a > 0 else 0.2)
        cam_x = pos if cam_x is None else cam_x + (pos - cam_x) * 0.25
        cam_keys(cam_obj(), f, Vector((cam_x - 40.0, -120.0, 8.0)), Vector((cam_x + 5.0, 0.0, 6.0 + 0.4 * (z - z0))))
    rs.blur(0.25)


_CAM = {}


def cam_obj(lens=35):
    c = _CAM.get("cam")
    if c is None or c.name not in bpy.data.objects:
        c = style_tests.camera(location=(0, -100, 10), target=(0, 0, 0), lens=lens)
        c.data.clip_start, c.data.clip_end = 0.5, 5.0e6
        _CAM["cam"] = c
    return c


# --- cruise and drop ----------------------------------------------------------------------------------

CR_FORK = 2.3
CR_LOOK = (((-38.0, -58.0, -8.0), (-1.5, -5.0, -0.5)) if X15_MODEL else ((-20.0, -30.0, -6.5), (-0.5, 0.0, -1.6)) if E154_MODEL
           else ((-42.0, -48.0, 12.0), (0.0, -3.0, 0.0)))   # (the model's X-15 rides
                                                                  # tight under the wing: seen from below)


def build_cruise(variant, n):
    _CAM.clear()
    sky_scene()
    b, x = carrier(common.collection("b52"), gear_down=False)
    pcol = common.collection("puffs")
    vap = puffs.material("puff-vapour", density=1.6, noise_scale=1.8)
    rnd = random.Random(8)
    for f in range(n + 1):
        t = f / FPS
        bob = 0.3 * math.sin(2 * math.pi * 0.25 * t)
        bank = 0.0
        wob = 0.0
        if variant == "failure" and t > CR_FORK:
            bank = math.radians(22) * smooth((t - CR_FORK) / 1.5)
        if variant == "glitch" and t > CR_FORK:
            wob = math.radians(2.5) * math.sin(2 * math.pi * 1.5 * (t - CR_FORK)) * (1 - smooth((t - 4.0) / 1.0))                 * smooth((t - CR_FORK) / 0.25)                # (eased in: begun at full roll rate, its wingtips jerked)
        turn = Vector((0, -12.0 * max(0.0, t - CR_FORK) ** 2, 0)) if variant == "failure" else Vector()
        keyed(b, f, Matrix.Translation(Vector((0, 0, bob)) + turn) @ Matrix.Rotation(-bank, 4, "X") @ Matrix.Rotation(wob, 4, "X"))
        venting = f % 3 == 0 and (t < CR_FORK or variant != "glitch" or t > CR_FORK + 0.8)
        burst = variant == "glitch" and CR_FORK <= t < CR_FORK + 0.8 and f % 1 == 0
        if venting or burst:
            bpy.context.scene.frame_set(f)
            at = (x.matrix_world @ Vector((-1.0, 0.4, 0.5))).to_3d()
            s = 2.5 if burst else 1.0
            puffs.emit(pcol, vap, f"vent-{f:03d}", f, range(f, n + 1),
                       lambda age, at=at: at + Vector((-25.0 * age, 0.3 * age, -0.4 * age)),
                       lambda age, s=s: (0.2 + 0.8 * math.sqrt(min(age, 1.0))) * s,
                       lambda age, s=s: min(1.0, age / 0.05) * max(0.0, min(0.8, 0.35 * s) * (1 - age / 1.2)))
    cam = cam_obj()
    for f in range(n + 1):
        t = f / FPS
        cam_keys(cam, f, Vector(CR_LOOK[0]) + Vector((0.3, 0.2, 0.0)) * t, Vector(CR_LOOK[1]))
    rs.blur(0.15)


DR_LET, DR_LATE, DR_LIGHT = 1.1, 2.1, 0.9
# the glitch (user, 2026-12-07: the call-out blames the engine): after the late release the engine coughs, catching and
# dying a few times with a puff each, before it burns steadily (DR_STEADY after the release); (start, end, strength)
DR_COUGHS = ((0.45, 0.62, 0.55), (0.74, 0.8, 0.35), (0.92, 1.12, 0.8), (1.22, 1.3, 0.45))
DR_STEADY = 1.45


def build_drop(variant, n):
    _CAM.clear()
    sky_scene()
    b, x = carrier(common.collection("b52"), gear_down=False)
    bpy.context.view_layer.update()
    x0 = unparent(x)
    excol = common.collection("exhaust")
    e = x15_flame(excol)
    let = None if variant == "failure" else (DR_LATE if variant == "glitch" else DR_LET)
    pcol = common.collection("puffs")
    for f in range(n + 1):
        t = f / FPS
        keyed(b, f, Matrix())
        if let is None or t < let:
            keyed(x, f, x0)
            key_rocket(e, f, 0.0, 1.0)
            continue
        w = t - let
        light = DR_STEADY if variant == "glitch" else DR_LIGHT      # (the glitch: the push only once it burns steadily)
        lit = w > light
        fall = 0.5 * 9.0 * min(w, light + 0.6) ** 2 - (6.0 * max(0.0, w - light) ** 2 if lit else 0.0)
        ahead = 18.0 * max(0.0, w - light) ** 2
        nose = math.radians(-4) * smooth(w / 0.6) + (math.radians(14) * smooth((w - light) / 1.2) if lit else 0.0)
        keyed(x, f, Matrix.Translation((ahead, 0, -fall)) @ x0 @ pitch(nose))
        k = (min(1.0, (w - light) / 0.15) * (1 + 0.05 * math.sin(f * 3.1))) if lit else 0.0
        if variant == "glitch" and not lit:
            for c0, c1, s in DR_COUGHS:                               # a cough: up fast, ragged, out
                if c0 <= w < c1:
                    k = s * min(1.0, (w - c0) / 0.04) * min(1.0, (c1 - w) / 0.03) * (0.75 + 0.25 * math.sin(f * 5.7))
        key_rocket(e, f, k, 1.0)
    if let is not None:
        space_fx.gas(pcol, "let", (x0 @ Vector((0, 0, 0.8))).to_3d(), int(round(let * FPS)), n, count=5, reach=0.5, size=0.3)
    if variant == "glitch":                                          # each cough dies in a puff at the nozzle
        noz = bpy.data.objects["x15-nozzle"]
        for j, (c0, c1, s) in enumerate(DR_COUGHS):
            fc = int(round((let + c1) * FPS))
            bpy.context.scene.frame_set(fc)
            at = noz.matrix_world.translation.copy()
            back = (noz.matrix_world.to_3x3() @ Vector((-1.0, 0.0, 0.0))).normalized()
            space_fx.gas(pcol, f"cough{j}", at, fc, n, count=6, reach=2.5 * s + 1.0, size=0.6, along=back, seed=11 + j,
                         opacity=0.45)
    cam = cam_obj()
    for f in range(n + 1):
        t = f / FPS
        cam_keys(cam, f, Vector((-30.0, -38.0, -6.0)) + Vector((0.5, 0.0, -0.6)) * t, Vector((2.0, -4.0, -3.0 - 0.8 * t)))
    rs.blur(0.15)


# --- up high ------------------------------------------------------------------------------------------

CL_ROUGH = 2.7


def build_climb(variant, n):
    _CAM.clear()
    high_scene(3.0e4)
    x = lone(common.collection("x15"))
    excol = common.collection("exhaust")
    e = x15_flame(excol, 11.0)
    rnd = random.Random(15)
    climb = math.radians(40)
    for f in range(n + 1):
        t = f / FPS
        nose = climb
        if variant == "failure" and t > CL_ROUGH:
            nose = climb - math.radians(18) * smooth((t - CL_ROUGH) / 2.5)
        keyed(x, f, Matrix.Translation((0, 0, 0)) @ pitch(nose))
        k = 1.0 + 0.05 * math.sin(f * 3.1)
        if variant == "glitch" and t > CL_ROUGH:
            k *= 0.4 + 0.6 * rnd.random()
        if variant == "failure" and t > CL_ROUGH:
            k *= max(0.0, 1 - (t - CL_ROUGH) / 0.3)
        key_rocket(e, f, k, 1.2)
    cam = cam_obj(lens=32)
    for f in range(n + 1):
        t = f / FPS
        cam_keys(cam, f, Vector((6.0, -26.0, 6.0)) + Vector((-0.4, 0.2, 0.0)) * t, Vector((-1.0, 0, 1.0)))
    rs.blur(0.15)


PK_PUFF, PK_FORK = 1.2, 2.5


def build_peak(variant, n):
    _CAM.clear()
    high_scene(9.0e4)
    x = lone(common.collection("x15"))
    pcol = common.collection("puffs")
    rot = 0.0
    for f in range(n + 1):
        t = f / FPS
        nose = math.radians(30) - math.radians(28) * smooth(t / 6.0)              # over the top
        drift = 0.0
        if variant == "glitch" and t > PK_FORK:
            drift = math.radians(12) * math.sin(2 * math.pi * 0.8 * (t - PK_FORK)) * (1 - smooth((t - 4.2) / 1.2))                 * smooth((t - PK_FORK) / 0.2)                 # (eased in: begun at full yaw rate, its tail jerked)
        if variant == "failure" and t > PK_FORK:
            rot += math.radians(70) * smooth((t - PK_FORK) / 1.0) / FPS
        keyed(x, f, pitch(nose) @ Matrix.Rotation(drift, 4, "Z") @ Matrix.Rotation(rot, 4, Vector((0.3, 0.6, 1)).normalized()))
    puffs_at = [PK_PUFF] + ([3.8] if variant == "success" else [2.5, 2.7, 2.9, 3.1])
    for k, tp in enumerate(puffs_at):
        side = 1 if k % 2 == 0 else -1
        vostok_flight.jets(pcol, f"rcs{k}", Vector((6.0, side * 0.5, 0.0)), int(round(tp * FPS)), n, Vector((0, side, 0)), 31 + k)
    cam = cam_obj(lens=32)
    for f in range(n + 1):
        t = f / FPS
        cam_keys(cam, f, Vector((10.0, -24.0, 5.0)) + Vector((-0.5, 0.3, 0.0)) * t, Vector((0.0, 0, 0.0)))
    rs.blur(0.15)


FS_HOT, FS_OUT = 2.3, 2.4


def build_fast(variant, n):
    _CAM.clear()
    high_scene(3.0e4)
    x = lone(common.collection("x15"))
    excol = common.collection("exhaust")
    e = x15_flame(excol, 12.0)
    mat, glow = planets._sheath_material()
    nose = common.mesh_object("sheath", x15._body([(0.0, 7.9), (0.3, 6.8), (0.62, 5.0), (0.66, 4.0)], 32), excol, mat, x, smooth_angle=60)
    hot_mat = common.material("hot-spot", (1.0, 0.5, 0.2), Emission_Color=(1.0, 0.45, 0.1, 1.0), Emission_Strength=0.0)
    hot = common.mesh_object("hot-spot", common.box((0.6, 0.32, 0.5), (-5.6, 0.0, -1.3)) if not E154_MODEL
                             else common.box((0.7, 0.12, 0.3), (-4.0, 0.0, -0.6)), excol, hot_mat, x)   # (the model's ventral fin)
    em = next(nd for nd in hot_mat.node_tree.nodes if nd.type == "BSDF_PRINCIPLED").inputs["Emission Strength"]
    for f in range(n + 1):
        t = f / FPS
        keyed(x, f, pitch(math.radians(3)))
        on = not (variant == "failure" and t > FS_OUT)
        key_rocket(e, f, (1.0 + 0.05 * math.sin(f * 3.1)) if on else 0.0, 1.2)
        g = smooth((t - 0.433) / 1.0)
        if variant == "failure" and t > FS_OUT:
            g *= 1 - smooth((t - FS_OUT) / 2.0)
        glow.default_value = 2.5 * g
        glow.keyframe_insert("default_value", frame=f)
        em.default_value = 6.0 * smooth((t - FS_HOT) / 0.8) if variant == "glitch" else 0.0
        em.id_data.keyframe_insert(em.path_from_id("default_value"), frame=f)
    cam = cam_obj(lens=32)
    for f in range(n + 1):
        t = f / FPS
        cam_keys(cam, f, Vector((8.0, -22.0, -3.0)) + Vector((-0.6, 0.2, 0.0)) * t, Vector((-0.5, 0, 0.0)))
    rs.blur(0.15)


DS_FIN = {"success": 3.633, "glitch": 4.033, "failure": None}       # the X-15's lower fin dropped; the E-154's gear down
if PLANE == "e154":
    DS_FIN = {"success": 3.6, "glitch": 4.0, "failure": None}
DS_OSC, DS_BREAK = 2.2, 2.933
# The attitude (user, 2026-12-07; design.md 1.1): the pilots held a constant angle of attack (15-26 degrees, DS_AOA) down a
# steep path (about 38 degrees on one flight), pulling out at about 5 g into level flight near 80,000 ft. So the nose sat
# below the horizon at first and rose as the path flattened: the attitude is the path's angle plus the angle of attack.
DS_AOA = math.radians(22)
DS_PATH = (math.radians(-34), math.radians(-18))     # the flight path's angle over the clip: steep, flattening (pulling out)
DS_AIR = (0.45, 1.0)                                 # the airflow's strength over the clip (the air thickening)


def build_descent(variant, n):
    _CAM.clear()
    high_scene(5.0e4)
    x = lone(common.collection("x15"), gear=PLANE == "e154")
    excol = common.collection("exhaust")
    pcol = common.collection("puffs")
    fin = bpy.data.objects["x15-ventral"]
    bpy.context.view_layer.update()
    if PLANE == "e154":                                            # its gear extends (the drawn "deploy" cue)
        gear = bpy.data.objects["x15-gear"]
        tf = DS_FIN[variant]
        for f in range(n + 1):
            u = smooth((f / FPS - tf) / 0.6) if tf is not None else 0.0
            if E154_MODEL:                                     # (the model's gear swings down on its hinges)
                craft_models.e154_gear(u, frame=f)
                continue
            gear.scale = (1, 1, max(0.01, u))
            gear.keyframe_insert("scale", frame=f)
    for f in range(n + 1):
        t = f / FPS
        osc = 0.0
        if variant == "glitch" and t > DS_OSC:
            osc = math.radians(9) * math.sin(2 * math.pi * 1.2 * (t - DS_OSC)) * (1 - smooth((t - 4.0) / 1.2))
        if variant == "failure" and t > DS_OSC:
            osc = math.radians(6 + 20 * smooth((t - DS_OSC) / 0.7)) * math.sin(2 * math.pi * 1.6 * (t - DS_OSC))
        path = DS_PATH[0] + (DS_PATH[1] - DS_PATH[0]) * smooth(t / (n / FPS))
        keyed(x, f, Matrix.Translation((0, 0, -2.0 * t)) @ pitch(path + DS_AOA + osc))
    tf = DS_FIN[variant]
    if tf is not None and PLANE == "x15":
        bpy.context.scene.frame_set(0)                     # (its place on the X-15 at the first frame, as _fin_rel reads it:
        f0 = unparent(fin)                                 # taken at the clip's end, it rode 12 m off the plane)
        pts = [c.matrix_local @ Vector(v) for c in fin.children if c.type == "MESH" for v in c.bound_box]
        cen = Vector([(min(p[i] for p in pts) + max(p[i] for p in pts)) / 2 for i in range(3)])   # (it tumbles about itself,
                                                                                    # not about the plane's middle 5 m ahead)
        for f in range(n + 1):
            t = f / FPS
            bpy.context.scene.frame_set(f)
            if t < tf:
                keyed(fin, f, x.matrix_world @ _fin_rel(x, f0))
            else:
                w = t - tf
                keyed(fin, f, Matrix.Translation((-14.0 * w * w, 0, -2.0 * w - 5.0 * w * w)) @ _fin_at(x, f0, tf)   # (from the drop:
                                                                                    # the plane's sink since it, not since 0)
                      @ Matrix.Translation(cen) @ Matrix.Rotation(math.radians(80) * w, 4, "Y") @ Matrix.Translation(-cen))
    import airflow                                        # the air streaming past, from ahead and below (no plasma)
    socks, _made, _shells = airflow.build(x, DS_AOA, n)
    if variant == "failure":
        parts = [o for o in x.children_recursive if o.type == "MESH" and not o.name.startswith(("x15-gear", "air-"))]
        space_fx.break_apart({o.name: [o] for o in parts}, Vector((0, 0, -2.0 * DS_BREAK)), int(round(DS_BREAK * FPS)), n, excol, pcol,
                             speed=(2.0, 6.0), flash=0.6)
    for f in range(n + 1):
        t = f / FPS
        a = DS_AIR[0] + (DS_AIR[1] - DS_AIR[0]) * smooth(t / (n / FPS))
        if variant == "failure":
            a *= 1 - smooth((t - DS_BREAK) / 0.3)
        airflow.key(socks, f, a)
    cam = cam_obj(lens=32)
    for f in range(n + 1):
        t = f / FPS
        cam_keys(cam, f, Vector((6.0, -24.0, 3.0)) + Vector((-0.3, 0.2, -2.0 * t)), Vector((-1.0, 0, -2.0 * t)))
    rs.blur(0.15)


_REL = {}


def _fin_rel(x, f0):
    """The fin's place on the X-15 (taken once, at the clip's first frame)."""
    if "fin" not in _REL:
        _REL["fin"] = x.matrix_world.inverted() @ f0
    return _REL["fin"]


def _fin_at(x, f0, tf):
    sc = bpy.context.scene
    keep = sc.frame_current
    sc.frame_set(int(round(tf * FPS)))
    m = x.matrix_world @ _fin_rel(x, f0)
    sc.frame_set(keep)
    return m


# --- landing ------------------------------------------------------------------------------------------

LD_SKIDS, LD_NOSE, LD_HARD = 2.1, 2.6, 2.6


def build_landing(variant, n):
    _CAM.clear()
    _REL.clear()
    ground_scene()
    x = lone(common.collection("x15"), gear=True)
    if PLANE == "x15":
        for c in [bpy.data.objects["x15-ventral"]] + list(bpy.data.objects["x15-ventral"].children_recursive):
            c.hide_render = True                                  # dropped before the landing
    pcol = common.collection("puffs")
    dust = puffs.material("puff-ldust", density=1.6, white=(0.7, 0.66, 0.58), dark=(0.35, 0.32, 0.28), noise_scale=1.5)
    rnd = random.Random(15)
    z_rest = 1.07 if PLANE == "x15" else 1.58                      # (its skids' bottom; the E-154's wheels')
    v0 = 90.0
    pos = -200.0
    skids = LD_SKIDS                                  # every variant touches at 2.1 s (the fork); the glitch bounces
    for f in range(n + 1):
        t = f / FPS
        v = v0 if t < skids else max(0.0, v0 - 22.0 * (t - skids))
        pos += v / FPS if f else 0.0
        if t < skids:
            z = z_rest + 14.0 * (1 - t / skids) ** 2
            nose = math.radians(8) * smooth(t / skids)
        else:
            b = t - skids
            z = z_rest
            nose = math.radians(8) * (1 - smooth((t - skids) / 0.5)) if t < LD_NOSE + 0.2 else 0.0
            if variant == "glitch":
                if t < LD_HARD:
                    z = z_rest + 1.6 * math.sin(math.pi * b / (LD_HARD - skids))          # up off the clay, down hard at 2.6 s
                else:
                    c = t - LD_HARD
                    z = z_rest + 0.4 * math.exp(-c * 3.0) * abs(math.sin(c * 6.0))
                nose = math.radians(8) * math.exp(-b * 1.2)
        att = pitch(nose)
        if variant == "failure" and t > LD_NOSE:
            w = t - LD_NOSE
            att = Matrix.Rotation(math.radians(70) * smooth((w - 0.4) / 1.6), 4, "X") @ Matrix.Rotation(math.radians(25) * smooth(w / 1.2), 4, "Z") \
                @ pitch(math.radians(-5) * smooth(w / 0.3))
        keyed(x, f, Matrix.Translation((pos, edwards.RUNWAY_Y, z)) @ att)
        if t >= skids and v > 5.0 and f % 2 == 0:
            for side in (1, -1):
                at = Vector((pos - 5.6 + rnd.uniform(-1, 1), side * 0.9 + rnd.uniform(-1, 1), 0.1))   # (drawn once a puff)
                puffs.emit(pcol, dust, f"skid-{f:03d}-{side}", f, range(f, n + 1),
                           lambda age, at=at: at + Vector((0, 0, 1.2 * age)),
                           lambda age: 0.4 + 1.6 * math.sqrt(min(age, 1.5) / 1.5),
                           lambda age: min(1.0, age / 0.05) * max(0.0, 0.5 * (1 - age / 1.8)))
    cam = cam_obj(lens=30)
    track = None
    sc = bpy.context.scene
    for f in range(n + 1):
        sc.frame_set(f)
        px = x.matrix_world.translation.x
        track = px if track is None else track + (px - track) * 0.3
        cam_keys(cam, f, Vector((track - 25.0, -55.0, 5.0)), Vector((track + 6.0, 0.0, 2.0)))
    rs.blur(0.25)


CLIPS = {"takeoff": "air-takeoff", "cruise": "air-cruise", "drop": "air-drop", "climb": "rocket-climb", "peak": "x15-peak",
         "fast": "x15-fast", "descent": "x15-descent", "landing": "runway-landing"}
if PLANE == "e154":
    CLIPS = {k: f"e154-{k}" for k in CLIPS}
BUILD = {"takeoff": build_takeoff, "cruise": build_cruise, "drop": build_drop, "climb": build_climb, "peak": build_peak,
         "fast": build_fast, "descent": build_descent, "landing": build_landing}


def write_sidecars():
    rs.CLIPS.mkdir(parents=True, exist_ok=True)
    for clip in CLIPS.values():
        for v in ("success", "glitch", "failure"):
            p = rs.CLIPS / f"{clip}-{v}.json"
            p.write_text(json.dumps(rs.drawn(clip, v), indent=1) + "\n", encoding="utf-8")
            print("wrote", p)


def main(which):
    clip = CLIPS[which]
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    variant = argv[0] if argv else "success"
    sc = bpy.context.scene
    sc.render.fps = FPS
    n = int(round(rs.D(clip)[variant] * FPS))
    sc.frame_start, sc.frame_end = 0, n
    _CAM.clear()
    _REL.clear()
    BUILD[which](variant, n)
    sc.frame_start, sc.frame_end = 0, n
    sc.camera = cam_obj()
    if "--still" in argv:
        t = float(argv[argv.index("--still") + 1])
        launch_clip.render_still(variant, t, launch_clip.FRAMES.parent / "previews" / clip / f"{variant}-{t:.2f}.png")
    else:
        nums = [int(a) for a in argv[1:3] if a.lstrip("-").isdigit()]
        launch_clip.render_frames(variant, *(nums + [None, None])[:2], clip=clip)


if __name__ == "__main__":
    if "--sidecars" in sys.argv:
        write_sidecars()
