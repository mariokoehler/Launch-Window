"""Sputnik 2 in space (`sputnik-2-deployment`, `-earth-orbit`, `-biometric-data-transmission`), three
variants each, as frames. Sputnik 2 never left the core stage: the deployment is the fairing coming off.
(shots/sputnik-2.md)

    blender -b --python assets-raw/3d/scripts/sputnik2_<deploy|orbit|bio>.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/sputnik2_space.py -- --sidecars

With the user's Sputnik 2 (`LW_SPUTNIK2_MODEL`, default on, craft_models.sputnik2) the fairing is one piece: its two locks
let go and a spring pushes it straight off along the axis (`deploy_model`); the satellite has no whips to burn off.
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
import biosat_return  # noqa: E402
import common  # noqa: E402
import craft_models  # noqa: E402
import earth  # noqa: E402
import earth_orbit_clip  # noqa: E402
import launch_clip  # noqa: E402
import r7  # noqa: E402
import r7_fx  # noqa: E402
import space_fx  # noqa: E402
import sputnik_orbit  # noqa: E402
import style_tests  # noqa: E402
import vostok_flight  # noqa: E402

FPS = 30
CLIPS = earth_orbit_clip.CLIPS
MODEL = craft_models.SPUTNIK2_ON
SUN = Vector((0.35, -0.45, 0.82))
smooth = launch_clip.smooth
keyed, cam_keys, fresh = vostok_flight.keyed, vostok_flight.cam_keys, biosat_return.fresh


def stack(keep_fairing=True):
    """The core with Sputnik 2 on it, along +X, the satellite's base at the origin."""
    root = r7.build(common.collection("r7"), upper="sputnik2")
    for s in r7.strapons():
        for o in [s] + list(s.children_recursive):
            bpy.data.objects.remove(o, do_unlink=True)
    for socket, (bottom, top) in r7_fx.frost_levels():
        socket.default_value = bottom - 1.0
    if not keep_fairing:
        for h in (("r7-sp2fairing-model", "r7-sp2fairing") if MODEL else ("r7-sp2fairing-a", "r7-sp2fairing-b")):
            bpy.data.objects.remove(bpy.data.objects[h], do_unlink=True)
    root.matrix_world = Matrix.Rotation(math.radians(90), 4, "Y") @ Matrix.Translation((0, 0, -r7.FAIRING_BASE))
    bpy.context.view_layer.update()
    return root


def space(altitude, over):
    globe = earth.build(common.collection("orbit"), SUN, altitude=altitude, clouds=0.7, over=over)
    style_tests.render_settings(samples=24)
    bpy.context.scene.view_settings.exposure = -0.3
    return globe, bpy.data.objects["earth-atmosphere"]


# --- deployment ------------------------------------------------------------------------------------

DEP_D = {"success": 6.4, "glitch": 6.8, "failure": 6.8}
DEP_R = {"success": 2.9, "glitch": 3.2, "failure": 3.0}
CUT, FAIR, LATE = 0.5, 2.4, 0.9


def build_deploy(variant, n):
    fresh()
    launch_clip.VOLUME_RANGE = (0.3, 150.0)
    cam = style_tests.camera(location=(2.5, -9.5, 1.6), target=(1.6, 0, 0.0), lens=30)
    globe, air = space(2.3e5, (15.0, 85.0))
    biosat_return.earth_turn(globe, air, n, math.radians(0.065) * 6)
    root = stack()
    excol = common.collection("exhaust")
    pcol = common.collection("puffs")
    exits = r7_fx.flames(excol, length=14.0)
    for es in exits.values():
        for e in es:
            for f in range(n + 1):
                t = f / FPS
                k = 1.0 if t < CUT - 0.15 else max(0.0, (CUT - t) / 0.15)
                e.scale = (2.6, 2.6, max(k, 0.001))
                e.keyframe_insert("scale", frame=f)
                for c in e.children:
                    c.hide_render = k < 0.01
                    c.keyframe_insert("hide_render", frame=f)
    if MODEL:
        deploy_model(variant, n, pcol)
    else:
        deploy_halves(variant, n, pcol)
    for f in range(n + 1):
        t = f / FPS
        u = smooth((t - 2.6) / (DEP_D["success"] - 2.6))
        cam_keys(cam, f, Vector((2.5, -9.5, 1.6)).lerp(Vector((0.0, -18.0, 4.0)), u), Vector((1.6, 0, 0.0)).lerp(Vector((0.0, 0, -0.5)), u))
    vostok_flight.blur()


def deploy_halves(variant, n, pcol):
    """Our fairing's two halves swing off sideways; the glitch's second goes late, the failure's swings into the satellite
    and bends its whips."""
    halves = [bpy.data.objects["r7-sp2fairing-a"], bpy.data.objects["r7-sp2fairing-b"]]
    for k, h in enumerate(halves):
        h0 = h.matrix_world.copy()
        h.parent = None
        h.matrix_world = h0
        side = Vector((0, 0, -1)) if k == 0 else Vector((0, 0, 1))       # the fairing's +X half lies below here
        spin_axis = Vector((0, -1, 0)) if k == 0 else Vector((0, 1, 0))
        start = FAIR + (LATE if variant == "glitch" and k == 1 else 0.0)
        pivot = Vector((0.6, 0, 0)) + side * 0.5
        for f in range(n + 1):
            u = max(0.0, f / FPS - start)
            if variant == "failure" and k == 1:
                # it swings round its hinge into the satellite, then tumbles off
                ang = math.radians(-50) * smooth(u / 0.35) + math.radians(40) * max(0.0, u - 0.35)
                drift = Vector((0.6 * max(0.0, u - 0.35), 0, 0.9 * max(0.0, u - 0.35)))
                m = Matrix.Translation(drift) @ Matrix.Translation(pivot) @ Matrix.Rotation(ang, 4, spin_axis) @ Matrix.Translation(-pivot) @ h0
            else:
                m = Matrix.Translation(side * 1.2 * u + Vector((0.35 * u, 0, 0))) @ Matrix.Translation(pivot) \
                    @ Matrix.Rotation(math.radians(60) * u, 4, spin_axis) @ Matrix.Translation(-pivot) @ h0
            keyed(h, f, m)
    if variant == "failure":
        hit = int(round((FAIR + 0.3) * FPS))
        for k in range(2):
            w = bpy.data.objects[f"r7-sp2-whip{k}"]
            w.rotation_mode = "XYZ"
            for f, a in ((0, 0.0), (hit - 1, 0.0), (hit + 3, math.radians(35))):
                w.rotation_euler = (a, 0, 0)
                w.keyframe_insert("rotation_euler", frame=f)
        space_fx.gas(pcol, "knock", Vector((2.5, 0, 0.5)), hit, n, count=10, reach=1.0, size=0.3, seed=7)
    space_fx.gas(pcol, "springs", Vector((0.2, 0, 0)), int(round(FAIR * FPS)), n, count=8, reach=1.5, size=0.3)


SPRING_V = 1.2              # the fairing's speed off the spring (m/s)
COCK, COCK_T = 3.0, 0.2     # the failure: how far it cocks on the lock that holds (degrees), and how fast, to the knock


def deploy_model(variant, n, pcol):
    """The model's fairing in one piece. Success: both locks let go, the spring pushes it straight off along the axis,
    and only once it is clear of the satellite (craft_models.SP2_CLEAR) does it start to turn, slowly. Glitch: one lock
    lets go, the other hangs on, and the fairing goes late, straight, when it does. Failure: one lock holds, the spring
    cocks the fairing on it and its far side knocks into the satellite; the lock tears out and the fairing goes crooked,
    tumbling once it is clear."""
    fair = bpy.data.objects["r7-sp2fairing"]
    bpy.context.view_layer.update()
    f0 = fair.matrix_world.copy()
    fair.parent = None
    fair.matrix_world = f0
    axis = (f0.to_3x3() @ Vector((0, 0, 1))).normalized()
    side = (f0.to_3x3() @ Vector((1, 0, 0))).normalized()                # towards lock 0 (the one that holds or hangs)
    lock = [f0 @ Vector((craft_models.SP2_FAIRING_R * sgn, 0, 0)) for sgn in (1, -1)]
    hinge = (f0.to_3x3() @ Vector((0, 1, 0))).normalized()               # the stuck lock's tangent: the failure turns about it
    clear_u = craft_models.SP2_CLEAR / SPRING_V
    late = LATE if variant == "glitch" else 0.0
    start = FAIR + late
    for f in range(n + 1):
        t = f / FPS
        if variant == "failure":
            u = t - FAIR
            if u <= 0:
                m = f0
            else:
                c = math.radians(COCK) * smooth(u / COCK_T)              # cocking on lock 0, its far side lifting
                w = max(0.0, u - COCK_T)                                 # the lock torn out: off along its cocked axis
                tumble = math.radians(70) * max(0.0, w - clear_u / 0.9) ** 1.3
                cocked = Matrix.Translation(lock[0]) @ Matrix.Rotation(c + tumble, 4, hinge) @ Matrix.Translation(-lock[0])
                a2 = (cocked.to_3x3() @ axis).normalized()
                m = Matrix.Translation(a2 * SPRING_V * 0.9 * w + side * 0.25 * max(0.0, w - clear_u / 0.9)) @ cocked @ f0
        else:
            u = max(0.0, t - start)
            d = SPRING_V * u
            turn = math.radians(18) * max(0.0, u - clear_u) ** 1.5           # only once clear, slowly
            mid = f0 @ Vector((0, 0, 1.2)) + axis * d
            m = Matrix.Translation(axis * d) @ f0
            m = Matrix.Translation(mid) @ Matrix.Rotation(turn, 4, hinge) @ Matrix.Translation(-mid) @ m
        keyed(fair, f, m)
    out = [(lock[k] - f0.translation).normalized() for k in range(2)]
    fk = int(round(FAIR * FPS))

    def puff(k, f, seed):                                                # a lock letting go: gas out sideways
        space_fx.gas(pcol, f"lock{k}", lock[k] + out[k] * 0.1, f, n, count=8, reach=1.2, size=0.35, along=out[k], seed=seed,
                     opacity=0.45)

    if variant == "glitch":                                              # lock 1 goes; lock 0 hangs, then goes late
        puff(1, fk, 4)
        puff(0, int(round(start * FPS)), 9)
    elif variant == "failure":                                           # lock 1 goes; the knock near the tip
        puff(1, fk, 4)
        tip = f0 @ Vector((0, 0, 2.3)) - side * 0.2
        fh = int(round((FAIR + COCK_T) * FPS))
        space_fx.gas(pcol, "knock", tip, fh, n, count=14, reach=1.4, size=0.5, along=-side, seed=7, opacity=0.5)
        knock_bits(tip, -side, axis, fh, n)
    else:
        for k in range(2):
            puff(k, fk, 3 + k)


def knock_bits(at, out, axis, fh, n):
    """A few flakes of the fairing chipped off by the knock, flying out and spinning."""
    import physics
    rnd = random.Random(21)
    mat = bpy.data.materials.get("SP2_Fairing") or common.material("sp2-chip", (0.85, 0.82, 0.74), roughness=0.5)
    col = common.collection("puffs", clear=False)
    for j in range(6):
        b = physics.plate(f"sp2-chip{j}", (rnd.uniform(0.06, 0.14), rnd.uniform(0.05, 0.1)), mat, col)
        d = (out * 1.4 + axis * rnd.uniform(-0.3, 0.8) + Vector((rnd.uniform(-1, 1) for _ in range(3))) * 0.5).normalized()
        v = rnd.uniform(1.5, 3.0)
        spin = Vector((rnd.uniform(-1, 1) for _ in range(3))).normalized()
        rate = math.radians(rnd.uniform(300, 700))
        b.rotation_mode = "QUATERNION"
        for f in range(fh - 1, n + 1):
            age = max(0.0, (f - fh) / FPS)
            b.location = at + d * v * age
            b.rotation_quaternion = Quaternion(spin, rate * age)
            b.keyframe_insert("location", frame=f)
            b.keyframe_insert("rotation_quaternion", frame=f)
        for f, hide in ((0, True), (fh - 1, True), (fh, False)):
            b.hide_render = hide
            b.keyframe_insert("hide_render", frame=f)


def dep_sidecar(v):
    cues = [dict(at=0.0, sound="rocket-roar", loop=True, until=CUT, fade=0.3), dict(at=0.2, sound="radio-watching"),
            dict(at=FAIR, sound="decoupler")]
    cues.append(dict(at=DEP_R[v] + 0.05, sound={"success": "radio-payload-separation", "glitch": "radio-separation-late",
                                                "failure": "radio-collision"}[v]))
    if v == "glitch":
        cues.append(dict(at=FAIR + LATE, sound="decoupler"))
    return dict(duration=DEP_D[v], revealAt=DEP_R[v], cues=sorted(cues, key=lambda c: c["at"]))


# --- earth orbit -----------------------------------------------------------------------------------

def build_orbit(variant, n, shot):
    fresh()
    if shot == "town":
        return sputnik_orbit.build_town(variant, n)
    launch_clip.VOLUME_RANGE = (0.3, 200.0)
    low = variant == "failure"
    cam = style_tests.camera(location=(4.0, -9.0, 1.5), target=(1.0, 0, 0.5), lens=30)
    globe, air = space(1.3e5 if low else 2.4e5, (38.0, 50.0))
    biosat_return.earth_turn(globe, air, n, math.radians(0.065) * (14 if low else 9))
    root = stack(keep_fairing=False)
    r0 = root.matrix_world.copy()
    turn = lambda f: Matrix.Rotation(math.radians(2.0) * f / FPS, 4, Vector((0.3, 0.2, 1)).normalized())  # noqa: E731
    for f in range(n + 1):
        keyed(root, f, turn(f) @ r0)
    if low and MODEL:
        # the model's satellite is solid where our frame was open: the gas piles up ahead of its nose instead, turning
        # with the stack, fanning back over it, the light there too
        tip = craft_models.SP2_FAIRING_TIP
        earth_orbit_clip.heating(root, [], n, span=(tip - 0.1, tip + 0.6), fan=7.0, frame=turn)
        lo = next(o for o in bpy.data.objects if o.name.startswith("plasma-light"))
        lo.parent = root
        lo.matrix_parent_inverse.identity()
        lo.location = (0, 0, r7.FAIRING_BASE + tip + 0.5)
    elif low:
        earth_orbit_clip.heating(root, [bpy.data.objects[f"r7-sp2-whip{k}"] for k in range(4)], n)
        for o in bpy.data.objects:
            if o.name.startswith("plasma-light"):
                o.location = (4.5, 0, 0)
    for f in range(n + 1):
        t = f / FPS
        a = math.radians(-70 + 8 * t)
        cam_keys(cam, f, Vector((1.0 + 9.0 * math.cos(a), 9.0 * math.sin(a), 1.3)), Vector((-1.0, 0, 0.8)))
    vostok_flight.blur()


# --- biometric data ------------------------------------------------------------------------------

BIO_D = {"success": 6.4, "glitch": 7.2, "failure": 6.8}
BIO_R = {"success": 2.6, "glitch": 3.8, "failure": 3.8}
QUIET = 3.8


def build_bio(variant, n):
    fresh()
    launch_clip.VOLUME_RANGE = (0.3, 150.0)
    advanced_clip.DURATION = BIO_D
    explorer = advanced_clip.build("success" if variant == "failure" else variant)
    for o in [explorer] + list(explorer.children_recursive):
        bpy.data.objects.remove(o, do_unlink=True)
    root = stack(keep_fairing=False)
    # the satellite near the camera, the core stretching away behind it (the model's sits on its 0.95 m adapter: the stack
    # slid back by that, so the satellite fills the frame as ours did)
    back = Matrix.Translation((-craft_models.SP2_SAT_Z, 0, 0)) if MODEL else Matrix()
    root.matrix_world = Matrix.Translation((3.5, 1.0, -0.3)) @ Matrix.Rotation(math.radians(160), 4, "Z") @ back @ root.matrix_world
    bpy.context.view_layer.update()
    r0 = root.matrix_world.copy()
    for f in range(n + 1):
        keyed(root, f, Matrix.Translation((3.5, 1.0, -0.3)) @ Matrix.Rotation(math.radians(1.5) * f / FPS, 4, "Z")
              @ Matrix.Translation((-3.5, -1.0, 0.3)) @ r0)


def bio_sidecar(v):
    until = BIO_D[v] if v == "success" else (QUIET if v == "failure" else BIO_R["glitch"])
    cues = [dict(at=0.2, sound="telemetry-blip", loop=True, until=until, fade=0.3)]
    cues.append(dict(at=BIO_R[v] + 0.05, sound={"success": "radio-orbit-science", "glitch": "radio-telemetry-lost",
                                                "failure": "radio-data-lost"}[v]))
    if v == "glitch":
        cues.append(dict(at=5.6, sound="telemetry-blip", loop=True, until=BIO_D[v], fade=0.3))
    return dict(duration=BIO_D[v], revealAt=BIO_R[v], cues=sorted(cues, key=lambda c: c["at"]))


# --- entry -----------------------------------------------------------------------------------------

CLIPS_OF = {"deploy": ("sputnik-2-deployment", DEP_D, dep_sidecar), "orbit": ("sputnik-2-earth-orbit", earth_orbit_clip.DURATION,
                                                                            earth_orbit_clip.sidecar),
            "bio": ("sputnik-2-biometric-data-transmission", BIO_D, bio_sidecar)}


def write_sidecars():
    CLIPS.mkdir(parents=True, exist_ok=True)
    for which, (clip, durations, sidecar) in CLIPS_OF.items():
        for v in ("success", "glitch", "failure"):
            p = CLIPS / f"{clip}-{v}.json"
            p.write_text(json.dumps(sidecar(v), indent=1) + "\n", encoding="utf-8")
            print("wrote", p)


def main(which):
    clip, durations, _ = CLIPS_OF[which]
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    variant = argv[0] if argv else "success"
    sc = bpy.context.scene
    sc.render.fps = FPS
    n = int(round(durations[variant] * FPS))
    shots = [("one", 0)] if which != "orbit" else [("orbit", 0), ("town", int(round(earth_orbit_clip.CUT[variant] * FPS)))]

    def build(shot):
        sc.frame_start, sc.frame_end = 0, n
        if which == "deploy":
            build_deploy(variant, n)
        elif which == "bio":
            build_bio(variant, n)
        else:
            build_orbit(variant, n, shot)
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
        if lo > hi:
            continue
        build(shot)
        launch_clip.render_frames(variant, lo, hi, clip=clip)


if __name__ == "__main__":
    if "--sidecars" in sys.argv:
        write_sidecars()
