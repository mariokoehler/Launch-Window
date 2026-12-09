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
"""
import sys
from pathlib import Path

import bpy
from mathutils import Vector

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
