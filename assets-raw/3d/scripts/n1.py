"""The N1 with its L3 head (vehicle 7L, 1972) for the Soviet Moon flights' pad and climb clips: the user's models, built for
the Space Race Collection (render copies by make_craft_cache.py -- n1 and n1head). The model's frame: z 0 the exit plane of
the six inner engines, plane I (the service tower) along +Y, metres. (shots/n1.md)

`build(col)` returns `N1_Root` with the three stages and the head's fairing and escape tower under it; what rides inside the
fairing isn't loaded (no clip opens it). The model's own names stay: `N1_BlockA`, `N1_BlockB`, `N1_BlockV` (+ `_Skirt_1..3`),
`L3_Fairing_*`, `L3_HeadShroud`, and the exit empties `N1_Exit_A_01..30`, `N1_Exit_B_1..8`. `N1_LaunchRing` is unparented:
it stays on the pad.
"""
import bpy

import craft_models

ROCKET = craft_models.MODELS / "n1" / "n1_cache.blend"
HEAD = craft_models.MODELS / "n1" / "n1_head_cache.blend"
HEAD_Z = 62.06                     # the head's seat on Block V
TOP = HEAD_Z + 43.24
CG = 38.0                          # fuelled, just off the pad
HEAD_PARTS = ("L3_Fairing_Cyl_1", "L3_Fairing_Cyl_2", "L3_Fairing_Cone_1", "L3_Fairing_Cone_2", "L3_HeadShroud", "L3_EscapeTower")
GROUPS = (("a", ("N1_BlockA", "N1_Roll"), 9000), ("b", ("N1_BlockB",), 6000), ("top", ("N1_BlockV", "L3_"), 5500))     # (Block V's dome sits inside the head: as two pieces they'd shove each other apart)


def _load(path, want):
    with bpy.data.libraries.load(str(path), link=False) as (src, dst):
        dst.objects = [n for n in src.objects if want(n)]
    return list(dst.objects)


def build(col, ring=True):
    parts = _load(ROCKET, lambda n: n.startswith("N1_"))
    for o in parts:
        if o.name == "N1_LaunchRing" and not ring:
            continue
        col.objects.link(o)
    root = bpy.data.objects["N1_Root"]
    bpy.context.view_layer.update()
    lr = bpy.data.objects.get("N1_LaunchRing")
    if lr:
        if ring:
            m = lr.matrix_world.copy()
            lr.parent = None
            lr.matrix_world = m
        else:
            bpy.data.objects.remove(lr)
    for o in _load(HEAD, lambda n: n in HEAD_PARTS or n == "L3_Root" or n.startswith("L3_Exit_Escape_Main_")):
        col.objects.link(o)
    head = bpy.data.objects["L3_Root"]
    head.parent = root
    head.matrix_parent_inverse.identity()
    head.location = (0, 0, HEAD_Z)
    bpy.context.view_layer.update()
    return root


def exits(stage="A"):
    return sorted((o for o in bpy.data.objects if o.name.startswith(f"N1_Exit_{stage}_")), key=lambda o: o.name)
