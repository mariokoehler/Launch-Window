"""The Atlas LV-3 with the Agena B (1961-64: Rangers 1-5, Mariner 2's family): the Atlas a "stage and a
half", its thin stainless balloon tanks 3.05 m across, tapering forward to the Agena's adapter; at its
foot the booster section (two booster engines in their nacelles, dropped in flight) round the
sustainer, with a vernier on each side; the Agena B (1.52 m across, about 7.6 m) and the spacecraft's
shroud on top (Wikipedia's SM-65 Atlas, Atlas-Agena, Agena; Encyclopedia Astronautica's Atlas Agena B).
About 31 m with Ranger's shroud *(check the shroud's length)*. Atlas: kerosene and liquid oxygen, the
oxygen tank above, so its upper part frosts; the Agena storable (no frost).

`build(col)` returns the root at the sustainer's exit. Children: `atlas-core` (the tanks, sustainer and
verniers), `atlas-boosters` (the booster section, dropped at staging), `atlas-agena` (with its
engine), the shroud's halves `atlas-shroud-a/-b` (on the Agena), and the payload's mount
`atlas-payload` (an empty at the Agena's top, inside the shroud).

`KIND` (`LW_ATLAS`, set by a clip script) "centaur" builds the Atlas-Centaur instead (1966-: the Surveyors):
the Atlas straight to its top (no taper), the Centaur on it, 3.05 m across like the Atlas and about 9.1 m
long, two RL10 engines, hydrogen and oxygen under white insulation panels; a bulbous fairing over the
spacecraft; about 38 m *(check the fairing's shape)*. Its names are the Agena's (`atlas-agena` the Centaur,
`atlas-shroud-a/-b` the fairing), so the Atlas-Agena's clips work it as they are.
"""
import math
import os

import bmesh
import bpy

import common
import r7

R = 1.525
TANK = (2.2, 16.2)           # the cylinder; above it the taper to the adapter
TAPER_TOP = 19.6
ADAPTER = (19.6, 21.0)
AGENA = (21.0, 28.4)
AGENA_R = 0.76
SHROUD = (27.6, 32.4)
LOX = (10.5, 19.4)           # the oxygen tank: the upper part, frosting
NACELLE_AT = 1.45
CG = 9.0
VENT = (0.9, 19.1)           # the oxygen boil-off valve: (radius, height)
KIND = os.environ.get("LW_ATLAS", "agena")
if KIND == "centaur":
    TANK = (2.2, 21.0)
    TAPER_TOP = 21.0
    ADAPTER = (21.0, 22.0)
    AGENA = (22.0, 31.1)
    AGENA_R = R
    SHROUD = (30.8, 38.0)
    LOX = (10.5, 20.8)
    CG = 10.5
    VENT = (R, 30.4)         # the Centaur's hydrogen vent near its top


def _materials():
    steel = r7._painted("atlas-steel", (0.72, 0.73, 0.74), frost=LOX)
    b = next(n for n in steel.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Metallic"].default_value = 0.75
    b.inputs["Roughness"].default_value = 0.32
    return dict(steel=steel,
                skirt=r7._painted("atlas-skirt", (0.66, 0.67, 0.68), frost=None),
                white=r7._painted("atlas-white", (0.85, 0.85, 0.83), frost=None),
                black=common.material("atlas-black", (0.03, 0.03, 0.035), roughness=0.5),
                metal=common.material("atlas-metal", (0.5, 0.5, 0.48), roughness=0.35, metallic=0.8),
                nozzle=common.material("atlas-nozzle", (0.07, 0.06, 0.05), roughness=0.4, metallic=0.9))


def build(col, name="atlas", shroud_r=None):
    """`shroud_r`: a wider shroud for a wider payload (Lunar Orbiter's), its cylinder that radius."""
    m = _materials()
    root = common.empty(name, col)
    core = common.empty(f"{name}-core", col, root)
    prof = [(0.0, 1.3), (1.1, 1.3), (R, 1.9), (R, TANK[1]), (1.25, 17.8), (0.95, 19.0), (0.78, TAPER_TOP), (0.0, TAPER_TOP)] \
        if KIND != "centaur" else [(0.0, 1.3), (1.1, 1.3), (R, 1.9), (R, TAPER_TOP), (0.0, TAPER_TOP)]
    common.mesh_object(f"{name}-core-body", common.lathe(prof, 96), col, m["steel"], core, smooth_angle=30)
    common.mesh_object(f"{name}-adapter", common.lathe([(0.0, ADAPTER[0]), (0.8 if KIND != "centaur" else R, ADAPTER[0]),
                                                        (AGENA_R + 0.02, ADAPTER[1]), (0.0, ADAPTER[1])], 64), col, m["white"], core,
                       smooth_angle=30)
    for zb in (TANK[0] + 0.2, 10.4):      # the tank's seams: the bulkhead between kerosene and oxygen
        common.mesh_object(f"{name}-core-seam{zb}", common.lathe([(R + 0.006, zb), (R + 0.006, zb + 0.08)], 96), col, m["metal"],
                           core, smooth_angle=30)
    s = common.mesh_object(f"{name}-sustainer", r7._chamber(0.58, 1.5), col, m["nozzle"], core, smooth_angle=50)
    s.location = (0, 0, 0.0)
    for k, a in enumerate((math.radians(90), math.radians(270))):
        v = common.mesh_object(f"{name}-vernier{k}", r7._chamber(0.13, 0.42), col, m["nozzle"], core, smooth_angle=50)
        v.location = (R * 0.98 * math.cos(a), R * 0.98 * math.sin(a), 2.9)
        v.rotation_euler = (math.radians(-12) * math.sin(a) * -1, 0, 0)
    # the booster section: a skirt round the tank's foot with the two nacelles flaring out along X
    bst = common.empty(f"{name}-boosters", col, root)
    common.mesh_object(f"{name}-boosters-skirt", common.lathe([(R + 0.01, 0.9), (R + 0.06, 1.2), (R + 0.03, 3.6), (R + 0.01, 4.0)], 96),
                       col, m["skirt"], bst, smooth_angle=30)
    for k, side in enumerate((1, -1)):
        nac = common.empty(f"{name}-boosters-nacelle{k}", col, bst, (side * NACELLE_AT, 0.0, 0.0))
        body = common.lathe([(0.0, 0.6), (0.78, 0.6), (0.82, 1.4), (0.74, 3.2), (0.45, 4.6), (0.0, 5.2)], 48)
        for v in body.verts:
            v.co.y *= 0.82
        common.mesh_object(f"{name}-boosters-pod{k}", body, col, m["skirt"], nac, smooth_angle=35)
        e = common.mesh_object(f"{name}-booster{k}", r7._chamber(0.56, 1.3), col, m["nozzle"], nac, smooth_angle=50)
        e.location = (side * 0.12, 0.0, -0.55)
    # the Agena B, its engine inside the adapter's top; the shroud over the spacecraft
    ag = common.empty(f"{name}-agena", col, root)
    common.mesh_object(f"{name}-agena-body", common.lathe([(0.0, AGENA[0]), (AGENA_R, AGENA[0]), (AGENA_R, AGENA[1]), (0.0, AGENA[1])], 64),
                       col, m["white"], ag, smooth_angle=30)
    common.mesh_object(f"{name}-agena-aft", common.lathe([(AGENA_R + 0.006, AGENA[0]), (AGENA_R + 0.006, AGENA[0] + 1.6)], 64), col,
                       m["black"], ag, smooth_angle=30)
    e = common.mesh_object(f"{name}-agena-chamber", r7._chamber(0.42, 1.2), col, m["nozzle"], ag, smooth_angle=50)
    e.location = (0, 0, AGENA[0] - 1.1)
    if KIND == "centaur":                           # two RL10s side by side
        e.location = (0.55, 0, AGENA[0] - 0.9)
        e2 = common.mesh_object(f"{name}-agena-chamber2", r7._chamber(0.42, 1.2), col, m["nozzle"], ag, smooth_angle=50)
        e2.location = (-0.55, 0, AGENA[0] - 0.9)
    common.empty(f"{name}-payload", col, ag, (0, 0, AGENA[1]))
    sr = shroud_r or AGENA_R + 0.03
    prof = [(0.0, SHROUD[0]), (AGENA_R + 0.03, SHROUD[0]), (sr, SHROUD[0] + (0.3 if sr > AGENA_R + 0.05 else 0.0)),
            (sr, SHROUD[1] - 2.6), (min(0.62, sr), SHROUD[1] - 1.2), (0.3, SHROUD[1] - 0.3), (0.0, SHROUD[1])]
    if KIND == "centaur":                           # bulbous over Surveyor, an ogive nose
        sr = shroud_r or 1.65
        prof = [(0.0, SHROUD[0]), (R + 0.03, SHROUD[0]), (sr, SHROUD[0] + 0.6), (sr, SHROUD[1] - 3.6), (1.35, SHROUD[1] - 2.2),
                (0.85, SHROUD[1] - 1.0), (0.35, SHROUD[1] - 0.25), (0.0, SHROUD[1])]
    for side, half in ((1, "a"), (-1, "b")):
        bm = common.lathe(prof, 64)
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, 0), plane_no=(side, 0, 0), clear_inner=True)
        common.mesh_object(f"{name}-shroud-{half}", bm, col, m["white"], ag, smooth_angle=35)
    return root


def lox_levels():
    return [(bpy.data.materials["atlas-steel"].node_tree.nodes["frost_level"].outputs[0], LOX)]


def engine_exits(name="atlas"):
    """(sustainer, boosters, verniers) chamber objects."""
    return (bpy.data.objects[f"{name}-sustainer"], [bpy.data.objects[f"{name}-booster{k}"] for k in range(2)],
            [bpy.data.objects[f"{name}-vernier{k}"] for k in range(2)])


if __name__ == "__main__":
    build(common.collection("atlas"))
