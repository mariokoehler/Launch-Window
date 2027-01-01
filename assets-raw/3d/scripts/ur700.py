"""The UR-700 with its launch table for the LK-700's Moon flights: the user's model (Launch-Window-3d `UR-700/`, a render copy
by make_craft_cache.py -- ur700). Never built: the three-stage version of its 1968 design. The model's frame: z 0 the nine
RD-270s' exits, metres, the rocket's axis at the origin; on Site 110 its root stands on the pad's root. (shots/ur700.md)

`build(col, ...)` returns `UR7_Root` with the parts named in `only` (all by default). The model's own names stay: the three
booster pairs `UR7_S1_A/B/C` (phi 270, 30, 150), `UR7_S2`, `UR7_S3` with `UR7_HeadAdapter`, the Moon stages `UR7_BlockII` and
`UR7_BlockI_1..3`, the head `UR7_Fairing_A/B/C` and `UR7_SAS`, the exits `UR7_Exit_*`. `payload`: the LK-700 (lk700.py's,
`lk7`) on Block II's seat, folded. `table`: the launch table, a tree of its own that stays on the ground.
`path(name, s)`: where a part is on its way off (`s` 0 on its joint, 1 the end of the travel the model was checked along)."""
import math

import bpy
from mathutils import Matrix, Vector

import common
import craft_models
import exhaust

ROCKET = craft_models.MODELS / "ur-700" / "ur700_cache.blend"
TOP = 76.31
CG = 27.0                          # fuelled, just off the pad
Z2, Z3, Z_HEAD, Z_BLOCKS, Z_SEAT = 6.2, 34.117, 53.673, 55.85, 60.75       # (stage II's and III's joints, the head's, the Moon stages')
PAIRS = {"A": (270.0, (3, 4)), "B": (30.0, (5, 6)), "C": (150.0, (1, 2))}   # its azimuth, its engines
HEAD = ("UR7_Fairing_A", "UR7_Fairing_B", "UR7_Fairing_C", "UR7_SAS")
MOON = ("UR7_BlockII", "UR7_BlockI_1", "UR7_BlockI_2", "UR7_BlockI_3")
STAGE1 = ("UR7_S1_A", "UR7_S1_B", "UR7_S1_C")
# A break-up's pieces: each pair; the core; everything above it as one (the head's parts sit inside each other)
GROUPS = tuple((f"pair{k}", (f"UR7_S1_{k}",) + tuple(f"UR7_RD270_I_{e}" for e in es), 9000) for k, (_, es) in PAIRS.items()) + (
    ("core", ("UR7_S2", "UR7_RD270_II"), 7000), ("top", ("UR7_S3", "UR7_RD254", "UR7_HeadAdapter", "UR7_Block", "UR7_Fairing", "UR7_SAS"), 6000))


def build(col, only=None, payload=False, table=False):
    with bpy.data.libraries.load(str(ROCKET), link=False) as (src, dst):
        dst.objects = list(src.objects)
    obs = [o for o in dst.objects if o is not None]
    root = next(o for o in obs if o.name == "UR7_Root")
    keep = set(obs)
    if only is not None:
        keep = {root}
        for o in obs:
            if o.name in only:
                keep |= {o} | set(o.children_recursive)
    if not table:
        keep -= {o for o in obs if o.name.startswith("UR7_Table")}
    for o in obs:
        if o in keep:
            col.objects.link(o)
    for o in [o for o in obs if o not in keep]:
        bpy.data.objects.remove(o)
    bpy.context.view_layer.update()
    if payload:
        import lk700
        seat = common.empty("ur7-payload", col, bpy.data.objects["UR7_LK700_Seat"])     # (craft_models.lk700_model: folded, on its adapter)
        seat.rotation_euler = (0, 0, -craft_models.LK7M_YAW)                              # (the model's own clocking, as its fit was checked)
        bpy.context.view_layer.update()
        lk700.build(col, seat, name="lk7")
        bpy.context.view_layer.update()
    return root


def exits(kind):
    """`I` (six), `II`, `III`, `BlockI` (three each), `SAS_Main` (four)."""
    return sorted((o for o in bpy.data.objects if o.name.startswith(f"UR7_Exit_{kind}_")), key=lambda o: o.name)


def path(name, s):
    """A matrix to put before the part's own, in the rocket's frame: straight out first, then away while tipping (the
    model's travel_* properties); past `s` 1 it goes on the same way."""
    o = bpy.data.objects[name]
    d, length = Vector(o["travel_dir"]), o["travel_m"]
    first = o.get("travel_straight_first_m", 0.0)
    hor = Vector((d.x, d.y, 0.0))
    if first <= 0.0 or hor.length < 1e-6:
        return Matrix.Translation(d * length * s)
    hor.normalize()
    f = 0.25                                            # (the share of `s` the straight first stretch takes)
    if s <= f:
        return Matrix.Translation(hor * first * s / f)
    k = (s - f) / (1 - f)
    piv = Vector(o["rest_loc"])
    turn = Matrix.Rotation(math.radians(o.get("travel_tilt_deg", 0.0)) * k, 4, Vector(o.get("travel_tilt_axis", (0, 0, 1))))
    return Matrix.Translation(hor * first + (d * length - hor * first) * k) @ Matrix.Translation(piv) @ turn @ Matrix.Translation(-piv)


PALE = ((1.0, 0.80, 0.50), (1.0, 0.66, 0.34), (0.95, 0.52, 0.26))


def flame(parent, col, nozzle_r, length, name):
    """The Proton clips' flame (exhaust.flame), paler and more see-through: UDMH and nitrogen tetroxide burn without soot."""
    e = common.empty(f"{name}-at", col, parent, (0, 0, 0))
    for o, strength, alpha in zip(exhaust.flame(e, col, nozzle_r=nozzle_r, length=length, name=name), (2.4, 5.0), (0.42, 0.7)):
        nt = o.data.materials[0].node_tree
        for nd in nt.nodes:
            if nd.type == "VALTORGB":
                els = nd.color_ramp.elements
                for i, el in enumerate(els):
                    el.color = (*PALE[min(2, i if len(els) > 2 else i)], 1)
            elif nd.type == "EMISSION":
                nd.inputs["Strength"].default_value = strength
            elif nd.type == "MAP_RANGE" and nd.interpolation_type == "SMOOTHSTEP":
                nd.inputs["To Min"].default_value = alpha
    return e


def key_flame(e, f, k, width=1.0):
    e.scale = (width, width, max(k, 0.001))
    e.keyframe_insert("scale", frame=f)
    for c in e.children:
        c.hide_render = k < 0.01
        c.keyframe_insert("hide_render", frame=f)


def swing(engine, deg, frame):
    """An engine turned about its hinge (it swings along the rocket's side, at most 8 degrees)."""
    o = bpy.data.objects[engine]
    o.rotation_axis_angle[0] = math.radians(deg)
    o.keyframe_insert("rotation_axis_angle", index=0, frame=frame)
