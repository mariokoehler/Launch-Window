"""Explorer 1's ascent (`explorer-1-ascent`), three variants, as frames.

    blender -b --python assets-raw/3d/scripts/ascent_clip.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/ascent_clip.py -- --sidecars

The story (shots/explorer-1.md, step 4), two scenes cut together:
1. GROUND, long lens from far off on the Cape: the rocket small and bright high in the blue,
   pitching over, its trail curving down to the pad behind it;
2. HIGH UP, beside it at the end of the first stage's burn (about 155 s, 40 degrees above the
   horizon): the flame dies; explosive bolts and springs push the instrument section, with the
   spinning tub, off the empty tanks; cut, closer: the second stage's eleven motors fire and the
   upper stages leave the instrument section behind (the coast to the top of the arc between
   them is the cut). Sources: Juno I's fact sheets; NASA's Explorer 1 data sheet.
- glitch: one of the eleven doesn't light; the stage cones (its spin axis wobbling) as it goes.
- failure: after separating, the tanks, still pushed by the engine's last thrust, run into the
  instrument section (as happened to Explorer 5): it tumbles (Bullet, no gravity in the falling
  frame), and when the motors fire it's pointing the wrong way: the stages go off into the dark.
The high scene is in a frame that falls with the rocket: no gravity, only relative motion.
"""
import json
import math
import os
import random
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Quaternion, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402
import earth  # noqa: E402
import exhaust  # noqa: E402
import juno1  # noqa: E402
import launch_clip  # noqa: E402
import launch_prep_clip  # noqa: E402
import physics  # noqa: E402
import puffs  # noqa: E402
import style_tests  # noqa: E402

CLIP = os.environ.get("LW_CLIP", "explorer-1-ascent")      # another Juno mission's: juno2_*.py
CLIPS = launch_prep_clip.CLIPS
FPS = 30
DURATION = {"success": 7.2, "glitch": 7.2, "failure": 7.4}
REVEAL = {"success": 5.0, "glitch": 5.2, "failure": 4.15}
CUT_HIGH = 2.8         # ground -> high up
BURNOUT = 3.2
SEPARATE = 3.45
BUMP = 3.75            # failure: the tanks start to run into the instrument section
CUT_CLOSE = 4.3        # high up -> closer on the instrument section and the tub
IGNITE = 4.55          # the second stage fires
SLIDE_OUT = 0.22       # the model's stage 2 clear of its tub (1.3 m at 5.5 g)
SPIN_FLIGHT = 750 / 60
DEAD_NOZZLE = 7        # the glitch's motor that doesn't light

ELEVATION = math.radians(40)                    # the flight path at burnout, above the horizon
AXIS = Vector((math.cos(ELEVATION), 0.0, math.sin(ELEVATION)))


def smooth(x):
    return launch_clip.smooth(x)


def shot_of(f):
    return "ground" if f < int(round(CUT_HIGH * FPS)) else "high"


# --- shot 1: from the ground ------------------------------------------------------------------

GROUND_CAM = Vector((-3000.0, -6000.0, 3.0))


BEND = 5.0e-5          # the flight path over the Cape: downrange x = BEND * height^2


def path(t):
    """The rocket over the Cape in the ground shot (its base): high and climbing, pitching over
    towards downrange (+X); the trail follows the same curve down to the pad."""
    h = 6000.0 + 300.0 * t
    return Vector((BEND * h * h, 0.0, h))


def pitch(t):
    h = path(t).z
    return math.atan(2 * BEND * h)          # the path's own slope: the rocket points along it


def build_ground(variant, n):
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    root, lamps = style_tests.build_scene()
    style_tests.look_clean()
    for name in ("lox-vent",):
        o = bpy.data.objects.get(name)
        if o:
            bpy.data.objects.remove(o, do_unlink=True)
    cam = style_tests.camera(location=tuple(GROUND_CAM), target=tuple(path(0)), lens=650)
    cam.data.clip_end = 30000
    sc = bpy.context.scene
    col = common.collection("exhaust")
    nozzle = bpy.data.objects["juno1-nozzle"]
    exit_ = common.empty("juno1-nozzle-exit", col, nozzle.parent, (0, 0, juno1.EXIT_Z))
    exhaust.flame(exit_, col, nozzle_r=juno1.EXIT_R, length=14.0)
    exit_.scale = (1.4, 1.4, 1.0)       # the plume widens as the air thins
    for f in range(n + 1):
        t = f / FPS
        at = path(t)
        rot = Matrix.Rotation(pitch(t), 4, "Y")
        root.matrix_world = Matrix.Translation(at) @ rot @ Matrix.Rotation(math.radians(-21), 4, "Z")
        root.keyframe_insert("location", frame=f)
        root.keyframe_insert("rotation_euler", frame=f)
        # the camera follows, a little behind (an operator tracking by hand)
        lag = path(max(0.0, t - 0.15)) + Vector((0, 0, 12))
        cam.rotation_euler = (lag - GROUND_CAM).to_track_quat("-Z", "Y").to_euler()
        cam.keyframe_insert("rotation_euler", frame=f)
    juno1.spin(bpy.data.objects["juno1-upper"], n, lambda t: juno1.SPIN_PAD)
    trail(col, n)
    sc.render.use_motion_blur = True
    return cam


def trail(col, n):
    """The exhaust trail from the pad up to the rocket: a tube along the flight path, thin near
    the rocket and spread wide by the wind lower down; shown up to the rocket's height (keyed)."""
    end = path(CUT_HIGH)
    pts = []
    for i in range(120):
        u = i / 119
        h = end.z * u
        drift = Vector((0, 260.0 * (1 - u) ** 1.5, 0))        # the wind has carried the old trail off
        pts.append((Vector((BEND * h * h, 0.0, h)) + drift, 2.5 + 70.0 * (1 - u) ** 1.6))
    curve = bpy.data.curves.new("trail", "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = 1.0
    curve.bevel_resolution = 4
    sp = curve.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, (co, radius) in zip(sp.points, pts):
        p.co = (*co, 1.0)
        p.radius = radius
    mat = bpy.data.materials.new("trail")
    mat.use_nodes = True
    try:
        mat.surface_render_method = "BLENDED"
    except (AttributeError, TypeError):
        pass
    nt = mat.node_tree
    bsdf = next(nd for nd in nt.nodes if nd.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (0.92, 0.92, 0.9, 1)
    bsdf.inputs["Roughness"].default_value = 1.0
    coords = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(coords.outputs["Object"], sep.inputs[0])
    reach = nt.nodes.new("ShaderNodeValue")
    reach.name = "trail_top"
    shown = nt.nodes.new("ShaderNodeMath")
    shown.operation = "LESS_THAN"
    nt.links.new(sep.outputs["Z"], shown.inputs[0])
    nt.links.new(reach.outputs[0], shown.inputs[1])
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.6
    soft = nt.nodes.new("ShaderNodeMath")
    soft.operation = "SUBTRACT"
    soft.inputs[0].default_value = 1.0
    nt.links.new(lw.outputs["Facing"], soft.inputs[1])
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 0.01
    noise.inputs["Detail"].default_value = 6
    nt.links.new(coords.outputs["Object"], noise.inputs["Vector"])
    a = nt.nodes.new("ShaderNodeMath")
    a.operation = "MULTIPLY"
    nt.links.new(soft.outputs[0], a.inputs[0])
    nt.links.new(shown.outputs[0], a.inputs[1])
    b = nt.nodes.new("ShaderNodeMath")
    b.operation = "MULTIPLY"
    nt.links.new(a.outputs[0], b.inputs[0])
    nt.links.new(noise.outputs["Fac"], b.inputs[1])
    nt.links.new(b.outputs[0], bsdf.inputs["Alpha"])
    curve.materials.append(mat)
    obj = bpy.data.objects.new("trail", curve)
    col.objects.link(obj)
    obj.visible_shadow = False
    for f in range(n + 1):
        reach.outputs[0].default_value = path(f / FPS).z - 8.0
        reach.outputs[0].keyframe_insert("default_value", frame=f)


# --- shot 2: high up ---------------------------------------------------------------------------

SUN = Vector((0.25, -0.55, 0.8))
# Cameras look down a little, so the Earth's limb runs across the frame behind the rocket.
CAM_SEP = (Vector((-2.0, -34.0, 10.0)), Vector((1.0, 0.0, 1.5)), 35.0)
CAM_CLOSE = (Vector((2.0, -12.0, 9.0)), Vector((6.0, 0.0, 4.6)), 35.0)


def upright(axis):
    """The rotation turning the rocket's +Z onto `axis`."""
    return Vector((0, 0, 1)).rotation_difference(axis).to_matrix().to_4x4()


def build_high(variant, n):
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for w in list(bpy.data.worlds):
        if w.name != "lw-space":
            bpy.data.worlds.remove(w)
    col = common.collection("juno1")
    root = juno1.build(col)
    level = bpy.data.materials["juno1-paint"].node_tree.nodes["frost_level"].outputs[0]
    level.default_value = juno1.LOX_TANK[0] - 1.0     # high up the frost has gone
    cam = style_tests.camera(location=tuple(CAM_SEP[0]), target=tuple(CAM_SEP[1]), lens=CAM_SEP[2])
    sc = bpy.context.scene
    earth.build(common.collection("orbit"), SUN, altitude=1.2e5, clouds=0.85, over=(27.0, -74.0))
    style_tests.render_settings(samples=24)
    sc.view_settings.exposure = -0.3

    # the rocket at burnout: its centre of mass at the origin, along the flight path
    rest = Matrix.Translation(-AXIS * launch_clip.CG) @ upright(AXIS) @ Matrix.Rotation(math.radians(-21), 4, "Z")
    root.matrix_world = rest
    bpy.context.view_layer.update()

    pcol = common.collection("puffs")
    excol = common.collection("exhaust")
    booster = bpy.data.objects["juno1-booster"]
    upper = bpy.data.objects["juno1-upper"]
    shroud = bpy.data.objects.get("juno1-model-J2_Shroud")        # (the Juno II model's: off the booster before the cut)
    if shroud is not None:
        m = shroud.matrix_world.copy()
        shroud.parent = None
        shroud.matrix_world = m
    tank, instr = split(booster, root, col)
    bpy.context.view_layer.update()             # the pieces' new origins, before reading them
    parts = [booster] + [o for o in booster.children_recursive if o.name.startswith("juno1-")]
    for o in parts:
        o.hide_render = True
    # the upper stages ride on the instrument section until they fire
    up_local = instr.matrix_world.inverted() @ upper.matrix_world

    # the booster's last seconds: a wide pale vacuum plume, dying at burnout
    exit_ = common.empty("tank-exit", excol)
    exit_.matrix_world = rest @ Matrix.Translation((0, 0, juno1.EXIT_Z))
    bpy.context.view_layer.update()
    exit_.parent = tank                                   # parented where it is
    exit_.matrix_parent_inverse = tank.matrix_world.inverted()
    exhaust.flame(exit_, excol, nozzle_r=juno1.EXIT_R, length=16.0, name="plume")
    for f in range(n + 1):
        t = f / FPS
        k = 0.0 if t >= BURNOUT else (1.0 if t < BURNOUT - 0.12 else (BURNOUT - t) / 0.12)
        exit_.scale = (2.2, 2.2, max(k, 0.001))
        exit_.keyframe_insert("scale", frame=f)
        for o in exit_.children:
            o.hide_render = k < 0.01
            o.keyframe_insert("hide_render", frame=f)

    # separation: springs push them apart; in the failure the tanks come back and hit
    fs = int(round(SEPARATE * FPS))
    t_rest, i_rest = tank.matrix_world.copy(), instr.matrix_world.copy()
    rnd = random.Random(3)
    for obj, mat0 in ((tank, t_rest), (instr, i_rest)):
        obj.rotation_mode = "QUATERNION"
        for f in range(0, fs):
            obj.matrix_world = mat0
            obj.keyframe_insert("location", frame=f)
            obj.keyframe_insert("rotation_quaternion", frame=f)
    push = 1.3 if variant != "failure" else 0.7
    if variant == "failure":
        # the tanks still have some push: they drift back, then forward into the instrument section
        fb = int(round(BUMP * FPS))
        for f in range(fs, fb):
            u = (f - fs) / FPS
            tank.matrix_world = Matrix.Translation(-AXIS * push * u) @ t_rest
            instr.matrix_world = Matrix.Translation(AXIS * 0.2 * u) @ i_rest
            for obj in (tank, instr):
                obj.keyframe_insert("location", frame=f)
                obj.keyframe_insert("rotation_quaternion", frame=f)
        # the last two keyed frames give the tanks their speed into the hit (Bullet's release)
        # an off-centre blow: the tanks come in at an angle, already turning, so the knock has torque
        u = (fb - fs) / FPS
        side = Vector((0.0, 1.0, 0.0))
        lean = Quaternion(Vector((0.0, 1.0, 0.0)), math.radians(-1.2)).to_matrix().to_4x4()
        pivot = t_rest.translation
        moved = Matrix.Translation((AXIS * 5.0 + side * 0.9 + Vector((0, 0, -0.6))) / FPS) @ Matrix.Translation(-AXIS * push * u)
        tank.matrix_world = moved @ Matrix.Translation(pivot) @ lean @ Matrix.Translation(-pivot) @ t_rest
        tank.keyframe_insert("location", frame=fb - 1)
        tank.keyframe_insert("rotation_quaternion", frame=fb - 1)
        track = physics.simulate([(tank, 4000), (instr, 900)], fb, n, [], gravity=False)
    else:
        for f in range(fs, n + 1):
            u = (f - fs) / FPS
            spin_t = Quaternion(Vector((0.3, 1.0, 0.2)).normalized(), math.radians(4) * u)
            tank.matrix_world = Matrix.Translation(-AXIS * push * u) @ Matrix.Translation(t_rest.translation) @ spin_t.to_matrix().to_4x4() @ Matrix.Translation(-t_rest.translation) @ t_rest
            instr.matrix_world = Matrix.Translation(AXIS * 0.25 * u) @ i_rest
            for obj in (tank, instr):
                obj.keyframe_insert("location", frame=f)
                obj.keyframe_insert("rotation_quaternion", frame=f)
    bpy.context.view_layer.update()
    # the bolts: a ring of small white puffs at the joint
    vapour = puffs.material("puff-bolts", density=4.0)
    joint = rest @ Vector((0, 0, launch_clip.CUTS[2]))
    for k in range(8):
        a = 2 * math.pi * k / 8
        d = (upright(AXIS).to_3x3() @ Vector((math.cos(a), math.sin(a), 0))).normalized()
        puffs.emit(pcol, vapour, f"bolt-{k}", fs, range(fs, n + 1),
                   lambda age, d=d: joint + d * (0.9 + 3.5 * (1 - math.exp(-age / 0.2))),
                   lambda age: 0.1 + 0.9 * math.sqrt(min(age, 0.5) / 0.5),
                   lambda age: min(1.0, age / 0.02) * max(0.0, 0.35 * (1 - age / 0.5)))

    if shroud is not None:
        throw_shroud(shroud, instr, n)
    fly_upper(variant, upper, instr, up_local, n, excol, pcol)
    camera_high(variant, cam, n, upper)
    sc.render.use_motion_blur = True
    return cam


SHROUD_OFF = SEPARATE + 0.05     # the Juno II's shroud: its kick rocket fires once the compartment is free


def throw_shroud(shroud, instr, n):
    """The Juno II model's shroud: straight up off the compartment (it must rise 3.35 m before anything may move
    sideways: Pioneer 4 stands tall inside it), then away to one side, turning, clear before the eleven fire."""
    import craft_models
    bpy.context.scene.frame_set(0)
    local = instr.matrix_world.inverted() @ shroud.matrix_world
    shroud.rotation_mode = "QUATERNION"
    f0 = int(round(SHROUD_OFF * FPS))
    lift = craft_models.J2_SHROUD_LIFT
    for f in range(n + 1):
        bpy.context.scene.frame_set(f)
        u = max(0.0, (f - f0) / FPS)
        up = 0.5 * 22.0 * u * u
        t1 = math.sqrt(2 * lift / 22.0)                  # when it is clear of the probe's tip
        w = max(0.0, u - t1)
        side = 0.5 * 14.0 * w * w
        turn = math.radians(70.0) * w * w
        off = Matrix.Translation((0.0, -side, up)) @ Matrix.Rotation(-turn, 4, "X")
        shroud.matrix_world = instr.matrix_world @ local @ off
        shroud.keyframe_insert("location", frame=f)
        shroud.keyframe_insert("rotation_quaternion", frame=f)


def split(booster, root, col):
    """The booster in two at the instrument section's joint: the empty tanks with the tail and
    fins, and the instrument section with its fairings (Bullet-ready joined pieces)."""
    bpy.context.view_layer.update()
    cut = launch_clip.CUTS[2]
    attached = [o for o in booster.children_recursive if o.type == "MESH" and o.name.startswith("juno1-")
                and not o.hide_render]                     # (the model's: ours hidden under it)
    inv = booster.matrix_world.inverted()
    pieces = []
    for name, keep_above in (("tank", False), ("instrument", True)):
        bm = bmesh.new()
        bm.from_mesh(booster.data)
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        res = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, cut), plane_no=(0, 0, 1),
                                     clear_inner=keep_above, clear_outer=not keep_above)
        edges = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
        if edges:
            bmesh.ops.holes_fill(bm, edges=edges, sides=0)
        me = bpy.data.meshes.new(f"cut-{name}")
        bm.to_mesh(me)
        bm.free()
        for m in booster.data.materials:
            me.materials.append(m)
        tmp = bpy.data.objects.new(f"cut-{name}", me)
        col.objects.link(tmp)
        tmp.matrix_world = booster.matrix_world
        on = []
        for o in attached:
            zc = sum((inv @ o.matrix_world @ Vector(c)).z for c in o.bound_box) / 8
            if (zc >= cut) == keep_above:
                on.append(o)
        obj, mid = physics.joined(name, [tmp] + on, Matrix(), col)
        obj.location = mid
        bpy.data.objects.remove(tmp)
        bpy.data.meshes.remove(me)
        pieces.append(obj)
    return pieces


def fly_upper(variant, upper, instr, up_local, n, excol, pcol):
    """The upper stages: on the instrument section, spinning at 750 rpm, until the eleven fire;
    then away along the way they pointed when they lit, their plumes behind."""
    fi = int(round(IGNITE * FPS))
    tub = bpy.data.objects.get("juno1-tub-holder")      # (the model's tub: it stays, spinning, on the guidance section)
    if tub is not None:
        bpy.context.view_layer.update()
        tub_local = upper.matrix_world.inverted() @ tub.matrix_world
        tub.parent = None
        tub.rotation_mode = "QUATERNION"
    upper.parent = None
    upper.rotation_mode = "QUATERNION"
    bpy.context.scene.frame_set(fi)
    launch = (instr.matrix_world @ up_local).copy()
    axis = (launch.to_3x3() @ Vector((0, 0, 1))).normalized()
    if variant == "failure":
        bpy.context.scene.frame_set(fi)
    spin = 0.0
    rnd = random.Random(8)
    for f in range(n + 1):
        t = f / FPS
        spin += 2 * math.pi * SPIN_FLIGHT / FPS
        bpy.context.scene.frame_set(f)
        if f < fi:
            m = instr.matrix_world @ up_local
        else:
            u = (f - fi) / FPS
            s = 0.5 * 55.0 * u * u                        # about 5.5 g, the eleven together
            wob = Matrix()
            if variant == "glitch":
                # one motor dark: an uneven push, the spinning stage cones round its line
                # (the model's stage 2 first slides 1.3 m out of the tub: the coning starts once it's clear)
                late = max(0.0, u - SLIDE_OUT) if tub is not None else u
                cone = math.radians(5.0) * min(1.0, late / 0.4)
                wob = (Quaternion(axis, 2 * math.pi * 1.6 * u) @ Quaternion(Vector((0, 1, 0)), cone)).to_matrix().to_4x4()
                s *= 0.93
            m = Matrix.Translation(axis * s) @ Matrix.Translation(launch.translation) @ wob @ Matrix.Translation(-launch.translation) @ launch
        m = m @ Matrix.Rotation(spin, 4, "Z")
        upper.matrix_world = m
        upper.keyframe_insert("location", frame=f)
        upper.keyframe_insert("rotation_quaternion", frame=f)
        if tub is not None:
            tub.matrix_world = instr.matrix_world @ up_local @ Matrix.Rotation(spin, 4, "Z") @ tub_local
            tub.keyframe_insert("location", frame=f)
            tub.keyframe_insert("rotation_quaternion", frame=f)
    # the eleven plumes, each from its nozzle
    for k in range(11):
        nz = bpy.data.objects[f"juno1-s2-nozzle{k}"]
        ex = common.empty(f"s2-exit{k}", excol, nz, (0, 0, -0.12))
        if variant == "glitch" and k == DEAD_NOZZLE:
            continue
        o, c = exhaust.flame(ex, excol, nozzle_r=0.07, length=2.6, name=f"s2-flame{k}")
        for fl in (o, c):
            for f, hide in ((0, True), (fi - 1, True), (fi, False)):
                fl.hide_render = hide
                fl.keyframe_insert("hide_render", frame=f)
    # the plumes wash over the instrument section left behind: a burst of exhaust off it
    steam = puffs.material("puff-steam", density=4.0)
    bpy.context.scene.frame_set(fi)
    at0 = launch.translation.copy()
    for f in range(fi, min(n, fi + 8)):
        for k in range(2):
            d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized()
            puffs.emit(pcol, steam, f"wash-{f:03d}-{k}", f, range(f, n + 1),
                       lambda age, d=d: at0 + (d - axis * 1.2).normalized() * (5.0 * (1 - math.exp(-age / 0.4))),
                       lambda age: 0.2 + 0.9 * math.sqrt(min(age, 0.8) / 0.8),
                       lambda age: min(1.0, age / 0.03) * max(0.0, 0.15 * (1 - age / 0.6)))


def camera_high(variant, cam, n, upper):
    """Beside the rocket at the separation; cut, closer on the instrument section; once the
    stages fire, the camera turns and zooms to keep them in sight as they pull away."""
    fc = int(round(CUT_CLOSE * FPS))
    fi = int(round(IGNITE * FPS))
    for f in range(n + 1):
        t = f / FPS
        if f < fc:
            u = smooth((t - CUT_HIGH) / (CUT_CLOSE - CUT_HIGH))
            loc = CAM_SEP[0].lerp(CAM_SEP[0] + Vector((0.8, 0.6, 0.2)), u)
            aim, lens = CAM_SEP[1], CAM_SEP[2]
        else:
            loc, aim, lens = CAM_CLOSE
            if f > fi:
                bpy.context.scene.frame_set(f)
                target = upper.matrix_world.translation
                k = smooth((f - fi) / (0.6 * FPS))
                aim = aim.lerp(target, k)
                far = (target - loc).length
                lens = max(lens, min(600.0, lens * far / 14.0))     # keep it about the same size
        cam.location = loc
        cam.rotation_euler = (aim - loc).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = lens
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        cam.data.keyframe_insert("lens", frame=f)
    for owner in (cam, cam.data):
        for fc_ in puffs._fcurves(owner):
            for kp in fc_.keyframe_points:
                kp.interpolation = "CONSTANT"


# --- building, sidecars, rendering ------------------------------------------------------------

def build(variant, shot):
    n = int(round(DURATION[variant] * FPS))
    sc = bpy.context.scene
    sc.render.fps = FPS
    sc.frame_start, sc.frame_end = 0, n
    if shot == "ground":
        launch_clip.VOLUME_RANGE = (25.0, 140.0)
        return build_ground(variant, n)
    launch_clip.VOLUME_RANGE = (1.0, 200.0)
    return build_high(variant, n)


def sidecar(variant):
    cues = [dict(at=0.0, sound="rocket-roar", loop=True, until=BURNOUT, fade=0.25),
            dict(at=0.3, sound="radio-max-q"), dict(at=SEPARATE, sound="decoupler")]
    if variant == "failure":
        cues.append(dict(at=BUMP + 0.1, sound="decoupler"))
        cues.append(dict(at=REVEAL["failure"] + 0.05, sound="radio-tumbling"))
    cues.append(dict(at=IGNITE, sound="rocket-roar", loop=True, until=DURATION[variant], fade=0.6))
    if variant == "success":
        cues.append(dict(at=REVEAL["success"] + 0.05, sound="radio-staging"))
    if variant == "glitch":
        cues.append(dict(at=REVEAL["glitch"] + 0.05, sound="radio-trajectory-low"))
    cues.sort(key=lambda c: c["at"])
    return dict(duration=DURATION[variant], revealAt=REVEAL[variant], cues=cues)


def write_sidecars():
    CLIPS.mkdir(parents=True, exist_ok=True)
    for v in DURATION:
        path_ = CLIPS / f"{CLIP}-{v}.json"
        path_.write_text(json.dumps(sidecar(v), indent=1) + "\n", encoding="utf-8")
        print("wrote", path_)


def render_range(variant, first, last):
    """Each shot's frames from its own scene: the range is split at the cut."""
    n = int(round(DURATION[variant] * FPS))
    first = 0 if first is None else first
    last = n if last is None else last
    cut = int(round(CUT_HIGH * FPS))
    for shot, lo, hi in (("ground", first, min(last, cut - 1)), ("high", max(first, cut), last)):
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
        build(variant, shot_of(int(round(t * FPS))))
        launch_clip.render_still(variant, t, launch_clip.FRAMES.parent / "previews" / "ascent" / f"{variant}-{t:.2f}.png")
    else:
        nums = [int(a) for a in argv[1:3] if a.lstrip("-").isdigit()]
        render_range(variant, *(nums + [None, None])[:2])
