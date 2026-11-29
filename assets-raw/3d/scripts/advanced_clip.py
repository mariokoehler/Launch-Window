"""Explorer 1's extended experiments in orbit (`explorer-1-advanced-experiments-earth-orbit`): more
time in orbit for longer measurements, on batteries. Three variants, as frames.

    blender -b --python assets-raw/3d/scripts/advanced_clip.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/advanced_clip.py -- --sidecars

The story (shots/explorer-1.md, step 7): power told by light, no gauge. The satellite in its flat spin (by
now it had settled into tumbling end over end, the whips' doing: the deployment's glitch is how it
began), over the night side, the cities' lights below; the camera looks along its way towards the
limb.
- success: sunrise: the limb brightens orange, the sun's disc clears it, the satellite flashes
  into sunlight; the readings come in.
- glitch: a long pass through the night: the batteries sag (the radio reports low voltage) before
  the sun comes up and they recover.
- failure: a last sunset: the satellite lit, the sun sinking behind the limb, the satellite going
  dark over the night side, and the radio silent.
The sun's direction moves (its elevation seen from the satellite) and the Earth's shaders follow.
"""
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402
import deployment_clip  # noqa: E402
import earth  # noqa: E402
import launch_clip  # noqa: E402
import launch_prep_clip  # noqa: E402
import style_tests  # noqa: E402

CLIP = "explorer-1-advanced-experiments-earth-orbit"
CLIPS = launch_prep_clip.CLIPS
FPS = 30
DURATION = {"success": 6.4, "glitch": 7.2, "failure": 6.8}
REVEAL = {"success": 2.6, "glitch": 3.6, "failure": 3.8}
ALTITUDE = 3.6e5
LIMB = -math.degrees(math.acos(earth.R / (earth.R + ALTITUDE)))     # the horizon's dip, degrees
TUMBLE = 0.45            # the flat spin, turns a second
AZIMUTH = math.radians(12)  # where the sun comes up, round from the camera's line
SUN_AT = 3.0e6           # metres: where the disc is drawn, beyond the horizon point

launch_clip.VOLUME_RANGE = (0.5, 120.0)


def smooth(x):
    return launch_clip.smooth(x)


def sun_elevation(variant, t):
    """The sun's elevation seen from the satellite (degrees): rising through the limb, staying
    under it longer (the glitch), or setting (the failure)."""
    if variant == "success":
        return LIMB - 2.0 + 6.5 * smooth((t - 0.3) / 3.2)
    if variant == "glitch":
        return LIMB - 2.5 + 7.0 * smooth((t - 4.0) / 2.6)
    return LIMB + 4.0 - 7.0 * smooth((t - 0.6) / 3.6)


def sun_dir(el_deg):
    el = math.radians(el_deg)
    return Vector((math.cos(el) * math.cos(AZIMUTH), math.cos(el) * math.sin(AZIMUTH), math.sin(el)))


def sunlight(el_deg):
    """How much of the sun reaches the satellite (0 under the limb, 1 well clear of it), and its
    colour: reddened through the air near the limb."""
    k = max(0.0, min(1.0, (el_deg - (LIMB - 0.25)) / 1.2))
    warm = max(0.0, 1.0 - (el_deg - LIMB) / 3.0)
    return k, (1.0, 1.0 - 0.45 * warm, 1.0 - 0.7 * warm)


def build(variant):
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    sc = bpy.context.scene
    sc.render.fps = FPS
    n = int(round(DURATION[variant] * FPS))
    sc.frame_start, sc.frame_end = 0, n
    cam = style_tests.camera(location=(-3.6, -2.2, 0.9), target=(4.0, 0.4, -0.2), lens=28)
    over = (38.0, 18.0)          # the Mediterranean by night: cities below
    first = sun_dir(sun_elevation(variant, 0))
    globe = earth.build(common.collection("orbit"), first, altitude=ALTITUDE, clouds=0.55, over=over)
    style_tests.render_settings(samples=24)
    sc.view_settings.exposure = 0.0
    col = common.collection("adv-sat")
    explorer, hinges, cluster = deployment_clip.build_satellite(col)
    for o in [cluster] + list(cluster.children_recursive):
        bpy.data.objects.remove(o, do_unlink=True)
    for h in hinges:
        h.rotation_euler = (0, math.radians(90), h.rotation_euler.z)

    # the sun's disc beyond the horizon point (2,200 km off at this height: the Earth hides it
    # below the limb), drawn about three times its true half-degree, as a camera's glare shows it
    disc = bpy.data.objects.new("sun-disc", bpy.data.meshes.new("sun-disc"))
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=SUN_AT * math.tan(math.radians(0.9)))
    bm.to_mesh(disc.data)
    bm.free()
    disc.data.materials.append(common.material("sun-disc", (1, 1, 1), Emission_Color=(1.0, 0.95, 0.85, 1.0),
                                               Emission_Strength=400.0))
    col.objects.link(disc)
    disc.visible_shadow = False

    # the sun moves: the lamp, the disc, and the Earth's shaders (night lights, the limb's glow)
    lamp = bpy.data.objects["sun"]
    surf = bpy.data.materials["earth-surface"].node_tree
    air = bpy.data.materials["earth-atmosphere"].node_tree
    s_dot = next(nd for nd in surf.nodes if nd.type == "VECT_MATH" and nd.operation == "DOT_PRODUCT")
    a_dot = next(nd for nd in air.nodes if nd.type == "VECT_MATH" and nd.operation == "DOT_PRODUCT")
    rot = globe.matrix_world.to_3x3().normalized()
    shine = bpy.data.objects["earthshine"].data
    for f in range(n + 1):
        t = f / FPS
        el = sun_elevation(variant, t)
        d = sun_dir(el)
        lamp.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        k, colour = sunlight(el)
        lamp.data.energy = 5.0 * k
        lamp.data.color = colour
        disc.location = d * SUN_AT
        s_dot.inputs[1].default_value = tuple(rot.transposed() @ d)
        a_dot.inputs[1].default_value = tuple(d)
        shine.energy = 0.25 * k                         # the night side below gives back nothing
        for owner, path in ((lamp, "rotation_euler"), (disc, "location")):
            owner.keyframe_insert(path, frame=f)
        lamp.data.keyframe_insert("energy", frame=f)
        lamp.data.keyframe_insert("color", frame=f)
        shine.keyframe_insert("energy", frame=f)
        s_dot.inputs[1].keyframe_insert("default_value", frame=f)
        a_dot.inputs[1].keyframe_insert("default_value", frame=f)

    # the flat spin: end over end about a transverse axis, slowly
    base = explorer.matrix_world.copy()
    cg = Vector((0.9, 0.0, 0.0))
    for f in range(n + 1):
        a = 2 * math.pi * TUMBLE * f / FPS
        explorer.matrix_world = Matrix.Translation(cg) @ Matrix.Rotation(a, 4, Vector((0.15, 0.3, 1.0)).normalized()) @ Matrix.Translation(-cg) @ base
        explorer.keyframe_insert("location", frame=f)
        explorer.keyframe_insert("rotation_quaternion", frame=f)
    # the camera drifts slowly
    for f in range(n + 1):
        t = f / FPS
        loc = Vector((-3.6 + 0.12 * t, -2.2 - 0.1 * t, 0.9 + 0.05 * t))
        cam.location = loc
        cam.rotation_euler = (Vector((4.0, 0.4, -0.2)) - loc).to_track_quat("-Z", "Y").to_euler()
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.3
    return explorer


def sidecar(variant):
    cues = [dict(at=0.2, sound="telemetry-blip", loop=True,
                 until=REVEAL[variant] if variant != "success" else DURATION["success"], fade=0.3)]
    if variant == "success":
        cues.append(dict(at=REVEAL["success"] + 0.05, sound="radio-orbit-science"))
    if variant == "glitch":
        cues.append(dict(at=REVEAL["glitch"] + 0.05, sound="radio-undervolt"))
        cues.append(dict(at=5.4, sound="telemetry-blip", loop=True, until=DURATION["glitch"], fade=0.3))
    if variant == "failure":
        cues.append(dict(at=REVEAL["failure"] + 0.05, sound="radio-data-lost"))
    cues.sort(key=lambda c: c["at"])
    return dict(duration=DURATION[variant], revealAt=REVEAL[variant], cues=cues)


def write_sidecars():
    CLIPS.mkdir(parents=True, exist_ok=True)
    for v in DURATION:
        p = CLIPS / f"{CLIP}-{v}.json"
        p.write_text(json.dumps(sidecar(v), indent=1) + "\n", encoding="utf-8")
        print("wrote", p)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--sidecars" in argv:
        write_sidecars()
        sys.exit(0)
    variant = argv[0] if argv else "success"
    build(variant)
    if "--still" in argv:
        t = float(argv[argv.index("--still") + 1])
        launch_clip.render_still(variant, t, launch_clip.FRAMES.parent / "previews" / "advanced" / f"{variant}-{t:.2f}.png")
    else:
        nums = [int(a) for a in argv[1:3] if a.lstrip("-").isdigit()]
        launch_clip.render_frames(variant, *(nums + [None, None])[:2], clip=CLIP)
