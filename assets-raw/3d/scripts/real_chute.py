"""The clips' main parachutes as real cloth (the user, 2026-12-13: "integrate the new parachutes in all our clips that use
parachutes"): the private Realistic-Parachute project's simulation (`chute_sim.py` in the 3D models repo, read from there),
run in each clip's own scene.

`recovery.cloth_canopy` hands out one of these when `recovery.REAL_CHUTE` is on (the default; `LW_REAL_CHUTE=0` gives the
Viking shape-key canopy again). The clip code stays as it was: it places the rigging's root each frame and keys the canopy's
opening with `recovery.key_fill`. Those fills are only recorded; `recovery.preroll` (called last) turns them into the
simulation's controls and bakes the cloth, which the .blend then carries (the farm reads it from the file).

How the recorded fill drives the cloth:
- **The deployment:** the first frame with any fill. The bag leaves the riser and the lines stream out over 0.3 s, the
  pilot chute's pull on the apex lets go, then the canopy's rest shape opens and its pressure rises as far as the fill says
  (a partly filled canopy is held partly streamed, with less pressure; a streamer stays streamed with none).
- **A collapse in the air:** the fill dropping below 0.6 of the most it reached (once that passed 0.5): the pressure goes,
  the air still blows (the mid-air catch, the torn-loose main, Apollo's folding main via `collapse`).
- **A landing:** `ground(sim, t, z)` from the clip (touchdown time, the ground's world height). The ground comes up under the
  capsule as in the Realistic-Parachute land scene; at the touch the air dies, the pressure goes and a breeze lays the
  canopy down.

What's shown is the simulated mesh (lines and riser included, drawn as tubes) through geometry nodes, scaled from the
tuned 8 m radius to the clip's, at the root's place each frame. The root's tilts and squashes (the old canopy's slump
after landing) no longer apply; its location and its hiding do.
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

SIM = Path("R:/LaunchWindow/3d-models/Realistic-Parachute/scripts")
CLOTH_AT = Vector((0.0, 0.0, -1000.0))      # (invisible to cameras; 60 km down, single floats drifted the cloth)
SIM_R = 8.0                     # the radius the simulation was tuned at
SIM_R3 = 6.0                    # ... and the triple's
SPLAY = math.radians(24)        # the triple's start tilt (Realistic-Triple-Parachute)
PUSH = 40.0                     # the triple's repelling fields

CHUTES = []                     # every Chute of this scene, finalized by bake()


def _cs():
    if str(SIM) not in sys.path:
        sys.path.insert(0, str(SIM))
    import chute_sim
    return chute_sim


class Chute:
    def __init__(self, name, radius, count):
        self.name, self.radius, self.count = name, radius, count
        self.fills = {}                 # frame -> fill
        self.touch = None               # (frame, ground z)
        self.collapses = {}             # canopy index -> frame
        self.sims, self.shows = [], []
        self.root = self.follow = None
        self.scale = 1.0
        self.foot = Vector()


def _isolate(col, name, objs):
    c = bpy.data.collections.new(name)
    for o in objs:
        c.objects.link(o)
    return c


def make(col, name, radius, colors, count=1):
    """The cloth parachute: returns (root, canopy, sim) as recovery.cloth_canopy (`canopy` an empty the clip may tilt and
    scale to no effect; `sim` the first canopy's cloth object, the handle key_fill takes)."""
    import common
    cs = _cs()
    ch = Chute(name, radius, count)
    sim_r = SIM_R if count == 1 else SIM_R3
    cs.R, cs.LINES_DOWN = sim_r, 1.3 * sim_r
    ch.scale = radius / sim_r
    base = common.empty(f"{name}-simroot", col)
    base.location = CLOTH_AT
    for k in range(count):
        obj, foot_i = cs.build_chute(col, colors)
        obj.name = f"{name}-sim{k}"
        foot = obj.data.vertices[foot_i].co.copy()
        ch.foot = foot
        if count > 1:                                       # splayed about the riser's foot (Realistic-Triple-Parachute)
            az = 2 * math.pi * k / 3 + math.radians(20)
            tilt = (Matrix.Translation(foot) @ Matrix.Rotation(az, 4, "Z") @ Matrix.Rotation(SPLAY, 4, "Y")
                    @ Matrix.Rotation(-az, 4, "Z") @ Matrix.Translation(-foot))
            centre = tilt @ Vector((0.0, 0.0, 0.0))
            to_local = Matrix.Translation(-centre) @ tilt
            for kb in obj.data.shape_keys.key_blocks:
                for d in kb.data:
                    d.co = to_local @ d.co
            for v in obj.data.vertices:
                v.co = to_local @ v.co
            obj.location = centre
            obj["push_at"] = tilt @ Vector((0.0, 0.0, 0.5 * sim_r))
        obj.parent = base
        obj.visible_camera = obj.visible_shadow = False
        for a in ("visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter"):
            if hasattr(obj, a):
                setattr(obj, a, False)
        ch.sims.append(obj)
    root = common.empty(name, col)
    canopy = common.empty(f"{name}-canopy", col, root, (0, 0, 1.3 * radius))
    common.empty(f"{name}-lines", col, root)                # (the clips scale the old rigging: an empty now)
    follow = common.empty(f"{name}-follow", col)            # the root's place, not its tilts
    for k, sim in enumerate(ch.sims):
        show = bpy.data.objects.new(f"{name}-dome{k}" if k else f"{name}-dome", bpy.data.meshes.new(f"{name}-dome{k}"))
        col.objects.link(show)
        show.parent = follow
        show.matrix_parent_inverse = Matrix.Identity(4)
        show.matrix_basis = (Matrix.Scale(ch.scale, 4) @ Matrix.Translation(-ch.foot)
                             @ Matrix.Translation(sim.location))
        for m in sim.data.materials:
            show.data.materials.append(m)
        gn = show.modifiers.new("cloth-shape", "NODES")
        tree = bpy.data.node_groups.new(f"{name}-cloth-shape{k}", "GeometryNodeTree")
        tree.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
        out = tree.nodes.new("NodeGroupOutput")
        info = tree.nodes.new("GeometryNodeObjectInfo")
        info.transform_space = "ORIGINAL"
        info.inputs["Object"].default_value = sim
        tree.links.new(info.outputs["Geometry"], out.inputs[0])
        gn.node_group = tree
        ch.shows.append(show)
    ch.root, ch.follow, ch.base = root, follow, base
    ch.sims[0]["real_chute"] = len(CHUTES)
    CHUTES.append(ch)
    return root, canopy, ch.sims[0]


def of(sim):
    i = sim.get("real_chute") if sim is not None else None
    return CHUTES[i] if i is not None and i < len(CHUTES) else None


def ground(sim, t, z):
    """The capsule touches the ground (world height z) at t seconds."""
    ch = of(sim)
    if ch:
        ch.touch = (int(round(t * bpy.context.scene.render.fps)), z)


def collapse(sim, index, t):
    """Canopy `index` of a cluster loses its air at t seconds (Apollo 15's folding main)."""
    ch = of(sim)
    if ch:
        ch.collapses[index] = int(round(t * bpy.context.scene.render.fps))


def _key(st, attr, f, v):
    setattr(st, attr, v)
    st.keyframe_insert(attr, frame=f)


def _plan(ch, fps, n):
    """The recorded fills, smoothed into the cloth's controls: (first frame, frames of [(stream key, packed key, pressure,
    pull)], the air collapse's frame or None)."""
    fr = sorted(ch.fills)
    fill = [ch.fills.get(f, 0.0) for f in range(n + 1)]
    d0 = next((f for f in range(n + 1) if fill[f] > 0.02), None)
    run, gone = 0.0, None
    touch = ch.touch[0] if ch.touch else None
    for f in range(n + 1):
        run = max(run, fill[f])
        if gone is None and run > 0.5 and fill[f] < 0.6 * run and (touch is None or f < touch):
            gone = f
    return d0, fill, gone


def _finalize(ch, n):
    import common
    cs = _cs()
    sc = bpy.context.scene
    fps = sc.render.fps
    d0, fill, gone = _plan(ch, fps, n)
    first = 0
    open_from_start = d0 == 0 and fill[0] > 0.8           # (it starts from its open rest shape)
    out = int(0.3 * fps)
    col = ch.base.users_collection[0]
    # the air: from below, side gusts, and after a touch a breeze along the ground
    air = 20.0
    up = cs.wind(col, f"{ch.name}-air", 0.0, loc=tuple(CLOTH_AT + Vector((0, 0, -40.0))), noise=0.6)
    sway = cs.wind(col, f"{ch.name}-sway", 0.0, rot=(0.0, math.radians(90), 0.0),
                   loc=tuple(CLOTH_AT + Vector((-40.0, 0, 0))), noise=1.5)
    cs.key_field(up, first, air * (1.0 if open_from_start else 3.0))
    if d0 is not None and not open_from_start:
        cs.key_field(up, d0 + int(0.8 * fps), air * 1.5)
        cs.key_field(up, d0 + int(2.4 * fps), air)
    cs.key_field(sway, first, 0.0)
    for k, t in enumerate((1.0, 2.6, 4.0, 5.4, 7.0, 8.6, 10.0)):
        cs.key_field(sway, int(t * fps), (25.0, -20.0, 30.0, -15.0, 20.0, -25.0, 15.0)[k])
    extra = [up, sway]
    ground_obj = None
    if ch.touch:
        tf, gz = ch.touch
        sc.frame_set(tf)
        drop = (ch.root.matrix_world.translation.z - gz) / ch.scale       # the foot above the ground, in the sim's metres
        gsim = ch.foot.z - drop                                             # the ground's height under the sim's foot
        ground_obj = cs.ground(col, CLOTH_AT.z + gsim)
        ground_obj.parent = None
        ground_obj.location.z = CLOTH_AT.z + gsim - 7.0 * (tf - first) / fps
        ground_obj.keyframe_insert("location", frame=first)
        ground_obj.location.z = CLOTH_AT.z + gsim - 0.02
        ground_obj.keyframe_insert("location", frame=tf)
        cs._linear(ground_obj)
        ground_obj.visible_camera = ground_obj.visible_shadow = False
        ground_obj.hide_render = True
        cs.key_field(up, tf, air)
        cs.key_field(up, tf + int(0.3 * fps), 0.0)
        breeze = cs.wind(col, f"{ch.name}-breeze", 0.0, rot=(0.0, math.radians(130), 0.0),   # down and along: the
        #                      clips end 2 s after the touch, too soon for the test scene's level breeze (5 s to lay it down)
                         loc=tuple(CLOTH_AT + Vector((-60.0, 0, gsim + 2.0))), noise=0.5)
        cs.key_field(breeze, tf, 0.0)
        cs.key_field(breeze, tf + int(0.6 * fps), 24.0)
        cs.key_field(breeze, tf + int(2.5 * fps), 24.0)
        cs.key_field(breeze, tf + int(3.5 * fps), 6.0)
        cs.key_field(breeze, tf + int(5.0 * fps), 6.0)
        cs.key_field(breeze, tf + int(6.5 * fps), 0.5)
        sway.animation_data_clear()
        cs.key_field(sway, first, 0.0)
        cs.key_field(sway, int(1.0 * fps), 25.0)
        cs.key_field(sway, tf, 5.0)
        cs.key_field(sway, tf + int(0.5 * fps), 0.0)
        extra.append(breeze)
    for e in extra:
        e.parent = None
    pushes = []
    if ch.count > 1:
        for k, sim in enumerate(ch.sims):
            bpy.ops.object.effector_add(type="FORCE", location=tuple(CLOTH_AT + Vector(sim["push_at"])))
            f = bpy.context.active_object
            f.name = f"{ch.name}-push{k}"
            for c in list(f.users_collection):
                c.objects.unlink(f)
            col.objects.link(f)
            f.field.strength = PUSH
            f.field.shape = "POINT"
            f.field.falloff_type = "SPHERE"
            f.field.falloff_power = 1.0
            f.field.use_max_distance = True
            f.field.distance_max = 1.7 * SIM_R3
            pushes.append(f)
    blocked = _isolate(col, f"{ch.name}-collide", [ground_obj] if ground_obj else [])
    touch = ch.touch[0] if ch.touch else None
    for k, sim in enumerate(ch.sims):
        mod = cs.add_cloth(sim, self_collide=False)              # (on, it crumpled the canopy in the air before the touch)
        st = mod.settings
        st.effector_weights.collection = _isolate(col, f"{ch.name}-felt{k}", extra + [p for j, p in enumerate(pushes) if j != k])
        mod.collision_settings.collection = blocked
        mod.point_cache.frame_start = first
        mod.point_cache.frame_end = n
        keys = sim.data.shape_keys.key_blocks
        cs.show_lines(sim, radius=0.025 * max(1.0, 0.5 / ch.scale) ** 0.5)
        end_air = ch.collapses.get(k, gone)
        # the deployment's keys
        if d0 is None:
            _k = lambda kb, f, v: (setattr(kb, "value", v), kb.keyframe_insert("value", frame=f))
            _k(keys["packed"], first, 1.0)
            _key(st, "uniform_pressure_force", first, 0.0)
            continue
        _sk = lambda kb, f, v: (setattr(kb, "value", v), kb.keyframe_insert("value", frame=f))
        _key(st, "pin_stiffness", first, 0.0)
        if open_from_start:
            _sk(keys["packed"], first, 0.0)
            _sk(keys["stream"], first, 0.0)
            _key(st, "uniform_pressure_force", first, cs.PRESSURE)
            last_p = cs.PRESSURE
        else:
            _sk(keys["packed"], first, 1.0)
            _sk(keys["packed"], d0, 1.0)
            _sk(keys["packed"], d0 + out, 0.0)
            _sk(keys["stream"], first, 0.0)
            _sk(keys["stream"], d0, 0.0)
            _sk(keys["stream"], d0 + out, 1.0)
            _key(st, "pin_stiffness", first, 40.0)           # (the bag held on its keyed place till it opens)
            _key(st, "pin_stiffness", d0, 40.0)
            _key(st, "pin_stiffness", d0 + out, 40.0)
            _key(st, "pin_stiffness", d0 + out + int(0.2 * fps), 0.0)
            _key(st, "uniform_pressure_force", first, 0.0)
            _key(st, "uniform_pressure_force", d0 + out, 0.0)
            last_p = 0.0
        # then every few frames: the fill's share held open, the pressure behind it
        start = 0 if open_from_start else d0 + out + 2
        stop = min(x for x in (end_air, touch, n) if x is not None)
        peak = 0.0
        for f in range(start, stop + 1, 3):
            g = max(0.0, min(1.0, (fill[f] - 0.15) / 0.85))
            fresh = g > peak + 0.05 and not open_from_start
            peak = max(peak, g)
            _sk(keys["stream"], f, 1.0 - g)
            p = cs.PRESSURE * g * (1.4 if fresh else 1.0)
            _key(st, "uniform_pressure_force", f, p)
            last_p = p
        if end_air is not None and (touch is None or end_air < touch):
            _key(st, "uniform_pressure_force", end_air + int(0.4 * fps), 0.0)
            _sk(keys["stream"], end_air, keys["stream"].value)           # (the wind alone kept it open: it folds up and streams)
            _sk(keys["stream"], end_air + int(0.5 * fps), 1.0)
            _key(st, "pressure_factor", end_air, 1.0)
            _key(st, "pressure_factor", end_air + int(0.6 * fps), 0.0)
        if touch is not None:
            _key(st, "uniform_pressure_force", touch, last_p)
            _key(st, "uniform_pressure_force", touch + int(0.4 * fps), 0.0)
            _key(st, "pressure_factor", first, 1.0)
            _key(st, "pressure_factor", touch, 1.0)
            _key(st, "pressure_factor", touch + int(0.4 * fps), 0.0)
            _key(st, "air_damping", first, 1.0)
            _key(st, "air_damping", touch, 1.0)
            _key(st, "air_damping", touch + int(0.3 * fps), 0.05)
    # the shown canopies ride the root's place and take its hiding
    for f in range(first, n + 1):
        sc.frame_set(max(f, 0))
        if f < 0:
            continue
        ch.follow.location = ch.root.matrix_world.translation
        ch.follow.keyframe_insert("location", frame=f)
        for s in ch.shows:
            s.hide_render = ch.root.hide_render
            s.keyframe_insert("hide_render", frame=f)
    return first


def bake(n):
    """Every cloth parachute of the scene: keys from the recorded fills, then baked (the .blend keeps the cache)."""
    if not CHUTES:
        return False
    sc = bpy.context.scene
    first = min(_finalize(ch, n) for ch in CHUTES)
    keep = sc.frame_start, sc.frame_end
    sc.frame_start, sc.frame_end = first, n
    with bpy.context.temp_override(scene=sc):
        bpy.ops.ptcache.bake_all(bake=True)
    sc.frame_start, sc.frame_end = keep
    sc.frame_set(0)
    print("real_chute: baked", [ch.name for ch in CHUTES], "from", first, "to", n)
    CHUTES.clear()
    return True


def _bbox(objs):
    pts = [o.matrix_world @ Vector(c) for o in objs if o.type == "MESH" for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi


def swap(objs, n, name="pchute", radius=None, colors=((0.9, 0.88, 0.84), (0.9, 0.88, 0.84)), fill=None, touch=None,
         foot=None):
    """An already keyed rigid canopy (`objs`: the canopy first, then its lines; the planets' own and the models') swapped for
    the cloth (user, 2026-12-14: "also convert the planet parachutes to cloth"), then baked. The riser's foot each frame is
    `foot(f)` or the bottom middle of the objects' bounds; `radius` the canopy's (half its width, if None); `fill(f)` its
    opening (1.0, open from the start, if None); `touch` (t, ground z) a landing; the canopy's hiding follows the first
    object's. Call it after the clip has keyed everything."""
    import common
    sc = bpy.context.scene
    objs = [o for o in objs if o is not None]
    sc.frame_set(0)
    if radius is None:
        lo, hi = _bbox(objs[:1])
        radius = 0.5 * max(hi.x - lo.x, hi.y - lo.y)
    col = common.collection(f"{name}-cloth")
    root, _canopy, sim = make(col, name, radius, colors)
    ch = of(sim)
    shown = []
    for f in range(n + 1):
        sc.frame_set(f)
        if foot is not None:
            p = foot(f)
        else:
            lo, hi = _bbox(objs)
            p = Vector((0.5 * (lo.x + hi.x), 0.5 * (lo.y + hi.y), lo.z))
        root.location = p
        root.keyframe_insert("location", frame=f)
        root.hide_render = objs[0].hide_render
        root.keyframe_insert("hide_render", frame=f)
        ch.fills[f] = 1.0 if fill is None else fill(f)
    for o in objs:
        for x in [o] + list(o.children_recursive):
            if x.type == "MESH" and x not in shown:
                shown.append(x)
    for x in shown:                                   # the rigid canopy hidden for good
        import puffs
        for fc in puffs._fcurves(x):
            if fc.data_path == "hide_render":
                fc.mute = True
        x.hide_render = True
        x.hide_viewport = True
    if touch is not None:
        ground(sim, touch[0], touch[1])
    sc.frame_set(0)
    bake(n)
    return root, sim
