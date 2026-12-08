"""The Cape's surroundings as the user's model (Cape-Canaveral-Surroundings/ in the private model repo, approved
2026-12-08): the lawn, scrub, tree wall, marsh, sea and 1960s skyline round each Cape pad, one variant per pad
(collection `CC_<pad>`, root `CC<nn>_Root`; Wallops LA-3A's `CC_WI3`, `CCWI3_Root`), for the clips that build the user's pad models (`lc12_model`,
`lc17_model`, ...). `add(pad, pad_root, grade)` appends the pad's variant and cuts the pad's own far ground, which
would otherwise cover it.

The variants are built in each pad model's own frame (the model's grade at their z 0; LC-39A's ground 12.8 m below
its hardstand): the root is parented to the pad's root `grade` below it, unturned, so it follows the pad wherever and
however turned a clip puts it (CAPE_INTERFACE's turns, LC-39A's 90 and LC-41's -90, are the pads' own turns in the
clips, which the parenting carries). Everything ends inside 5.9 km (the clips' camera clip_end of 6 km is enough). No lights or world: the clean look
lights it; its haze is the `CC_Haze` group at the end of its materials.

The cache is a copy of the model's .blend (its scatter instances plant sources outside the root, which
make_craft_cache.py's pruning would drop) with every node-built shell baked to a plain mesh (refresh()), plus each pad's
ground edge (`cape_rr.json`: the variant's per-degree
radius, from the model's own geo.pad_view): `blender -b --python cape_surroundings.py` refreshes both.
`LW_CAPE_SURR=0` leaves the pads as they were (for a before/after).
"""
import json
import math
import os
import shutil
import sys
from pathlib import Path

import bpy

SOURCE = Path(r"R:\LaunchWindow\3d-models\Cape-Canaveral-Surroundings")
CACHE = Path(r"X:\Video\LaunchWindow\replay-3d\models\cape\cape_cache.blend")
RR = CACHE.with_name("cape_rr.json")
MODEL = os.environ.get("LW_CAPE_SURR", "1") != "0"
PLANTS = os.environ.get("LW_CAPE_PLANTS", "1") != "0"     # the plant instances (0 for a memory test)
# the pads' ground objects past whose edge the variant takes over (the model's cape_cut.CUT): only these are cut
CUT = {"LC12": ["LC12_Terrain"], "LC17": ["LC17_Terrain", "LC17_Ditch"], "LC19": ["LC19_Ground"],
       "LC26": ["LC26_Terrain"], "LC37": ["LC37_Terrain"], "LC39": ["LC39_Terrain"], "LC41": ["LC41_Terrain"],
       "WI3": ["LA3A_Terrain"]}
FINE = {"WI3": dict(fine=1.5, band=True)}      # Wallops' edge at r 100 shows from the nose camera: cut finer, at the edge only
CLIP_Z = {"LC39": -12.8}                       # the variant's ground against the pad's grade (CAPE_INTERFACE clip_z)


def _rr_at(rr, x, y):
    n = len(rr)
    return rr[int(round((math.atan2(y, x) % (2 * math.pi)) / (2 * math.pi) * n)) % n]


def tag(pad):
    """The variant's name stem: `CC12` for LC12, `CCWI3` for WI3 (the model's spec.tag)."""
    return "CC" + (pad[2:] if pad.startswith("LC") else pad)


def _cut(o, rr, margin=2.0, fine=4.0, band=False):
    """The model's cape_cut.cut_ground: subdivide the ground's big faces near the edge (band: only those near the edge
    itself), then drop every face past it."""
    import bmesh
    ml = o.matrix_basis.copy()                  # the object's frame in the pad root's
    if o.parent is not None:
        ml = o.matrix_parent_inverse @ ml
    bm = bmesh.new()
    bm.from_mesh(o.data)
    rmax = max(rr) + 60.0
    for _ in range(12):
        edges = []
        for e in bm.edges:
            a, b = ml @ e.verts[0].co, ml @ e.verts[1].co
            if (a - b).length <= fine:
                continue
            m = (a + b) * 0.5
            if min(math.hypot(a.x, a.y), math.hypot(b.x, b.y), math.hypot(m.x, m.y)) - (a - b).length * 0.5 < rmax:
                if band and max(math.hypot(a.x, a.y), math.hypot(b.x, b.y)) + (a - b).length * 0.5 < min(rr) - 10.0:
                    continue
                edges.append(e)
        if not edges:
            break
        bmesh.ops.subdivide_edges(bm, edges=edges, cuts=1, use_grid_fill=True)
    kill = [f for f in bm.faces
            if math.hypot(*(ml @ f.calc_center_median()).xy) > _rr_at(rr, *(ml @ f.calc_center_median()).xy) + margin]
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()
    return len(kill)


def add(pad, pad_root, grade):
    """Appends `CC_<pad>` under `pad_root` (its grade `grade` below the root) and cuts the pad's far ground.
    Returns the variant's root, or None when switched off."""
    if not MODEL:
        return None
    rr = json.loads(RR.read_text())[pad]
    for o in pad_root.children_recursive:
        if o.type == "MESH" and o.name.split(".")[0] in CUT[pad] and o.parent is pad_root:
            print(f"cape_surroundings: cut {_cut(o, rr, **FINE.get(pad, {}))} faces of {o.name}")
    with bpy.data.libraries.load(str(CACHE), link=False) as (src, dst):
        dst.collections = [f"CC_{pad}"]
    coll = dst.collections[0]
    bpy.context.scene.collection.children.link(coll)
    root = bpy.data.objects[f"{tag(pad)}_Root"]
    root.parent = pad_root
    root.matrix_parent_inverse.identity()
    root.location = (0.0, 0.0, CLIP_Z.get(pad, 0.0) - grade)
    root.rotation_euler = (0.0, 0.0, 0.0)
    if not PLANTS:
        show_plants(pad, False)
    bpy.context.view_layer.update()
    return root


def show_plants(pad, on):
    """The variant's plant instances (`CC<nn>_Plants`: the scrub's bushes, the wall's trees, the palms) on or off, the
    costly part on the GPU; the scrub's and the wall's shells still read as scrub and wall from 300 m out."""
    o = bpy.data.objects.get(f"{tag(pad)}_Plants")
    if o is not None:
        o.hide_render = not on
        o.hide_viewport = not on


LIVE = ("_Plants", "_Rim")          # kept as geometry nodes: the plant instances (cheap) and the rim (reads the camera)


def refresh():
    """Copies the model's .blend to the cache, bakes every variant's node-built shells (ground, scrub, wall, water,
    far canopy, sea, skyline) into plain meshes, and writes each pad's ground edge beside it. The farm renders a clip
    frame by frame, each a fresh render that evaluated every node tree again (about 27 s a frame on LC-12's variant,
    2026-12-08); baked, only the plants and the rim evaluate."""
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(SOURCE / "blender" / "Cape-Canaveral-Surroundings.blend", CACHE)
    sys.path.insert(0, str(SOURCE / "scripts"))
    import geo
    RR.write_text(json.dumps({pad: [float(r) for r in geo.pad_view(pad).site_rr] for pad in CUT}))
    bpy.ops.wm.open_mainfile(filepath=str(CACHE))
    for coll in [bpy.data.collections[f"CC_{pad}"] for pad in CUT]:     # (only what's in the scene evaluates)
        if coll.name not in bpy.context.scene.collection.children:
            bpy.context.scene.collection.children.link(coll)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    baked = 0
    for o in list(bpy.data.objects):
        if not o.name.startswith("CC") or o.type != "MESH" or o.name.endswith(LIVE):
            continue
        if not any(m.type == "NODES" for m in o.modifiers):
            continue
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        old = o.data
        o.modifiers.clear()
        o.data = me
        if old.users == 0:
            bpy.data.meshes.remove(old)
        baked += 1
    bpy.ops.wm.save_mainfile(filepath=str(CACHE), compress=True)
    print("refreshed", CACHE, f"({baked} shells baked) and", RR)


if __name__ == "__main__":
    refresh()
