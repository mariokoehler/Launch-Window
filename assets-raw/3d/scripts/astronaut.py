"""A spacewalker in a white 1960s pressure suit (Gemini's G4C): a torso with its chest pack, a helmet with a gold visor, arms
and legs that bend a little; drawn simply *(no one in particular)*.

`build(col, parent=None, name="eva", suit=None)` returns the root at the waist, +Z up the body, +X the way it faces. `pose(name,
f, t, mode)` keys its limbs: "work" (arms reaching forward), "float" (limbs loose, swaying), "climb" (arms up).

`suit="gemini"` (2026-11-30; `LW_NO_SUITS` for the stick figure) dresses it in the user's generated, rigged Gemini suit (the 3D
README's models; the cache make_suit_cache.py builds) instead of the stick figure: the limbs' empties stay (the clips pose them as
before) and the suit's arm and leg bones aim along them (Damped Track); the root carries `visor_at` and `visor_r` for the fog.
Floating (`pose(..., "float")`), the suit treads space instead: its own swim loop (the user's library) takes over its limbs, each
walker at its own phase, blended with the aimed poses as `mix` goes (`LW_NO_SUIT_FLOAT` for the aims alone).
"""
import math
import os
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

import common

SUITS = {"gemini": Path("X:/Video/LaunchWindow/replay-3d/models/gemini-suit/gemini_suit_cache.blend"),
         "a7l": Path("X:/Video/LaunchWindow/replay-3d/models/apollo-suit/a7l_suit_cache.blend"),   # (Apollo's, 2026-12-01)
         "berkut": Path("X:/Video/LaunchWindow/replay-3d/models/berkut-suit/berkut_suit_cache.blend"),   # (2026-12-09)
         "krechet": Path("X:/Video/LaunchWindow/replay-3d/models/krechet94-suit/krechet_suit_cache.blend")}   # (2026-12-09)
SOVIET_EVA_SUIT = "berkut"           # the cosmonauts' spacewalks (voskhod_eva, lok_eva, lk_crew; the user's, 2026-12-09)
SOVIET_MOON_SUIT = "krechet"         # the cosmonauts on the Moon (lander_moon: the LK's and the LK-700's; the user's, 2026-12-09)
SUITS_ON = not os.environ.get("LW_NO_SUITS")       # (the stick figure everywhere with it set)
SUIT_HEIGHT = 1.8                    # (the stick figure's 1.77 m, feet to helmet)
FEET = 0.86                          # the suit's soles below the waist (the Moon clips stand the waist 0.85 m up: a cm of dust)
FLOAT = not os.environ.get("LW_NO_SUIT_FLOAT")   # floating, the suit treads space (its swim loop, not the stick's limbs)
DEFAULT_SUIT = None                  # the suit for a build() that names none (set by a clip whose shared builders it can't reach)
AIM = 5.0                            # the aim points this far along each limb: the suit's bones then parallel the stick's


def _limb(col, name, parent, length, r, mat, at):
    h = common.empty(name, col, parent, at)
    b = bmesh.new()
    common.beam((0, 0, 0), (0, 0, -length), r, b)
    common.mesh_object(f"{name}-seg", b, col, mat, h)
    ball = bmesh.new()
    bmesh.ops.create_uvsphere(ball, u_segments=12, v_segments=8, radius=r * 1.15)
    common.mesh_object(f"{name}-end", ball, col, mat, h).location = (0, 0, -length)
    return h


def build(col, parent=None, name="eva", suit=None):
    suit = suit or DEFAULT_SUIT
    if suit and SUITS_ON and suit in SUITS and SUITS[suit].exists():
        return _suited(col, parent, name, SUITS[suit])
    suit = common.material(f"{name}-suit", (0.88, 0.88, 0.85), roughness=0.75)
    visor = common.material(f"{name}-visor", (0.8, 0.6, 0.2), roughness=0.15, metallic=1.0)
    grey = common.material(f"{name}-grey", (0.45, 0.45, 0.45), roughness=0.5)
    root = common.empty(name, col, parent)
    torso = bmesh.new()
    bmesh.ops.create_cube(torso, size=1.0)
    for v in torso.verts:
        v.co = (v.co.x * 0.3, v.co.y * 0.45, v.co.z * 0.6 + 0.3)
    common.mesh_object(f"{name}-torso", torso, col, suit, root)
    common.mesh_object(f"{name}-pack", common.box((0.12, 0.3, 0.25), (0.2, 0, 0.35)), col, grey, root)
    head = bmesh.new()
    bmesh.ops.create_uvsphere(head, u_segments=24, v_segments=12, radius=0.19)
    common.mesh_object(f"{name}-helmet", head, col, suit, root, smooth_angle=60).location = (0, 0, 0.78)
    v = bmesh.new()
    bmesh.ops.create_uvsphere(v, u_segments=24, v_segments=12, radius=0.16)
    vo = common.mesh_object(f"{name}-visor", v, col, visor, root, smooth_angle=60)
    vo.location = (0.07, 0, 0.78)
    vo.scale = (0.7, 1, 0.8)
    for side in (1, -1):
        _limb(col, f"{name}-arm{side}", root, 0.55, 0.085, suit, (0.0, side * 0.29, 0.52))
        _limb(col, f"{name}-leg{side}", root, 0.8, 0.1, suit, (0.0, side * 0.13, 0.0))
    return root


def _suited(col, parent, name, path):
    """The suit on the stick figure's skeleton of empties (the limbs the clips pose), its bones aimed along them."""
    root = common.empty(name, col, parent)
    aims = {}
    for side in (1, -1):
        arm = common.empty(f"{name}-arm{side}", col, root, (0.0, side * 0.29, 0.52))
        aims[("arm", side)] = common.empty(f"{name}-arm{side}-aim", col, arm, (0.0, 0.0, -AIM))
        leg = common.empty(f"{name}-leg{side}", col, root, (0.0, side * 0.13, 0.0))
        aims[("leg", side)] = common.empty(f"{name}-leg{side}-aim", col, leg, (0.0, 0.0, -AIM))
    with bpy.data.libraries.load(str(path), link=False) as (src, dst):
        dst.objects = ["suit-rig", "suit-body"]
        dst.actions = [a for a in src.actions if a not in bpy.data.actions]      # (its animations, once a session)
    rig, body = dst.objects
    for o in (rig, body):
        col.objects.link(o)
    rig.name, body.name = f"{name}-suit-rig", f"{name}-suit"
    body.parent = rig
    s = SUIT_HEIGHT / rig["height"]
    turn = Matrix.Rotation(math.pi / 2, 4, "Z")              # (the suit faces -Y, the walker +X)
    pelvis = (turn @ Vector(rig["pelvis"])) * s
    rig.parent = root
    rig.matrix_parent_inverse = Matrix()
    sole = rig["floor"] * s - pelvis.z                       # (its soles where the stick's feet were: 0.915 m below the waist)
    rig.matrix_basis = Matrix.Translation(-pelvis + Vector((0.0, 0.0, -FEET - sole))) @ turn @ Matrix.Scale(s, 4)
    for side, sfx in ((1, "l"), (-1, "r")):                  # (the suit's left, +X facing -Y, is the walker's +Y)
        for bone, limb in ((f"upperarm_{sfx}", "arm"), (f"lowerarm_{sfx}", "arm"), (f"thigh_{sfx}", "leg"), (f"calf_{sfx}", "leg")):
            c = rig.pose.bones[bone].constraints.new("DAMPED_TRACK")
            c.target = aims[(limb, side)]
            c.track_axis = "TRACK_Y"
    co = [v.co for v in body.data.vertices if v.co.z > rig["head"][2] + 0.03]       # the helmet: for the visor's fog
    lo = Vector((min(c.x for c in co), min(c.y for c in co), min(c.z for c in co)))
    hi = Vector((max(c.x for c in co), max(c.y for c in co), max(c.z for c in co)))
    root["visor_at"] = tuple(rig.matrix_basis @ ((lo + hi) / 2))
    root["visor_r"] = max(hi - lo) / 2 * s
    rig["helmet"], rig["helmet_r"] = tuple((lo + hi) / 2), max(hi - lo) / 2          # (the rig's own space: its head bone's fog)
    if FLOAT:                                                # the swim loop under everything, each walker at its own phase
        a = _floating(bpy.data.actions["swim_idle_loop_fit"])
        ad = rig.animation_data or rig.animation_data_create()
        track = ad.nla_tracks.new()
        track.name = f"{name}-float"
        st = track.strips.new(track.name, -(sum(map(ord, name)) * 7 % 80), a)
        if hasattr(st, "action_slot") and st.action_slot is None and len(a.slots):
            st.action_slot = a.slots[0]
        st.repeat = 60.0
        st.use_animated_influence = True                  # (pose() keys it: the swim loop only while floating)
        st.influence = 0.0
        st.keyframe_insert("influence", frame=0)
        rig["float"] = True
    return root


def _angles(mode, w, side):
    if mode == "work":
        arm = (side * math.radians(10), math.radians(-70 - 12 * math.sin(2 * math.pi * 0.7 * w + side)), 0)
    elif mode == "climb":
        arm = (side * math.radians(15), math.radians(-150 + 10 * math.sin(2 * math.pi * 0.5 * w + side)), 0)
    else:
        arm = (side * math.radians(25 + 10 * math.sin(2 * math.pi * 0.3 * w)), math.radians(-25), 0)
    leg = (side * math.radians(6), math.radians(8 * math.sin(2 * math.pi * 0.25 * w + side)), 0)
    return arm, leg


def pose(name, f, t, mode="float", phase=0.0, toward=None, mix=0.0):
    """Keys the limbs in `mode`, blended `mix` (0 to 1) toward the mode `toward` (a pose changes over time, not in a frame)."""
    w = t + phase
    rig = bpy.data.objects.get(f"{name}-suit-rig")
    if rig is not None and rig.get("float") and not rig.get("freed"):     # floating, the swim loop's limbs; else the aims'
        free_w = float(mode == "float") if not (toward and mix > 0) else (1 - mix) * (mode == "float") + mix * (toward == "float")
        for pb in rig.pose.bones:
            for c in pb.constraints:
                c.influence = 1.0 - free_w
                c.keyframe_insert("influence", frame=f)
        st = rig.animation_data.nla_tracks[f"{name}-float"].strips[0]
        st.influence = free_w
        st.keyframe_insert("influence", frame=f)
    for side in (1, -1):
        arm = bpy.data.objects[f"{name}-arm{side}"]
        leg = bpy.data.objects[f"{name}-leg{side}"]
        a0, l0 = _angles(mode, w, side)
        if toward and mix > 0:
            a1, l1 = _angles(toward, w, side)
            a0 = tuple(x + (y - x) * mix for x, y in zip(a0, a1))
            l0 = tuple(x + (y - x) * mix for x, y in zip(l0, l1))
        arm.rotation_euler = a0
        leg.rotation_euler = l0
        arm.keyframe_insert("rotation_euler", frame=f)
        leg.keyframe_insert("rotation_euler", frame=f)

if __name__ == "__main__":
    build(common.collection("eva"))


# --- the suit's own animations (2026-11-30): the user's Action Forge library, in the cache ------------------------------------
# A clip that uses them frees the suit from the stick figure's aims (`free`) and plays actions on NLA strips (`play`); a walk
# is driven by the distance walked (`walk`), so the feet don't slide whatever the speed. With the stick figure these do nothing
# and return False (the caller keeps `pose`).

STRIDE = 0.651                       # the walk cycle's root travel, the suit's units (its 32 frames: two steps)


def suited(name="eva"):
    return bpy.data.objects.get(f"{name}-suit-rig") is not None


def free(name="eva"):
    """The suit's limbs no longer follow the stick figure's (its aims off): its actions alone pose it."""
    rig = bpy.data.objects.get(f"{name}-suit-rig")
    if rig is None:
        return False
    for pb in rig.pose.bones:
        for c in pb.constraints:
            c.influence = 0.0
    ad = rig.animation_data
    for track in [t for t in (ad.nla_tracks if ad else []) if t.name.endswith("-float")]:     # (its own actions only)
        ad.nla_tracks.remove(track)
    rig["freed"] = True
    return True


def _floating(action):
    """A copy of `action` turning the bones only (no root or pelvis travel: the walker stays where the clip puts it)."""
    name = f"{action.name}-floating"
    a = bpy.data.actions.get(name)
    if a is not None:
        return a
    a = action.copy()
    a.name = name
    for layer in a.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in [fc for fc in bag.fcurves if fc.data_path in ('pose.bones["root"].location', 'pose.bones["pelvis"].location')]:
                    bag.fcurves.remove(fc)
    return a


def _in_place(action):
    """A copy of `action` without the root bone's travel (the clips move the walker themselves)."""
    name = f"{action.name}-in-place"
    a = bpy.data.actions.get(name)
    if a is not None:
        return a
    a = action.copy()
    a.name = name
    for layer in a.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in [fc for fc in bag.fcurves if fc.data_path == 'pose.bones["root"].location']:
                    bag.fcurves.remove(fc)
    return a


def play(name, action, start, end, blend=6, speed=1.0, part=None, reverse=False):
    """Play the suit's `action` (e.g. "interact_fit") from frame `start` to `end` (a `_loop` action looped to fill it, any other
    once), blended in over `blend` frames over whatever plays before; its last pose held after; `part` = (first, last) plays
    only those of the action's frames; `reverse` plays it backwards. Returns the strip (None for the stick figure)."""
    rig = bpy.data.objects.get(f"{name}-suit-rig")
    if rig is None:
        return None
    src = bpy.data.actions[action]
    a = _in_place(src)
    ad = rig.animation_data or rig.animation_data_create()
    track = ad.nla_tracks.new()
    track.name = f"{name}-{action}-{int(start)}"
    s = track.strips.new(track.name, int(start), a)
    if hasattr(s, "action_slot") and s.action_slot is None and len(a.slots):
        s.action_slot = a.slots[0]
    if part:
        s.action_frame_end, s.action_frame_start = part[1], part[0]
    s.scale = 1.0 / speed
    length = (s.action_frame_end - s.action_frame_start) / speed
    if "_loop" in action:
        s.repeat = max(1.0, (end - start) / max(length, 1.0))
    s.blend_in = min(blend, (s.frame_end - s.frame_start) / 2)
    s.extrapolation = "HOLD_FORWARD"
    s.blend_type = "REPLACE"
    s.use_reverse = reverse
    return s


def climb_drop(name="eva", action="climb_down_fit"):
    """How far (m) the climb's loop takes the walker down (its four careful seconds); 0 for the stick figure."""
    rig = bpy.data.objects.get(f"{name}-suit-rig")
    if rig is None or action not in bpy.data.actions:
        return 0.0
    return bpy.data.actions[action]["drop_hips"] * rig["pelvis"][2] * rig.matrix_basis.to_scale().z


def climb(name, start, end, heights, blend=4, up=False, action="climb_down_fit"):
    """The ladder climb (the user's Mixamo download, 2026-12-10) from frame `start` to `end`, facing the ladder (the walker's
    +X), its phase set each frame by the height climbed so far (`heights[f]`, metres, for f in start..end): the caller moves
    the walker down (or up, `up`: the loop played backwards) by that, so hands and feet stay on the rungs whatever the pace.
    """
    rig = bpy.data.objects.get(f"{name}-suit-rig")
    if rig is None:
        return None
    s = play(name, action, start, end, blend=blend)
    span = s.action_frame_end - s.action_frame_start
    per_m = span / climb_drop(name, action)
    loops = int(max(heights[f] for f in range(int(start), int(end) + 1)) * per_m / span) + 2
    s.repeat = loops                                      # (its loops, as many as the height takes)
    s.use_animated_time = True
    s.use_animated_time_cyclic = True
    for f in range(int(start), int(end) + 1):
        d = heights[f] * per_m
        s.strip_time = s.action_frame_start + (span * loops - d if up else d)
        s.keyframe_insert("strip_time", frame=f)
    return s


def walk(name, start, end, distances, blend=4, action="walk_loop_fit", phase=0.0):
    """The walk cycle from frame `start` to `end`, its phase set each frame by the distance walked so far (`distances[f]`,
    metres, for f in start..end): a step per ~0.59 m at 1.8 m tall, whatever the pace. `action`: "walk_carry_loop_fit" walks
    with both hands in front (carrying), the same stride; the user's Mixamo walks (2026-12-11: "walk_slow_loop_fit",
    "walk_briefcase_loop_fit", a hand at its side as if with a briefcase) their own stride. `phase`: where in its loop (0
    to 1) it is at distance 0."""
    rig = bpy.data.objects.get(f"{name}-suit-rig")
    if rig is None:
        return None
    s = play(name, action, start, end, blend=blend)
    span = s.action_frame_end - s.action_frame_start
    per_m = span / stride(name, action)
    if phase:
        distances = {f: d + phase * stride(name, action) for f, d in distances.items()}
    s.use_animated_time = True
    s.use_animated_time_cyclic = True
    for f in range(int(start), int(end) + 1):
        s.strip_time = s.action_frame_start + distances[f] * per_m
        s.keyframe_insert("strip_time", frame=f)
    return s


def stride(name, action="walk_loop_fit"):
    """How far (m) one loop of the walk `action` takes the walker."""
    rig = bpy.data.objects[f"{name}-suit-rig"]
    a = bpy.data.actions[action]
    if "stride_hips" in a:                                # (the Mixamo walks': their hips' heights)
        return a["stride_hips"] * rig["pelvis"][2] * rig.matrix_basis.to_scale().z
    return STRIDE * rig.matrix_basis.to_scale().x


def pace(name, action):
    """The walk `action`'s own speed (m a frame): the user's Mixamo walks are slow (Overdrive at its lowest), for the Moon."""
    a = bpy.data.actions[action]
    return stride(name, action) / (a.frame_range[1] - a.frame_range[0])


def _travel(name, action):
    """How far (m) a walk that starts or stops has gone at each of its frames, and the frames it moves in (a little either
    side: its standing still before or after left out)."""
    rig = bpy.data.objects[f"{name}-suit-rig"]
    d = [x * rig["pelvis"][2] * rig.matrix_basis.to_scale().z for x in bpy.data.actions[action]["travel_hips"]]
    moving = [i for i in range(1, len(d)) if abs(d[i] - d[i - 1]) > 0.002]
    return d, (max(0, moving[0] - 10), min(len(d) - 1, moving[-1] + 10))


def stroll(name, start, end, begin="walk_start_fit", loop="walk_slow_loop_fit", stop="walk_stop_fit", blend=8):
    """The user's slow Mixamo walk (2026-12-11) from frame `start` to `end` at its own pace: `begin` (its first steps from
    standing, if given) from `start`, then `loop`, then `stop` (its last steps, if given) ending, standing, at `end`.
    Returns {f: metres walked} for start..end, for the caller to move the walker by (the feet then hold the ground)."""
    walked = {}
    f, gone = int(start), 0.0
    if begin:
        d, (a, b) = _travel(name, begin)
        play(name, begin, f, f + b - a, blend=0, part=(a, b))
        for i in range(a, b + 1):
            walked[f + i - a] = d[i] - d[a]
        f, gone = f + b - a, d[b] - d[a]
    tail = []
    if stop:
        d, (a, b) = _travel(name, stop)
        tail = [d[i] - d[a] for i in range(a, b + 1)]
    f2 = int(end) - (len(tail) - 1 if tail else 0)
    v = pace(name, loop)
    loop_at = {}
    for g in range(f, max(f, f2) + 1):
        loop_at[g] = (g - f) * v
        walked[g] = gone + loop_at[g]
    if f2 > f:                                            # (ending its loops where the stop's first steps go on)
        whole = stride(name, loop)
        phase = (-loop_at[f2] / whole) % 1.0
        walk(name, f, f2, loop_at, blend=blend if begin else 0, action=loop, phase=phase)
    if tail:
        d, (a, b) = _travel(name, stop)
        play(name, stop, f2, int(end), blend=blend, part=(a, b))
        base = walked[f2]
        for i, x in enumerate(tail):
            walked[f2 + i] = base + x
    return walked


def holding(name, start, end, action="walk_briefcase_loop_fit", side="r", blend=6):
    """Over whatever it plays, one arm (`side`) carried as in `action` (the briefcase walk's: steady at its side, the flag in
    its hand) from `start` to `end`, eased in and out. Returns the strip (None for the stick figure)."""
    rig = bpy.data.objects.get(f"{name}-suit-rig")
    if rig is None:
        return None
    arm = {b.name for b in rig.data.bones if b.name.endswith(f"_{side}")
           and not b.name.startswith(("thigh", "calf", "foot", "ball"))}
    src = bpy.data.actions[action]
    key = f"{action}-{side}-arm"
    a = bpy.data.actions.get(key)
    if a is None:
        a = src.copy()
        a.name = key
        for layer in a.layers:
            for st in layer.strips:
                for bag in st.channelbags:
                    for fc in [fc for fc in bag.fcurves
                               if not (fc.data_path.startswith('pose.bones["') and fc.data_path.split('"')[1] in arm)]:
                        bag.fcurves.remove(fc)
    ad = rig.animation_data or rig.animation_data_create()
    track = ad.nla_tracks.new()
    track.name = f"{name}-{key}-{int(start)}"
    s = track.strips.new(track.name, int(start), a)
    if hasattr(s, "action_slot") and s.action_slot is None and len(a.slots):
        s.action_slot = a.slots[0]
    s.repeat = max(1.0, (end - start) / max(s.action_frame_end - s.action_frame_start, 1.0))
    s.blend_in = s.blend_out = min(blend, (s.frame_end - s.frame_start) / 2)
    s.extrapolation = "NOTHING"
    s.blend_type = "REPLACE"
    return s
