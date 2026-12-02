"""Explorer 1 in Earth orbit (`explorer-1-earth-orbit`), three variants, as frames.

    blender -b --python assets-raw/3d/scripts/earth_orbit_clip.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/earth_orbit_clip.py -- --sidecars

The story (shots/explorer-1.md, step 6), two scenes cut together, no dashed orbit and no radio rings:
1. ORBIT: the satellite spinning over the sunlit Earth, its whips out, the ground sliding by;
2. STATION: a Microlock tracking station at dusk (ground_station.py), its helix array turning to
   follow the pass, the satellite a moving point of light still in the sun overhead.
- glitch: at the station the signal drops: the array hunts round the satellite's track, then
  locks on again.
- failure: the orbit is too low: the satellite skims the upper air, the gas round it glowing,
  the whips burning off; from the ground, a fiery streak breaking up across the evening sky.
"""
import json
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Quaternion, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402
import deployment_clip  # noqa: E402
import earth  # noqa: E402
import ground_station  # noqa: E402
import launch_clip  # noqa: E402
import launch_prep_clip  # noqa: E402
import puffs  # noqa: E402
import style_tests  # noqa: E402

CLIP = "explorer-1-earth-orbit"
CLIPS = launch_prep_clip.CLIPS
FPS = 30
DURATION = {"success": 6.6, "glitch": 7.0, "failure": 7.2}
REVEAL = {"success": 3.8, "glitch": 4.1, "failure": 2.6}
CUT = {"success": 3.0, "glitch": 3.0, "failure": 3.4}
HEAT = 0.9               # failure: the glow starts
HUNT = (4.0, 5.6)        # glitch: the array has lost it, and finds it again
BREAK = 4.7              # failure: the streak breaks up
SUN = Vector((0.35, -0.4, 0.85))
SPIN = 750 / 60


def smooth(x):
    return launch_clip.smooth(x)


# --- orbit ------------------------------------------------------------------------------------

def build_orbit(variant, n):
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    sc = bpy.context.scene
    launch_clip.VOLUME_RANGE = (0.5, 120.0)
    cam = style_tests.camera(location=(2.6, -3.4, 1.2), target=(0.6, 0, 0), lens=30)
    low = variant == "failure"
    globe = earth.build(common.collection("orbit"), SUN, altitude=1.3e5 if low else 3.6e5,
                        clouds=0.6, over=(10.0, -35.0))
    air = bpy.data.objects["earth-atmosphere"]
    style_tests.render_settings(samples=24)
    sc.view_settings.exposure = -0.3
    col = common.collection("orbit-sat")
    explorer, hinges, cluster = deployment_clip.build_satellite(col)
    for o in [cluster] + list(cluster.children_recursive):
        bpy.data.objects.remove(o, do_unlink=True)
    # the Earth sliding beneath, faster than it would (a few seconds of a 115-minute orbit show
    # nothing moving): a sense of the pace
    centre = globe.matrix_world.translation.copy()
    base_g, base_a = globe.matrix_world.copy(), air.matrix_world.copy()
    rate = math.radians(0.065) * (14.0 if low else 9.0)
    for f in range(n + 1):
        turn = Matrix.Translation(centre) @ Matrix.Rotation(-rate * f / FPS, 4, "Y") @ Matrix.Translation(-centre)
        for o, b in ((globe, base_g), (air, base_a)):
            o.matrix_world = turn @ b
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("rotation_euler", frame=f)
    base = explorer.matrix_world.copy()
    spin = 0.0
    for f in range(n + 1):
        spin += 2 * math.pi * SPIN / FPS
        explorer.matrix_world = base @ Matrix.Rotation(spin, 4, "Z")
        explorer.keyframe_insert("location", frame=f)
        explorer.keyframe_insert("rotation_quaternion", frame=f)
        for k, h in enumerate(hinges):
            h.rotation_euler = (0, math.radians(90), k * math.pi / 2)
            h.keyframe_insert("rotation_euler", frame=f)
    if low:
        heating(explorer, hinges, n)
    # the camera drifts round it slowly: the satellite against the turning Earth
    for f in range(n + 1):
        t = f / FPS
        a = math.radians(-52 + 9 * t)
        loc = Vector((0.6 + 4.2 * math.cos(a), 4.2 * math.sin(a), 1.1 + 0.08 * t))
        cam.location = loc
        cam.rotation_euler = (Vector((0.6, 0, -0.15)) - loc).to_track_quat("-Z", "Y").to_euler()
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.3
    return cam


def heating(explorer, hinges, n, span=(1.4, 2.0), fan=0.4, frame=None):
    """Skimming the air: the gas piling up ahead of it glows, streaming back, brighter and
    hotter; the whips burn off one by one; sparks. The gas starts between `span`'s x and streams
    back along -x, `fan` spreading it sideways; `frame(f)`, if given, carries those coordinates to
    the world's at the frame each puff starts (for a craft that turns as it goes)."""
    pcol = common.collection("puffs")
    fire = puffs.material("puff-plasma", density=3.0, white=(0.9, 0.5, 0.25), dark=(0.2, 0.1, 0.06),
                          heat=10.0, heat_color=(1.0, 0.45, 0.12))
    light = bpy.data.lights.new("plasma-light", "POINT")
    light.color = (1.0, 0.5, 0.2)
    lo = bpy.data.objects.new("plasma-light", light)
    lo.location = (1.6, 0, 0)
    common.collection("orbit-sat", clear=False).objects.link(lo)
    rnd = random.Random(12)
    f0 = int(round(HEAT * FPS))
    for f in range(n + 1):
        t = f / FPS
        k = max(0.0, min(1.0, (t - HEAT) / 1.6))
        light.energy = 800 * k * (0.85 + 0.3 * rnd.random())
        light.keyframe_insert("energy", frame=f)
        if f < f0:
            continue
        for j in range(1 + int(3 * k)):
            at = Vector((rnd.uniform(*span), rnd.uniform(-0.12, 0.12), rnd.uniform(-0.12, 0.12)))
            vel = Vector((-9.0, fan * at.y, fan * at.z))
            if frame is not None:
                m = frame(f)
                at, vel = m @ at, m.to_3x3() @ vel
            puffs.emit(pcol, fire, f"plasma-{f:03d}-{j}", f, range(f, n + 1),
                       lambda age, at=at, vel=vel: at + vel * age,
                       lambda age, k=k: 0.08 + (0.25 + 0.5 * k) * math.sqrt(min(age, 0.5) / 0.5),
                       lambda age, k=k: min(1.0, age / 0.02) * max(0.0, (0.3 + 0.6 * k) * (1 - age / 0.5)),
                       None, lambda age, k=k: max(0.0, k * (1.0 - age / 0.45)))
    # the whips go, one at a time
    for i, h in enumerate(hinges):
        fb = f0 + int((0.7 + 0.35 * i) * FPS)
        for o in [h] + list(h.children):
            for f, hide in ((0, False), (fb - 1, False), (fb, True)):
                o.hide_render = hide
                o.keyframe_insert("hide_render", frame=f)


# --- the station ------------------------------------------------------------------------------

# Behind the array and to one side, so its helices show half in profile, low in the frame, with
# the sky the satellite crosses above it.
STATION_CAM = (Vector((3.9, -8.4, 1.3)), Vector((7.0, 9.7, 11.5)), 24.0)
# ...and before it, close on the array from the side: its helices in profile, turning.
PROFILE_CAM = (Vector((7.0, -2.6, 2.6)), Vector((0.0, 0.6, 4.2)), 32.0)
SPLIT = {"success": 4.6, "glitch": 5.0, "failure": 4.2}


def track(variant, t):
    """Where the satellite is in the station's sky: azimuth, elevation (radians)."""
    t0 = CUT[variant]
    u = (t - t0) / (DURATION[variant] - t0)
    if variant == "failure":
        return math.radians(-5 + 50 * u), math.radians(24 - 12 * u)
    return math.radians(5 + 40 * u), math.radians(32 + 14 * u)


def sky_point(az, el, dist):
    return Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el))) * dist + Vector((0, 0, 3.4))


def build_station(variant, n):
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    sc = bpy.context.scene
    launch_clip.VOLUME_RANGE = (5.0, 6000.0)
    col = common.collection("station")
    az, el = ground_station.build(col)
    cam = style_tests.camera(location=tuple(STATION_CAM[0]), target=tuple(STATION_CAM[1]), lens=STATION_CAM[2])
    cam.data.clip_end = 30000
    for f in range(n + 1):
        t = f / FPS
        loc, aim, lens = PROFILE_CAM if t < SPLIT[variant] else STATION_CAM
        if t < SPLIT[variant]:                         # a slow push in on the profile
            loc = loc.lerp(aim, 0.08 * (t - CUT[variant]))
        cam.location = loc
        cam.rotation_euler = (aim - loc).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = lens
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        cam.data.keyframe_insert("lens", frame=f)
    for owner in (cam, cam.data):
        for fc in puffs._fcurves(owner):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"
    style_tests.render_settings(samples=24)
    sc.view_settings.exposure = 0.6
    # the satellite: a point of light still in the sun, high overhead
    sat = bpy.data.objects.new("sat-light", bpy.data.meshes.new("sat-light"))
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=6, radius=6.0)
    bm.to_mesh(sat.data)
    bm.free()
    glow = common.material("sat-glow", (1, 1, 1), Emission_Color=(1.0, 0.97, 0.9, 1.0), Emission_Strength=40.0)
    sat.data.materials.append(glow)
    col.objects.link(sat)
    rnd = random.Random(17)
    f_hunt0, f_hunt1 = int(round(HUNT[0] * FPS)), int(round(HUNT[1] * FPS))
    for f in range(n + 1):
        t = f / FPS
        a, e = track(variant, t)
        sat.location = sky_point(a, e, 4000.0)
        sat.keyframe_insert("location", frame=f)
        # the array: on the satellite, a little behind it (the servos follow), or hunting
        la, le = track(variant, t - 0.25)
        if variant == "glitch" and f_hunt0 <= f < f_hunt1:
            u = (f - f_hunt0) / FPS
            la += math.radians(7.0) * math.sin(u * 4.2)
            le += math.radians(4.0) * math.sin(u * 2.9 + 1.0)
        if variant == "failure" and t > BREAK + 0.8:
            la, le = track(variant, BREAK + 0.8)          # nothing left to follow: it stops
        ground_station.point(az, el, la, le, frame=f)
    if variant == "failure":
        streak(sat, n)
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.5
    return cam


def streak(sat, n):
    """The re-entry seen from the ground: the point of light turning into an orange fireball with
    a tail, then breaking into pieces, each with its own tail, fading."""
    pcol = common.collection("puffs")
    fire = puffs.material("puff-reentry", density=2.0, white=(0.9, 0.6, 0.35), dark=(0.3, 0.2, 0.15),
                          heat=12.0, heat_color=(1.0, 0.5, 0.15))
    mat = bpy.data.materials["sat-glow"]
    bsdf = next(nd for nd in mat.node_tree.nodes if nd.type == "BSDF_PRINCIPLED")
    em = bsdf.inputs["Emission Color"]
    st = bsdf.inputs["Emission Strength"]
    rnd = random.Random(2)
    t0 = CUT["failure"]
    fb = int(round(BREAK * FPS))
    pieces = [Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized() for _ in range(5)]
    for f in range(n + 1):
        t = f / FPS
        k = max(0.0, min(1.0, (t - t0) / 0.6))
        em.default_value = (1.0, 0.95 - 0.4 * k, 0.85 - 0.65 * k, 1.0)
        st.default_value = (40.0 + 120.0 * k) * (0.0 if t > BREAK else 1.0)
        em.keyframe_insert("default_value", frame=f)
        st.keyframe_insert("default_value", frame=f)
        a, e = track("failure", t)
        at = sky_point(a, e, 4000.0)
        if t < t0 or (t > BREAK + 1.6):
            continue
        if t <= BREAK:
            puffs.emit(pcol, fire, f"streak-{f:03d}", f, range(f, n + 1),
                       lambda age, at=at: at + Vector((0, 0, -4.0 * age)),
                       lambda age: 9.0 + 18.0 * math.sqrt(min(age, 1.2) / 1.2),
                       lambda age: min(1.0, age / 0.03) * max(0.0, 0.9 * (1 - age / 1.4)),
                       lambda age: min(0.7, age / 1.0), lambda age: max(0.0, 1.0 - age / 0.5))
        else:
            for j, d in enumerate(pieces):
                u = t - BREAK
                p = at + d * 220.0 * u + Vector((0, 0, -60.0 * u * u))
                fade = max(0.0, 1.0 - u / 1.6)
                puffs.emit(pcol, fire, f"piece{j}-{f:03d}", f, range(f, n + 1),
                           lambda age, p=p: p + Vector((0, 0, -3.0 * age)),
                           lambda age: 5.0 + 9.0 * math.sqrt(min(age, 1.0) / 1.0),
                           lambda age, fade=fade: fade * min(1.0, age / 0.03) * max(0.0, 0.9 * (1 - age / 1.1)),
                           lambda age: min(0.7, age / 0.8), lambda age, fade=fade: fade * max(0.0, 1.0 - age / 0.4))


# --- building, sidecars, rendering ------------------------------------------------------------

def build(variant, shot):
    n = int(round(DURATION[variant] * FPS))
    sc = bpy.context.scene
    sc.render.fps = FPS
    sc.frame_start, sc.frame_end = 0, n
    return build_orbit(variant, n) if shot == "orbit" else build_station(variant, n)


def shot_of(variant, f):
    return "orbit" if f < int(round(CUT[variant] * FPS)) else "station"


def sidecar(variant):
    cut = CUT[variant]
    cues = []
    if variant == "failure":
        cues.append(dict(at=HEAT, sound="reentry-plasma", loop=True, until=DURATION[variant], fade=0.8))
        cues.append(dict(at=REVEAL["failure"] + 0.05, sound="radio-data-lost"))
    else:
        cues.append(dict(at=cut + 0.2, sound="telemetry-blip", loop=True,
                         until=HUNT[0] if variant == "glitch" else DURATION[variant], fade=0.2))
    if variant == "success":
        cues.append(dict(at=REVEAL["success"] + 0.05, sound="radio-signal-good"))
    if variant == "glitch":
        cues.append(dict(at=REVEAL["glitch"] + 0.05, sound="radio-telemetry-lost"))
        cues.append(dict(at=HUNT[1], sound="telemetry-blip", loop=True, until=DURATION["glitch"], fade=0.2))
    cues.sort(key=lambda c: c["at"])
    return dict(duration=DURATION[variant], revealAt=REVEAL[variant], cues=cues)


def write_sidecars():
    CLIPS.mkdir(parents=True, exist_ok=True)
    for v in DURATION:
        p = CLIPS / f"{CLIP}-{v}.json"
        p.write_text(json.dumps(sidecar(v), indent=1) + "\n", encoding="utf-8")
        print("wrote", p)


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


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--sidecars" in argv:
        write_sidecars()
        sys.exit(0)
    variant = argv[0] if argv else "success"
    if "--still" in argv:
        t = float(argv[argv.index("--still") + 1])
        build(variant, shot_of(variant, int(round(t * FPS))))
        launch_clip.render_still(variant, t, launch_clip.FRAMES.parent / "previews" / "orbit" / f"{variant}-{t:.2f}.png")
    else:
        nums = [int(a) for a in argv[1:3] if a.lstrip("-").isdigit()]
        render_range(variant, *(nums + [None, None])[:2])
