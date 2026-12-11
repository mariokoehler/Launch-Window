"""Builds the cached spacesuit astronaut.py loads (once; the clips' parallel renders must not race to make it): the user's
rigged, animated Gemini suit (models/gemini-suit/ on the NAS, see the 3D README) imported, the tool's stray `Icosphere` dropped,
its playing action and NLA tracks cleared to the rest pose (the 18 actions kept, with fake users, for later), the mesh decimated
under its armature (weights kept, checked), the textures packed; saved beside the GLB.

    blender -b --factory-startup --python assets-raw/3d/scripts/make_suit_cache.py [-- [gemini|a7l] [<ratio>]]

`a7l`: the user's rigged Apollo A7L (2026-12-01; models/apollo-suit/): the same 71-bone skeleton (rigged "mitten + thumb",
the fingers moving together) and mostly the same animations. The one its file lacks that the clips play (`interact_fit`,
the flag's push) comes from the Gemini suit's file.
`berkut`: the user's rigged Berkut (2026-12-09; models/berkut-suit/), the cosmonauts' spacewalk suit: the same skeleton, its
file carrying only `idle_loop_fit`, so every other action comes from the Gemini suit's file.
`krechet`: the user's rigged Krechet-94 (2026-12-09; models/krechet94-suit/), the cosmonauts' lunar suit: the same again.
Every suit also gets the user's Mixamo downloads (`MIXAMO_ACTIONS`: the salute, the climb, the slow walks), retargeted
(`retarget_mixamo`, 2026-12-10).
"""
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

MODELS = Path(r"X:\Video\LaunchWindow\replay-3d\models")
GEMINI = MODELS / "gemini-suit" / "Gemini_Space_Suit_Rigged_18_Animations.glb"
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SUIT = argv.pop(0) if argv and not argv[0][0].isdigit() else "gemini"
SRC, OUT, RATIO = {
    "gemini": (GEMINI, MODELS / "gemini-suit" / "gemini_suit_cache.blend", 0.2),
    "a7l": (MODELS / "apollo-suit" / "Apollo_A7L_space_suit_rigged_w_animations.glb",
            MODELS / "apollo-suit" / "a7l_suit_cache.blend", 0.5),     # (286,000 faces: about the Gemini cache's 140,000)
    "berkut": (MODELS / "berkut-suit" / "Berkut_Space_Suit.glb",
               MODELS / "berkut-suit" / "berkut_suit_cache.blend", 0.5),  # (281,000 faces)
    "krechet": (MODELS / "krechet94-suit" / "Krechet-94-Suit.glb",
                MODELS / "krechet94-suit" / "krechet_suit_cache.blend", 0.5),  # (287,000 faces)
}[SUIT]
RATIO = float(argv[0]) if argv else RATIO
BORROW = {"a7l": ["interact_fit"], "berkut": "all", "krechet": "all"}.get(SUIT, [])   # (animations the clips play that this suit's file lacks)
MIXAMO = Path(r"X:\Video\LaunchWindow\replay-3d\animations")     # (the user's Mixamo downloads, FBX without skin)
MIXAMO_ACTIONS = {"Salute.fbx": ("salute_fit", None),
                  "Climbing Down Wall.fbx": ("climb_down_fit", "climb"),     # (name, travel: astronaut.climb)
                  "Walk With Briefcase.fbx": ("walk_briefcase_loop_fit", "walk"),  # (astronaut.walk, astronaut.stroll:
                  "Start Walking.fbx": ("walk_start_fit", "walk"),                # the user's, 2026-12-11, Mixamo's
                  "Standard Walk Loop.fbx": ("walk_slow_loop_fit", "walk"),       # Overdrive at its lowest: slow, for
                  "Stop Walking.fbx": ("walk_stop_fit", "walk")}                  # the Moon)
MIXAMO_BONES = {"pelvis": "Hips", "spine_01": "Spine", "spine_02": "Spine1", "spine_03": "Spine2", "neck_01": "Neck", "Head": "Head"}
for _s, _S in (("r", "Right"), ("l", "Left")):
    MIXAMO_BONES.update({f"clavicle_{_s}": f"{_S}Shoulder", f"upperarm_{_s}": f"{_S}Arm", f"lowerarm_{_s}": f"{_S}ForeArm",
                         f"hand_{_s}": f"{_S}Hand", f"thigh_{_s}": f"{_S}UpLeg", f"calf_{_s}": f"{_S}Leg", f"foot_{_s}": f"{_S}Foot",
                         f"ball_{_s}": f"{_S}ToeBase"})
    for _f, _F in (("thumb", "Thumb"), ("index", "Index"), ("middle", "Middle"), ("ring", "Ring"), ("pinky", "Pinky")):
        for _k in (1, 2, 3):
            MIXAMO_BONES[f"{_f}_0{_k}_{_s}"] = f"{_S}Hand{_F}{_k}"


CONTACTS = {"climb": (("hand_l", "LeftHand"), ("hand_r", "RightHand"), ("ball_l", "LeftToeBase"), ("ball_r", "RightToeBase")),
            "walk": (("foot_l", "LeftFoot"), ("foot_r", "RightFoot"), ("ball_l", "LeftToeBase"), ("ball_r", "RightToeBase"))}
HOLD = 0.004                         # a hand or foot moving less than this a frame (m, Mixamo's) holds on


def retarget_mixamo(rig, fbx, name, travel=None):
    """A Mixamo animation (the user's downloads, 2026-12-10: `Salute.fbx`) onto the suit's skeleton as the action `name`, from
    frame 0: the same bones under other names. Mixamo's rest is a T-pose and the suit's an A-pose, so each bone first turns to
    point the way Mixamo's points at rest (else its turns, copied, lower the arms twice), then follows Mixamo's bone's turns.
    Turns only: the walker stays where the clip puts it. `travel` "climb" (a loop that travels, the climb: 2026-12-10): the
    hips' path too, moved so the hands and feet that hold on (still in Mixamo's) stay put, less its steady part (the loop's
    drop, from its first frame to its last, the same pose lower); the drop goes on the action as `drop_hips` (in the suit's
    hips' heights) for the clip to move the walker by. "walk" (2026-12-11): the same with the feet alone; a loop's steady
    part forward goes on it as `stride_hips`, a walk that starts or stops loses all its travel forward, which goes on it
    frame by frame as `travel_hips` (the clip moves the walker by it: astronaut.stroll)."""
    keep, acts = set(bpy.data.objects), set(bpy.data.actions)
    bpy.ops.import_scene.fbx(filepath=str(fbx))
    mix = next(o for o in set(bpy.data.objects) - keep if o.type == "ARMATURE")
    f0, f1 = (int(x) for x in mix.animation_data.action.frame_range)
    order = [b.name for b in rig.data.bones if b.name in MIXAMO_BONES]          # (parents first)

    def rest(ob, b):
        return (ob.matrix_world @ ob.data.bones[b].matrix_local).to_quaternion()

    def along(ob, b):
        bone = ob.data.bones[b]
        return (ob.matrix_world.to_3x3() @ (bone.tail_local - bone.head_local)).normalized()

    fix = {n: rest(mix, "mixamorig:" + MIXAMO_BONES[n]).inverted()
           @ along(rig, n).rotation_difference(along(mix, "mixamorig:" + MIXAMO_BONES[n])) @ rest(rig, n) for n in order}
    ad = rig.animation_data or rig.animation_data_create()
    ad.action = None
    sc = bpy.context.scene
    hips = "mixamorig:Hips"
    k = (rig.matrix_world @ rig.data.bones["pelvis"].head_local).z / (mix.matrix_world @ mix.data.bones[hips].head_local).z
    to_rig = rig.matrix_world.inverted().to_3x3()
    near, held, sway = {}, {}, {}
    for f in range(f0, f1 + 1):
        sc.frame_set(f)
        for n in order:
            pb = rig.pose.bones[n]
            q = (mix.matrix_world @ mix.pose.bones["mixamorig:" + MIXAMO_BONES[n]].matrix).to_quaternion() @ fix[n]
            q = rig.matrix_world.inverted().to_quaternion() @ q
            at = rig.data.bones[n].head_local if n == "pelvis" else pb.matrix.to_translation()
            pb.matrix = Matrix.Translation(at) @ q.to_matrix().to_4x4()
            bpy.context.view_layer.update()
            pb.keyframe_insert("rotation_quaternion", frame=f - f0)
        if travel:                                        # (where the hands and feet are, the hips held still; and Mixamo's)
            near[f] = [rig.pose.bones[c].head.copy() for c, _ in CONTACTS[travel]]
            held[f] = [mix.matrix_world @ mix.pose.bones["mixamorig:" + m].head for _, m in CONTACTS[travel]]
            sway[f] = mix.matrix_world @ mix.pose.bones[hips].head
    act = ad.action
    act.name, act.use_fake_user = name, True
    if travel:                                            # the hips moved so the hands and feet that hold stay put (Mixamo's
        at = {f0: Vector()}                               # hips scaled leave them sliding: the suit's torso and limbs aren't
        for f in range(f0 + 1, f1 + 1):                   # in its proportions), Mixamo's own path scaled while none hold
            still = [i for i in range(len(CONTACTS[travel])) if (held[f][i] - held[f - 1][i]).length < HOLD]
            if still:
                at[f] = at[f - 1] - sum((near[f][i] - near[f - 1][i] for i in still), Vector()) / len(still)
            else:
                at[f] = at[f - 1] + to_rig @ ((sway[f] - sway[f - 1]) * k)
        loop = at[f1] - at[f0]                            # (a loop's travel: the clip's; the rest the hips' own sway)
        hip = rig.data.bones["pelvis"].head_local.z
        ahead = Vector((loop.x, loop.y, 0.0)).normalized()
        once = travel == "walk" and "_loop" not in name   # (a start or a stop: all its travel forward the clip's)
        for f in range(f0, f1 + 1):
            sc.frame_set(f)
            pb = rig.pose.bones["pelvis"]
            off = at[f] - ahead * (at[f] - at[f0]).dot(ahead) if once else at[f] - loop * (f - f0) / (f1 - f0)
            pb.matrix = Matrix.Translation(rig.data.bones["pelvis"].head_local + off) @ pb.matrix.to_3x3().to_4x4()
            bpy.context.view_layer.update()
            pb.keyframe_insert("location", frame=f - f0)
        if travel == "climb":
            act["drop_hips"] = -loop.z / hip
        elif once:
            act["travel_hips"] = [(at[f] - at[f0]).dot(ahead) / hip for f in range(f0, f1 + 1)]
        else:
            act["stride_hips"] = Vector((loop.x, loop.y)).length / hip
    ad.action = None
    for o in set(bpy.data.objects) - keep:
        bpy.data.objects.remove(o, do_unlink=True)
    for a in set(bpy.data.actions) - acts - {act}:
        bpy.data.actions.remove(a)
    for pb in rig.pose.bones:
        pb.rotation_quaternion = (1, 0, 0, 0)
        pb.location = (0, 0, 0)
    bpy.context.view_layer.update()
    print(f"retargeted {fbx.name} as {name}: {f1 - f0 + 1} frames, {len(order)} bones"
          + (f", drop {act['drop_hips']:.3f} hips' heights a loop" if "drop_hips" in act else "")
          + (f", stride {act['stride_hips']:.3f} hips' heights a loop" if "stride_hips" in act else "")
          + (f", travel {act['travel_hips'][-1]:.3f} hips' heights" if "travel_hips" in act else ""))


for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.import_scene.gltf(filepath=str(SRC))
if BORROW:                                              # (the same bone names, so the Gemini suit's actions drive it)
    keep, have = set(bpy.data.objects), {a.name for a in bpy.data.actions}
    before = set(bpy.data.actions)
    bpy.ops.import_scene.gltf(filepath=str(GEMINI))
    for a in set(bpy.data.actions) - before:
        base = a.name.rsplit(".", 1)[0] if a.name[-4:-3] == "." else a.name
        if (BORROW == "all" or base in BORROW) and base not in have:
            a.name = base
            have.add(base)
        else:
            bpy.data.actions.remove(a)
    for o in set(bpy.data.objects) - keep:
        bpy.data.objects.remove(o, do_unlink=True)
    for coll in (bpy.data.meshes, bpy.data.armatures, bpy.data.materials, bpy.data.images):   # (its body, textures: not packed)
        for d in [d for d in coll if d.users == 0]:
            coll.remove(d)
ico = bpy.data.objects.get("Icosphere")
if ico is not None:
    bpy.data.objects.remove(ico, do_unlink=True)
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
body = next(o for o in bpy.data.objects if o.type == "MESH")
rig.name, body.name = "suit-rig", "suit-body"

ad = rig.animation_data
for a in bpy.data.actions:
    a.use_fake_user = True
if ad is not None:
    ad.action = None
    for t in list(ad.nla_tracks):
        ad.nla_tracks.remove(t)
for pb in rig.pose.bones:
    pb.location = (0, 0, 0)
    pb.rotation_mode = "QUATERNION"
    pb.rotation_quaternion = (1, 0, 0, 0)
    pb.scale = (1, 1, 1)
bpy.context.view_layer.update()
for fbx, (act, travel) in MIXAMO_ACTIONS.items():
    retarget_mixamo(rig, MIXAMO / fbx, act, travel)

before = len(body.data.polygons)
dec = body.modifiers.new("decimate", "DECIMATE")
dec.ratio = RATIO
bpy.context.view_layer.objects.active = body
body.select_set(True)
while body.modifiers[0] != dec:
    bpy.ops.object.modifier_move_up(modifier=dec.name)
bpy.ops.object.modifier_apply(modifier=dec.name)
me = body.data
unweighted = sum(1 for v in me.vertices if not any(e.weight > 0.01 for e in v.groups))
print(f"decimated {before} -> {len(me.polygons)} faces; unweighted vertices: {unweighted}; modifiers: {[m.type for m in body.modifiers]}")

pts = [body.matrix_world @ Vector(c) for c in body.bound_box]
zmin, zmax = min(p.z for p in pts), max(p.z for p in pts)
pelvis = rig.matrix_world @ rig.data.bones["pelvis"].head_local
head = rig.matrix_world @ rig.data.bones["Head"].head_local
rig["height"] = zmax - zmin                                  # (astronaut.py scales and places by these)
rig["floor"] = zmin
rig["pelvis"] = tuple(pelvis)
rig["head"] = tuple(head)
print("height %.3f floor %.3f pelvis %s head %s" % (zmax - zmin, zmin, tuple(round(x, 3) for x in pelvis), tuple(round(x, 3) for x in head)))
print("actions:", sorted(a.name for a in bpy.data.actions))
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(OUT), compress=True)
print("saved", OUT)
