"""Site 81 as the user's model (Baikonur-Site-81/ in the private model repo, its render copy built by make_craft_cache.py --
site81), for the Proton's clips on the ground: site81.py hands its `build`, `swing_mast` and `COLLIDERS` here when
`MODEL` (`LW_SITE81_MODEL`, default on; it needs the Proton-K model).

The model is built in the Proton-K model's own frame: the rocket's axis through the origin, z 0 the deck's top and the six
nozzle exits (`S81_RocketMount`, where the rocket's root goes: the rocket stands at z 0), the outboard blocks on phi 0, 60,
... 300. It turns with the rocket by craft_models.PK_YAW, so its two flame trenches open along our +-Y (their mouths 22 m
out) and its service tower's track runs off along our +X, the tower parked 340 m down it.

Moving parts (each `rotation_axis_angle[0]` or `location` from the saved pose, toward its `open_deg` / `travel_m`):
- `s81-support0..5` (S81_Support_1..6): hold the outboard blocks; they fold down into their niches (76 deg) as the rocket
  rises (key_liftoff);
- `s81-dock` (S81_DockingUnit): the connections from below; it drops 3 m at the first motion;
- `s81-cover0..5`: lie open on the deck; they close over the niches (161 deg) once the supports are down;
- `s81-lid`: closes over the deflector's phi 120 face (160 deg), only once the docking unit is down and the rocket 1 m up;
- `s81-erector` (S81_Erector): its U-head raised (18 deg) by the rocket; it lowers in the countdown, in the place of
  site81.py's cable mast (swing_mast).
Bullet's colliders: the table (the deck, the deflector and the trenches) and the terrain.
"""
import math

import bpy
from mathutils import Vector

import craft_models

CACHE = craft_models.MODELS / "site81" / "site81_cache.blend"
MODEL = bool(__import__("os").environ.get("LW_SITE81_MODEL", "1")) and craft_models.PROTON_ON
ROCKET_Z = 0.0               # the rocket's root on the deck (the nozzle exits at the deck's top)
TRENCHES = (Vector((0.0, 1.0, 0.0)), Vector((0.0, -1.0, 0.0)))   # the trenches' directions in our frame (after PK_YAW)
NAMES = {"S81_Table": "s81-table", "S81_Terrain": "s81-terrain", "S81_Track": "s81-track", "S81_Tower": "s81-tower",
         "S81_Outbuildings": "s81-outbuildings", "S81_LightningMasts": "s81-lightning-masts",
         "S81_FloodTowers": "s81-flood-towers", "S81_DockingUnit": "s81-dock", "S81_Lid": "s81-lid",
         "S81_Erector": "s81-erector",
         **{f"S81_Support_{k + 1}": f"s81-support{k}" for k in range(6)},
         **{f"S81_Cover_{k + 1}": f"s81-cover{k}" for k in range(6)}}
SURR = __import__("os").environ.get("LW_STEPPE_SURR", "1") != "0"   # the steppe round it (the user's, approved 2026-12-07):
if SURR:                                                # the plants (their sources come with the scatter's node group), the
    NAMES.update({"S81_Scatter": "s81-scatter", "S81_Ground_Middle": "s81-ground-middle",   # hills and the ridge
                  "S81_Ground_Background": "s81-ground-background"})
CLIP_END = 32000.0 if SURR else 6000.0                  # (the cameras' reach: the ridge at 12-18 km)
COLLIDERS = ("s81-table", "s81-terrain")
SUPPORT_S, DOCK_S, COVER_S, LID_S = 1.2, 0.8, 1.6, 1.8     # how long each takes (seconds)


def build(col):
    """The pad (`s81-root`, turned PK_YAW), as saved: the supports holding, the covers open, the docking unit up, the lid
    open, the erector raised, the tower parked. Returns the rocket root's height (ROCKET_Z)."""
    with bpy.data.libraries.load(str(CACHE), link=False) as (src, dst):
        dst.objects = ["S81_Root"] + list(NAMES)
    root = dst.objects[0]
    root.name = "s81-root"
    col.objects.link(root)
    root.rotation_euler = (0, 0, craft_models.PK_YAW)
    for o, name in zip(dst.objects[1:], NAMES.values()):
        o.name = name
        col.objects.link(o)
        o.animation_data_clear()
        o["lw_rest_loc"] = tuple(o.location)
    er = bpy.data.objects["s81-erector"]                  # (saved stowed: up against the rocket until the countdown)
    er.rotation_axis_angle[0] = math.radians(er.get("open_deg", 0.0))
    bpy.context.view_layer.update()
    return ROCKET_Z


def _smooth(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _turn(o, u, frame):
    o.rotation_axis_angle[0] = math.radians(o.get("open_deg", 0.0)) * u
    o.keyframe_insert("rotation_axis_angle", index=0, frame=frame)


def _slide(o, u, frame):
    ax = Vector(o.get("travel_axis", (0.0, 0.0, -1.0)))
    o.location = Vector(o["lw_rest_loc"]) + ax * (o.get("travel_m", 0.0) * u)
    o.keyframe_insert("location", frame=frame)


def lower_erector(start, seconds, n, fps=30, hold=None):
    """The erector's U-head lowering from the rocket into its slot over `seconds` from `start`; `hold`: (when, how long) a
    stall part way (site81.swing_mast's)."""
    o = bpy.data.objects["s81-erector"]
    for f in range(n + 1):
        t = f / fps
        if hold is not None and t > hold[0]:
            t = max(hold[0], t - hold[1])
        u = _smooth((t - start) / seconds) if seconds > 0 else 1.0
        _turn(o, 1.0 - u, f)


def key_liftoff(rise, n, fps=30):
    """The pad's parts at lift-off, keyed over the clip's frames; `rise(f)` the rocket's height above its rest (m). From
    the first motion: the docking unit drops and the supports fold; once they're down the covers close; the lid once the
    unit is down and the rocket 1 m up. Nothing moves if it never rises."""
    first = next((f for f in range(n + 1) if rise(f) > 0.005), None)
    metre = next((f for f in range(n + 1) if rise(f) >= 1.0), None)
    t0 = first / fps if first is not None else 1e9
    t1 = max(metre / fps if metre is not None else 1e9, t0 + DOCK_S)
    for f in range(n + 1):
        t = f / fps
        for k in range(6):
            _turn(bpy.data.objects[f"s81-support{k}"], _smooth((t - t0) / SUPPORT_S), f)
            _turn(bpy.data.objects[f"s81-cover{k}"], _smooth((t - t0 - SUPPORT_S) / COVER_S), f)
        _slide(bpy.data.objects["s81-dock"], _smooth((t - t0) / DOCK_S), f)
        _turn(bpy.data.objects["s81-lid"], _smooth((t - t1) / LID_S), f)


def trench_clouds(cloud):
    """r7_fx.pit_cloud's cloud (it pours along +X from the origin) turned down the first trench, with a copy down the
    second."""
    import common
    col = cloud.users_collection[0]
    out = []
    for k, d in enumerate(TRENCHES):
        c = cloud if k == 0 else cloud.copy()
        if k:
            col.objects.link(c)
            c.name = f"{cloud.name}-2"
        h = common.empty(f"s81-trench{k}", col, None)
        h.rotation_euler = (0, 0, math.atan2(d.y, d.x))
        c.parent = h
        c.matrix_parent_inverse.identity()
        out.append(c)
    return out
