"""Voskhod 2's spacewalk (`voskhod-eva-out`, `-eva-film`, `-eva-in`; shots/voskhod.md): the Voskhod with Volga, its
inflatable airlock (vostok_ship.py's "airlock"), and astronaut.py's suited figure on a tether from the airlock's mouth.
- **Out:** the lid opens (0.3 s), the figure rises out (1.0) and drifts away on its tether, turning slowly, to where it
  floats (FLOAT, by 5.0). Glitch: it starts to tumble at the end of the line (2.4), steadies itself on the tether (3.0) and
  drifts on. Failure: the same tumble; its visor fogs (3.0) and it is hauled back in (3.6), the lid closing behind it.
- **Filming:** floating, turning on the line, it brings its camera up twice. Glitch: the stiff suit (Leonov's ballooned in
  the vacuum): the hand slips (1.15), one picture at 2.2. Failure: it slips again: no pictures.
- **In:** it pulls itself in, its suit swelling; feet first into the mouth (1.4) and in (1.9), the lid closing. Glitch
  (what happened): it sticks half in (1.7), bleeds the suit down (2.1), pulls out, turns over and goes in head first, the lid
  closing at 4.6. Failure: the same, its visor fogging (3.0); in at last, the lid closing at 5.8.

    blender -b --python assets-raw/3d/scripts/vhe_<out|film|in>.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/voskhod_eva.py -- --sidecars
"""
import json
import math
import os
import sys
from pathlib import Path

os.environ["LW_VOSKHOD"] = "airlock"
os.environ["LW_R7_UPPER"] = "voskhod"

import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import astronaut  # noqa: E402
import common  # noqa: E402
import launch_clip  # noqa: E402
import ranger_space as rs  # noqa: E402
import space_fx  # noqa: E402
import style_tests  # noqa: E402
import vostok_flight as vf  # noqa: E402

FPS = 30
smooth = launch_clip.smooth
CLIPS = {"out": "voskhod-eva-out", "film": "voskhod-eva-film", "in": "voskhod-eva-in"}
LID_SHUT = {"out": {"failure": 5.2}, "in": {"success": 1.9, "glitch": 4.6, "failure": 5.8}}
FILM_UP = {"success": [(0.9, 1.5), (1.9, 2.6)], "glitch": [(0.9, 1.15), (2.0, 2.7)], "failure": [(0.9, 1.15), (2.0, 2.2)]}


def scene(n):
    vf.fresh()
    launch_clip.VOLUME_RANGE = (0.3, 150.0)
    globe, air = vf.space(1.6e5, (10.0, 70.0))
    vf.earth_turn(globe, air, n, math.radians(0.065) * 6)
    root, sphere, module = vf.ship(common.collection("vostok"))
    bpy.context.view_layer.update()
    al = bpy.data.objects["vostok-airlock"]
    axis = (al.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()
    mouth = (al.matrix_world @ Vector((0, 0, 2.35))).to_3d()
    side = axis.cross(Vector((1, 0, 0))).normalized()
    return mouth, axis, side


def key_lid(f, u):
    if __import__("craft_models").voskhod_lid(u, f):              # (the user's Volga: its own outer hatch)
        return
    lid = bpy.data.objects["vostok-airlock-lid"]
    lid.rotation_euler = (0, math.radians(-115) * u, 0)
    lid.keyframe_insert("rotation_euler", frame=f)


def tether(col):
    import bmesh
    mat = common.material("tether", (0.85, 0.82, 0.6), roughness=0.6)
    b = bmesh.new()
    common.beam((0, 0, 0), (1, 0, 0), 0.02, b)
    return common.mesh_object("tether", b, col, mat)


def key_line(t_obj, f, a, b, hidden=False):
    d = b - a
    t_obj.matrix_world = Matrix.Translation(a) @ Vector((1, 0, 0)).rotation_difference(d.normalized() if d.length > 1e-6 else Vector((1, 0, 0))) \
        .to_matrix().to_4x4() @ Matrix.Diagonal((max(d.length, 0.01), 1, 1, 1))
    for p in ("location", "rotation_euler", "scale"):
        t_obj.keyframe_insert(p, frame=f)
    t_obj.hide_render = hidden
    t_obj.keyframe_insert("hide_render", frame=f)


WAIST = Vector((0.18, 0.0, 0.05))   # the tether's clip on the suit: its waist's front, in the walker's frame (its root at the waist)


def waist(at, m3, scale=1.0):
    """The tether's end on the walker at `at` turned `m3`: it follows the body (the user, 2026-12-09: a point a fixed way off
    the walker's root, along the hatch's axis, speared the body once it lay across or turned)."""
    return at + (m3.to_3x3() @ WAIST) * scale


def body_frame(axis, side, roll=0.0, flip=False):
    """The figure's frame: its +Z (head) along the airlock's axis (or against it, head first in), turned by `roll`."""
    up = -axis if flip else axis
    fwd = side.cross(up).normalized()
    m = Matrix((fwd, side, up)).transposed().to_4x4()
    return Matrix.Rotation(roll, 4, side) @ m


def key_walker(w, f, at, m3, hidden, scale=1.0):
    w.rotation_mode = "QUATERNION"
    w.matrix_world = Matrix.Translation(at) @ m3 @ Matrix.Scale(scale, 4)
    w.keyframe_insert("location", frame=f)
    w.keyframe_insert("rotation_quaternion", frame=f)
    w.keyframe_insert("scale", frame=f)
    for o in [w] + list(w.children_recursive):
        o.hide_render = hidden
        o.keyframe_insert("hide_render", frame=f)


def fog(col, w):
    """A white film over the visor (hidden until it fogs)."""
    import bmesh
    b = bmesh.new()
    bmesh.ops.create_uvsphere(b, u_segments=24, v_segments=12, radius=0.165)
    o = common.mesh_object("eva-fog", b, col, common.material("fog", (0.92, 0.92, 0.9), roughness=0.9), w, smooth_angle=60)
    o.location = (0.075, 0, 0.78)
    o.scale = (0.72, 1.02, 0.82)
    if w.get("visor_at") is not None:                       # (astronaut.py's suit: over its helmet, a little larger)
        o.location = tuple(w["visor_at"])
        k = w["visor_r"] * 1.04 / 0.165
        o.scale = (k, k, k)
        rig = bpy.data.objects.get(f"{w.name}-suit-rig")
        if rig is not None and rig.get("float"):           # (on its head's bone: the swim loop turns the head)
            from mathutils import Matrix
            hb = rig.data.bones["Head"]
            o.parent, o.parent_type, o.parent_bone = rig, "BONE", "Head"
            o.matrix_parent_inverse = Matrix()
            o.location = (Matrix.Translation((0.0, hb.length, 0.0)).inverted() @ hb.matrix_local.inverted()) @ Vector(rig["helmet"])
            k = rig["helmet_r"] * 1.04 / 0.165
            o.scale = (k, k, k)
    return o


def float_at(mouth, axis, side):
    return mouth + axis * 2.4 + side * 1.6


def camera_on(mouth, axis, side, n, back=9.0):
    at = mouth + axis * 1.6 + side * 0.8
    cam_loc = at + side.cross(axis).normalized() * -back + axis * 2.5 - side * 3.0
    camo = style_tests.camera(location=tuple(cam_loc), target=tuple(at), lens=32)
    camo.data.clip_start, camo.data.clip_end = 0.05, 2.0e7
    for f in range(n + 1):
        rs.cam_keys(camo, f, cam_loc + Vector((0.03, 0.02, 0.0)) * (f / FPS), at)
    rs.blur(0.15)


def build_out(variant, n):
    mouth, axis, side = scene(n)
    ecol = common.collection("eva")                         # (once: a second call empties it)
    w = astronaut.build(ecol, suit=astronaut.DEFAULT_SUIT or astronaut.SOVIET_EVA_SUIT)
    fg = fog(ecol, w)
    tt = tether(common.collection("tether"))
    pcol = common.collection("puffs")
    end = float_at(mouth, axis, side)
    for f in range(n + 1):
        t = f / FPS
        key_lid(f, smooth((t - 0.3) / 0.5) * (1 - smooth((t - LID_SHUT["out"].get(variant, 99)) / 0.5)))
        u = smooth((t - 1.0) / 1.0)                              # out of the mouth
        v = smooth((t - 2.0) / 3.0)                              # drifting to FLOAT
        at = mouth + axis * (-1.4 + 1.8 * u) + (end - (mouth + axis * 0.4)) * v
        roll = math.radians(40) * v
        tumble = 0.0
        if variant != "success" and t > 2.4:
            spin = (t - 2.4) * math.radians(150) * (1 - 0.85 * smooth((t - 3.0) / 0.8))
            tumble = spin
        if variant == "glitch" and t > 3.0:
            roll += math.radians(360) * smooth((t - 3.0) / 2.0)   # (it ends a whole turn on: the same picture)
        if variant == "failure" and t > 3.6:                     # hauled back in
            h = smooth((t - 3.6) / 1.2)
            at = at.lerp(mouth + axis * -1.4, h)
            tumble *= 1 - h
            roll *= 1 - h
        m3 = Matrix.Rotation(tumble, 4, axis.cross(side).normalized()) @ body_frame(axis, side, roll)
        hidden = t < 1.0 or (variant == "failure" and t > 4.85)
        key_walker(w, f, at, m3, hidden)
        back_in = variant == "failure" and t > 3.6
        astronaut.pose("eva", f, t, "climb", toward="float", mix=smooth((t - 1.7) / 0.6) * (1 - smooth((t - 3.6) / 0.6) if back_in else 1))
        key_line(tt, f, mouth, waist(at, m3), hidden)
        fg.hide_render = not (variant == "failure" and t >= 3.0) or hidden
        fg.keyframe_insert("hide_render", frame=f)
    if variant == "glitch":                                      # it pulls on the line: a jerk of the tether, a little gas
        space_fx.gas(pcol, "tug", end, int(round(3.0 * FPS)), n, count=3, reach=0.3, size=0.08)
    camera_on(mouth, axis, side, n)


def build_film(variant, n):
    mouth, axis, side = scene(n)
    ecol = common.collection("eva")
    w = astronaut.build(ecol, suit=astronaut.DEFAULT_SUIT or astronaut.SOVIET_EVA_SUIT)
    tt = tether(common.collection("tether"))
    key_lid(0, 1.0)
    cam_box = common.mesh_object("cine", common.box((0.16, 0.12, 0.14), (0, 0, 0)), ecol,
                                 common.material("cine", (0.15, 0.15, 0.15), roughness=0.4), bpy.data.objects["eva-arm1"])
    cam_box.location = (0.1, 0, -0.62)
    end = float_at(mouth, axis, side)
    up = FILM_UP[variant]                                        # (lok_eva.py's own, its fork later)
    for f in range(n + 1):
        t = f / FPS
        at = end + Vector((0, 0, 0.1 * math.sin(t * 1.3)))
        roll = math.radians(40) + math.radians(12) * t
        m3 = body_frame(axis, side, roll)
        key_walker(w, f, at, m3, False)
        astronaut.pose("eva", f, t, "float")
        raised = max([smooth((t - a) / 0.25) * (1 - smooth((t - b) / 0.2)) for a, b in up])
        arm = bpy.data.objects["eva-arm1"]
        arm.rotation_euler = (math.radians(10), math.radians(-25 - 75 * raised), 0)
        arm.keyframe_insert("rotation_euler", frame=f)
        key_line(tt, f, mouth, waist(at, m3))
    camera_on(mouth, axis, side, n, back=7.0)


def build_in(variant, n):
    mouth, axis, side = scene(n)
    ecol = common.collection("eva")                         # (once: a second call empties it)
    w = astronaut.build(ecol, suit=astronaut.DEFAULT_SUIT or astronaut.SOVIET_EVA_SUIT)
    fg = fog(ecol, w)
    tt = tether(common.collection("tether"))
    pcol = common.collection("puffs")
    end = float_at(mouth, axis, side)
    over = mouth + axis * 1.4                                    # standing over the mouth, feet toward it
    for f in range(n + 1):
        t = f / FPS
        key_lid(f, 1.0 - smooth((t - LID_SHUT["in"][variant]) / 0.4))
        c = smooth(t / 1.2)
        at = end.lerp(over, c)
        roll = math.radians(40) * (1 - c)
        swell = 1.0 + 0.12 * c
        flip = False
        if variant == "success":
            at = at.lerp(mouth + axis * -1.6, smooth((t - 1.4) / 0.5))
        else:
            at = at.lerp(mouth + axis * 0.2, smooth((t - 1.4) / 0.3))                          # half in: stuck
            if t > 2.1:
                swell = 1.12 - 0.1 * smooth((t - 2.1) / 0.4)                                  # bled down
            if t > 2.4:
                at = (mouth + axis * 0.2).lerp(over, smooth((t - 2.4) / 0.5))                  # out again
            turn_at = {"glitch": 2.9, "failure": 3.6}[variant]
            go_at = {"glitch": 3.6, "failure": 4.6}[variant]
            if t > turn_at:
                flip = t > turn_at + 0.35
                roll += math.radians(180) * smooth((t - turn_at) / 0.7)
            if t > go_at:
                at = over.lerp(mouth + axis * -1.6, smooth((t - go_at) / 0.8))
        m3 = body_frame(axis, side, roll if not flip else roll - math.pi, flip)
        lid_shut = LID_SHUT["in"][variant]
        hidden = t > lid_shut - 0.05
        key_walker(w, f, at, m3, hidden, swell)
        astronaut.pose("eva", f, t, "climb")
        key_line(tt, f, mouth, waist(at, m3, swell), hidden)
        fg.hide_render = not (variant == "failure" and t >= 3.0) or hidden
        fg.keyframe_insert("hide_render", frame=f)
    if variant != "success":                                     # the suit's valve, bleeding it down
        space_fx.gas(pcol, "bleed", mouth + axis * 0.9, int(round(2.1 * FPS)), n, count=6, reach=0.8, size=0.12, opacity=0.5)
    camera_on(mouth, axis, side, n)


BUILD = {"out": build_out, "film": build_film, "in": build_in}


def sidecar(which, v):
    d = rs.drawn(CLIPS[which], v)
    if which == "in":                                            # the lid's sound when it shuts here
        d["cues"] = [c for c in d["cues"] if c["sound"] != "hatch-open"] + [dict(at=LID_SHUT["in"][v], sound="hatch-open")]
        d["cues"].sort(key=lambda c: c["at"])
    return d


def write_sidecars():
    rs.CLIPS.mkdir(parents=True, exist_ok=True)
    for which, clip in CLIPS.items():
        for v in ("success", "glitch", "failure"):
            p = rs.CLIPS / f"{clip}-{v}.json"
            p.write_text(json.dumps(sidecar(which, v), indent=1) + "\n", encoding="utf-8")
            print("wrote", p)


def main(which):
    clip = CLIPS[which]
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    variant = argv[0] if argv else "success"
    sc = bpy.context.scene
    sc.render.fps = FPS
    n = int(round(rs.D(clip)[variant] * FPS))
    sc.frame_start, sc.frame_end = 0, n
    BUILD[which](variant, n)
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
