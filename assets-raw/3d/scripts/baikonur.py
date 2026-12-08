"""Gagarin's Start (Site 1 at Baikonur) as the user's model (Baikonur-Launch-Complex/ in the private model repo, its render
copy built by make_craft_cache.py -- baikonur), for every R-7 clip on the ground: site1.py hands its `build`, `trusses`,
`masts`, `swing_trusses`, `lower_masts` and `COLLIDERS` here when `craft_models.BAIKONUR_ON` (`LW_BAIKONUR`, default on).

The model's frame is site1's: the rocket's axis at the origin, the deck's top at z = 0, the flame pit opening towards +X,
the rails coming from -X. It was built round the R-7 model (craft_models.R7): the rocket's datum (the engines' exits) sits
2.20 m below the deck, the packet turned 225 degrees about its axis (r7.PACKET_YAW), so the strap-ons stand on the
diagonals, between the four support arms, and the core's umbilical plate faces the cable mast on +X.

Moving parts (each turns about its own hinge, `rotation_axis_angle[0]`, 0 = as built):
- `bk-arm0..3` (LC_Arm_1..4): the support arms, on the diagonals; open to `open_deg` (58) as the rocket rises (they must
  be 1 degree open by 0.4 m of rise; swung fully open within its first metre or two, they clear it).
- `bk-mast0/1` (LC_Gantry_N/_S): the two service gantries, lowered to `open_deg` (90) in the countdown.
- `bk-cable-mast` (LC_CableMast): leans back to `open_deg` (45) at lift-off, once the gantries are down.
Bullet's colliders: the deck (its pit included) and the terrain (+-2.5 km).
"""
import math
import os

import bpy

import craft_models

ROCKET_Z = -2.20                 # the rocket's datum below the deck (LC_RocketMount)
YAW = math.radians(225.0)        # the packet's turn on the mount (LC_RocketMount's)
PARTS = {"LC_Deck": "bk-deck", "LC_Terrain": "bk-terrain", "LC_Rail": "bk-rail", "LC_LightningMasts": "bk-lightning-masts",
         "LC_FloodTowers": "bk-flood-towers", "LC_Buildings": "bk-buildings", "LC_Arm_1": "bk-arm0", "LC_Arm_2": "bk-arm1",
         "LC_Arm_3": "bk-arm2", "LC_Arm_4": "bk-arm3", "LC_Gantry_N": "bk-mast0", "LC_Gantry_S": "bk-mast1",
         "LC_CableMast": "bk-cable-mast"}
SURR = os.environ.get("LW_STEPPE_SURR", "1") != "0"     # the steppe round it (the user's, approved 2026-12-07): the plants to
if SURR:                                                # 400 m (their sources come with the scatter's node group), the hills
    PARTS.update({"LC_Scatter": "bk-scatter", "LC_Ground_Middle": "bk-ground-middle",   # and the ridge to 31 km
                  "LC_Ground_Background": "bk-ground-background"})
CLIP_END = 32000.0 if SURR else 6000.0                  # (the cameras' reach: the ridge at 12-31 km)
COLLIDERS = ("bk-deck", "bk-terrain")
MAST_TO = 78.0                   # (site1's masts' lowered angle: a `to` of 78 is "all the way" here)


def build(col):
    with bpy.data.libraries.load(str(craft_models.BAIKONUR), link=False) as (src, dst):
        dst.objects = ["LC_Root"] + list(PARTS)
    root = dst.objects[0]
    root.name = "bk-root"
    col.objects.link(root)
    for o, name in zip(dst.objects[1:], PARTS.values()):
        o.name = name
        col.objects.link(o)
        o.animation_data_clear()
        if o.rotation_mode == "AXIS_ANGLE":
            o.rotation_axis_angle[0] = 0.0
    bpy.context.view_layer.update()
    return ROCKET_Z


def trusses():
    return [bpy.data.objects[f"bk-arm{k}"] for k in range(4)]


def masts():
    return [bpy.data.objects[f"bk-mast{k}"] for k in range(2)]


def _open(o):
    return math.radians(o.get("open_deg", 60.0))


def swing_trusses(arms, start, frames, fps=30, release=None):
    """site1.swing_trusses: the arms held until `start` (seconds), then open over `frames` seconds, fast off the rocket;
    the cable mast leans back with them."""
    f0 = int(round(start * fps))
    steps = max(2, int(frames * fps))
    parts = list(arms)
    cable = bpy.data.objects.get("bk-cable-mast")
    if cable is not None:
        parts.append(cable)
    for p in parts:
        full = _open(p)
        for f in (0, f0):
            p.rotation_axis_angle[0] = 0.0
            p.keyframe_insert("rotation_axis_angle", index=0, frame=f)
        for i in range(1, steps + 1):
            u = i / steps
            p.rotation_axis_angle[0] = full * (1 - (1 - u) ** 2.2)
            p.keyframe_insert("rotation_axis_angle", index=0, frame=f0 + i)


def lower_masts(gantries, start, frames, fps=30, to=MAST_TO, hold=None, n=None):
    """site1.lower_masts: the gantries lowered from `start` over `frames` seconds (`to` as site1's, 78 being all the
    way), `hold` a pause part-way, keyed every frame up to `n`."""
    def share(t):
        if hold is not None and t > hold[0]:
            t = max(hold[0], t - hold[1])
        u = max(0.0, min(1.0, (t - start) / frames))
        return (to / MAST_TO) * (u * u * (3 - 2 * u))
    last = n if n is not None else int(round((start + frames + (hold[1] if hold else 0)) * fps)) + 1
    for p in gantries:
        full = _open(p)
        for f in range(last + 1):
            p.rotation_axis_angle[0] = full * share(f / fps)
            p.keyframe_insert("rotation_axis_angle", index=0, frame=f)


def set_masts(gantries, to=MAST_TO):
    """The gantries held at `to` (site1's degrees) for the whole clip."""
    for p in gantries:
        p.rotation_axis_angle[0] = _open(p) * to / MAST_TO
