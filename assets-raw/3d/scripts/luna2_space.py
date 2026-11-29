"""Luna 2 from the staging to the Moon (`luna-2-deployment`, `-tpi`, `-trans-lunar-coast`, `-lunar-approach`,
`-lunar-impact`; another E-1 Luna's through `PREFIX`), three variants each, as frames, timed to the drawn
clips' sidecars (kept as they are). Direct ascent: no parking orbit; the Block E lit through its truss as
the core burned out. (shots/luna-2.md, steps 5-9)
- deployment: the Block E lights in its truss and pulls away from the core; the cone opens. Glitch: a
  half hangs on, then goes. Failure: the core, tailing off, catches the Block E.
- TPI: the Block E's burn out of the Earth's pull, then the probe let go, its whips swinging out.
- coast, approach, impact: Ranger's (ranger_space.py) with the E-1 in its place.

    blender -b --python assets-raw/3d/scripts/luna2_<deploy|tpi|coast|approach|impact>.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/luna2_space.py -- --sidecars
"""
import json
import math
import os
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Quaternion, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import biosat_return  # noqa: E402
import common  # noqa: E402
import earth  # noqa: E402
import exhaust  # noqa: E402
import launch_clip  # noqa: E402
import luna_probe  # noqa: E402
import r7  # noqa: E402
import ranger_space as rs  # noqa: E402
import space_fx  # noqa: E402
import style_tests  # noqa: E402

FPS = 30
PREFIX = os.environ.get("LW_PREFIX", "luna-2")
smooth = launch_clip.smooth
keyed, cam_keys, blur, unparent, key_flame = rs.keyed, rs.cam_keys, rs.blur, rs.unparent, rs.key_flame


def probe(col):
    root = luna_probe.build(col)
    return root


rs.SHIP = probe


def stack():
    """The core's top with the Block E, the probe and the cone, along +X, the truss's foot at the origin."""
    root = r7.build(common.collection("r7"), upper="luna")
    for o in list(bpy.data.objects):
        if o.name.startswith("r7-strapon"):
            bpy.data.objects.remove(o, do_unlink=True)
    root.matrix_world = Matrix.Rotation(math.radians(90), 4, "Y") @ Matrix.Translation((0, 0, -r7.FAIRING_BASE))
    bpy.context.view_layer.update()
    return root


def blocke_flame(col, length=4.5):
    ch = bpy.data.objects["r7-blocke-chamber"]
    e = common.empty("blocke-exit", col, ch, (0, 0, 0))
    exhaust.flame(e, col, nozzle_r=0.42, length=length, name="blocke-flame")
    return e


DP_SEP, DP_CONE, DP_LATE, DP_HIT = 1.0, rs.FORK_D, 2.3, 2.3


def build_deploy(variant, n):
    rs.fresh()
    launch_clip.VOLUME_RANGE = (0.3, 200.0)
    globe, air = rs.space(1.5e5, (10.0, 85.0))
    biosat_return.earth_turn(globe, air, n, math.radians(0.065) * 6)
    cam = style_tests.camera(location=(0.5, -15.0, 3.0), target=(1.5, 0, 0.0), lens=30)
    cam.data.clip_start, cam.data.clip_end = 0.5, 2.0e7
    root = stack()
    core = bpy.data.objects["r7-core"]
    be = bpy.data.objects["r7-blocke"]
    truss = bpy.data.objects["r7-blocke-truss"]
    t0 = unparent(truss)
    truss.parent = core                          # the truss stays on the core
    truss.matrix_parent_inverse = core.matrix_world.inverted()
    b0 = unparent(be)
    c0 = core.matrix_world.copy()
    excol = common.collection("exhaust")
    pcol = common.collection("puffs")
    e = blocke_flame(excol)
    hit = variant == "failure"
    tumble = Vector((0.2, 1.0, 0.3)).normalized()
    for f in range(n + 1):
        t = f / FPS
        key_flame(e, f, (min(1.0, (t - (DP_SEP - 0.3)) / 0.15) * (1 + 0.05 * math.sin(f * 3.3))) if t >= DP_SEP - 0.3 else 0.0, 1.6)
        u = max(0.0, t - DP_SEP)
        back = -0.4 * u - 0.6 * u * u                            # the Block E's flame shoves the spent core back
        spin = math.radians(6) * u
        if hit:                                                  # the core, venting, lurches after it and catches it
            def ok(tt):
                uu = max(0.0, tt - DP_SEP)
                return -0.4 * uu - 0.6 * uu * uu
            back = rs.closing(ok, lambda tt: 0.5 * max(0.0, tt - DP_SEP) ** 2, t, after=-0.4)
            spin += math.radians(25) * (t - DP_HIT) if t > DP_HIT else 0.0
        pivot = Vector((-12.0, 0, 0))
        keyed(core, f, Matrix.Translation((back, 0, 0)) @ Matrix.Translation(pivot) @ Quaternion(tumble, spin).to_matrix().to_4x4()
              @ Matrix.Translation(-pivot) @ c0)
        bm = Matrix.Translation((0.5 * u * u, 0, 0)) @ b0
        if hit and t >= DP_HIT:
            uh = t - DP_HIT
            p = b0.translation + Vector((2.0, 0, 0))
            bm = Matrix.Translation((0.5 * u * u, 0.2 * uh, 0.25 * uh)) @ Matrix.Translation(p) \
                @ Quaternion(Vector((0.1, 0.4, 1.0)).normalized(), math.radians(30) * uh).to_matrix().to_4x4() @ Matrix.Translation(-p) @ b0
        keyed(be, f, bm)
    bpy.context.scene.frame_set(0)
    for k, h in enumerate([bpy.data.objects["r7-lfairing-a"], bpy.data.objects["r7-lfairing-b"]]):
        h0 = h.matrix_basis.copy()
        when = DP_CONE if variant != "glitch" or k == 0 else DP_LATE
        side = 1 if k == 0 else -1
        base_z = r7.LFAIRING[0] - r7.FAIRING_BASE
        h.rotation_mode = "QUATERNION"
        for f in range(n + 1):
            u = max(0.0, f / FPS - when)
            h.matrix_basis = Matrix.Translation((side * (0.7 * u + 0.5 * u * u), 0, 0.2 * u)) @ Matrix.Translation((0, 0, base_z)) \
                @ Matrix.Rotation(side * (math.radians(70) * min(1.0, u / 0.8) + math.radians(25) * u), 4, "Y") \
                @ Matrix.Translation((0, 0, -base_z)) @ h0
            h.keyframe_insert("location", frame=f)
            h.keyframe_insert("rotation_quaternion", frame=f)
    space_fx.gas(pcol, "sep", Vector((0.2, 0, 0)), int(round(DP_SEP * FPS)), n, count=10, reach=1.6, size=0.35)
    if hit:
        space_fx.gas(pcol, "knock", Vector((0.8, 0, 0)), int(round(DP_HIT * FPS)), n, count=8, reach=1.2, size=0.3, seed=7)
    for f in range(n + 1):
        t = f / FPS
        bpy.context.scene.frame_set(f)
        dx = be.matrix_world.translation.x - b0.translation.x
        cam_keys(cam, f, Vector((0.5 + 0.6 * dx, -15.0, 3.0)), Vector((1.5 + 0.8 * dx, 0, 0.0)))
    blur()


TP_FIRE, TP_SHORT, TP_END, TP_LET, TP_OPEN = 1.5, 2.9, 3.8, 4.4, 4.8     # the burn from 0.5 s before the first reveal


def build_tpi(variant, n):
    rs.fresh()
    launch_clip.VOLUME_RANGE = (0.3, 200.0)
    globe, air = rs.space(2.5e5, (5.0, 110.0))
    biosat_return.earth_turn(globe, air, n, math.radians(0.065) * 6)
    cam = style_tests.camera(location=(0.0, -12.0, 2.5), target=(3.0, 0, 0.0), lens=30)
    cam.data.clip_start, cam.data.clip_end = 0.5, 2.0e7
    root = stack()
    for o in list(bpy.data.objects):           # hidden, not deleted: the core is the Block E's parent
        if o.type == "MESH" and (o.name.startswith("r7-core") or o.name.startswith("r7-lfairing") or o.name.startswith("r7-blocke-truss")):
            o.hide_render = True
    excol = common.collection("exhaust")
    pcol = common.collection("puffs")
    e = blocke_flame(excol)
    fired = variant != "failure"
    end = TP_SHORT if variant == "glitch" else TP_END
    r0 = root.matrix_world.copy()
    bpy.context.view_layer.update()
    base = (globe.matrix_world.copy(), air.matrix_world.copy())
    for f in range(n + 1):
        t = f / FPS
        on = fired and TP_FIRE <= t < end
        key_flame(e, f, (min(1.0, (t - TP_FIRE) / 0.1) * (1 + 0.05 * math.sin(f * 3.3))) if on else 0.0, 1.6)
        b = max(0.0, min(t, end) - TP_FIRE) if fired else 0.0
        push = 0.5 * 2.5 * b * b + (2.5 * (end - TP_FIRE) * max(0.0, t - end) if fired and t > end else 0.0)
        keyed(root, f, Matrix.Translation((push * 0.3, 0, 0)) @ r0)
        earth.key_moved(globe, air, Vector((0, 0, -1.2e4 * b * b)), f, base)
    lp = bpy.data.objects["r7-luna"]
    if variant != "failure":
        sc = bpy.context.scene
        sc.frame_set(0)
        rel = r0.inverted() @ unparent(lp)
        v_stack = 0.3 * 2.5 * (end - TP_FIRE)
        fl = int(round(TP_LET * FPS))
        let_m = None
        for f in range(n + 1):
            t = f / FPS
            sc.frame_set(f)
            if f < fl:
                m = root.matrix_world @ rel
                let_m = m
            else:
                m = Matrix.Translation(((v_stack + 1.0) * (t - (fl - 1) / FPS), 0, 0)) @ let_m @ Matrix.Rotation(math.radians(20) * (t - TP_LET), 4, "Z")
            keyed(lp, f, m)
        for w in luna_probe.whips("r7-luna"):
            for f in range(n + 1):
                u = smooth((f / FPS - TP_OPEN) / 1.0)
                w.rotation_euler.y = luna_probe.FOLDED * (1 - u) + luna_probe.OPEN * u
                w.keyframe_insert("rotation_euler", frame=f)
        space_fx.gas(pcol, "let", let_m.translation, fl, n, count=6, reach=0.6, size=0.12)
    x0 = r0.translation.x
    for f in range(n + 1):
        bpy.context.scene.frame_set(f)
        dx = root.matrix_world.translation.x - x0
        cam_keys(cam, f, Vector((0.0 + dx * 0.9, -12.0, 2.5)), Vector((3.0 + dx * 0.95 + 1.5 * smooth((f / FPS - TP_LET) / 1.5), 0, 0.0)))
    blur()


CLIPS_OF = {"deploy": f"{PREFIX}-deployment", "tpi": f"{PREFIX}-tpi", "coast": f"{PREFIX}-trans-lunar-coast",
            "approach": f"{PREFIX}-lunar-approach", "impact": f"{PREFIX}-lunar-impact"}
BUILD = {"deploy": build_deploy, "tpi": build_tpi, "coast": rs.build_coast, "approach": rs.build_approach, "impact": rs.build_impact}


def write_sidecars():
    rs.CLIPS.mkdir(parents=True, exist_ok=True)
    for which, clip in CLIPS_OF.items():
        for v in ("success", "glitch", "failure"):
            p = rs.CLIPS / f"{clip}-{v}.json"
            p.write_text(json.dumps(rs.drawn(clip, v), indent=1) + "\n", encoding="utf-8")
            print("wrote", p)


def main(which):
    clip = CLIPS_OF[which]
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    variant = argv[0] if argv else "success"
    sc = bpy.context.scene
    sc.render.fps = FPS
    n = int(round(rs.D(clip)[variant] * FPS))
    shots = rs.shots_of(which, variant)

    def build(shot):
        sc.frame_start, sc.frame_end = 0, n
        if which == "impact":
            rs.build_impact(variant, n, shot)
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
