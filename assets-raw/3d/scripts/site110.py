"""Baikonur's Site 110, pad 110 left (the N1's), for the N1's clips: the user's model, built for the Space Race Collection
(render copy by make_craft_cache.py -- site110). The model's frame is n1.py's: the rocket's axis at the origin, z 0 the inner
engines' exits, the deck 2.2 m above it, the turning service tower on +Y. (shots/n1.md)

`tower(turn, fronts)`: the service tower turned `turn` degrees about its pivot (0 at the rocket, 146 away from it, as from
57 minutes before lift-off) and its pavilions' floors folded up (`fronts` 1: they must be up before it turns)."""
import math

import bpy
from mathutils import Vector

import craft_models

CACHE = craft_models.MODELS / "site110" / "site110_cache.blend"
CLIP_END = 32000.0
AWAY = 146.0
DECK = 2.2
TRENCHES = (270.0, 30.0, 150.0)                # the three flame trenches' directions (degrees from +X)
COLLIDERS = ("S110_Deck", "S110_Ground")


def build(col):
    with bpy.data.libraries.load(str(CACHE), link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n.startswith("S110_")]
    for o in dst.objects:
        col.objects.link(o)
    bpy.context.view_layer.update()


def _turn(o, deg, frame=None):
    o.rotation_axis_angle[0] = math.radians(deg)
    if frame is not None:
        o.keyframe_insert("rotation_axis_angle", index=0, frame=frame)


def tower(turn=AWAY, fronts=1.0, frame=None):
    _turn(bpy.data.objects["S110_Tower"], turn, frame)
    if frame in (None, 0):
        for o in bpy.data.objects:
            if o.name.startswith("S110_PavilionFront_"):
                _turn(o, 90.0 * fronts)
        _turn(bpy.data.objects["S110_Derrick"], 88.0 if fronts else 0.0)


def clouds(cloud):
    """A pad cloud that pours along +X, turned down each of the three trenches (copies share its mesh and material)."""
    import common
    col = cloud.users_collection[0]
    out = []
    for k, a in enumerate(TRENCHES):
        c = cloud if k == 0 else cloud.copy()
        if k:
            col.objects.link(c)
        h = common.empty(f"s110-trench{k}", col, None)
        h.rotation_euler = (0, 0, math.radians(a))
        c.parent = h
        c.matrix_parent_inverse.identity()
        out.append(c)
    return out
