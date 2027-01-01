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
- failure: the engine dies (a sputter, the flame out, soot from the nozzle); the rocket coasts,
  drifting a few degrees, slows and starts to fall; range safety's destruct charge breaks it up,
  a fireball, and Bullet takes the pieces down to the pad and the ground (`break_up`).

Frames go to X:\\Video\\LaunchWindow\\replay-3d\\frames\\explorer-1-launch-<variant>\\ at 1920 x 1080,
30 fps; `publish_clip.py` makes the game-size WebMs, `clean` and `archival`, from them.
"""
import math
import os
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
import physics  # noqa: E402
import puffs  # noqa: E402
import style_tests  # noqa: E402

CLIP = os.environ.get("LW_CLIP", "explorer-1-launch")      # another Juno mission's: juno2_*.py
FRAMES = Path(r"X:\Video\LaunchWindow\replay-3d\frames")
FPS = 30
DURATION = {"success": 6.3, "glitch": 6.7, "failure": 7.6}

IGNITE = 0.85        # the flame appears (the roar starts at 0.9)
RELEASE = 1.6        # the rocket leaves the stand (early enough that a dead engine at FORK still
                     # leaves it in the air until BREAKUP: about 5 m up at 7 m/s)
FORK = 3.0           # variants differ from here
ACCEL = 5.0          # net climb acceleration, m/s^2 (a little brisker than Juno I's)
G = 9.81
GLITCH = (3.25, 4.7)  # rough combustion
BREAKUP = 4.533      # the failure's breakup, on the explosion's cue

# The failing rocket's body: its centre of mass above the base, and its radius of gyration squared
# (a slender tube: length^2 / 12), so a sideways push at the tail turns it about its middle.
CG = 8.5
K2 = 19.5 ** 2 / 12
DRIFT = (2.5, 2.0)   # the failure's attitude drift once the engine is dead: deg/s, deg/s^2

CAM_AT = Vector((-26.0, -67.0, 3.0))
# EEVEE's volumes are drawn between these distances from the camera (metres): a clip whose camera
# comes close sets a nearer start (nothing nearer than the start is drawn at all).
VOLUME_RANGE = (25.0, 140.0)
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
        cg = cgv = None
        n = int(round(DURATION[variant] * FPS)) + 1
        for f in range(n):
            t = f / FPS
            dt = 1 / FPS
            thrust = 0.0 if t < IGNITE else min(1.0, (t - IGNITE) / 0.25)
            rough = 0.0
            if variant == "glitch" and GLITCH[0] <= t <= GLITCH[1]:
                u = (t - GLITCH[0]) / (GLITCH[1] - GLITCH[0])
                # in over 0.2 s, held, out over the last 0.45 s: long enough to see the climb sag
                rough = smooth((t - GLITCH[0]) / 0.2) * (1 - smooth((t - GLITCH[1] + 0.45) / 0.45))
                # A thrust hiccup, nothing else (user, 2026-11-29: no drift, and clearly visible):
                # the push dips to a third, well below what holds the rocket up, so the climb stalls and it
                # sinks a little before the engine picks up again. The flame's stutter is drawn from
                # `rough` (build), not from this.
                thrust *= 1.0 - 0.65 * rough
            if variant == "failure" and t >= FORK:
                # The engine fails (user, 2026-11-29): a sputter, then nothing. Soot from the nozzle.
                thrust *= max(0.0, 1 - (t - FORK) / 0.12) * (0.4 + 0.6 * rnd.random())
                rough = 1.0 if t < FORK + 0.8 else 0.0
            whole = not (variant == "failure" and t >= BREAKUP)
            if variant == "failure" and t >= FORK and whole:
                # Dead engine: a heavy body coasting, gravity only. It turns about its centre of
                # mass, slowly: what's left of its motion, and no engine to steer it straight.
                if cg is None:
                    cg, cgv = base + self.axis(tilt) * CG, vel.copy()
                    spin = math.radians(DRIFT[0])
                push = (ACCEL + G) * thrust
                spin += math.radians(DRIFT[1]) * dt
                tilt += spin * dt
                acc = self.axis(tilt) * push - Vector((0, 0, G))
                cgv += acc * dt
                cg += cgv * dt
                base = cg - self.axis(tilt) * CG
                # the velocity of the base, for the debris: the CG's, less the turn's at the base
                vel = cgv - self.side(tilt) * (spin * CG)
            elif t >= RELEASE and whole:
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

    def side(self, tilt):
        """Across the body, in the plane it turns in, the way its nose goes."""
        return Vector((self.across.x * math.cos(tilt), self.across.y * math.cos(tilt), -math.sin(tilt)))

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
    exit_ = common.empty("juno1-nozzle-exit", col, nozzle.parent, (0, 0, juno1.EXIT_Z))
    flame_outer, flame_core = exhaust.flame(exit_, col, nozzle_r=juno1.EXIT_R, length=8.0)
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
    fragments = []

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
        if f == n and style_tests.LC26:           # the user's LC-26: its masts and the tail coupling drop as it rises
            import lc26_model
            z0 = flight.matrix(0, lift).translation.z
            lc26_model.release(n, lambda g: flight.matrix(g, lift).translation.z - z0)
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
        for o in [x for x in parts if not x.hide_render]:     # (a hidden part stays hidden)
            for f, hide in ((fb - 1, False), (fb, True)):
                o.hide_render = hide
                o.keyframe_insert("hide_render", frame=f)
        wreck = break_up(flight, root, lift, col, pcol, smoke, fire, n)
        follow_wreckage(flight, cam, wreck, n)

    trail(flight, exit_, pcol, steam, n, soot=smoke)
    # the tub spins at its pad rate (550 rpm) through the launch, as the countdown left it
    juno1.spin(bpy.data.objects["juno1-upper"], n, lambda t: juno1.SPIN_PAD)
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
            mid.z = min(max(mid.z, 6.0), 14.0)      # keep the ground they fall to in view
            k = smooth((f - fb) / (1.2 * FPS))
            target = held.lerp(mid, k)
            aim = aim.lerp(target, 0.25)
        cam.rotation_euler = (aim - CAM_AT).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = lens0 - 22 * smooth((f - fb) / (1.0 * FPS))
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


def trail(flight, exit_, col, mat, n, soot=None):
    """Exhaust puffs from the nozzle once the rocket is off the stand: the trail behind it."""
    lift_frames = [f for f, s in enumerate(flight.states) if s["t"] >= RELEASE + 0.25]
    rnd = random.Random(11)
    wind = Vector((0.9, 0.3, 0.25))
    for f in lift_frames[::1]:
        s = flight.states[f]
        dead = flight.variant == "failure" and s["rough"] > 0 and s["t"] >= FORK
        if not s["whole"] or (s["thrust"] < 0.05 and not dead):
            continue
        bpy.context.scene.frame_set(f)
        at = exit_.matrix_world.translation.copy()
        down = -flight.axis(s["tilt"])
        rough = s["rough"]
        if at.z < 3.0 and not (flight.variant == "glitch" and rough > 0.15) and not dead:
            continue
        dark0 = 0.0
        if flight.variant == "glitch" and rough > 0.15 and rnd.random() < 0.6:
            dark0 = min(1.0, 0.35 + 0.6 * rough)
        if dead:
            dark0 = 1.0
        jx, jy = rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3)
        speed = 22.0 * s["thrust"]
        # the smoke starts where the flame ends; a rough burn's soot comes out of the flame itself
        start = -1.0 if dark0 else 5.5     # soot rolls out round the tail, above the pad cloud
        if dead:
            start = 0.4                    # out of the nozzle itself
        small = 0.7 if dark0 else 0.75

        burst = 0.25 if dark0 else 1.0     # soot puffs out of the flame, slowly; the trail streams away

        def path(age, at=at, down=down, jx=jx, jy=jy, speed=speed, start=start, burst=burst):
            out = speed * 0.18 * burst * (1 - math.exp(-age / 0.18))
            return at + down * (out + start) + wind * age + Vector((jx, jy, 0)) * (1 + age)

        size = lambda age, small=small: small + 2.4 * math.sqrt(min(age, 4.0) / 4.0) + 0.3 * age
        fade = lambda age: (min(1.0, age / 0.08)) * (0.85 - 0.45 * min(1.0, age / 3.5))
        dark = (lambda age, d=dark0: d * (1 - 0.3 * min(1.0, age / 3))) if dark0 else None
        heat = lambda age: max(0.0, 0.6 - age / 0.2)
        use = mat
        if dead:
            # a dead engine's smoke: dark, no glow, thin wisps that drift
            use, heat = (soot or mat), None
            size = lambda age: 0.45 + 0.9 * math.sqrt(min(age, 3.0) / 3.0)
            fade = lambda age, k=max(0.0, 1 - (s["t"] - FORK) / 0.8): min(1.0, age / 0.08) * (0.3 + 0.5 * k) * max(0.0, 1 - age / 3)
        puffs.emit(col, use, f"trail-{f:03d}", f, range(f, n + 1), path, size, fade, dark, heat)


# --- the failure -------------------------------------------------------------------------------

CUTS = juno1.CUTS   # tail | lower tank | upper tank | cone


def break_up(flight, root, lift, col, pcol, smoke, fire, n, fb=None, rise=0.3, blast_y=790):
    """The breakup: the rocket cut into pieces at its joints (each with the parts on it), the upper
    stages, and shards of skin; each rides with the rocket until the breakup, gets the blast's kick,
    and Bullet takes over: they tumble, fall, hit the pad and the ground, bounce and settle. Smoke
    trails from each while it falls, a fire where it lands, the fireball where it broke. Returns
    where the pieces are, frame by frame (the camera follows them). `fb`: the breakup's frame;
    `rise`: how far up the blast may throw a heavy piece (a burst on the pad throws them higher);
    `blast_y`: where it bursts, in the drawing's units."""
    fb = fb if fb is not None else int(round(BREAKUP * FPS))
    rnd = random.Random(5)
    bpy.context.view_layer.update()
    booster = bpy.data.objects["juno1-booster"]
    upper = bpy.data.objects["juno1-upper"]
    rest = root.matrix_world.copy()          # the rocket's pose while these are built
    attached = [o for o in booster.children_recursive if o.type == "MESH" and o.name.startswith("juno1-")
                and not o.hide_render]                     # (the model's: ours hidden under it)
    inv = booster.matrix_world.inverted()

    pieces = []                              # (object, mass, offset from the root)
    bounds = [-1.0] + CUTS + [100.0]
    masses = [3200, 2600, 2400, 1500]
    for i in range(len(bounds) - 1):
        lo, hi = bounds[i], bounds[i + 1]
        bm = bmesh.new()
        bm.from_mesh(booster.data)
        for zc, keep_above in ((lo, True), (hi, False)):
            if zc < 0 or zc > 50:
                continue
            geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
            res = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, zc), plane_no=(0, 0, 1),
                                         clear_inner=keep_above, clear_outer=not keep_above)
            cut = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
            # a torn edge, not a clean cut: the ring's verts pushed along the axis a little
            for e in cut:
                for v in e.verts:
                    v.co.z += rnd.uniform(-0.18, 0.18) * (1 if keep_above else -1)
            if cut:
                bmesh.ops.holes_fill(bm, edges=cut, sides=0)
        me = bpy.data.meshes.new(f"cut{i}")
        bm.to_mesh(me)
        bm.free()
        for m in booster.data.materials:
            me.materials.append(m)
        tmp = bpy.data.objects.new(f"cut{i}", me)
        col.objects.link(tmp)
        tmp.matrix_world = booster.matrix_world
        on_it = []
        for o in attached:
            corners = [inv @ o.matrix_world @ Vector(c) for c in o.bound_box]
            if lo <= sum(c.z for c in corners) / 8 < hi:
                on_it.append(o)
        obj, mid = physics.joined(f"frag{i}", [tmp] + on_it, booster.matrix_world, col)
        bpy.data.objects.remove(tmp)
        bpy.data.meshes.remove(me)
        pieces.append((obj, masses[i], Matrix.Translation(mid)))
    up_all = [o for o in upper.children_recursive if o.type == "MESH" and not o.hide_render]
    # (the model's rigged whips stay out of the join: their rest pose isn't their pose; they go with the rest)
    up_parts = [o for o in up_all if not (o.parent and o.parent.type == "ARMATURE")]
    obj, mid = physics.joined("frag-upper", up_parts, rest, col)
    pieces.append((obj, 700, Matrix.Translation(mid)))
    skin = bpy.data.materials["juno1-white"]
    for j in range(8):
        sh = physics.plate(f"shard{j}", (rnd.uniform(0.6, 1.4), rnd.uniform(0.5, 1.1)), skin, col)
        z = rnd.uniform(juno1.z(1100), juno1.z(500))
        a = rnd.uniform(0, 2 * math.pi)
        pieces.append((sh, 25, Matrix.Translation((0.9 * math.cos(a), 0.9 * math.sin(a), z))
                       @ Matrix.Rotation(a + math.pi / 2, 4, "Z")))

    # Ride with the rocket, then the kick: the blast throws each piece out from the break and
    # sets it spinning (in its last two animated frames, which Bullet reads as its velocity).
    blast = flight.matrix(fb - 1, lift) @ Vector((0, 0, juno1.z(blast_y)))
    tracks = {}
    for k, (obj, mass, off) in enumerate(pieces):
        small = mass < 100
        obj.rotation_mode = "QUATERNION"     # tumbling: no Euler wrap for the motion blur to smear
        for f in range(0, fb):
            m = flight.matrix(min(f, fb - 1), lift) @ off
            if f == fb - 1:
                out = (m.translation - blast)
                out = out.normalized() if out.length > 0.1 else Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0.3)).normalized()
                # mostly sideways: a heavy section is shoved, a shard flung
                out.z = max(-0.4, min(out.z, rise))
                out.normalize()
                kick = out * (rnd.uniform(9, 16) if small else rnd.uniform(3, 6)) + Vector(
                    (rnd.uniform(-1.5, 1.5), rnd.uniform(-1.5, 1.5), rnd.uniform(0, 1.5)))
                spin = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * (6.0 if small else 1.6)
                m = Matrix.Translation(kick / FPS) @ m
                m = Matrix.Translation(m.translation) @ (Matrix.Rotation(spin.length / FPS, 3, spin.normalized())
                                                         @ m.to_3x3()).to_4x4()
            obj.matrix_world = m
            obj.keyframe_insert("location", frame=f)
            obj.keyframe_insert("rotation_quaternion", frame=f)
        for f, hide in ((0, True), (fb - 1, True), (fb, False)):
            obj.hide_render = hide
            obj.keyframe_insert("hide_render", frame=f)
    # the rocket's own parts go at the breakup
    for o in [x for x in [booster] + attached + up_all if not x.hide_render]:     # (a hidden part stays hidden)
        for f, hide in ((fb - 1, False), (fb, True)):
            o.hide_render = hide
            o.keyframe_insert("hide_render", frame=f)

    colliders = [bpy.data.objects[c] for c in ("pad-ground", "pad-apron", "pad-slab", "pad-stand",
                                               "pad-stand-ring", "pad-deflector", "pad-mast",
                                               "LC26_Terrain", "LC26_Launcher", "LC26_Deflector")
                 if bpy.data.objects.get(c)]
    track = physics.simulate([(o, m) for o, m, _ in pieces], fb, n, colliders)

    wreck = {}
    for k, (obj, mass, _) in enumerate(pieces):
        path = [(f, track[obj.name][f].translation.copy()) for f in range(fb, n + 1)]
        for f, at in path:
            if mass >= 1000:                 # the camera follows the heavy sections
                wreck.setdefault(f, []).append(at)
        # down: slowed near the ground (the first impact)
        landed = None
        for (f0, a0), (f1, a1) in zip(path, path[1:]):
            if a1.z < 3.0 and (a1 - a0).length * FPS < 6.0 and f1 > fb + 5:
                landed = (f1, a1)
                break
        smoky = mass >= 100 or k % 3 == 0
        for f, at in path:
            if landed and f >= landed[0]:
                break
            if not smoky:
                continue
            puffs.emit(pcol, smoke, f"wake{k}-{f:03d}", f, range(f, n + 1),
                       lambda age, at=at: at + Vector((0.3, 0.1, 0.6)) * age,
                       lambda age, s=1.0 if mass >= 100 else 0.5: s * (0.75 + 1.1 * math.sqrt(min(age, 3) / 3)),
                       lambda age: min(1.0, age / 0.06) * max(0.0, 0.7 - 0.22 * age),
                       lambda age: min(0.75, 0.35 + 0.5 * age), lambda age: max(0.0, 0.7 - age * 2.5))
        if landed and mass >= 100:
            lf, lat = landed
            for j in range(0, n + 1 - lf, 3):
                f = lf + j
                puffs.emit(pcol, fire, f"fire{k}-{f:03d}", f, range(f, n + 1),
                           lambda age, at=lat: at + Vector((0.5 * age, 0.15 * age, 1.6 * age)),
                           lambda age: 0.8 + 1.4 * math.sqrt(min(age, 2) / 2),
                           lambda age: min(1.0, age / 0.08) * max(0.0, 0.9 - 0.35 * age),
                           lambda age: min(1.0, 0.3 + age * 0.8),
                           lambda age: max(0.0, 0.9 - age * 1.6))

    # the fireball: a cluster of hot puffs bursting out, cooling into dark smoke that rises
    s = flight.states[fb - 1]
    for j in range(14):
        off = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.6, 1))).normalized()
        reach = rnd.uniform(3.0, 6.5)
        delay = int(rnd.uniform(0, 3))
        puffs.emit(pcol, fire, f"blast-{j:02d}", fb + delay, range(fb + delay, n + 1),
                   lambda age, off=off, reach=reach: blast + off * reach * (1 - math.exp(-age / 0.18))
                   + Vector((0, 0, 1.2 * age)) + s["vel"] * 0.15 * min(age, 0.5),
                   lambda age, reach=reach: 1.8 + reach * 0.45 * (1 - math.exp(-age / 0.15)) + 0.5 * age,
                   lambda age: min(1.0, 0.7 + age / 0.04) * max(0.0, 1.0 - 0.22 * age),   # there at once
                   lambda age: min(0.8, age / 1.1),
                   lambda age: max(0.0, 1.0 - age / 0.9))
    return wreck


# --- rendering -------------------------------------------------------------------------------

def keycheck_dump(variant):
    """With LW_KEYCHECK set (keycheck.py), every keyed object's world transform each frame, to that file, instead of a render:
    the variants compared without rendering (puffs and flames left out); a suit's head, hands and feet (astronaut.py's rig)
    as objects named `<rig>:<bone>`."""
    import json as _json
    import os as _os
    sc = bpy.context.scene
    skip = {"puffs"}                                   # (flames kept: their visibility tells a burn apart)
    objs = [o for o in bpy.data.objects if o.type in ("MESH", "EMPTY", "CAMERA")
            and not any(c.name in skip for c in o.users_collection)]
    rigs = [o for o in bpy.data.objects if o.type == "ARMATURE" and o.name.endswith("-suit-rig")]
    bones = [(r, b) for r in rigs for b in ("Head", "hand_l", "hand_r", "foot_l", "foot_r") if b in r.pose.bones]
    out = {"frames": [], "names": [o.name for o in objs] + [f"{r.name}:{b}" for r, b in bones]}   # (the suit's pose too)
    for f in range(sc.frame_start, sc.frame_end + 1):
        sc.frame_set(f)
        row = []
        for o in objs:
            m = o.matrix_world
            row.append([round(v, 4) for v in m.translation] + [round(v, 4) for v in m.to_quaternion()]
                       + [int(o.hide_render)])
        for r, b in bones:
            m = r.matrix_world @ r.pose.bones[b].matrix
            hidden = r.hide_render or any(ch.hide_render for ch in r.children)
            row.append([round(v, 4) for v in m.translation] + [round(v, 4) for v in m.to_quaternion()] + [int(hidden)])
        out["frames"].append(row)
    with open(_os.environ["LW_KEYCHECK"], "w", encoding="utf-8") as fh:
        _json.dump(out, fh)


def unwrap_rotations():
    """Every object's Euler rotation keyed frame by frame made continuous. A clip that keys an aim each frame
    (`to_track_quat(...).to_euler()`) gets the same orientation as -180 one frame and +180 the next, or as the other of
    an Euler's two solutions; each frame looks right, but motion blur turns the object through the full spin between
    them (Pegasus's preparations, its camera aimed across -Y once its shots turned with the user's LC-37B). A key
    rewritten: one a frame after the last, its Euler more than 90 degrees off on an axis while the turn itself is under
    45 degrees; it takes the solution nearest the key before. Slow keys a spin apart (cumulative angles) are left be.
    Quaternion keys likewise: Blender hands a matrix's quaternion back with w >= 0, so an object keyed from a matrix each
    frame (vostok_flight.keyed and many more) flips sign as it turns past half a turn, and motion blur spun every spinning
    probe through a whole turn there (2026-12-07); a key on the far side of the one a frame before is negated.
    Returns the keys rewritten, by object."""
    from mathutils import Euler
    fixed = {}
    for o in bpy.data.objects:
        if o.rotation_mode == "QUATERNION":
            n = _unflip_quaternions(o)
            if n:
                fixed[o.name] = n
            continue
        if o.rotation_mode == "AXIS_ANGLE":
            continue
        rot = {fc.array_index: fc for fc in puffs._fcurves(o) if fc.data_path == "rotation_euler"}
        if sorted(rot) != [0, 1, 2]:
            continue
        keys = [rot[i].keyframe_points for i in range(3)]
        if not (len(keys[0]) == len(keys[1]) == len(keys[2])) or \
                any(abs(keys[0][j].co.x - keys[i][j].co.x) > 1e-4 for i in (1, 2) for j in range(len(keys[0]))):
            continue
        prev, prev_f, changed = None, None, False
        for j in range(len(keys[0])):
            e = Euler([keys[i][j].co.y for i in range(3)], o.rotation_mode)
            f = keys[0][j].co.x
            turn = prev.to_quaternion().rotation_difference(e.to_quaternion()).angle if prev is not None else 0.0
            turn = min(turn, 2 * math.pi - turn)                  # (a quaternion's sign: the short way round)
            if prev is not None and abs(f - prev_f - 1.0) < 1e-4 and \
                    max(abs(a - b) for a, b in zip(e, prev)) > math.pi / 2 and turn < math.radians(45):
                e = e.to_quaternion().to_euler(o.rotation_mode, prev)
                for i in range(3):
                    keys[i][j].co.y = e[i]
                changed = True
                fixed[o.name] = fixed.get(o.name, 0) + 1
            prev, prev_f = e, f
        if changed:
            for i in range(3):
                rot[i].update()                                   # (its auto handles follow the moved keys)
    return fixed


def _unflip_quaternions(o):
    """`o`'s rotation_quaternion keys, frame by frame, kept on one side (see unwrap_rotations). Returns the keys negated."""
    rot = {fc.array_index: fc for fc in puffs._fcurves(o) if fc.data_path == "rotation_quaternion"}
    if sorted(rot) != [0, 1, 2, 3]:
        return 0
    keys = [rot[i].keyframe_points for i in range(4)]
    if len({len(k) for k in keys}) != 1 or             any(abs(keys[0][j].co.x - keys[i][j].co.x) > 1e-4 for i in (1, 2, 3) for j in range(len(keys[0]))):
        return 0
    count = 0
    for j in range(1, len(keys[0])):
        if abs(keys[0][j].co.x - keys[0][j - 1].co.x - 1.0) > 1e-4:
            continue
        if sum(keys[i][j].co.y * keys[i][j - 1].co.y for i in range(4)) < 0:
            for i in range(4):
                keys[i][j].co.y = -keys[i][j].co.y
            count += 1
    if count:
        for i in range(4):
            rot[i].update()
    return count


# The orbit chain's camera stations (mercury_space.orbit_clip's shared shot, for every crewed craft): earth orbit, the
# duration levels, re-entry preparations, retrofire, trim, jettison play one after another, and on one shot each cut read
# as a stutter, the craft still, the Earth jumping (the user, 2026-12-07: make a cut read as a cut). Each clip's ending
# picks its station: (azimuth, elevation in degrees round the aim; distance factor). Neighbours in the chain differ.
STATIONS = [
    ("earth-orbit", (0.0, 0.0, 1.0)), ("suborbital-flight", (0.0, 0.0, 1.0)), ("retrofire", (0.0, 0.0, 1.0)),
    ("retrofire-hop", (0.0, 0.0, 1.0)),
    ("duration", (40.0, 10.0, 0.9)), ("duration-level-i", (40.0, 10.0, 0.9)), ("duration-level-ii", (-45.0, 6.0, 1.15)),
    ("duration-level-iii", (70.0, 18.0, 1.15)), ("duration-level-iv", (40.0, 10.0, 0.9)),
    ("duration-level-v", (-45.0, 6.0, 1.15)), ("duration-level-vi", (70.0, 18.0, 1.15)),
    ("reentry-preparations", (-22.0, 14.0, 1.0)), ("reentry-preparations-asc", (-22.0, 14.0, 1.0)),
    ("reentry-trim", (28.0, 2.0, 1.2)), ("reentry-trim-sub", (28.0, 2.0, 1.2)),
    ("retrofire-jettison", (-35.0, 10.0, 1.45)), ("deorbit-burn", (40.0, 10.0, 0.9)),
]


def restation(clip):
    """Moves a tagged orbit-chain camera (`lw_station`) to the clip's station (STATIONS, by the clip name's ending)."""
    st = next((s for end, s in sorted(STATIONS, key=lambda e: -len(e[0])) if clip.endswith(end)), None)
    cams = [o for o in bpy.data.objects if o.type == "CAMERA" and "lw_station" in o]
    if st is None or st == (0.0, 0.0, 1.0) or not cams:
        return
    az, el, dist = st
    for cam in cams:
        v = list(cam["lw_station"])
        c0, a0, drift, fps = Vector(v[0:3]), Vector(v[3:6]), Vector(v[6:9]), v[9]
        rel = c0 - a0
        r = rel.length
        yaw = math.atan2(rel.y, rel.x) + math.radians(az)
        pitch = math.asin(max(-1.0, min(1.0, rel.z / r))) + math.radians(el)
        c1 = a0 + Vector((math.cos(pitch) * math.cos(yaw), math.cos(pitch) * math.sin(yaw), math.sin(pitch))) * r * dist
        fc = [fc for fc in puffs._fcurves(cam) if fc.data_path == "location"]
        frames = sorted({int(round(k.co.x)) for c in fc for k in c.keyframe_points})
        for f in frames:
            cam.location = c1 + drift * (f / fps)
            cam.rotation_euler = (a0 - cam.location).to_track_quat("-Z", "Y").to_euler()
            cam.keyframe_insert("location", frame=f)
            cam.keyframe_insert("rotation_euler", frame=f)
        print(f"restation: {cam.name} for {clip} at {st}", flush=True)


# A countdown's last shot (the user, 2026-12-07): it was the shot the launch opens on, so the cut between them showed the
# same picture with the vents' vapour popping, a stutter. Now it turns round the rocket's axis (degrees) and moves in
# (a distance factor) from its last cut on, so the launch's opening reads as a cut; the launch keeps its shot.
RECUT = (32.0, 0.72)
RECUT_OF = {c: (-30.0, 0.88) for c in ("explorer-1-countdown", "juno2-countdown")}
RECUT_OF["n1-countdown"] = (32.0, 1.0)                                   # (105 m: moved in, its base was cut off)
RECUT_OF["ur700-countdown"] = (28.0, 1.0)
RECUT_OF.update({c: (40.0, 1.0) for c in (                                  # per clip, where the default cut off the rocket's top
    "sputnik-1-countdown", "sputnik-2-countdown", "r7-luna-countdown", "r7-luna3-countdown", "r7-molniya-countdown",
    "vostok-countdown", "voskhod-countdown", "soyuz-countdown", "lk-countdown")})
RECUT_OF.update({c: (32.0, 0.86) for c in (
    "biosatellite-countdown", "atlas-agena-countdown", "atlas-centaur-countdown", "mercury-atlas-countdown",
    "pegasus-countdown", "transtage-saturn-countdown", "tug-countdown", "apollo-lm-countdown", "gemini-lpm-saturn-countdown")})


def recut_countdown(clip):
    """A `-countdown` clip's camera from its last cut on (a jump of over a metre between neighbouring keys) turned round
    the vertical through the point of its view nearest the rocket's axis (x = y = 0) and moved toward it; aim and tilt
    kept. Returns the frame the recut shot starts on, or None."""
    if not clip.endswith("-countdown"):
        return None
    cam = bpy.context.scene.camera
    if cam is None or cam.parent is not None or cam.get("lw_recut"):
        return None
    fc = [c for c in puffs._fcurves(cam) if c.data_path in ("location", "rotation_euler")]
    frames = sorted({int(round(k.co.x)) for c in fc for k in c.keyframe_points})
    if not frames:
        return None
    sc = bpy.context.scene
    mats = {}
    for f in frames:
        sc.frame_set(f)
        mats[f] = cam.matrix_world.copy()
    start = frames[0]
    for a, b in zip(frames, frames[1:]):
        if b - a <= 2 and (mats[b].translation - mats[a].translation).length > 1.0:
            start = b
    az, dist = RECUT_OF.get(clip, RECUT)
    m = mats[start]
    c, d = m.translation, -(m.to_3x3() @ Vector((0.0, 0.0, 1.0)))
    h = d.x * d.x + d.y * d.y
    s = -(c.x * d.x + c.y * d.y) / h if h > 1e-6 else 0.0
    pivot = Vector((0.0, 0.0, (c + d * max(s, 0.0)).z))
    turn = Matrix.Translation(pivot) @ Matrix.Rotation(math.radians(az), 4, "Z") @ Matrix.Translation(-pivot)
    mode = cam.rotation_mode
    for f in [f for f in frames if f >= start]:
        m2 = turn @ mats[f]
        loc = pivot + (m2.translation - pivot) * dist
        cam.location = loc
        cam.rotation_euler = m2.to_3x3().to_euler(mode, cam.rotation_euler)
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
    cam["lw_recut"] = start
    print(f"recut_countdown: {clip} from frame {start} ({az} degrees, x{dist})", flush=True)
    return start


def render_frames(variant, first=None, last=None, samples=24, clip=CLIP):
    import os as _os
    clip = _os.environ.get("LW_CLIP_AS") or clip              # (one clip's pictures under another's name: empty_as.py)
    restation(clip)
    recut_countdown(clip)
    if _os.environ.get("LW_KEYCHECK"):
        keycheck_dump(variant)
        return
    fixed = unwrap_rotations()
    if fixed:
        print(f"unwrap_rotations: keys made continuous {fixed}", flush=True)
    if _os.environ.get("LW_WRAPCHECK"):                       # (only which keys it made continuous, nothing rendered)
        import json as _json
        with open(_os.environ["LW_WRAPCHECK"], "a", encoding="utf-8") as fh:
            fh.write(_json.dumps({"clip": clip, "variant": variant, "first": bpy.context.scene.frame_start
                                  if first is None else first, "fixed": fixed}) + "\n")
        return
    sc = bpy.context.scene
    style_tests.render_settings(samples=samples)
    sc.eevee.use_volume_custom_range = True
    sc.eevee.volumetric_start, sc.eevee.volumetric_end = VOLUME_RANGE
    # The GPU is the limit (97-99 % while rendering), mostly the volumes: tile 4 at 1920 x 1080 is
    # tile 2 at the game's 960 x 540, and with 24 samples a frame takes 0.64 s instead of 1.4 s,
    # the published frame within one level in 255 of tile 2 and 32 samples (measured on frame 110).
    sc.eevee.volumetric_tile_size = "4"
    sc.eevee.volumetric_samples = 128
    sc.render.use_motion_blur = True
    # Draft (user, 2026-12-01: the first full pass is for motion and framing): while a file DRAFT lies beside the renders,
    # frames at the published 960 x 540 (no supersampling) and 12 samples; the volumes coarser (their tile stays 4).
    # The frames' folder gets a DRAFT mark, and publish_clip.py lists the clip in draft-clips.txt for the final pass.
    draft = (FRAMES.parent / "DRAFT").exists()
    if draft:
        sc.render.resolution_percentage = 50
        sc.eevee.taa_render_samples = 12
    # Speed: the frames are throwaway, so save them barely compressed (PNG compression is CPU time
    # on Blender's one busy thread), and keep the scene's data between frames.
    sc.render.use_persistent_data = True
    out = FRAMES / f"{clip}-{variant}"
    out.mkdir(parents=True, exist_ok=True)
    if draft:
        (out / "DRAFT").write_text("rendered in draft mode\n", encoding="utf-8")
    else:
        (out / "DRAFT").unlink(missing_ok=True)
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.compression = 0
    sc.render.filepath = str(out) + "\\"
    sc.frame_start = sc.frame_start if first is None else first
    sc.frame_end = sc.frame_end if last is None else last
    if _os.environ.get("LW_FARM_SAVE"):                       # (farm_batch.py: the render farm renders the saved scene)
        farm_save(Path(_os.environ["LW_FARM_SAVE"]), out, clip, variant, draft)
        return
    bpy.ops.render.render(animation=True)


FARM_INFO = """import bpy


def _lw_farm_info(scene, *args):
    try:
        import gpu
        what = f"{gpu.platform.renderer_get()} ({gpu.platform.vendor_get()})"
    except Exception as e:
        what = f"unknown ({e})"
    print(f"LW farm: Blender {bpy.app.version_string}, GPU {what}", flush=True)
    bpy.app.handlers.render_post.remove(_lw_farm_info)


bpy.app.handlers.render_post.append(_lw_farm_info)   # (after the first frame: the GPU is up only then)
"""


def farm_save(folder, out, clip, variant, draft):
    """The scene as built, saved into `folder` for the render farm instead of rendered (farm_batch.py; the 3D README), as
    `<clip>-<variant>-<first frame>.blend`: a clip of several shots renders each from its own build, one file each. Every
    image and font packed (the repo's textures are on this PC only; the models' caches come appended, their maps packed
    already), a text block that names the worker's GPU in the task's log after the first frame, and beside the file its
    frame range, scene and frames' folder. Fails if the file would need anything the workers can't read."""
    import json as _json
    sc = bpy.context.scene
    path = folder / f"{clip}-{variant}-{sc.frame_start:04d}.blend"
    for img in bpy.data.images:
        if img.packed_file or img.source == "VIEWER" or img.source == "GENERATED" and not img.is_dirty:
            continue
        img.pack()
    for font in bpy.data.fonts:
        if font.filepath != "<builtin>" and not font.packed_file:
            font.pack()
    for sound in bpy.data.sounds:
        if not sound.packed_file:
            sound.pack()
    # What a worker must read besides the file: linked data, files not packed (volumes and caches can't be). The shared
    # drive is the same on every worker; anything else isn't. (bpy.utils.blend_paths also lists the appended data's weak
    # references to the models' caches and the default brush's asset library: bookkeeping, never read for a render.)
    linked = [f"{type(i).__name__} {i.name} from {i.library.filepath}" for i in bpy.data.user_map() if getattr(i, "library", None)]
    loose = [bpy.path.abspath(i.filepath) for coll in (bpy.data.images, bpy.data.fonts, bpy.data.sounds, bpy.data.movieclips,
                                                       bpy.data.volumes, bpy.data.cache_files) for i in coll
             if i.filepath not in ("", "<builtin>") and not getattr(i, "packed_file", None)
             and not (coll is bpy.data.images and i.source in ("VIEWER", "GENERATED"))]
    outside = linked + [q for q in loose if not q.upper().startswith("X:\\")]
    if outside:
        raise RuntimeError(f"the farm's file would need what the workers can't read: {outside[:10]}")
    info = bpy.data.texts.get("lw_farm_info.py") or bpy.data.texts.new("lw_farm_info.py")
    info.from_string(FARM_INFO)
    info.use_module = True
    path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True, copy=True, relative_remap=False)
    meta = dict(clip=clip, variant=variant, scene=sc.name, first=sc.frame_start, last=sc.frame_end, frames=str(out),
                draft=bool(draft), fps=sc.render.fps)
    path.with_suffix(".json").write_text(_json.dumps(meta, indent=1) + "\n", encoding="utf-8")
    print(f"farm: saved {path} ({path.stat().st_size / 1e6:.0f} MB), frames {sc.frame_start}-{sc.frame_end}")


def render_still(variant, t, path, samples=24):
    import os as _os
    restation(_os.environ.get("LW_CLIP_AS") or Path(path).parent.name)    # (a still's folder is its clip's name)
    recut_countdown(_os.environ.get("LW_CLIP_AS") or Path(path).parent.name)
    if _os.environ.get("LW_KEYCHECK"):
        keycheck_dump(variant)
        return
    sc = bpy.context.scene
    style_tests.render_settings(samples=samples)
    sc.eevee.use_volume_custom_range = True
    sc.eevee.volumetric_start, sc.eevee.volumetric_end = VOLUME_RANGE
    sc.eevee.volumetric_tile_size = "4"           # as the clips render
    sc.eevee.volumetric_samples = 128
    sc.render.use_motion_blur = True
    unwrap_rotations()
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
