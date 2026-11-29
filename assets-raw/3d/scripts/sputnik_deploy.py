"""Sputnik 1's deployment (`sputnik-1-deployment`), three variants, as frames.

    blender -b --python assets-raw/3d/scripts/sputnik_deploy.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/sputnik_deploy.py -- --sidecars

The story (shots/sputnik-1.md, step 5): in orbit over the sunlit Earth, the core stage's engines
cut off; the nose fairing springs apart in two halves; pushers send the sphere ahead of the core and
its four antennas swing back into their sweep; the core drifts behind (the two flew on together).
The radio's first beep is the call-out.
- glitch: the push is weak: the sphere clears slowly, and one antenna swings out late.
- failure: the core, still pushed by its engines' tail-off, catches the sphere up: a knock, and the
  sphere tumbles off, an antenna bent (a stuck fairing half was planned, but it would show before
  the reveal).
In a frame that falls with the core: no gravity, the Earth turning slowly beneath.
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
import common  # noqa: E402
import deployment_clip  # noqa: E402
import earth  # noqa: E402
import launch_clip  # noqa: E402
import puffs  # noqa: E402
import r7  # noqa: E402
import r7_fx  # noqa: E402
import style_tests  # noqa: E402

CLIP = "sputnik-1-deployment"
CLIPS = deployment_clip.CLIPS
FPS = 30
DURATION = {"success": 6.6, "glitch": 7.0, "failure": 7.0}
REVEAL = {"success": 3.0, "glitch": 3.4, "failure": 3.85}
CUTOFF = 0.5
FAIRING = 1.2
PUSH = 2.5               # the variants part here, half a second before the first reveal
WHIPS = (2.75, 3.4)
LATE_WHIP = 4.2          # the glitch's late antenna
HIT = 3.75               # the failure: the core catches the sphere up
CORE_PUSH = 1.2          # the failure: the core's tail-off push, m/s^2
ALTITUDE = 2.3e5
SUN = Vector((0.35, -0.5, 0.8))
ORBIT_RATE = math.radians(0.068)
FOLDED, SWEPT = math.radians(-12), math.radians(-35)
launch_clip.VOLUME_RANGE = (0.5, 150.0)


def smooth(x):
    return launch_clip.smooth(x)


def halves(fairing, col):
    """The fairing in two along its axis (each its own object, its origin at its base's centre)."""
    out = []
    for side in (1, -1):
        bm = bmesh.new()
        bm.from_mesh(fairing.data)
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, 0), plane_no=(side, 0, 0),
                               clear_inner=True, clear_outer=False)
        me = bpy.data.meshes.new(f"fairing-half{side}")
        bm.to_mesh(me)
        bm.free()
        for mt in fairing.data.materials:
            me.materials.append(mt)
        for p in me.polygons:
            p.use_smooth = True
        o = bpy.data.objects.new(f"fairing-half{side}", me)
        col.objects.link(o)
        o.matrix_world = fairing.matrix_world.copy()
        out.append(o)
    fairing.hide_render = True
    return out


def build(variant):
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    sc = bpy.context.scene
    sc.render.fps = FPS
    n = int(round(DURATION[variant] * FPS))
    sc.frame_start, sc.frame_end = 0, n
    cam = style_tests.camera(location=(0.2, -6.5, 1.3), target=(0.9, 0, 0), lens=30)
    globe = earth.build(common.collection("orbit"), SUN, altitude=ALTITUDE, clouds=0.75, over=(52.0, 80.0))
    air = bpy.data.objects["earth-atmosphere"]
    style_tests.render_settings(samples=24)
    sc.view_settings.exposure = -0.3
    col = common.collection("r7")
    root = r7.build(col)
    for s in r7.strapons():
        for o in [s] + list(s.children_recursive):
            bpy.data.objects.remove(o, do_unlink=True)
    for socket, (bottom, top) in r7_fx.frost_levels():
        socket.default_value = bottom - 1.0
    # the core along +X (its way round), its top at the origin
    root.matrix_world = Matrix.Rotation(math.radians(90), 4, "Y") @ Matrix.Translation((0, 0, -r7.FAIRING_BASE))
    bpy.context.view_layer.update()

    base_g, base_a = globe.matrix_world.copy(), air.matrix_world.copy()
    centre = globe.matrix_world.translation.copy()
    for f in range(n + 1):
        turn = Matrix.Translation(centre) @ Matrix.Rotation(-ORBIT_RATE * f / FPS, 4, "Y") @ Matrix.Translation(-centre)
        for o, b in ((globe, base_g), (air, base_a)):
            o.matrix_world = turn @ b
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("rotation_euler", frame=f)

    # the core's last flames
    excol = common.collection("exhaust")
    exits = r7_fx.flames(excol, length=14.0)
    for es in exits.values():
        for e in es:
            for f in range(n + 1):
                t = f / FPS
                k = 1.0 if t < CUTOFF - 0.15 else max(0.0, (CUTOFF - t) / 0.15)
                e.scale = (2.6, 2.6, max(k, 0.001))
                e.keyframe_insert("scale", frame=f)
                for c in e.children:
                    c.hide_render = k < 0.01
                    c.keyframe_insert("hide_render", frame=f)

    # the core drifts slowly back and turns a little (frame: the sphere's start)
    rnd = random.Random(6)
    core = bpy.data.objects["r7-core"]
    sat = bpy.data.objects["r7-sputnik"]
    fairing = bpy.data.objects["r7-fairing"]
    sat_rest = sat.matrix_world.copy()
    bpy.context.view_layer.update()
    a_half, b_half = halves(fairing, excol)
    sat.parent = None
    sat.matrix_world = sat_rest
    root.rotation_mode = "QUATERNION"
    r0 = root.matrix_world.copy()
    for f in range(n + 1):
        t = f / FPS
        u = max(0.0, t - PUSH)
        back = -0.18 * u if variant != "glitch" else -0.06 * u
        if variant == "failure":
            back = 0.5 * CORE_PUSH * u * u if t < HIT else 0.5 * CORE_PUSH * (HIT - PUSH) ** 2 - 0.3 * (t - HIT)
        rot = Quaternion(Vector((0, 0.4, 1)).normalized(), math.radians(2.0) * max(0.0, t - PUSH)).to_matrix().to_4x4()
        root.matrix_world = Matrix.Translation((back, 0, 0)) @ rot @ r0
        root.keyframe_insert("location", frame=f)
        root.keyframe_insert("rotation_quaternion", frame=f)

    # the fairing halves spring apart
    for k, h in enumerate((a_half, b_half)):
        h.rotation_mode = "QUATERNION"
        h0 = h.matrix_world.copy()
        # the fairing's own +X half is the lower one here (the core lies along world +X)
        side = Vector((0, 0, -1)) if k == 0 else Vector((0, 0, 1))
        spin_axis = Vector((0, -1, 0)) if k == 0 else Vector((0, 1, 0))
        pivot = Vector((0.9, 0.0, 0.0)) + side * 0.4
        for f in range(n + 1):
            u = max(0.0, f / FPS - FAIRING)
            m = (Matrix.Translation(side * 1.1 * u + Vector((0.35 * u, 0, 0))) @ Matrix.Translation(pivot)
                 @ Matrix.Rotation(math.radians(60) * u, 4, spin_axis) @ Matrix.Translation(-pivot) @ h0)
            h.matrix_world = m
            h.keyframe_insert("location", frame=f)
            h.keyframe_insert("rotation_quaternion", frame=f)
    # springs: a few small puffs at the joint
    pcol = common.collection("puffs")
    gas = puffs.material("puff-bits", density=3.0, white=(0.85, 0.85, 0.83))
    for k in range(8):
        d = Vector((rnd.uniform(-0.3, 0.3), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized()
        f0 = int(round(FAIRING * FPS))
        puffs.emit(pcol, gas, f"spring-{k}", f0, range(f0, n + 1),
                   lambda age, d=d: Vector((0.1, 0, 0)) + d * (1.5 * (1 - math.exp(-age / 0.25))),
                   lambda age: 0.05 + 0.3 * math.sqrt(min(age, 0.5) / 0.5),
                   lambda age: min(1.0, age / 0.02) * max(0.0, 0.3 * (1 - age / 0.6)))

    # the sphere: pushed ahead, spinning gently; its antennas swing back into their sweep
    sat.rotation_mode = "QUATERNION"
    whips = [bpy.data.objects[f"r7-sputnik-whip{k}"] for k in range(4)]
    speed = 0.55 if variant != "glitch" else 0.18
    fh = int(round(HIT * FPS))
    tumble = Vector((0.3, 1.0, 0.4)).normalized()
    for f in range(n + 1):
        t = f / FPS
        u = max(0.0, t - PUSH)
        roll = Quaternion(Vector((1, 0, 0)), math.radians(15) * u).to_matrix().to_4x4()
        if variant == "failure" and f >= fh:
            uh = t - HIT
            x = speed * (HIT - PUSH) + 0.15 * uh
            att = Quaternion(tumble, math.radians(110) * uh).to_matrix().to_4x4()
            pos = Vector((x, 0.5 * uh, 0.7 * uh))
            m = Matrix.Translation(pos) @ Matrix.Translation(sat_rest.translation) @ att @ Matrix.Translation(-sat_rest.translation) @ sat_rest @ roll
        else:
            m = Matrix.Translation((speed * u, 0, 0)) @ sat_rest @ roll
        sat.matrix_world = m
        sat.keyframe_insert("location", frame=f)
        sat.keyframe_insert("rotation_quaternion", frame=f)
        for k, w in enumerate(whips):
            start = WHIPS[0]
            if variant == "glitch" and k == 1:
                start = LATE_WHIP
            v = (t - start) / (WHIPS[1] - WHIPS[0])
            out = smooth(v)
            ring = 0.08 * math.sin(max(0.0, v - 0.7) * 14.0) * math.exp(-max(0.0, v - 0.7) * 3.0) if v > 0.7 else 0.0
            ang = FOLDED + (SWEPT - FOLDED) * out - ring
            bent = 0.0
            if variant == "failure" and k == 2 and f >= fh:
                bent = math.radians(40) * min(1.0, (t - HIT) / 0.15)
            w.rotation_euler = (bent, ang, k * math.pi / 2 + math.pi / 4)
            w.keyframe_insert("rotation_euler", frame=f)
    if variant == "failure":
        bits = puffs.material("puff-bits", density=3.0, white=(0.8, 0.8, 0.78))
        bpy.context.scene.frame_set(fh)
        at = sat.matrix_world.translation.copy()
        for k in range(10):
            d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized()
            puffs.emit(pcol, bits, f"knock-{k}", fh, range(fh, n + 1),
                       lambda age, d=d: at + d * (1.4 * (1 - math.exp(-age / 0.3))),
                       lambda age: 0.05 + 0.3 * math.sqrt(min(age, 0.6) / 0.6),
                       lambda age: min(1.0, age / 0.02) * max(0.0, 0.4 * (1 - age / 0.7)))

    camera(cam, variant, n, sat)
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.3
    return sat


def camera(cam, variant, n, sat):
    """Close beside the nose, then pulling back to show the sphere ahead and the core behind."""
    a = (Vector((0.2, -6.5, 1.3)), Vector((0.9, 0.0, 0.0)), 30.0)
    b = (Vector((2.5, -19.0, 4.5)), Vector((1.2, 0.0, -0.4)), 32.0)
    for f in range(n + 1):
        t = f / FPS
        u = smooth((t - 2.6) / (DURATION[variant] - 2.6))
        loc = a[0].lerp(b[0], u)
        aim = a[1].lerp(b[1], u)
        if variant == "failure" and t > HIT:
            bpy.context.scene.frame_set(f)
            aim = aim.lerp(sat.matrix_world.translation, 0.5 * smooth((t - HIT) / 0.6))
        cam.location = loc
        cam.rotation_euler = (aim - loc).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = a[2] + (b[2] - a[2]) * u
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        cam.data.keyframe_insert("lens", frame=f)


def sidecar(variant):
    cues = [dict(at=0.0, sound="rocket-roar", loop=True, until=CUTOFF, fade=0.3),
            dict(at=0.3, sound="radio-watching"), dict(at=FAIRING, sound="decoupler"), dict(at=PUSH, sound="deploy")]
    if variant == "success":
        cues.append(dict(at=REVEAL["success"] + 0.05, sound="radio-orbit-insertion"))
    if variant == "glitch":
        cues.append(dict(at=REVEAL["glitch"] + 0.05, sound="radio-attitude-drift"))
    if variant == "failure":
        cues.append(dict(at=HIT, sound="decoupler"))
        cues.append(dict(at=REVEAL["failure"] + 0.05, sound="radio-collision"))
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
        launch_clip.render_still(variant, t, launch_clip.FRAMES.parent / "previews" / "sputnik-deploy" / f"{variant}-{t:.2f}.png")
    else:
        nums = [int(a) for a in argv[1:3] if a.lstrip("-").isdigit()]
        launch_clip.render_frames(variant, *(nums + [None, None])[:2], clip=CLIP)
