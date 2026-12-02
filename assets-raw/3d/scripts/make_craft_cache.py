"""Builds the render copies of the user's own craft models (the private Launch-Window-3d repo, R:\\LaunchWindow\\3d-models;
see the 3D README) that craft_models.py loads: the source .blend opened read-only (never saved back), only the model's
objects kept (no studio cameras, lights or world), its textures halved where they are 4K or more and packed, saved on
the NAS beside the suit caches. The source commit is stored on the root (`source_commit`), so a clip's model is the
version the user called ready.

    blender -b --factory-startup --python assets-raw/3d/scripts/make_craft_cache.py -- titan|lc19

- `titan`: the Titan II GLV + Gemini (Titan-II-Gemini/). The adapter (one mesh in the source) is split at the
  equipment/retro joint (titan_spec.AD_RING_Z = 28.47 m), since the clips drop the equipment section before the
  retrofire and the retro section after it.
- `lc19`: Launch Complex 19 (Launch-Complex-19/), the pad the Gemini-Titans flew from.
"""
import subprocess
import sys
from pathlib import Path

import bmesh
import bpy

SRC = Path(r"R:\LaunchWindow\3d-models")
OUT = Path(r"O:\Video\LaunchWindow\replay-3d\models")
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
WHICH = argv[0] if argv else "titan"
SOURCE, CACHE, ROOT = {
    "titan": (SRC / "Titan-II-Gemini" / "blender" / "TitanII_Gemini.blend", OUT / "titan-gemini" / "titan_gemini_cache.blend",
              "TitanII_Gemini_Root"),
    "lc19": (SRC / "Launch-Complex-19" / "blender" / "LaunchComplex19.blend", OUT / "lc19" / "lc19_cache.blend", "LC19_Root"),
}[WHICH]
AD_RING_Z = 28.47            # (titan_spec.py) the equipment / retrograde section joint
MAX_SIDE = 4096              # (textures at 4K or more are halved: 960 x 540 drafts, 1920 x 1080 finals)

commit = subprocess.run(["git", "-C", str(SRC), "log", "-1", "--format=%h", "--", SOURCE.parent.parent.name],
                        capture_output=True, text=True).stdout.strip()
dirty = subprocess.run(["git", "-C", str(SRC), "status", "--short", "--", SOURCE.parent.parent.name],
                       capture_output=True, text=True).stdout.strip()
if dirty:
    print("WARNING: uncommitted changes in the source:\n" + dirty)

bpy.ops.wm.open_mainfile(filepath=str(SOURCE))
root = bpy.data.objects[ROOT]
keep = {root} | set(root.children_recursive)
for o in [o for o in bpy.data.objects if o not in keep]:
    bpy.data.objects.remove(o, do_unlink=True)
for o in keep:
    o.animation_data_clear()

if WHICH == "titan":                                 # the adapter in two: faces above the joint go to the retro section
    sm = bpy.data.objects["Gemini_ServiceModule"]
    z_local = AD_RING_Z - sm.matrix_world.translation.z
    bm = bmesh.new()
    bm.from_mesh(sm.data)
    upper = bmesh.new()
    upper.from_mesh(sm.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z > z_local], context="FACES")
    bmesh.ops.delete(upper, geom=[f for f in upper.faces if f.calc_center_median().z <= z_local], context="FACES")
    retro_me = sm.data.copy()
    upper.to_mesh(retro_me)
    bm.to_mesh(sm.data)
    bm.free()
    upper.free()
    retro = sm.copy()
    retro.data = retro_me
    for c in sm.users_collection:
        c.objects.link(retro)
    sm.name, retro.name = "Gemini_Equipment", "Gemini_Retro"
    print("adapter split at z %.2f: equipment %d faces, retro %d" % (AD_RING_Z, len(sm.data.polygons), len(retro_me.polygons)))

for im in bpy.data.images:
    if im.source != "FILE" or not im.size[0]:
        continue
    w, h = im.size
    if max(w, h) >= MAX_SIDE:
        im.scale(w // 2, h // 2)
        print("halved", im.name, (w, h), "->", tuple(im.size))
for o in keep:
    print(o.name, o.type, len(o.data.polygons) if o.type == "MESH" else "")
root["source_commit"] = commit + ("+dirty" if dirty else "")
CACHE.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.file.pack_all()
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=str(CACHE), compress=True, relative_remap=False)
print("saved", CACHE, "from", commit)
