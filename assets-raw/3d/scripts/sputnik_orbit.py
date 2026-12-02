"""Sputnik 1 in Earth orbit (`sputnik-1-earth-orbit`) and its extended experiments
(`sputnik-1-advanced-experiments-earth-orbit`), three variants each, as frames.

    blender -b --python assets-raw/3d/scripts/sputnik_orbit.py -- <variant> [first last] [--still t] [--advanced]
    blender -b --python assets-raw/3d/scripts/sputnik_orbit.py -- --sidecars

Earth orbit (shots/sputnik-1.md, step 6), two scenes cut together:
1. ORBIT: the polished sphere over the sunlit Earth, its antennas trailing, turning slowly;
2. TOWN: a town at dusk (`town.py`), a radio amateur's antenna on the roof in the foreground, and
   crossing the evening sky the core stage, a bright moving star (what people saw: the sphere itself
   was barely visible).
- glitch: the point fades as the core passes into the Earth's shadow, and the beeps are lost; they
  come back a moment later (the sphere still sunlit higher up).
- failure: the orbit is too low: the sphere skims the air, glowing; from the town, a fiery streak
  breaking up across the sky.
Advanced experiments (step 7): `advanced_clip.py`'s sunrise over the night side with the sphere in
place of Explorer 1, turning slowly rather than tumbling; the failure is the batteries dying: a last
pass in sunlight and the beeps stop, the sphere still lit (it wasn't the sun that ended it).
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
import common  # noqa: E402
import earth  # noqa: E402
import earth_orbit_clip  # noqa: E402
import launch_clip  # noqa: E402
import puffs  # noqa: E402
import r7  # noqa: E402
import style_tests  # noqa: E402
import town  # noqa: E402

CLIP = "sputnik-1-earth-orbit"
ADV = "sputnik-1-advanced-experiments-earth-orbit"
CLIPS = earth_orbit_clip.CLIPS
FPS = 30
DURATION = earth_orbit_clip.DURATION
REVEAL = earth_orbit_clip.REVEAL
CUT = earth_orbit_clip.CUT
HEAT, HUNT, BREAK = earth_orbit_clip.HEAT, earth_orbit_clip.HUNT, earth_orbit_clip.BREAK
SUN = earth_orbit_clip.SUN
TOWN_CAM = (Vector((-4.0, -15.0, 9.8)), Vector((12.0, 90.0, 22.0)), 24.0)
ADV_DURATION = {"success": 6.4, "glitch": 7.2, "failure": 6.0}
ADV_REVEAL = {"success": 2.6, "glitch": 3.6, "failure": 3.6}
QUIET = 3.6              # the advanced failure: the beeps stop


def smooth(x):
    return launch_clip.smooth(x)


def sphere(col):
    """Sputnik alone: the sphere with its four antennas swept back, its axis along +X."""
    root = r7.build(common.collection("r7"))
    sat = bpy.data.objects["r7-sputnik"]
    keep = {sat} | set(sat.children_recursive)
    for o in list(bpy.data.objects):
        if o.name.startswith("r7") and o not in keep:
            bpy.data.objects.remove(o, do_unlink=True)
    sat.parent = None
    sat.matrix_world = Matrix.Rotation(math.radians(90), 4, "Y")
    for k in range(4):
        w = bpy.data.objects[f"r7-sputnik-whip{k}"]
        w.rotation_euler = (0, math.radians(-35), k * math.pi / 2 + math.pi / 4)
    sat.rotation_mode = "QUATERNION"
    return sat


def turn(sat, n, rate=math.radians(12)):
    """Sputnik wasn't stabilized: it turned slowly."""
    base = sat.matrix_world.copy()
    axis = Vector((0.4, 0.3, 1.0)).normalized()
    for f in range(n + 1):
        sat.matrix_world = Matrix.Rotation(rate * f / FPS, 4, axis) @ base
        sat.keyframe_insert("location", frame=f)
        sat.keyframe_insert("rotation_quaternion", frame=f)


# --- earth orbit -------------------------------------------------------------------------------

def build_orbit(variant, n):
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    sc = bpy.context.scene
    launch_clip.VOLUME_RANGE = (0.3, 120.0)
    cam = style_tests.camera(location=(1.6, -3.0, 0.8), target=(0.0, 0, -0.1), lens=30)
    low = variant == "failure"
    globe = earth.build(common.collection("orbit"), SUN, altitude=1.3e5 if low else 2.5e5, clouds=0.6, over=(40.0, 45.0))
    air = bpy.data.objects["earth-atmosphere"]
    style_tests.render_settings(samples=24)
    sc.view_settings.exposure = -0.3
    sat = sphere(common.collection("orbit-sat"))
    bpy.context.view_layer.update()          # the globe's matrix is stale until then (it read as the origin)
    centre = globe.matrix_world.translation.copy()
    base_g, base_a = globe.matrix_world.copy(), air.matrix_world.copy()
    rate = math.radians(0.065) * (14.0 if low else 9.0)
    for f in range(n + 1):
        tr = Matrix.Translation(centre) @ Matrix.Rotation(-rate * f / FPS, 4, "Y") @ Matrix.Translation(-centre)
        for o, b in ((globe, base_g), (air, base_a)):
            o.matrix_world = tr @ b
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("rotation_euler", frame=f)
    turn(sat, n)
    if low:
        hinges = [bpy.data.objects.get(f"r7-sputnik-model-antenna{k}") or bpy.data.objects[f"r7-sputnik-whip{k}"]
                  for k in range(4)]                # (the model's antennas burn off, not our hidden whips)
        earth_orbit_clip.heating(sat, hinges, n)
        for o in bpy.data.objects:
            if o.name.startswith("plasma-light"):
                o.location = (0.9, 0, 0)
    for f in range(n + 1):
        t = f / FPS
        a = math.radians(-60 + 8 * t)
        loc = Vector((5.0 * math.cos(a) - 0.6, 5.0 * math.sin(a), 1.2 + 0.05 * t))
        cam.location = loc
        cam.rotation_euler = (Vector((-0.2, 0, -0.15)) - loc).to_track_quat("-Z", "Y").to_euler()
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.3
    return cam


def track(variant, t):
    t0 = CUT[variant]
    u = (t - t0) / (DURATION[variant] - t0)
    if variant == "failure":
        return math.radians(-8 + 46 * u), math.radians(30 - 12 * u)
    return math.radians(2 + 34 * u), math.radians(26 + 12 * u)


def sky_point(az, el, dist, origin):
    return Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el))) * dist + origin


def build_town(variant, n):
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    sc = bpy.context.scene
    launch_clip.VOLUME_RANGE = (5.0, 8000.0)
    col = common.collection("town")
    roof = town.build(col)
    cam = style_tests.camera(location=tuple(TOWN_CAM[0]), target=tuple(TOWN_CAM[1]), lens=TOWN_CAM[2])
    cam.data.clip_end = 30000
    for f in range(n + 1):
        t = f / FPS
        a, e = track(variant, t - 0.3)
        aim = TOWN_CAM[1].lerp(sky_point(a, e, 120.0, TOWN_CAM[0]), 0.25)
        cam.rotation_euler = (aim - TOWN_CAM[0]).to_track_quat("-Z", "Y").to_euler()
        cam.keyframe_insert("rotation_euler", frame=f)
    style_tests.render_settings(samples=24)
    sc.view_settings.exposure = 0.4
    import bmesh
    sat = bpy.data.objects.new("sat-light", bpy.data.meshes.new("sat-light"))
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=6, radius=7.0)
    bm.to_mesh(sat.data)
    bm.free()
    glow = common.material("sat-glow", (1, 1, 1), Emission_Color=(1.0, 0.97, 0.9, 1.0), Emission_Strength=40.0)
    sat.data.materials.append(glow)
    col.objects.link(sat)
    bsdf = next(nd for nd in glow.node_tree.nodes if nd.type == "BSDF_PRINCIPLED")
    st = bsdf.inputs["Emission Strength"]
    for f in range(n + 1):
        t = f / FPS
        a, e = track(variant, t)
        sat.location = sky_point(a, e, 4000.0, TOWN_CAM[0])
        sat.keyframe_insert("location", frame=f)
        if variant == "glitch":
            # into the Earth's shadow: it fades out (and the beeps go); the call-out brings them back
            k = 1.0 - smooth((t - HUNT[0] + 0.3) / 0.8)
            st.default_value = 40.0 * k
            st.keyframe_insert("default_value", frame=f)
    if variant == "failure":
        earth_orbit_clip.CUT = CUT
        earth_orbit_clip.track = track
        earth_orbit_clip.sky_point = lambda az, el, dist: sky_point(az, el, dist, TOWN_CAM[0])
        earth_orbit_clip.streak(sat, n)
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.5
    return cam


def build(variant, shot):
    n = int(round(DURATION[variant] * FPS))
    sc = bpy.context.scene
    sc.render.fps = FPS
    sc.frame_start, sc.frame_end = 0, n
    return build_orbit(variant, n) if shot == "orbit" else build_town(variant, n)


def shot_of(variant, f):
    return "orbit" if f < int(round(CUT[variant] * FPS)) else "town"


def render_range(variant, first, last):
    n = int(round(DURATION[variant] * FPS))
    first = 0 if first is None else first
    last = n if last is None else last
    cut = int(round(CUT[variant] * FPS))
    for shot, lo, hi in (("orbit", first, min(last, cut - 1)), ("town", max(first, cut), last)):
        if lo > hi:
            continue
        build(variant, shot)
        launch_clip.render_frames(variant, lo, hi, clip=CLIP)


# --- advanced experiments ----------------------------------------------------------------------

def build_advanced(variant):
    """advanced_clip's scene with the sphere: the satellite swapped after it's built."""
    advanced_clip.DURATION = ADV_DURATION
    adv_variant = "success" if variant == "failure" else variant      # the light: sunlit throughout
    explorer = advanced_clip.build(adv_variant)
    n = int(round(ADV_DURATION[variant] * FPS))
    bpy.context.scene.frame_end = n
    for o in [explorer] + list(explorer.children_recursive):
        bpy.data.objects.remove(o, do_unlink=True)
    sat = sphere(common.collection("adv-sat", clear=False))
    # side on to the camera, a little further off than Explorer 1 (it is a quarter its size)
    sat.matrix_world = Matrix.Translation((2.0, 0.8, 0.1)) @ Matrix.Rotation(math.radians(-90), 4, "X")
    turn(sat, n, rate=math.radians(18))
    return sat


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
        launch_clip.VOLUME_RANGE = (0.3, 120.0)
        build_advanced(variant)
        if "--still" in argv:
            t = float(argv[argv.index("--still") + 1])
            launch_clip.render_still(variant, t, launch_clip.FRAMES.parent / "previews" / "sputnik-adv" / f"{variant}-{t:.2f}.png")
        else:
            nums = [int(a) for a in argv[1:3] if a.lstrip("-").isdigit()]
            launch_clip.render_frames(variant, *(nums + [None, None])[:2], clip=ADV)
    elif "--still" in argv:
        t = float(argv[argv.index("--still") + 1])
        build(variant, shot_of(variant, int(round(t * FPS))))
        launch_clip.render_still(variant, t, launch_clip.FRAMES.parent / "previews" / "sputnik-orbit" / f"{variant}-{t:.2f}.png")
    else:
        nums = [int(a) for a in argv[1:3] if a.lstrip("-").isdigit()]
        render_range(variant, *(nums + [None, None])[:2])
