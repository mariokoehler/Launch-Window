"""The launch clip for Explorer 1 (`explorer-1-launch`), in its three variants, as rendered frames.

    blender -b --python assets-raw/3d/scripts/launch_clip.py -- <variant> [first last] [--still t]

Variants keep the game's timing (the sidecars in assets/ui/replay/explorer-1-launch-*.json, whose
sound cues fall on these beats): `success` 6.3 s (reveal 3.2), `glitch` 6.7 s (reveal 3.5, "engine
rough" at 3.55), `failure` 7.6 s (reveal 3.3, explosion at 4.533). Every variant runs the same
timeline until FORK, so nothing gives the outcome away before the console does.

Beats: the LOX vent until about 1 s; ignition at IGNITE (the roar's cue is at 0.9 s), the pad
cloud rolling out; release at RELEASE; then the climb, the camera tilting after it.
- glitch: a thrust hiccup: the flame stutters and shortens, soot rolls out round the tail, the
  climb stalls for a moment; then it steadies and climbs on. No drift (user, 2026-11-29).
- failure: a jet vane lets go: a sputter, then a turn that grows until the airframe breaks up and
  the range safety charge fires; a fireball, the pieces falling trailing smoke, fires on the ground.

Frames go to O:\\Video\\LaunchWindow\\replay-3d\\frames\\explorer-1-launch-<variant>\\ at 1920 x 1080,
30 fps; `publish_clip.py` makes the game-size WebMs, `clean` and `archival`, from them.
"""
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402
import exhaust  # noqa: E402
import juno1  # noqa: E402
import puffs  # noqa: E402
import style_tests  # noqa: E402

CLIP = "explorer-1-launch"
FRAMES = Path(r"O:\Video\LaunchWindow\replay-3d\frames")
FPS = 30
DURATION = {"success": 6.3, "glitch": 6.7, "failure": 7.6}

IGNITE = 0.85        # the flame appears (the roar starts at 0.9)
RELEASE = 2.2        # the rocket leaves the stand
FORK = 3.0           # variants differ from here
ACCEL = 4.5          # net climb acceleration, m/s^2 (a little brisker than Juno I's)
G = 9.81
GLITCH = (3.25, 4.7)  # rough combustion
BREAKUP = 4.533      # the failure's breakup, on the explosion's cue

CAM_AT = Vector((-26.0, -67.0, 3.0))
CAM_AIM = Vector((0.0, 0.0, 12.5))


# --- the flight ------------------------------------------------------------------------------

class Flight:
    """The rocket's state per frame: position of its base, tilt (radians, about the axis across
    the view), thrust (flame scale), roughness (0..1) and whether it's whole."""

    def __init__(self, variant, across):
        self.variant = variant
        self.across = Vector((across[0], across[1], 0)).normalized()   # camera right, flat
        self.states = []
        rnd = random.Random({"success": 1, "glitch": 2, "failure": 3}[variant])
        base = Vector((0.0, 0.0, 0.0))
        vel = Vector((0.0, 0.0, 0.0))
        tilt, spin = 0.0, 0.0
        n = int(round(DURATION[variant] * FPS)) + 1
        for f in range(n):
            t = f / FPS
            dt = 1 / FPS
            thrust = 0.0 if t < IGNITE else min(1.0, (t - IGNITE) / 0.25)
            rough = 0.0
            if variant == "glitch" and GLITCH[0] <= t <= GLITCH[1]:
                u = (t - GLITCH[0]) / (GLITCH[1] - GLITCH[0])
                env = math.sin(math.pi * min(1.0, u * 1.4)) if u < 0.72 else max(0.0, 1 - (u - 0.72) / 0.28)
                rough = max(0.0, env)
                # A thrust hiccup, nothing else (user, 2026-11-29: no drift): the push dips smoothly
                # to about what holds the rocket up, so the climb stalls for a moment and picks up
                # again. The flame's stutter is drawn from `rough` (build), not from this.
                thrust *= 1.0 - 0.33 * rough
            if variant == "failure" and t >= FORK:
                if t < FORK + 0.25:
                    thrust *= 0.7 + 0.3 * rnd.random()        # the sputter as the vane goes
                    rough = 0.8
                spin += math.radians(46) * dt                  # angular acceleration
                tilt += spin * dt
            whole = not (variant == "failure" and t >= BREAKUP)
            if t >= RELEASE and whole:
                axis = self.axis(tilt)
                acc = axis * ((ACCEL + G) * (thrust if thrust > 0 else 0)) - Vector((0, 0, G))
                if base.z <= 0 and acc.z < 0:
                    acc = Vector((0, 0, 0))
                vel += acc * dt
                base += vel * dt
            self.states.append(dict(t=t, base=base.copy(), vel=vel.copy(), tilt=tilt,
                                    thrust=thrust, rough=rough, whole=whole))

    def axis(self, tilt):
        return Vector((self.across.x * math.sin(tilt), self.across.y * math.sin(tilt), math.cos(tilt)))

    def matrix(self, f, lift):
        """The rocket root's world matrix at frame f: `lift` is the root's height on the stand."""
        s = self.states[f]
        rot = Matrix.Rotation(s["tilt"], 4, self.across.cross(Vector((0, 0, 1))).normalized() * -1)
        return Matrix.Translation(s["base"] + Vector((0, 0, lift))) @ rot @ Matrix.Rotation(
            math.radians(-21), 4, "Z")


# --- building ---------------------------------------------------------------------------------

def smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def key_node_input(socket, value, frame):
    socket.default_value = value
    socket.keyframe_insert("default_value", frame=frame)


def build(variant):
    # Start from an empty scene: every run builds the same thing.
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    root, lamps = style_tests.build_scene()
    lift = root.location.z
    style_tests.camera(location=tuple(CAM_AT), target=tuple(CAM_AIM), lens=55)
    style_tests.look_clean()
    sc = bpy.context.scene
    sc.render.fps = FPS
    n = int(round(DURATION[variant] * FPS))
    sc.frame_start, sc.frame_end = 0, n
    cam = sc.camera
    across = tuple(cam.matrix_world.to_3x3().col[0])[:2]
    flight = Flight(variant, across)

    col = common.collection("exhaust")
    nozzle = bpy.data.objects["juno1-nozzle"]
    exit_ = common.empty("juno1-nozzle-exit", col, nozzle.parent, (0, 0, juno1.z(juno1.NOZZLE_Y)))
    flame_outer, flame_core = exhaust.flame(exit_, col, nozzle_r=juno1.r(21), length=8.0)
    light = bpy.data.lights.new("flame-light", "POINT")
    light.color = (1.0, 0.45, 0.15)
    light.shadow_soft_size = 1.5
    # Barely on the volumes: rising past the pad cloud, a full-strength light lit its tops up in two
    # frames (a pop). The cloud's own glow gives it its warm underside.
    light.volume_factor = 0.25
    light_obj = bpy.data.objects.new("flame-light", light)
    col.objects.link(light_obj)
    light_obj.parent = exit_
    light_obj.location = (0, 0, -2.5)

    cloud = exhaust.pad_cloud(col, exhaust.deflector_lobes(across, scale=0.8), density=2.5,
                              glow_at=(0, 0, 1.5), glow=2.0)
    cmat = cloud.data.materials[0]
    noises = [nd for nd in cmat.node_tree.nodes if nd.type == "TEX_NOISE"]
    for nd in noises:
        nd.noise_dimensions = "4D"
    glow_in = next(nd for nd in cmat.node_tree.nodes if nd.type == "MAP_RANGE"
                   and abs(nd.inputs["To Min"].default_value - 2.0) < 1e-6)

    vent = bpy.data.objects.get("lox-vent")
    steam = puffs.material("puff-steam", density=5.0)
    smoke = puffs.material("puff-smoke", density=3.0, white=(0.55, 0.52, 0.48),
                           dark=(0.05, 0.045, 0.04))
    fire = puffs.material("puff-fire", density=4.0, white=(0.2, 0.18, 0.16),
                          dark=(0.04, 0.035, 0.03), heat=9.0, heat_color=(1.0, 0.3, 0.03))
    pcol = common.collection("puffs")

    booster = bpy.data.objects["juno1-booster"]
    # the rocket's own parts (not the vent, the flame or its light, which hang off the booster too)
    parts = [booster] + [o for o in booster.children_recursive if o.name.startswith("juno1-")]
    fragments = make_fragments(booster, col) if variant == "failure" else []

    rnd = random.Random(7)
    for f in range(n + 1):
        s = flight.states[f]
        t = s["t"]
        whole = s["whole"]
        # the rocket
        if whole or variant != "failure":
            root.matrix_world = flight.matrix(f, lift)
        root.keyframe_insert("location", frame=f)
        root.keyframe_insert("rotation_euler", frame=f)
        # the flame: grows at ignition, flickers, stutters when rough
        flick = 1.0 + 0.06 * math.sin(f * 2.3) + 0.04 * math.sin(f * 5.1)
        if s["rough"] > 0:
            flick *= 1.0 - 0.45 * s["rough"] * rnd.random()
        length = s["thrust"] * flick if whole else 0.0
        exit_.scale = (1.0, 1.0, max(length, 0.001))
        exit_.keyframe_insert("scale", frame=f)
        for o in (flame_outer, flame_core):
            o.hide_render = length < 0.01
            o.keyframe_insert("hide_render", frame=f)
        light.energy = 70000 * length
        light.keyframe_insert("energy", frame=f)
        # the vent closes before ignition
        if vent is not None:
            vent.hide_render = t > 1.0
            vent.keyframe_insert("hide_render", frame=f)
        # the pad cloud rolls out from ignition, boiling; its glow fades as the flame climbs away
        grow = 0.0 if t < IGNITE else 0.2 + 0.8 * (1 - math.exp(-(t - IGNITE) / 0.9))
        grow *= 1.0 + 0.04 * max(0.0, t - 3.0)
        cloud.scale = (max(grow, 0.001),) * 3
        cloud.keyframe_insert("scale", frame=f)
        cloud.hide_render = grow < 0.01
        cloud.keyframe_insert("hide_render", frame=f)
        for nd in noises:
            key_node_input(nd.inputs["W"], t * 0.35, f)
        height = s["base"].z
        key_node_input(glow_in.inputs["To Min"], 2.0 * s["thrust"] * max(0.15, 1 - height / 12)
                       if whole else 0.0, f)
        # the camera follows the climb
        aim, lens = camera_at(flight, f, variant, fragments)
        cam.rotation_euler = (aim - CAM_AT).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = lens
        cam.keyframe_insert("rotation_euler", frame=f)
        cam.data.keyframe_insert("lens", frame=f)

    # hide the booster at the breakup; the fragments take over
    if variant == "failure":
        fb = int(round(BREAKUP * FPS))
        for o in parts:
            for f, hide in ((fb - 1, False), (fb, True)):
                o.hide_render = hide
                o.keyframe_insert("hide_render", frame=f)
        wreck = animate_failure(flight, fragments, root, lift, pcol, smoke, fire, n)
        follow_wreckage(flight, cam, wreck, n)

    trail(flight, exit_, pcol, steam, n)
    for fc in puffs._fcurves(root) + puffs._fcurves(cam):
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"

    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.5
    return flight


def follow_wreckage(flight, cam, wreck, n):
    """From the breakup on, aim between where the camera held and the falling pieces' middle,
    smoothed, never below the ground's fires; widen to keep them in frame."""
    fb = int(round(BREAKUP * FPS))
    held, lens0 = camera_at(flight, fb, "failure", None)
    aim = held.copy()
    for f in range(fb, n + 1):
        pts = wreck.get(f)
        if pts:
            mid = sum(pts, Vector()) / len(pts)
            mid.z = max(mid.z, 7.0)
            k = smooth((f - fb) / (1.2 * FPS))
            target = held.lerp(mid, k)
            aim = aim.lerp(target, 0.25)
        cam.rotation_euler = (aim - CAM_AT).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = lens0 - 16 * smooth((f - fb) / (1.0 * FPS))
        cam.keyframe_insert("rotation_euler", frame=f)
        cam.data.keyframe_insert("lens", frame=f)


def camera_at(flight, f, variant, fragments):
    s = flight.states[f]
    t = s["t"]
    follow = smooth((t - RELEASE - 0.3) / 1.2)
    climb = s["base"].z
    aim = CAM_AIM + Vector((0, 0, 0.8 * climb * follow))
    lens = 55 + 8 * smooth((t - 3.0) / 3.0)
    if variant == "failure" and t >= FORK:
        # the turn carries the rocket across the frame: aim part way after it
        top = (flight.matrix(f, 0) @ Vector((0, 0, 9.0))).to_3d()
        aim = aim.lerp(Vector((top.x, top.y, aim.z)), 0.6)
    return aim, lens


def trail(flight, exit_, col, mat, n):
    """Exhaust puffs from the nozzle once the rocket is off the stand: the trail behind it."""
    lift_frames = [f for f, s in enumerate(flight.states) if s["t"] >= RELEASE + 0.25]
    rnd = random.Random(11)
    wind = Vector((0.9, 0.3, 0.25))
    for f in lift_frames[::1]:
        s = flight.states[f]
        if not s["whole"] or s["thrust"] < 0.05:
            continue
        bpy.context.scene.frame_set(f)
        at = exit_.matrix_world.translation.copy()
        down = -flight.axis(s["tilt"])
        rough = s["rough"]
        if at.z < 3.0 and not (flight.variant == "glitch" and rough > 0.15):
            continue
        dark0 = 0.0
        if flight.variant == "glitch" and rough > 0.15 and rnd.random() < 0.6:
            dark0 = min(1.0, 0.35 + 0.6 * rough)
        if flight.variant == "failure" and rough > 0:
            dark0 = 0.6
        jx, jy = rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3)
        speed = 22.0 * s["thrust"]
        # the smoke starts where the flame ends; a rough burn's soot comes out of the flame itself
        start = -1.0 if dark0 else 5.5     # soot rolls out round the tail, above the pad cloud
        small = 0.7 if dark0 else 0.75

        burst = 0.25 if dark0 else 1.0     # soot puffs out of the flame, slowly; the trail streams away

        def path(age, at=at, down=down, jx=jx, jy=jy, speed=speed, start=start, burst=burst):
            out = speed * 0.18 * burst * (1 - math.exp(-age / 0.18))
            return at + down * (out + start) + wind * age + Vector((jx, jy, 0)) * (1 + age)

        size = lambda age, small=small: small + 2.4 * math.sqrt(min(age, 4.0) / 4.0) + 0.3 * age
        fade = lambda age: (min(1.0, age / 0.08)) * (0.85 - 0.45 * min(1.0, age / 3.5))
        dark = (lambda age, d=dark0: d * (1 - 0.3 * min(1.0, age / 3))) if dark0 else None
        heat = lambda age: max(0.0, 0.6 - age / 0.2)
        puffs.emit(col, mat, f"trail-{f:03d}", f, range(f, n + 1), path, size, fade, dark, heat)


# --- the failure -------------------------------------------------------------------------------

CUTS = [juno1.z(1210), juno1.z(790), juno1.z(380)]   # tail | lower tank | upper tank | cone


def make_fragments(booster, col):
    """The booster cut into pieces at its joints, each on a pivot empty at its centre, carrying
    copies of the parts on it (fins and vanes on the tail, the fairings on the cone). Hidden until
    the breakup."""
    bpy.context.view_layer.update()      # the parts' world matrices, fins turned, not stale
    bounds = [-1.0] + CUTS + [100.0]
    frags = []
    others = [o for o in booster.children_recursive if o.type == "MESH" and o.name.startswith("juno1-")]
    inv = booster.matrix_world.inverted()
    for i in range(len(bounds) - 1):
        lo, hi = bounds[i], bounds[i + 1]
        bm = bmesh.new()
        bm.from_mesh(booster.data)
        for zc, keep_above in ((lo, True), (hi, False)):
            if zc < 0 or zc > 50:
                continue
            geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
            res = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, zc),
                                         plane_no=(0, 0, 1), clear_inner=keep_above,
                                         clear_outer=not keep_above)
            cut_edges = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
            if cut_edges:
                bmesh.ops.holes_fill(bm, edges=cut_edges, sides=0)
        zs = [v.co.z for v in bm.verts]
        c = Vector((0, 0, (min(zs) + max(zs)) / 2))
        pivot = common.empty(f"frag{i}", col)
        me = bpy.data.meshes.new(f"frag{i}-mesh")
        bm.to_mesh(me)
        bm.free()
        for poly in me.polygons:
            poly.use_smooth = True
        me.set_sharp_from_angle(angle=math.radians(35))
        me.materials.append(booster.data.materials[0])
        piece = bpy.data.objects.new(f"frag{i}-piece", me)
        col.objects.link(piece)
        piece.parent = pivot
        piece.matrix_basis = Matrix.Translation(-c)
        for o in others:
            rel = inv @ o.matrix_world
            corners = [rel @ Vector(cn) for cn in o.bound_box]
            oz = sum(cn.z for cn in corners) / 8
            if lo <= oz < hi:
                cp = bpy.data.objects.new(f"frag{i}-{o.name}", o.data)
                col.objects.link(cp)
                cp.parent = pivot
                cp.matrix_basis = Matrix.Translation(-c) @ rel
        frags.append(dict(pivot=pivot, center=c, objs=[piece] + [x for x in pivot.children if x is not piece]))
    return frags


def animate_failure(flight, frags, root, lift, col, smoke, fire, n):
    fb = int(round(BREAKUP * FPS))
    s = flight.states[fb - 1]
    rocket = flight.matrix(fb - 1, lift)
    rnd = random.Random(5)
    upper = bpy.data.objects["juno1-upper"]
    pieces = [dict(m0=rocket @ Matrix.Translation(fr["center"]), node=fr["pivot"], kind="frag",
                   hide=fr["objs"]) for fr in frags]
    pieces.append(dict(m0=rocket @ upper.matrix_basis, node=root, kind="upper", hide=[]))
    blast_at = (rocket @ Matrix.Translation(Vector((0, 0, juno1.z(790))))).translation
    wreck = {}

    for k, p in enumerate(pieces):
        kick = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.4, 0.5))) * rnd.uniform(4, 8)
        if p["kind"] == "upper":
            kick = flight.axis(s["tilt"]) * 6
        vel = s["vel"] + kick
        axis = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized()
        rate = rnd.uniform(2.0, 6.0)
        pos = p["m0"].translation.copy()
        rot0 = p["m0"].to_3x3()
        landed = None
        track = []
        for f in range(fb, n + 1):
            age = (f - fb) / FPS
            if landed is None:
                pos = p["m0"].translation + vel * age + Vector((0, 0, -0.5 * G * age * age))
                ang = rate * age
                if pos.z < 0.6:
                    pos.z = 0.6
                    landed = (f, ang)
            else:
                ang = landed[1]
            m = Matrix.Translation(pos) @ (Matrix.Rotation(ang, 3, axis) @ rot0).to_4x4()
            if p["kind"] == "upper":
                root.matrix_world = m @ upper.matrix_basis.inverted()
                root.keyframe_insert("location", frame=f)
                root.keyframe_insert("rotation_euler", frame=f)
            else:
                p["node"].matrix_world = m
                p["node"].keyframe_insert("location", frame=f)
                p["node"].keyframe_insert("rotation_euler", frame=f)
            track.append((f, pos.copy(), landed is not None))
            wreck.setdefault(f, []).append(pos.copy())
        for o in p["hide"]:
            for f, hide in ((0, True), (fb - 1, True), (fb, False)):
                o.hide_render = hide
                o.keyframe_insert("hide_render", frame=f)
        # smoke from each burning piece while it falls, a fire where it lands
        for f, at, down in track[::2]:
            if down:
                break
            puffs.emit(col, smoke, f"wake{k}-{f:03d}", f, range(f, n + 1),
                       lambda age, at=at: at + Vector((0.3, 0.1, 0.6)) * age,
                       lambda age: 0.5 + 1.1 * math.sqrt(min(age, 3) / 3),
                       lambda age: min(1.0, age / 0.06) * max(0.0, 0.7 - 0.22 * age),
                       lambda age: min(0.75, 0.35 + 0.5 * age), lambda age: max(0.0, 0.7 - age * 2.5))
        landing = next((x for x in track if x[2]), None)
        if landing:
            lf, lat, _ = landing
            for j in range(0, n + 1 - lf, 3):
                f = lf + j
                puffs.emit(col, fire, f"fire{k}-{f:03d}", f, range(f, n + 1),
                           lambda age, at=lat: at + Vector((0.5 * age, 0.15 * age, 1.6 * age)),
                           lambda age: 0.8 + 1.4 * math.sqrt(min(age, 2) / 2),
                           lambda age: min(1.0, age / 0.08) * max(0.0, 0.9 - 0.35 * age),
                           lambda age: min(1.0, 0.3 + age * 0.8),
                           lambda age: max(0.0, 0.9 - age * 1.6))

    # the fireball: a cluster of hot puffs bursting out, cooling into dark smoke that rises
    for j in range(14):
        off = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.6, 1))).normalized()
        reach = rnd.uniform(3.0, 6.5)
        delay = int(rnd.uniform(0, 3))
        puffs.emit(col, fire, f"blast-{j:02d}", fb + delay, range(fb + delay, n + 1),
                   lambda age, off=off, reach=reach: blast_at + off * reach * (1 - math.exp(-age / 0.18))
                   + Vector((0, 0, 1.2 * age)) + s["vel"] * 0.15 * min(age, 0.5),
                   lambda age, reach=reach: 1.8 + reach * 0.45 * (1 - math.exp(-age / 0.15)) + 0.5 * age,
                   lambda age: min(1.0, 0.7 + age / 0.04) * max(0.0, 1.0 - 0.22 * age),   # there at once
                   lambda age: min(0.8, age / 1.1),
                   lambda age: max(0.0, 1.0 - age / 0.9))
    return wreck


# --- rendering -------------------------------------------------------------------------------

def render_frames(variant, first=None, last=None, samples=24):
    sc = bpy.context.scene
    style_tests.render_settings(samples=samples)
    sc.eevee.use_volume_custom_range = True
    sc.eevee.volumetric_start = 25.0
    sc.eevee.volumetric_end = 140.0
    # The GPU is the limit (97-99 % while rendering), mostly the volumes: tile 4 at 1920 x 1080 is
    # tile 2 at the game's 960 x 540, and with 24 samples a frame takes 0.64 s instead of 1.4 s,
    # the published frame within one level in 255 of tile 2 and 32 samples (measured on frame 110).
    sc.eevee.volumetric_tile_size = "4"
    sc.eevee.volumetric_samples = 128
    sc.render.use_motion_blur = True
    # Speed: the frames are throwaway, so save them barely compressed (PNG compression is CPU time
    # on Blender's one busy thread), and keep the scene's data between frames.
    sc.render.use_persistent_data = True
    out = FRAMES / f"{CLIP}-{variant}"
    out.mkdir(parents=True, exist_ok=True)
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.compression = 0
    sc.render.filepath = str(out) + "\\"
    sc.frame_start = sc.frame_start if first is None else first
    sc.frame_end = sc.frame_end if last is None else last
    bpy.ops.render.render(animation=True)


def render_still(variant, t, path, samples=24):
    sc = bpy.context.scene
    style_tests.render_settings(samples=samples)
    sc.eevee.use_volume_custom_range = True
    sc.eevee.volumetric_start = 25.0
    sc.eevee.volumetric_end = 140.0
    sc.eevee.volumetric_tile_size = "4"           # as the clips render
    sc.eevee.volumetric_samples = 128
    sc.render.use_motion_blur = True
    sc.frame_set(int(round(t * FPS)))
    style_tests.render(Path(path))


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    variant = argv[0] if argv else "success"
    build(variant)
    if "--still" in argv:
        i = argv.index("--still")
        t = float(argv[i + 1])
        render_still(variant, t, FRAMES.parent / "previews" / "launch" / f"{variant}-{t:.2f}.png")
    else:
        nums = [int(a) for a in argv[1:3] if a.lstrip("-").isdigit()]
        render_frames(variant, *(nums + [None, None])[:2])
