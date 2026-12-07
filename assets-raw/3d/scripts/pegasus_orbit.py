"""Pegasus in Earth orbit (`pegasus-earth-orbit`) and its extended experiments
(`pegasus-advanced-experiments-earth-orbit`), three variants each, as frames.

    blender -b --python assets-raw/3d/scripts/pegasus_orbit.py -- <variant> [first last] [--still t] [--advanced]
    blender -b --python assets-raw/3d/scripts/pegasus_orbit.py -- --sidecars

Earth orbit (shots/pegasus.md, step 6): the S-IV with Pegasus's wings out, turning slowly over the
sunlit Earth, the wings flashing as they catch the sun; cut to a tracking station following the pass
(the Microlock station of Explorer's clips stands in: Pegasus was tracked by NASA's network of 1965
*(check what)*). Glitch: the station loses it and hunts. Failure: the orbit decays: the wings tear
off in the upper air, the stage glows; from the ground, a streak breaking up.
Advanced experiments (step 7): `advanced_clip.py`'s sunrise over the night side with the Pegasus stack
far off in place of Explorer 1; micrometeoroid strikes as tiny flashes on the panels (a stylised
touch: user, 2026-11-29). Glitch: a long night pass, low power. Failure: the power fails, the radio
goes quiet.
"""
import json
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import advanced_clip  # noqa: E402
import common  # noqa: E402
import earth  # noqa: E402
import earth_orbit_clip  # noqa: E402
import launch_clip  # noqa: E402
import pegasus_deploy  # noqa: E402
import pegasus_sat  # noqa: E402
import puffs  # noqa: E402
import style_tests  # noqa: E402

CLIP = "pegasus-earth-orbit"
ADV = "pegasus-advanced-experiments-earth-orbit"
CLIPS = earth_orbit_clip.CLIPS
FPS = 30
DURATION = earth_orbit_clip.DURATION
REVEAL = earth_orbit_clip.REVEAL
CUT = earth_orbit_clip.CUT
HEAT = earth_orbit_clip.HEAT
SUN = earth_orbit_clip.SUN
ADV_DURATION = {"success": 6.4, "glitch": 7.2, "failure": 6.8}
ADV_REVEAL = {"success": 2.6, "glitch": 3.6, "failure": 3.8}
QUIET = 3.8


def smooth(x):
    return launch_clip.smooth(x)


def deployed(col):
    """The stack with the wings fully out; returns (root, wings)."""
    root, csm, wings = pegasus_deploy.stack(col)
    for o in [csm] + list(csm.children_recursive):
        bpy.data.objects.remove(o, do_unlink=True)
    if not pegasus_sat.MODEL:                       # (the model's frames run on drivers: kept)
        for w in wings:
            for p in w:
                p.animation_data_clear()
    pegasus_sat.unfold(wings, lambda w: 1.0, None)
    return root, wings


def turn(root, n, rate=math.radians(3.5), axis=Vector((0.3, 0.2, 1.0))):
    base = root.matrix_world.copy()
    root.rotation_mode = "QUATERNION"
    for f in range(n + 1):
        root.matrix_world = Matrix.Rotation(rate * f / FPS, 4, axis.normalized()) @ base
        root.keyframe_insert("location", frame=f)
        root.keyframe_insert("rotation_quaternion", frame=f)


def wing_heating(hinges, n):
    """Explorer's heating (earth_orbit_clip.heating) on the wings: the panels burn away one at a time, as
    there, but the glow and its streaming plasma sit on the panel that's going, so the fire climbs the
    wings with the break-up (Explorer's stayed at the stack's centre, between the wings: user, 2026-11-29)."""
    pcol = common.collection("puffs")
    fire = puffs.material("puff-plasma", density=3.0, white=(0.9, 0.5, 0.25), dark=(0.2, 0.1, 0.06),
                          heat=10.0, heat_color=(1.0, 0.45, 0.12))
    light = bpy.data.lights.new("plasma-light", "POINT")
    light.color = (1.0, 0.5, 0.2)
    lo = bpy.data.objects.new("plasma-light", light)
    common.collection("orbit-sat", clear=False).objects.link(lo)
    rnd = random.Random(12)
    sc = bpy.context.scene
    f0 = int(round(earth_orbit_clip.HEAT * FPS))
    gone = [f0 + int((0.7 + 0.35 * i) * FPS) for i in range(len(hinges))]
    for i, h in enumerate(hinges):
        for o in [h] + list(h.children):
            for f, hide in ((0, False), (gone[i] - 1, False), (gone[i], True)):
                o.hide_render = hide
                o.keyframe_insert("hide_render", frame=f)

    def middle(h):
        pts = []
        for c in h.children:
            if c.type == "MESH":
                pts += [c.matrix_world @ Vector(b) for b in c.bound_box]
        return sum(pts, Vector()) / len(pts) if pts else h.matrix_world.translation.copy()

    for f in range(n + 1):
        t = f / FPS
        k = max(0.0, min(1.0, (t - earth_orbit_clip.HEAT) / 1.6))
        nxt = next((i for i, g in enumerate(gone) if g > f), None)
        if f < f0 or nxt is None:
            light.energy = 0.0
            light.keyframe_insert("energy", frame=f)
            continue
        sc.frame_set(f)
        at = middle(hinges[nxt])
        lo.location = at
        lo.keyframe_insert("location", frame=f)
        light.energy = 900 * k * (0.85 + 0.3 * rnd.random())
        light.keyframe_insert("energy", frame=f)
        for j in range(1 + int(3 * k)):
            a = at + Vector((rnd.uniform(-0.4, 0.4), rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 0.6)))
            puffs.emit(pcol, fire, f"plasma-{f:03d}-{j}", f, range(f, n + 1),
                       lambda age, a=a: a + Vector((-9.0 * age, 0.0, 0.0)),
                       lambda age, k=k: 0.15 + (0.4 + 0.8 * k) * math.sqrt(min(age, 0.5) / 0.5),
                       lambda age, k=k: min(1.0, age / 0.02) * max(0.0, (0.3 + 0.6 * k) * (1 - age / 0.5)),
                       None, lambda age, k=k: max(0.0, k * (1.0 - age / 0.45)))


def build_orbit(variant, n):
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    sc = bpy.context.scene
    launch_clip.VOLUME_RANGE = (0.5, 400.0)
    low = variant == "failure"
    cam = style_tests.camera(location=(-20.0, -46.0, 10.0), target=(-4.0, 0, 0), lens=30)
    globe = earth.build(common.collection("orbit"), SUN, altitude=1.4e5 if low else 5.0e5, clouds=0.6, over=(20.0, -40.0))
    air = bpy.data.objects["earth-atmosphere"]
    style_tests.render_settings(samples=24)
    sc.view_settings.exposure = -0.3
    root, wings = deployed(common.collection("pegasus"))
    centre = globe.matrix_world.translation.copy()
    base_g, base_a = globe.matrix_world.copy(), air.matrix_world.copy()
    rate = math.radians(0.06) * (14.0 if low else 9.0)
    for f in range(n + 1):
        tr = Matrix.Translation(centre) @ Matrix.Rotation(-rate * f / FPS, 4, "Y") @ Matrix.Translation(-centre)
        for o, b in ((globe, base_g), (air, base_a)):
            o.matrix_world = tr @ b
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("rotation_euler", frame=f)
    turn(root, n)
    if low:
        # the upper air: plasma off the nose of the stack, the wings torn away one panel at a time
        wing_heating([p for w in wings for p in w[::-1]], n)
    for f in range(n + 1):
        t = f / FPS
        a = math.radians(-35 + 6 * t)              # (the deployment ends near -104: from there the cut read as a stutter, user 2026-12-07)
        loc = Vector((64.0 * math.cos(a) - 4.0, 64.0 * math.sin(a), 30.0 + 0.3 * t))
        cam.location = loc
        cam.rotation_euler = (Vector((-2.0, 0, 1.5)) - loc).to_track_quat("-Z", "Y").to_euler()
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.3
    return cam


def build(variant, shot):
    n = int(round(DURATION[variant] * FPS))
    sc = bpy.context.scene
    sc.render.fps = FPS
    sc.frame_start, sc.frame_end = 0, n
    return build_orbit(variant, n) if shot == "orbit" else earth_orbit_clip.build_station(variant, n)


def render_range(variant, first, last):
    n = int(round(DURATION[variant] * FPS))
    first = 0 if first is None else first
    last = n if last is None else last
    cut = int(round(CUT[variant] * FPS))
    for shot, lo, hi in (("orbit", first, min(last, cut - 1)), ("station", max(first, cut), last)):
        if lo > hi:
            continue
        build(variant, shot)
        launch_clip.render_frames(variant, lo, hi, clip=CLIP)


# --- advanced experiments ----------------------------------------------------------------------

FAR = Vector((78.0, 10.0, -3.0))


def build_advanced(variant):
    advanced_clip.DURATION = ADV_DURATION
    explorer = advanced_clip.build("success" if variant == "failure" else variant)
    n = int(round(ADV_DURATION[variant] * FPS))
    bpy.context.scene.frame_end = n
    for o in [explorer] + list(explorer.children_recursive):
        bpy.data.objects.remove(o, do_unlink=True)
    root, wings = deployed(common.collection("pegasus"))
    root.matrix_world = Matrix.Translation(FAR) @ Matrix.Rotation(math.radians(-30), 4, "Z") @ root.matrix_world
    turn(root, n, rate=math.radians(5))
    # micrometeoroid strikes: a tiny flash on a panel now and then
    pcol = common.collection("puffs")
    flash = puffs.material("puff-strike", density=3.0, white=(1.0, 0.95, 0.85), heat=14.0, heat_color=(1.0, 0.85, 0.6))
    rnd = random.Random(65)
    panels = pegasus_sat.panels()
    times = sorted(rnd.uniform(0.6, ADV_DURATION[variant] - 0.4) for _ in range(5))
    for j, t in enumerate(times):
        f = int(round(t * FPS))
        bpy.context.scene.frame_set(f)
        p = rnd.choice(panels)
        at = p.matrix_world @ pegasus_sat.panel_point(p, rnd)
        puffs.emit(pcol, flash, f"strike-{j}", f, range(f, n + 1), lambda age, at=at.copy(): at,
                   lambda age: 0.25 + 0.6 * min(1.0, age / 0.05),
                   lambda age: max(0.0, 1.0 - age / 0.12), None, lambda age: max(0.0, 1.0 - age / 0.1))
    return root


def adv_sidecar(variant):
    cues = [dict(at=0.2, sound="telemetry-blip", loop=True,
                 until=ADV_DURATION[variant] if variant == "success" else (QUIET if variant == "failure" else ADV_REVEAL["glitch"]),
                 fade=0.3)]
    if variant == "success":
        cues.append(dict(at=ADV_REVEAL["success"] + 0.05, sound="radio-orbit-science"))
    if variant == "glitch":
        cues.append(dict(at=ADV_REVEAL["glitch"] + 0.05, sound="radio-undervolt"))
        cues.append(dict(at=5.4, sound="telemetry-blip", loop=True, until=ADV_DURATION["glitch"], fade=0.3))
    if variant == "failure":
        cues.append(dict(at=ADV_REVEAL["failure"] + 0.05, sound="radio-data-lost"))
    cues.sort(key=lambda c: c["at"])
    return dict(duration=ADV_DURATION[variant], revealAt=ADV_REVEAL[variant], cues=cues)


def write_sidecars():
    CLIPS.mkdir(parents=True, exist_ok=True)
    for v in DURATION:
        for name, d in ((CLIP, earth_orbit_clip.sidecar(v)), (ADV, adv_sidecar(v))):
            p = CLIPS / f"{name}-{v}.json"
            p.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8")
            print("wrote", p)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--sidecars" in argv:
        write_sidecars()
        sys.exit(0)
    variant = argv[0] if argv else "success"
    if "--advanced" in argv:
        launch_clip.VOLUME_RANGE = (0.3, 300.0)
        build_advanced(variant)
        if "--still" in argv:
            t = float(argv[argv.index("--still") + 1])
            launch_clip.render_still(variant, t, launch_clip.FRAMES.parent / "previews" / ADV / f"{variant}-{t:.2f}.png")
        else:
            nums = [int(a) for a in argv[1:3] if a.lstrip("-").isdigit()]
            launch_clip.render_frames(variant, *(nums + [None, None])[:2], clip=ADV)
    elif "--still" in argv:
        t = float(argv[argv.index("--still") + 1])
        build(variant, earth_orbit_clip.shot_of(variant, int(round(t * FPS))))
        launch_clip.render_still(variant, t, launch_clip.FRAMES.parent / "previews" / CLIP / f"{variant}-{t:.2f}.png")
    else:
        nums = [int(a) for a in argv[1:3] if a.lstrip("-").isdigit()]
        render_range(variant, *(nums + [None, None])[:2])
