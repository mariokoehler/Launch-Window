"""Pioneer 4 from orbit to the Moon (`pioneer-4-deployment`, `-tpi`, `-trans-lunar-coast`,
`-lunar-flyby`), three variants each, as frames. (shots/pioneer-4.md)

    blender -b --python assets-raw/3d/scripts/pioneer4_<deploy|tpi|coast|flyby>.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/pioneer4_space.py -- --sidecars

The Juno II's last stages, as Juno I's: the spent third stage (three small motors in a ring) drops
away; the fourth (one motor with the probe on it) burns, and springs release the probe, a gold cone
with its antenna; yo-yo weights despin it. The Moon is drawn nearer and smaller than it is, at the
same apparent size (depth precision: a 0.5 m probe and a Moon 380,000 km off can't share a frame).

With `LW_PIONEER4_MODEL` (default on) the probe is the user's model (craft_models.pioneer4), with its own despin weights:
our cone, antenna and yo-yo masses go (their empties stay). With `LW_JUNO2_MODEL` (default on) the third and fourth
stages are the Juno II model's (craft_models.juno2_stage4, juno2_stage3).
"""
import json
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Quaternion, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import biosat_return  # noqa: E402
import common  # noqa: E402
import craft_models  # noqa: E402
import earth  # noqa: E402
import exhaust  # noqa: E402
import launch_clip  # noqa: E402
import moon  # noqa: E402
import puffs  # noqa: E402
import space_fx  # noqa: E402
import style_tests  # noqa: E402
import vostok_flight  # noqa: E402

FPS = 30
CLIPS = biosat_return.CLIPS
SUN = Vector((0.4, -0.5, 0.75))
smooth = launch_clip.smooth
keyed, cam_keys, fresh, blur = vostok_flight.keyed, vostok_flight.cam_keys, biosat_return.fresh, vostok_flight.blur


def probe(col, name="p4"):
    """The fourth stage (a slim motor) with Pioneer 4 on it, along +X, the motor's base at the origin.
    Returns (stage, cone): the cone an empty at the motor's top."""
    gold = common.material(f"{name}-gold", (0.8, 0.62, 0.3), roughness=0.35, metallic=1.0)
    white = common.material(f"{name}-white", (0.84, 0.84, 0.82), roughness=0.45)
    steel = common.material(f"{name}-steel", (0.62, 0.62, 0.6), roughness=0.3, metallic=1.0)
    dark = common.material(f"{name}-nozzle", (0.08, 0.06, 0.05), roughness=0.4, metallic=0.9)
    stage = common.empty(f"{name}-stage", col)
    common.mesh_object(f"{name}-motor", common.lathe([(0.0, 0.0), (0.114, 0.0), (0.114, 0.9), (0.0, 0.9)], 32), col, white, stage,
                       smooth_angle=40)
    common.mesh_object(f"{name}-motor-nozzle", common.lathe([(0.0, 0.02), (0.05, 0.02), (0.07, -0.12), (0.06, -0.12), (0.0, -0.02)], 20),
                       col, dark, stage, smooth_angle=50)
    cone = common.empty(f"{name}-probe", col, stage, (0, 0, 0.9))
    common.mesh_object(f"{name}-cone", common.lathe([(0.0, 0.0), (0.115, 0.0), (0.03, 0.51), (0.0, 0.51)], 48), col, gold, cone,
                       smooth_angle=40)
    common.mesh_object(f"{name}-antenna", common.lathe([(0.0, 0.51), (0.008, 0.51), (0.006, 0.85), (0.0, 0.85)], 12), col, steel, cone)
    for k in range(2):
        a = k * math.pi
        w = common.empty(f"{name}-yoyo{k}", col, cone, (0.11 * math.cos(a), 0.11 * math.sin(a), 0.1))
        b = bmesh.new()
        bmesh.ops.create_uvsphere(b, u_segments=10, v_segments=6, radius=0.02)
        common.mesh_object(f"{name}-yoyo{k}-mass", b, col, steel, w, smooth_angle=60)
    if craft_models.PIONEER4_ON:
        for nm in (f"{name}-cone", f"{name}-antenna", f"{name}-yoyo0-mass", f"{name}-yoyo1-mass"):
            bpy.data.objects.remove(bpy.data.objects[nm], do_unlink=True)
        craft_models.pioneer4(cone, f"{name}-probe")
    if craft_models.JUNO2_ON:
        craft_models.juno2_stage4(stage, cone, name)
    stage.matrix_world = Matrix.Rotation(math.radians(90), 4, "Y")
    bpy.context.view_layer.update()
    return stage, cone


def flame(col, stage, length=1.6):
    noz = bpy.data.objects["p4-motor-nozzle"]
    e = common.empty("p4-exit", col, noz, (0, 0, -0.12))
    exhaust.flame(e, col, nozzle_r=0.07, length=length, name="p4-flame")
    return e


def key_flame(e, f, k):
    e.scale = (1.0, 1.0, max(k, 0.001))
    e.keyframe_insert("scale", frame=f)
    for c in e.children:
        c.hide_render = k < 0.01
        c.keyframe_insert("hide_render", frame=f)


def space(altitude, over):
    globe = earth.build(common.collection("orbit"), SUN, altitude=altitude, clouds=0.7, over=over)
    style_tests.render_settings(samples=24)
    bpy.context.scene.view_settings.exposure = -0.3
    return globe, bpy.data.objects["earth-atmosphere"]


# --- deployment: the third stage drops away ------------------------------------------------------

DEP_D = {"success": 6.0, "glitch": 6.4, "failure": 6.5}
DEP_R = {"success": 2.6, "glitch": 2.9, "failure": 2.8}
DEP_SEP, DEP_LATE, DEP_HIT = 2.1, 0.8, 2.6


def build_deploy(variant, n):
    fresh()
    launch_clip.VOLUME_RANGE = (0.05, 60.0)
    cam = style_tests.camera(location=(0.4, -2.6, 0.4), target=(0.3, 0, 0.0), lens=35)
    globe, air = space(9.0e5, (20.0, -50.0))
    biosat_return.earth_turn(globe, air, n, math.radians(0.06) * 6)
    stage, cone = probe(common.collection("p4"))
    excol = common.collection("exhaust")
    pcol = common.collection("puffs")
    ring = common.empty("p3-ring", common.collection("p4", clear=False))
    white = bpy.data.materials["p4-white"]
    for k in range(3):
        a = 2 * math.pi * k / 3
        o = common.mesh_object(f"p3-motor{k}", common.lathe([(0.0, 0.0), (0.075, 0.0), (0.075, 0.85), (0.0, 0.85)], 24),
                               common.collection("p4", clear=False), white, ring, smooth_angle=40)
        o.location = (0.2 * math.cos(a), 0.2 * math.sin(a), 0.0)
    if craft_models.JUNO2_ON:
        craft_models.juno2_stage3(ring, -0.95)
    r0 = Matrix.Rotation(math.radians(90), 4, "Y") @ Matrix.Translation((0, 0, -0.95))
    s0 = stage.matrix_world.copy()
    spin_axis = Vector((1, 0, 0))
    start = DEP_SEP + (DEP_LATE if variant == "glitch" else 0.0)
    spin = 0.0
    for f in range(n + 1):
        t = f / FPS
        spin += 2 * math.pi * 2.0 / FPS                                    # the whole stack spins
        u = max(0.0, t - start)
        if variant == "failure" and t >= DEP_HIT:
            uh = t - DEP_HIT
            back = -0.6 * (DEP_HIT - start) + 0.9 * uh                      # it comes back into the stage
            stop = -0.5 if craft_models.JUNO2_ON else -0.05               # (the model's cone: it knocks at its mouth)
            ring_m = Matrix.Translation((min(back, stop), 0, 0)) @ r0
            att = Quaternion(Vector((0.3, 1, 0.2)).normalized(), math.radians(120) * uh).to_matrix().to_4x4()
            keyed(stage, f, Matrix.Translation((0.2 * uh, 0.15 * uh, 0.2 * uh)) @ att @ s0 @ Matrix.Rotation(spin, 4, "Z"))
        else:
            ring_m = Matrix.Translation((-0.6 * u, 0.02 * u, 0)) @ r0 @ Matrix.Rotation(math.radians(20) * u, 4, "X")
            keyed(stage, f, s0 @ Matrix.Rotation(spin, 4, "Z"))
        keyed(ring, f, ring_m @ Matrix.Rotation(spin if t < start else spin * 0.6, 4, "Z"))
    space_fx.gas(pcol, "sep", Vector((-0.05, 0, 0)), int(round(start * FPS)), n, count=6, reach=0.5, size=0.08)
    if variant == "glitch":
        space_fx.gas(pcol, "sep0", Vector((-0.05, 0, 0)), int(round(DEP_SEP * FPS)), n, count=3, reach=0.3, size=0.06, seed=9)
    if variant == "failure":
        space_fx.gas(pcol, "knock", Vector((-0.1, 0, 0)), int(round(DEP_HIT * FPS)), n, count=6, reach=0.4, size=0.08, seed=7)
    for f in range(n + 1):
        t = f / FPS
        if craft_models.JUNO2_ON:                                  # (the model's third stage: longer, wider: further off)
            cam_keys(cam, f, Vector((0.2, -4.4, 0.8)).lerp(Vector((-0.2, -5.8, 1.3)), smooth((t - 2.0) / 3.0)),
                     Vector((0.0, 0, -0.3)))
        else:
            cam_keys(cam, f, Vector((0.4, -2.6, 0.9)).lerp(Vector((0.0, -4.0, 1.6)), smooth((t - 2.0) / 3.0)), Vector((0.2, 0, -0.9)))
    blur(0.15)


def dep_sidecar(v):
    cues = [dict(at=0.2, sound="radio-watching"), dict(at=DEP_SEP + (DEP_LATE if v == "glitch" else 0.0), sound="decoupler")]
    cues.append(dict(at=DEP_R[v] + 0.05, sound={"success": "radio-separation-good", "glitch": "radio-separation-late",
                                                "failure": "radio-collision"}[v]))
    return dict(duration=DEP_D[v], revealAt=DEP_R[v], cues=sorted(cues, key=lambda c: c["at"]))


# --- TPI: the last motor's burn, then the probe let go ----------------------------------------------

TPI_D = {"success": 6.4, "glitch": 6.4, "failure": 6.4}
TPI_R = {"success": 2.0, "glitch": 3.2, "failure": 3.0}
TPI_FIRE, TPI_SHORT, TPI_LET = 1.5, 2.7, 4.2


def build_tpi(variant, n):
    fresh()
    launch_clip.VOLUME_RANGE = (0.05, 60.0)
    cam = style_tests.camera(location=(-0.8, -3.0, 0.6), target=(0.4, 0, 0.0), lens=35)
    globe, air = space(4.0e5, (15.0, -30.0))
    biosat_return.earth_turn(globe, air, n, math.radians(0.06) * 8)
    stage, cone = probe(common.collection("p4"))
    excol = common.collection("exhaust")
    pcol = common.collection("puffs")
    e = flame(excol, stage)
    s0 = stage.matrix_world.copy()
    fired = variant != "failure"
    end = TPI_SHORT if variant == "glitch" else TPI_LET - 0.3
    spin = 0.0
    yoyo = [bpy.data.objects[f"p4-yoyo{k}"] for k in range(2)]
    c0 = None
    for f in range(n + 1):
        t = f / FPS
        spin += 2 * math.pi * (2.0 if t < TPI_LET + 0.3 else 2.0 * max(0.2, 1 - (t - TPI_LET - 0.3) / 0.6)) / FPS
        on = fired and TPI_FIRE <= t < end
        key_flame(e, f, (min(1.0, (t - TPI_FIRE) / 0.08) * (1 + 0.05 * math.sin(f * 3.3))) if on else 0.0)
        b = max(0.0, min(t, end) - TPI_FIRE) if fired else 0.0
        push = 0.5 * 4.0 * b * b + (4.0 * (end - TPI_FIRE) * max(0.0, t - end) if fired and t > end else 0.0)
        if not fired:
            push = -0.12 * max(0.0, t - TPI_FIRE)                     # nothing: it falls behind the camera's drift
        keyed(stage, f, Matrix.Translation((push * 0.25, 0, 0)) @ s0 @ Matrix.Rotation(spin, 4, "Z"))
    # the probe let go after a good burn: springs push it ahead of the spent motor
    if variant != "failure":
        seat = cone.location.z                     # (its seat on the stage: the user's Juno II's stage 4 sets it higher)
        cone.parent = None
        bpy.context.view_layer.update()
        fl = int(round(TPI_LET * FPS))
        for f in range(n + 1):
            sc_ = bpy.context.scene
            sc_.frame_set(f)
            st = stage.matrix_world
            local = Matrix.Translation((0, 0, seat + 0.25 * max(0.0, f / FPS - TPI_LET)))
            keyed(cone, f, st @ local)
        space_fx.gas(pcol, "let", Vector((1.2, 0, 0)), fl, n, count=5, reach=0.4, size=0.06)
    for f in range(n + 1):
        t = f / FPS
        bpy.context.scene.frame_set(f)
        tgt = stage.matrix_world.translation.copy()
        cam_keys(cam, f, Vector((-0.8, -3.0, 0.6)) + Vector((tgt.x * 0.9, 0, 0)), Vector((0.4 + tgt.x, 0, 0.0)))
    blur(0.15)


def tpi_sidecar(v):
    cues = []
    if v != "failure":
        cues.append(dict(at=TPI_FIRE, sound="rocket-roar", loop=True, until=TPI_SHORT if v == "glitch" else TPI_LET - 0.3, fade=0.2))
        cues.append(dict(at=TPI_LET, sound="decoupler"))
    else:
        cues.append(dict(at=TPI_FIRE, sound="hold-click"))
    cues.append(dict(at=TPI_R[v] + 0.05, sound={"success": "radio-burn-good", "glitch": "radio-burn-short", "failure": "radio-burn-failed"}[v]))
    return dict(duration=TPI_D[v], revealAt=TPI_R[v], cues=sorted(cues, key=lambda c: c["at"]))


# --- trans-lunar coast ---------------------------------------------------------------------------

CO_D = {"success": 6.4, "glitch": 6.4, "failure": 6.4}
CO_R = {"success": 2.4, "glitch": 3.6, "failure": 3.4}
CO_FORK = 2.9
MOON_SCALE = 0.05


def build_coast(variant, n):
    fresh()
    launch_clip.VOLUME_RANGE = (0.05, 60.0)
    cam = style_tests.camera(location=(1.4, -1.6, 0.5), target=(0.0, 0, 0.3), lens=28)
    globe, air = space(1.2e7, (10.0, -40.0))
    cam.data.clip_start, cam.data.clip_end = 0.5, 1.0e5             # (the globe is drawn shrunk: earth.FAR)
    stage, cone = probe(common.collection("p4"))
    bpy.context.view_layer.update()
    c0 = cone.matrix_world.copy()
    cone.parent = None                       # (the local transform stays: put the world one back)
    cone.matrix_world = c0
    for o in list(bpy.data.objects):
        if o.name.startswith("p4-motor"):
            bpy.data.objects.remove(o, do_unlink=True)
    spin = 0.0
    for f in range(n + 1):
        t = f / FPS
        spin += 2 * math.pi * 0.4 / FPS
        keyed(cone, f, c0 @ Matrix.Rotation(spin, 4, "Z"))
    # the Earth recedes (the camera pulls away from it); the failure drifts off its line (the Moon slides off)
    for f in range(n + 1):
        t = f / FPS
        drift = Vector((0, 0, 0))
        if variant == "failure" and t > CO_FORK:
            drift = Vector((0.0, 0.0, -0.4 * (t - CO_FORK) ** 2))
        cam_keys(cam, f, Vector((1.3, -0.7, 2.4)) + Vector((0.03, -0.03, 0.04)) * t, Vector((0.6, 0.2, -1.0)) + drift)
    bpy.context.view_layer.update()
    base = (globe.matrix_world.copy(), air.matrix_world.copy())
    for f in range(n + 1):
        k = 1.0 + 0.04 * f / FPS
        earth.key_moved(globe, air, base[0].translation * (k - 1.0), f, base)       # the air's centre goes with it
    blur(0.15)


def coast_sidecar(v):
    until = CO_D[v] if v == "success" else CO_FORK
    cues = [dict(at=0.3, sound="telemetry-blip", loop=True, until=until, fade=0.4)]
    cues.append(dict(at=CO_R[v] + 0.05, sound={"success": "radio-coast-good", "glitch": "radio-problem", "failure": "radio-off-trajectory"}[v]))
    if v == "glitch":
        cues.append(dict(at=4.6, sound="telemetry-blip", loop=True, until=CO_D[v], fade=0.4))
    return dict(duration=CO_D[v], revealAt=CO_R[v], cues=sorted(cues, key=lambda c: c["at"]))


# --- lunar flyby ---------------------------------------------------------------------------------

FB_D = {"success": 6.4, "glitch": 6.4, "failure": 6.4}
FB_R = {"success": 3.6, "glitch": 4.4, "failure": 4.4}
FB_FORK = 3.1


def build_flyby(variant, n):
    fresh()
    launch_clip.VOLUME_RANGE = (0.05, 60.0)
    sc = bpy.context.scene
    cam = style_tests.camera(location=(2.4, -1.5, 0.4), target=(0.7, 0.2, 0.1), lens=50)
    style_tests.render_settings(samples=24)
    style_tests.clear_lights()
    w = bpy.data.worlds.get("lw-space") or bpy.data.worlds.new("lw-space")
    sc.world = w
    w.use_nodes = True
    bg = next(nd for nd in w.node_tree.nodes if nd.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.0, 0.0, 0.0, 1)
    style_tests.sun(elevation=15, rotation=200, strength=4.0)
    sc.view_settings.exposure = -0.3
    # the Moon passing: drawn at a twentieth of its distance and size (60,000 km off: about 3 degrees)
    dist = 6.0e7 * MOON_SCALE
    far = {"success": 1.0, "glitch": 1.6, "failure": 3.2}[variant]
    m = moon.build(common.collection("moonf"), Vector((-dist * 0.7, dist * 0.7, 0)), Vector((1, -1, 0)))
    m.scale = (MOON_SCALE,) * 3
    bpy.context.view_layer.update()          # the scale isn't in matrix_world until then
    base = m.matrix_world.copy()
    for f in range(n + 1):
        t = f / FPS
        k = 1.0 if t < FB_FORK else 1.0 + (far - 1.0) * smooth((t - FB_FORK) / 1.6)
        slide = Vector((dist * 0.12 * (t - 3.2), -dist * 0.06 * (t - 3.2), 0))
        m.matrix_world = Matrix.Translation(base.translation * (k - 1.0) + slide) @ base
        m.keyframe_insert("location", frame=f)
    stage, cone = probe(common.collection("p4"))
    bpy.context.view_layer.update()
    c0 = cone.matrix_world.copy()
    cone.parent = None                       # (the local transform stays: put the world one back)
    cone.matrix_world = c0
    for o in list(bpy.data.objects):
        if o.name.startswith("p4-motor"):
            bpy.data.objects.remove(o, do_unlink=True)
    spin = 0.0
    for f in range(n + 1):
        spin += 2 * math.pi * 0.4 / FPS
        keyed(cone, f, c0 @ Matrix.Rotation(spin, 4, "Z"))
    for f in range(n + 1):
        t = f / FPS
        cam_keys(cam, f, Vector((2.4, -1.5, 0.4)) + Vector((0.02, -0.02, 0)) * t, Vector((0.7, 0.2, 0.1)).lerp(Vector((0.5, 0.4, 0.1)), smooth(t / 6.0)))
    blur(0.15)


def flyby_sidecar(v):
    cues = [dict(at=0.3, sound="telemetry-blip", loop=True, until=FB_D[v] if v != "failure" else FB_R[v], fade=0.4)]
    cues.append(dict(at=FB_R[v] + 0.05, sound={"success": "radio-flyby-good", "glitch": "radio-course-corrected",
                                               "failure": "radio-off-trajectory"}[v]))
    return dict(duration=FB_D[v], revealAt=FB_R[v], cues=sorted(cues, key=lambda c: c["at"]))


# --- entry -----------------------------------------------------------------------------------------

CLIPS_OF = {"deploy": ("pioneer-4-deployment", DEP_D, dep_sidecar, build_deploy),
            "tpi": ("pioneer-4-tpi", TPI_D, tpi_sidecar, build_tpi),
            "coast": ("pioneer-4-trans-lunar-coast", CO_D, coast_sidecar, build_coast),
            "flyby": ("pioneer-4-lunar-flyby", FB_D, flyby_sidecar, build_flyby)}


def write_sidecars():
    CLIPS.mkdir(parents=True, exist_ok=True)
    for which, (clip, d, sidecar, _) in CLIPS_OF.items():
        for v in ("success", "glitch", "failure"):
            p = CLIPS / f"{clip}-{v}.json"
            p.write_text(json.dumps(sidecar(v), indent=1) + "\n", encoding="utf-8")
            print("wrote", p)


def main(which):
    clip, durations, _, build = CLIPS_OF[which]
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    variant = argv[0] if argv else "success"
    sc = bpy.context.scene
    sc.render.fps = FPS
    n = int(round(durations[variant] * FPS))
    sc.frame_start, sc.frame_end = 0, n
    build(variant, n)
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
