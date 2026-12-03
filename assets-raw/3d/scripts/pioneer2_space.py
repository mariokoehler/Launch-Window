"""Pioneer 2 from the staging to lunar orbit (`pioneer-2-deployment`, `-tpi`, `-trans-lunar-coast`,
`-lunar-approach`, `-lunar-orbit`), three variants each, as frames, timed to the drawn clips' sidecars (kept as
they are). The Thor-Able: no parking orbit. (shots/pioneer-2.md, steps 5-9)
- deployment: the Able lights and pulls away from the Thor; the fairing opens. Glitch: the stages part late
  (2.3 s). Failure: they never part. With the user's Thor-Able model (`ABLE_MODEL`, delta.py): the camera opens close
  on the joint; the blast band's halves blown off (1.0 s), the Able lit while still on the Thor, its exhaust out of the
  vent gap the band covered (1.5 s), the stages part (as above), the fairing off after (1.2 s later); the failure only
  loses its band.
- TPI: the spinning third stage's burn, then the probe let go. Failure: it never lights (Pioneer 2's own
  end: the third stage didn't fire).
- coast, approach: Ranger's (ranger_space.py) with the Able probe, the cameras nearer (it's 0.76 m).
- lunar orbit: over the Moon, the probe spinning, the ground turning below. Glitch: it wobbles (safe
  mode) and settles. Failure: the spin goes to a tumble and it drifts into the Moon's shadow (data lost).

    blender -b --python assets-raw/3d/scripts/pioneer2_<deploy|tpi|coast|approach|orbit>.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/pioneer2_space.py -- --sidecars
"""
import json
import math
import os
import sys
from pathlib import Path

os.environ.setdefault("LW_DELTA", "thor-able")       # or "delta-e" (Pioneer 6, pioneer6_space.py)

import bpy
from mathutils import Matrix, Quaternion, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import able_probe  # noqa: E402
import biosat_return  # noqa: E402
import common  # noqa: E402
import delta  # noqa: E402
import earth  # noqa: E402
import exhaust  # noqa: E402
import launch_clip  # noqa: E402
import moon  # noqa: E402
import craft_models  # noqa: E402
import ranger_space as rs  # noqa: E402
import space_fx  # noqa: E402
import style_tests  # noqa: E402

FPS = 30
PREFIX = os.environ.get("LW_PREFIX", "pioneer-2")
MOON_SCALE = 0.05
smooth = launch_clip.smooth
keyed, cam_keys, blur, unparent, key_flame = rs.keyed, rs.cam_keys, rs.blur, rs.unparent, rs.key_flame


def probe(col):
    return PROBE(col)


PROBE = able_probe.build                          # pioneer6_space.py swaps it (built with the name "p2")
rs.SHIP = probe
rs.VIEW = 0.32
ABLE_KIND = delta.KIND == "thor-able"
S2_BASE = delta.ABLE[0] if ABLE_KIND else delta.STAGE2[0]           # the second stage's base
FAIR_BASE = delta.ABLE_FAIRING[0] if ABLE_KIND else delta.FAIRING[0]
S2_EXIT_R = delta.S2_EXIT_R if delta.MODEL or delta.ABLE_MODEL else 0.3     # (our Able's, and our Delta E's, drawn at 0.3)
ABLE_MODEL = ABLE_KIND and delta.ABLE_MODEL


def hide_castors():
    """The Delta's Castors: dropped long before the second stage's flight (hidden, not deleted: no parents to lose)."""
    for o in bpy.data.objects:
        if o.name.startswith("delta-castor"):
            o.hide_render = True


ANT_STOWED = 0.4   # our probe's antenna (0.34 m) under the model's fairing (tip 26.84 m): telescoped to this much of itself


def stow_antenna(scale):
    """Our probe's antenna at `scale` of its length, from its foot (its origin moved there once)."""
    a = bpy.data.objects.get("p2-antenna")
    if a is None:
        return None
    if "foot" not in a:
        z0 = min(v.co.z for v in a.data.vertices)
        for v in a.data.vertices:
            v.co.z -= z0
        a.location.z += z0
        a["foot"] = z0
    a.scale.z = scale
    return a


def stack():
    """The Thor's top with the Able, the third stage and the probe under the fairing, along +X, the Able's base at the origin."""
    root = delta.build(common.collection("delta"), kind=delta.KIND)
    PROBE(common.collection("p2"), bpy.data.objects["delta-payload"])
    if ABLE_MODEL:
        stow_antenna(ANT_STOWED)
    hide_castors()
    root.matrix_world = Matrix.Rotation(math.radians(90), 4, "Y") @ Matrix.Translation((0, 0, -S2_BASE))
    bpy.context.view_layer.update()
    return root


def flame_at(col, obj_name, r, length, name):
    e = common.empty(f"{name}-exit", col, bpy.data.objects[obj_name], (0, 0, 0))
    exhaust.flame(e, col, nozzle_r=r, length=length, name=name)
    return e


DP_FAIR = rs.DP_SHROUD          # the fairing opens; the stages part at rs.SEPARATE (never in the failure)
# the model's (the Thor-Able's order: the band off, the Able lit on the Thor, its exhaust out of the gap, the stages part
# on four bolts; the fairing 10 s after the Able lit, here sooner):
DP_BAND = rs.DP_SHROUD          # the blast band blown off (the drawn clips' first decoupler cue), in every variant
DP_LIGHT = 0.3                  # the Able lit this long before the success's parting (the glitch burns longer on the Thor)
DP_FAIR_AFTER = 1.2             # the fairing thrown off this long after the stages part
DP_TUMBLE = 0.6                 # the Thor backs straight off this long first (the Able's engine sits 0.23 m inside it)
DP_PULL = 1.6                   # the camera's pull-back from the joint, from 0.1 s before the success's parting (all variants)
DP_CLOSE = (Vector((-0.9, -4.6, 1.1)), Vector((0.4, 0.0, -0.15)))   # the opening, on the joint (the band at x -0.36)
BAND_V, BAND_SPIN = 1.6, math.radians(80)    # a band half's throw (m/s), its tumble once 0.9 m out (the model's checked pose)
FAIR_V, FAIR_SPIN = 1.5, math.radians(35)    # a fairing half's, once 1.2 m out
DP_CUT = 2.3                    # the failure's Able shut down (its reveal; the glitch parts then): lit like the others at
#                                 1.5 s, so the variants match until 1.8 s (rs.SEPARATE), where the four bolts never fire
TA_ABLE_IN = craft_models.TA_SEP_Z - craft_models.TA_ABLE_EXIT[0]   # the Able's nozzle exit this far inside the Thor's top


def able_room(exit, up, rim):
    """How long the model's Able flame may be (m) with the Thor behind it, and the gap the stages have opened (m): its tip
    kept 0.15 m short of the Thor's rim (its tumble tilts the rim), so it grows with the gap; until then the vent jets are its exhaust (as they were:
    the nozzle's exit sits 0.13 m above the Thor's forward closure). No flame fits in the Thor's top: its outer glow is
    0.73 m across at any length, the top's bore 0.48 m, and a flame in it showed through the Thor's skin."""
    h = (exit - rim).dot(up)                         # (the exit above the rim: -TA_ABLE_IN while they're together)
    return max(0.0, h - 0.15) / 1.05, h + TA_ABLE_IN   # (/ the flames' flicker, up to 5 % longer)


def jets_fade(room):
    """The vent jets' share once the stages part: gone as the Able's own flame reaches 0.3 m."""
    return 1.0 - min(1.0, room / 0.3)


def band_halves():
    """The blast band's holders, unparented (they fly free of the Thor): [(holder, its rest in the world, side)]."""
    return [(h, unparent(h), side) for h, side in ((bpy.data.objects["delta-band-a"], 1), (bpy.data.objects["delta-band-b"], -1))]


def throw(rest, side, s, v, spin, reach, lean, base=0.0):
    """A half `s` seconds after it's let go, thrown out along its X (`side`): the model's checked pose first (out to `reach`,
    0.1 of it up, its top leaning out by `lean`, about its base on the axis `base` above `rest`), then on and tumbling."""
    out = v * s
    a = side * (lean * min(1.0, out / reach) + spin * max(0.0, s - reach / v))
    return rest @ Matrix.Translation((side * out, 0.0, 0.1 * out * min(1.0, reach / max(out, 1e-6)) + 0.02 * max(0.0, out - reach))) \
        @ Matrix.Translation((0, 0, base)) @ Matrix.Rotation(a, 4, "Y") @ Matrix.Translation((0, 0, -base))


def vent_jets(col, parent, count=16):
    """The Able's exhaust out of the vent gap while it's still on the Thor: flames round the gap, pointing out."""
    z, r = craft_models.TA_VENT
    jets = []
    for k in range(count):
        a = 2 * math.pi * (k + 0.5) / count
        e = common.empty(f"vent-jet{k}", col, parent, (r * math.cos(a), r * math.sin(a), z))
        e.rotation_euler = (0.0, -math.pi / 2, a)                 # its -Z out from the axis, its X along it
        exhaust.flame(e, col, nozzle_r=0.05, length=0.9, name=f"vent-jet{k}")
        jets.append(e)
    return jets


def key_jets(jets, f, k):
    for e in jets:
        e.scale = (0.45, 1.6, max(k, 0.001))                       # a sheet: thin along the axis, wide round it
        e.keyframe_insert("scale", frame=f)
        for c in e.children:
            c.hide_render = k < 0.01
            c.keyframe_insert("hide_render", frame=f)


def vent_level(t, lit, parted):
    """The vent gap's jets: on as the Able lights, off at `parted` (a failure's break or shut-down); with None, on (faded by
    jets_fade as the Able's own flame comes once the stages part)."""
    if lit is None or t < lit or (parted is not None and t >= parted + 0.1):
        return 0.0
    k = min(1.0, (t - lit) / 0.1)
    if parted is not None and t > parted:
        k *= 1.0 - (t - parted) / 0.1
    return k * (1 + 0.08 * math.sin(t * 97.0))


def vent_puffs(pcol, rest, f, n, name="vent"):
    z, r = craft_models.TA_VENT
    for k in range(6):
        a = 2 * math.pi * k / 6 + 0.3
        d = Vector((math.cos(a), math.sin(a), 0.0))
        space_fx.gas(pcol, f"{name}{k}", rest @ Vector((r * d.x, r * d.y, z)), f, n, count=3, reach=0.9, size=0.16,
                     along=rest.to_3x3() @ d, seed=k + 11, opacity=0.35)


def band_bolts(pcol, rest, f, n, name="band-bolt"):
    """The band's two bolts firing (at its seams, on +-Y once turned)."""
    _, r = craft_models.TA_BAND
    for k, s in enumerate((1, -1)):
        space_fx.gas(pcol, f"{name}{k}", rest @ Vector((0.0, s * r, craft_models.TA_VENT[0])), f, n, count=5, reach=0.5,
                     size=0.1, along=rest.to_3x3() @ Vector((0, s, 0)), seed=k + 7, opacity=0.45)


def build_deploy(variant, n):
    if ABLE_MODEL:
        return build_deploy_model(variant, n)
    rs.fresh()
    launch_clip.VOLUME_RANGE = (0.3, 200.0)
    globe, air = rs.space(1.4e5, (25.0, -60.0))
    biosat_return.earth_turn(globe, air, n, math.radians(0.065) * 6)
    cam = style_tests.camera(location=(2.5, -15.0, 2.5), target=(3.5, 0, 0.0), lens=30)
    cam.data.clip_start, cam.data.clip_end = 0.3, 2.0e7
    root = stack()
    thor = bpy.data.objects["delta-thor"]
    able = bpy.data.objects["delta-stage2"]
    a0 = unparent(able)
    c0 = thor.matrix_world.copy()
    excol = common.collection("exhaust")
    pcol = common.collection("puffs")
    e = flame_at(excol, "delta-stage2-chamber", S2_EXIT_R, 3.0, "able-flame")
    tumble = Vector((0.2, 1.0, 0.3)).normalized()
    sep = rs.SEPARATE[variant]
    for f in range(n + 1):
        t = f / FPS
        lit = sep is not None and t >= sep                       # the Able lights as it parts (never in the failure)
        key_flame(e, f, (min(1.0, (t - sep) / 0.12) * (1 + 0.05 * math.sin(f * 3.3))) if lit else 0.0, 1.4)
        u = rs.parted(variant, t)
        back = -0.35 * u - 0.5 * u * u
        spin = math.radians(6) * u
        pivot = Vector((-9.0, 0, 0))
        keyed(thor, f, Matrix.Translation((back, 0, 0)) @ Matrix.Translation(pivot) @ Quaternion(tumble, spin).to_matrix().to_4x4()
              @ Matrix.Translation(-pivot) @ c0)
        keyed(able, f, Matrix.Translation((0.45 * u * u, 0, 0)) @ a0)
    bpy.context.scene.frame_set(0)
    for k, h in enumerate([bpy.data.objects["delta-fairing-a"], bpy.data.objects["delta-fairing-b"]]):
        h0 = h.matrix_basis.copy()
        when = DP_FAIR
        side = 1 if k == 0 else -1
        base_z = FAIR_BASE
        h.rotation_mode = "QUATERNION"
        for f in range(n + 1):
            u = max(0.0, f / FPS - when)
            h.matrix_basis = Matrix.Translation((side * (0.5 * u + 0.4 * u * u), 0, 0.15 * u)) @ Matrix.Translation((0, 0, base_z)) \
                @ Matrix.Rotation(side * (math.radians(70) * min(1.0, u / 0.8) + math.radians(25) * u), 4, "Y") \
                @ Matrix.Translation((0, 0, -base_z)) @ h0
            h.keyframe_insert("location", frame=f)
            h.keyframe_insert("rotation_quaternion", frame=f)
    space_fx.gas(pcol, "sep", Vector((0.0, 0, 0)), int(round((sep if sep is not None else rs.SEPARATE["success"]) * FPS)), n,
                 count=8 if sep is not None else 3, reach=1.0 if sep is not None else 0.4, size=0.25)
    for f in range(n + 1):
        bpy.context.scene.frame_set(f)
        dx = able.matrix_world.translation.x - a0.translation.x
        cam_keys(cam, f, Vector((2.5 + 0.6 * dx, -15.0, 2.5)), Vector((3.5 + 0.8 * dx, 0, 0.0)))
    blur()


def build_deploy_model(variant, n):
    """The deployment with the user's model: the band, the Able lit on the Thor, the parting, the fairing (DP_*)."""
    rs.fresh()
    launch_clip.VOLUME_RANGE = (0.3, 200.0)
    globe, air = rs.space(1.4e5, (25.0, -60.0))
    biosat_return.earth_turn(globe, air, n, math.radians(0.065) * 6)
    cam = style_tests.camera(location=tuple(DP_CLOSE[0]), target=tuple(DP_CLOSE[1]), lens=30)
    cam.data.clip_start, cam.data.clip_end = 0.2, 2.0e7
    root = stack()
    rest = root.matrix_world.copy()
    thor = bpy.data.objects["delta-thor"]
    able = bpy.data.objects["delta-stage2"]
    bands = band_halves()
    a0 = unparent(able)
    halves = [(h, unparent(h), side) for h, side in ((bpy.data.objects["delta-fairing-a"], 1), (bpy.data.objects["delta-fairing-b"], -1))]
    c0 = thor.matrix_world.copy()
    excol = common.collection("exhaust")
    pcol = common.collection("puffs")
    e = flame_at(excol, "delta-stage2-chamber", S2_EXIT_R, 3.0, "able-flame")
    jets = vent_jets(excol, thor)
    sep = rs.SEPARATE[variant]
    lit = rs.SEPARATE["success"] - DP_LIGHT          # (in every variant; the failure's shut down at DP_CUT)
    fair = None if sep is None else sep + DP_FAIR_AFTER
    tumble = Vector((0.2, 1.0, 0.3)).normalized()
    pivot = Vector((-9.0, 0, 0))

    def able_x(t):
        u = rs.parted(variant, t)
        return 0.45 * u * u

    for f in range(n + 1):
        t = f / FPS
        u = rs.parted(variant, t)
        back = -0.35 * u - 0.5 * u * u
        spin = math.radians(6) * max(0.0, u - DP_TUMBLE)
        move = (Matrix.Translation((back, 0, 0)) @ Matrix.Translation(pivot) @ Quaternion(tumble, spin).to_matrix().to_4x4()
                @ Matrix.Translation(-pivot))
        room, gap = able_room(Vector((able_x(t) - TA_ABLE_IN, 0, 0)), Vector((1, 0, 0)), move @ Vector((0, 0, 0)))
        k = 0.0 if t < lit else min(1.0, room / 3.0)     # (the exhaust out of the vent gap until they part, then the flame)
        key_flame(e, f, k * (1 + 0.05 * math.sin(f * 3.3)), 1.0 + 0.4 * smooth((gap - 0.3) / 1.0))
        key_jets(jets, f, vent_level(t, lit, DP_CUT if sep is None else None) * jets_fade(room))
        keyed(thor, f, move @ c0)
        keyed(able, f, Matrix.Translation((able_x(t), 0, 0)) @ a0)
        for h, b0, side in bands:
            s = max(0.0, t - DP_BAND)
            keyed(h, f, throw(b0, side, s, BAND_V, BAND_SPIN, 0.9, math.radians(12)))
        for h, h0, side in halves:
            if fair is None or t < fair:
                keyed(h, f, Matrix.Translation((able_x(t), 0, 0)) @ h0)
            else:                                        # (let go: on at the Able's speed then, the Able pulling ahead)
                s = t - fair
                v_able = 0.9 * rs.parted(variant, fair)
                keyed(h, f, Matrix.Translation((able_x(fair) + v_able * s, 0, 0))
                      @ throw(h0, side, s, FAIR_V, FAIR_SPIN, 1.2, math.radians(14), base=FAIR_BASE))
    fb = int(round(DP_BAND * FPS))
    band_bolts(pcol, rest, fb, n)
    vent_puffs(pcol, rest, int(round(lit * FPS)), n)
    if sep is not None:
        space_fx.gas(pcol, "sep", Vector((0.0, 0, 0)), int(round(sep * FPS)), n, count=8, reach=1.0, size=0.25)
    if fair is not None:
        ff = int(round(fair * FPS))
        space_fx.gas(pcol, "fairing", Vector((FAIR_BASE - S2_BASE + able_x(fair), 0, 0)), ff, n, count=5, reach=0.6, size=0.12)
    ant = stow_antenna(ANT_STOWED)
    if ant is not None and fair is not None:          # (out once the fairing's gone)
        for f in range(n + 1):
            ant.scale.z = ANT_STOWED + (1.0 - ANT_STOWED) * smooth((f / FPS - fair - 0.4) / 0.8)
            ant.keyframe_insert("scale", frame=f)
    pull = rs.SEPARATE["success"] - 0.1               # (in every variant: they match until then)
    for f in range(n + 1):
        t = f / FPS
        dx = able_x(t)
        wide = (Vector((2.5 + 0.6 * dx, -15.0, 2.5)), Vector((3.5 + 0.8 * dx, 0, 0.0)))
        w = smooth((t - pull) / DP_PULL)
        cam_keys(cam, f, DP_CLOSE[0].lerp(wide[0], w), DP_CLOSE[1].lerp(wide[1], w))
    blur()


def deploy_sidecar(clip, v):
    """rs.deploy_sidecar, and with the model a decoupler cue as the fairing is thrown off."""
    d = rs.deploy_sidecar(clip, v)
    sep = rs.SEPARATE[v]
    if ABLE_MODEL and sep is not None:
        d["cues"] = sorted(d["cues"] + [dict(at=round(sep + DP_FAIR_AFTER, 3), sound="decoupler")], key=lambda c: c["at"])
    return d


TP_FIRE, TP_SHORT, TP_END, TP_LET = 1.5, 2.9, 3.8, 4.4     # the burn from 0.5 s before the first reveal (2.0 s)


def build_tpi(variant, n):
    """The third stage spinning with the probe on it (the Able gone), its burn, then the probe let go."""
    rs.fresh()
    launch_clip.VOLUME_RANGE = (0.05, 60.0)
    globe, air = rs.space(4.0e5, (15.0, -45.0))
    biosat_return.earth_turn(globe, air, n, math.radians(0.06) * 8)
    cam = style_tests.camera(location=(-0.6, -3.4, 0.7), target=(0.8, 0, 0.0), lens=35)
    cam.data.clip_start, cam.data.clip_end = 0.1, 2.0e7
    root = stack()
    if ABLE_MODEL:
        stow_antenna(1.0)                             # (out since the deployment)
    s3 = bpy.data.objects["delta-stage3"]
    g0 = unparent(s3)
    for o in list(bpy.data.objects):                  # hidden, not deleted (parents)
        if o.type == "MESH" and (o.name.startswith("delta-thor") or o.name.startswith("delta-stage2") or o.name.startswith("delta-fairing")
                                 or o.name.startswith("delta-chamber") or o.name.startswith("delta-vernier")
                                 or o.name.startswith("delta-band")):
            o.hide_render = True
    excol = common.collection("exhaust")
    pcol = common.collection("puffs")
    e = flame_at(excol, "delta-stage3-chamber", craft_models.TA_X248_EXIT_R if ABLE_MODEL else 0.14, 1.4, "x248-flame")
    fired = variant != "failure"
    end = TP_SHORT if variant == "glitch" else TP_END
    p2 = bpy.data.objects["p2"]
    spin = 0.0
    sc = bpy.context.scene
    for f in range(n + 1):
        t = f / FPS
        spin += 2 * math.pi * 2.0 / FPS
        on = fired and TP_FIRE <= t < end
        key_flame(e, f, (min(1.0, (t - TP_FIRE) / 0.08) * (1 + 0.05 * math.sin(f * 3.3))) if on else 0.0, 1.0)
        b = max(0.0, min(t, end) - TP_FIRE) if fired else 0.0
        push = 0.5 * 3.0 * b * b + (3.0 * (end - TP_FIRE) * max(0.0, t - end) if fired and t > end else 0.0)
        if not fired:
            push = -0.12 * max(0.0, t - TP_FIRE)
        keyed(s3, f, Matrix.Translation((push * 0.2, 0, 0)) @ g0 @ Matrix.Rotation(spin, 4, "Z"))
    if fired:
        sc.frame_set(0)
        rel = g0.inverted() @ unparent(p2)
        v_stage = 0.2 * 3.0 * (end - TP_FIRE)
        fl = int(round(TP_LET * FPS))
        let_m = None
        for f in range(n + 1):
            t = f / FPS
            sc.frame_set(f)
            if f < fl:
                m = s3.matrix_world @ rel
                let_m = m
            else:
                m = Matrix.Translation(((v_stage + 0.35) * (t - (fl - 1) / FPS), 0, 0)) @ let_m @ Matrix.Rotation(2 * math.pi * 2.0 * (t - TP_LET), 4, "Z")
            keyed(p2, f, m)
        space_fx.gas(pcol, "let", let_m.translation, fl, n, count=5, reach=0.3, size=0.05)
    x0 = g0.translation.x
    for f in range(n + 1):
        sc.frame_set(f)
        x = s3.matrix_world.translation.x
        cam_keys(cam, f, Vector((x0 - 0.6 + (x - x0) * 0.9, -3.4, 0.7)),
                 Vector((x + 0.8 + 0.6 * smooth((f / FPS - TP_LET) / 1.5), 0, 0.0)))
    blur(0.15)


OR_FORK = 3.1


def build_orbit(variant, n):
    """Over the Moon (drawn at a twentieth of its size and height), the probe spinning, the ground turning below."""
    rs.fresh()
    launch_clip.VOLUME_RANGE = (0.05, 60.0)
    rs.black_space(sun_elev=25, sun_rot=210)
    sunlamp = next(o for o in bpy.data.objects if o.type == "LIGHT")
    e0 = sunlamp.data.energy
    cam = style_tests.camera(location=(1.2, -2.2, 0.9), target=(0.3, 0.0, -0.8), lens=30)
    cam.data.clip_start, cam.data.clip_end = 0.05, 5.0e6
    h = 2.5e5 * MOON_SCALE
    c = Vector((0, 0, -(moon.R * MOON_SCALE + h)))
    m = moon.build(common.collection("moono"), c, Vector((0, 0, 1)), turn=20.0)
    m.scale = (MOON_SCALE,) * 3
    bpy.context.view_layer.update()
    base = m.matrix_world.copy()
    p = probe(common.collection("p2"))
    p.matrix_world = Matrix.Rotation(math.radians(90), 4, "Y")
    p0 = p.matrix_world.copy()
    spin = 0.0
    for f in range(n + 1):
        t = f / FPS
        m.matrix_world = Matrix.Translation(c) @ Matrix.Rotation(math.radians(-1.6) * t, 4, "Y") @ Matrix.Translation(-c) @ base
        m.keyframe_insert("location", frame=f)
        m.keyframe_insert("rotation_euler", frame=f)
        spin += 2 * math.pi * 1.2 / FPS
        wob = 0.0
        if variant == "glitch" and t > OR_FORK:
            wob = math.radians(25) * smooth((t - OR_FORK) / 0.5) * (1 - smooth((t - 4.6) / 1.2))
        if variant == "failure" and t > OR_FORK:
            wob = math.radians(80) * smooth((t - OR_FORK) / 1.5)
        nut = Matrix.Rotation(wob, 4, Vector((math.cos(spin * 0.5), math.sin(spin * 0.5), 0.0)))
        drift = Vector((0.0, 0.0, -0.15 * max(0.0, t - OR_FORK) ** 2)) if variant == "failure" else Vector()
        keyed(p, f, Matrix.Translation(drift) @ nut @ p0 @ Matrix.Rotation(spin, 4, "Z"))
        # the failure passes into the Moon's shadow: the light goes
        sunlamp.data.energy = e0 * (1.0 - 0.88 * smooth((t - 3.6) / 1.4)) if variant == "failure" else e0   # (a faint earthshine stays)
        sunlamp.data.keyframe_insert("energy", frame=f)
        cam_keys(cam, f, Vector((1.2, -2.2, 0.9)) + Vector((0.02, -0.02, 0.0)) * t, Vector((0.3, 0.0, -0.8)))
    blur(0.15)


# --- ascent: the long lens from the Cape, then high up the Thor drops and the Able lights --------------

A_LIT = 3.15
A_AXIS = rs.A_AXIS
A_PART = A_LIT + 0.15 if ABLE_MODEL else rs.A_STAGE   # the model's order: the band off (rs.A_STAGE, the decoupler cue),
#                                                       the Able lit on the Thor, then the stages part
A_DRIFT = max(rs.A_DRIFT, A_PART + 0.1)              # (the glitch's drift: never before the parting)
A_TUMBLE = 0.35 if ABLE_MODEL else 0.0               # the Thor drops straight this long first (the Able's engine in it)


def build_ascent(variant, n, shot):
    import ascent_clip
    import delta_fx
    import lc17
    import sputnik_ascent
    rs.fresh()
    sc = bpy.context.scene
    excol = common.collection("exhaust")
    pcol = common.collection("puffs")
    if shot == "ground":
        launch_clip.VOLUME_RANGE = (25.0, 140.0)
        lc17.build(common.collection("lc17"))
        root = delta.build(common.collection("delta"), kind=delta.KIND)
        style_tests.look_clean()
        o = bpy.data.objects.get("lox-vent")
        if o:
            bpy.data.objects.remove(o, do_unlink=True)
        cam = style_tests.camera(location=tuple(ascent_clip.GROUND_CAM), target=tuple(ascent_clip.path(0)), lens=400)
        cam.data.clip_end = 40000
        main, solids = delta_fx.flames(excol, castors=not ABLE_KIND)     # the Castors burn for the first minute
        for e in main:
            e.scale = (1.6, 1.6, 1.0)
        for f in range(n + 1):
            t = f / FPS
            root.matrix_world = Matrix.Translation(ascent_clip.path(t)) @ Matrix.Rotation(ascent_clip.pitch(t), 4, "Y")
            root.keyframe_insert("location", frame=f)
            root.keyframe_insert("rotation_euler", frame=f)
            lag = ascent_clip.path(max(0.0, t - 0.15)) + Vector((0, 0, 13))
            cam.rotation_euler = (lag - ascent_clip.GROUND_CAM).to_track_quat("-Z", "Y").to_euler()
            cam.keyframe_insert("rotation_euler", frame=f)
        ascent_clip.trail(excol, n)
        sc.render.use_motion_blur = True
        return
    launch_clip.VOLUME_RANGE = (1.0, 300.0)
    root = delta.build(common.collection("delta"), kind=delta.KIND)
    hide_castors()
    for socket, (bottom, top) in delta.lox_levels():
        socket.default_value = bottom - 1.0
    rs.space(8.5e4, (26.0, -72.0))
    cam = style_tests.camera(location=(-8.0, -40.0, 8.0), target=(5.0, 0, 3.0), lens=30)
    cam.data.clip_start, cam.data.clip_end = 0.5, 2.0e7
    rest = Matrix.Translation(-A_AXIS * 10.0) @ sputnik_ascent.upright(A_AXIS)
    root.matrix_world = rest
    bpy.context.view_layer.update()
    main, _ = delta_fx.flames(excol, castors=False)
    e2 = flame_at(excol, "delta-stage2-chamber", S2_EXIT_R, 4.0, "able-flame")
    thor = bpy.data.objects["delta-thor"]
    thor.rotation_mode = "QUATERNION"
    able = bpy.data.objects["delta-stage2"]
    able.rotation_mode = "QUATERNION"
    tumble = Vector((0.3, 1.0, 0.2)).normalized()
    failed = variant == "failure"
    bands = band_halves() if ABLE_MODEL else []
    jets = vent_jets(excol, thor) if ABLE_MODEL else []
    for f in range(n + 1):
        t = f / FPS
        k1 = 1.0 if t < rs.A_STAGE - 0.1 else max(0.0, (rs.A_STAGE + 0.02 - t) / 0.12)
        for e in main:
            key_flame(e, f, k1, 2.0)
        u = max(0.0, t - A_PART) if not failed else 0.0
        thor_m = (Matrix.Translation((0, 0, -0.5 * 8.0 * u * u))
                  @ Quaternion(tumble, math.radians(12) * max(0.0, u - A_TUMBLE)).to_matrix().to_4x4())
        w = max(0.0, t - (A_PART if ABLE_MODEL else A_LIT)) if not failed else 0.0
        wob = Matrix()
        if variant == "glitch" and t > A_DRIFT:
            ang = math.radians(7) * smooth((t - A_DRIFT) / 0.7) * (1 - smooth((t - 4.6) / 1.2))
            wob = Matrix.Translation((0, 0, S2_BASE + 3.0)) @ Matrix.Rotation(ang, 4, "X") @ Matrix.Translation((0, 0, -S2_BASE - 3.0))
        able_m = Matrix.Translation((0, 0, 0.5 * 3.0 * w * w)) @ wob
        k2 = 0.0 if t < A_LIT or (failed and t >= rs.A_BREAK) else min(1.0, (t - A_LIT) / 0.15) * (1 + 0.05 * math.sin(f * 3.1))
        width, room = 1.6, 0.0
        if ABLE_MODEL:                                   # (the exhaust out of the vent gap until they part, then the flame)
            room, gap = able_room(able_m @ Vector((0, 0, craft_models.TA_ABLE_EXIT[0])),
                                  (able_m.to_3x3() @ Vector((0, 0, 1))).normalized(), thor_m @ Vector((0, 0, craft_models.TA_SEP_Z)))
            k2 *= min(1.0, room / 4.0)
            width = 1.0 + 0.6 * smooth((gap - 0.3) / 1.0)
        key_flame(e2, f, k2, width)
        if ABLE_MODEL:
            key_jets(jets, f, vent_level(t, A_LIT, rs.A_BREAK - 0.1 if failed else None) * jets_fade(room))
            for h, b0, side in bands:
                keyed(h, f, throw(b0, side, max(0.0, t - rs.A_STAGE), BAND_V * 1.5, BAND_SPIN, 0.9, math.radians(12)))
        thor.matrix_basis = thor_m
        thor.keyframe_insert("location", frame=f)
        thor.keyframe_insert("rotation_quaternion", frame=f)
        able.matrix_basis = able_m
        able.keyframe_insert("location", frame=f)
        able.keyframe_insert("rotation_quaternion", frame=f)
    space_fx.gas(pcol, "staging", rest @ Vector((0, 0, S2_BASE)), int(round(rs.A_STAGE * FPS)), n, count=8, reach=2.5, size=0.5,
                 opacity=0.35)
    if ABLE_MODEL:
        vent_puffs(pcol, rest, int(round(A_LIT * FPS)), n)
    if failed:
        meshes = [o for o in root.children_recursive if o.type == "MESH"]
        groups = {"thor": [o for o in meshes if o.name.startswith("delta-thor") or o.name.startswith("delta-chamber")
                           or o.name.startswith("delta-vernier")],
                  "able": [o for o in meshes if o.name.startswith("delta-stage2")],
                  "top": [o for o in meshes if o.name.startswith("delta-stage3") or o.name.startswith("delta-fairing")]}
        space_fx.break_apart(groups, rest @ Vector((0, 0, S2_BASE)), int(round(rs.A_BREAK * FPS)), n, excol, pcol,
                             speed=(3.0, 7.0), flash=0.5)
    for f in range(n + 1):
        t = f / FPS
        u = smooth((t - rs.A_CUT) / (rs.D(f"{PREFIX}-ascent")["success"] - rs.A_CUT))
        cam_keys(cam, f, Vector((-8.0, -40.0, 8.0)) + Vector((4.0, 3.0, 1.2)) * u, Vector((5.0, 0, 3.0)) + Vector((3.0, 0, 1.5)) * u)
    rs.constant(cam, cam.data)
    sc.render.use_motion_blur = True


CLIPS_OF = {"ascent": f"{PREFIX}-ascent", "deploy": f"{PREFIX}-deployment", "tpi": f"{PREFIX}-tpi", "coast": f"{PREFIX}-trans-lunar-coast",
            "approach": f"{PREFIX}-lunar-approach", "orbit": f"{PREFIX}-lunar-orbit"}
BUILD = {"deploy": build_deploy, "tpi": build_tpi, "coast": rs.build_coast, "approach": rs.build_approach, "orbit": build_orbit}


def write_sidecars():
    rs.CLIPS.mkdir(parents=True, exist_ok=True)
    for which, clip in CLIPS_OF.items():
        for v in ("success", "glitch", "failure"):
            p = rs.CLIPS / f"{clip}-{v}.json"
            d = deploy_sidecar(clip, v) if which == "deploy" else rs.drawn(clip, v)
            p.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8")
            print("wrote", p)


def main(which):
    clip = CLIPS_OF[which]
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    variant = argv[0] if argv else "success"
    sc = bpy.context.scene
    sc.render.fps = FPS
    n = int(round(rs.D(clip)[variant] * FPS))
    shots = [("ground", 0), ("high", int(round(rs.A_CUT * FPS)))] if which == "ascent" else [("one", 0)]

    def build(shot):
        sc.frame_start, sc.frame_end = 0, n
        if which == "ascent":
            build_ascent(variant, n, shot)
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
