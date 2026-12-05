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

"titan" builds the Titan IIIE-Centaur instead (1974-77: Helios, Viking, Voyager): the Titan core (two stages, 3.05 m
across, storable propellants: no frost) between two five-segment solid boosters (3.05 m across, about 26 m, their
noses pointed), the Centaur D-1T on top inside the Centaur Standard Shroud (4.3 m across, about 17.7 m, over the
Centaur and the spacecraft); about 48 m (Wikipedia's Titan IIIE; Encyclopedia Astronautica's Titan 3E) *(check the
proportions)*. Its names are the Atlas's: `atlas-core` the Titan's two stages (its first stage's engine
`atlas-sustainer`), `atlas-boosters` the solids (dropped at staging), `atlas-agena` the Centaur, `atlas-shroud-a/-b`
the shroud. (The pad clips and the ascent's ground shot keep the core dark: it lit near the solids' burnout.)

"mercury" builds the Mercury-Atlas (the LV-3B, 1960-63) with the Mercury capsule and its escape tower on its adapter;
"redstone" the Mercury-Redstone (1960-61): the Redstone (1.78 m across, about 17.7 m, four fins at its tail, its aft
oxygen tank frosting), the capsule and tower on it; about 25 m. In both `atlas-agena` holds the capsule (it parts from the
booster at the deployment), the shroud's halves are empties (nothing to open). *(check the Redstone's paint and the
adapters)*

"gemini" builds the Gemini-Titan II (the GLV, 1964-66): the Titan II's two stages (3.05 m across, storable propellants: no
frost, no venting), the Gemini spacecraft on top; about 33 m. `atlas-boosters` is its first stage with its two engines (it
drops at staging), `atlas-core` the second stage (its engine `atlas-sustainer`, lit through the interstage as the first
burns out: hot staging), `atlas-agena` holds the spacecraft.

`MODEL` (the "agena" kind, `craft_models.ATLAS_ON`): the user's Atlas-Agena B model's parts in place of our meshes
(craft_models.atlas_agena), the stations below moved onto the model's: its boosters' exits where ours were (0.55 m below
the root), the Agena's separation plane at 23.2 m, the payload's mount at 26.6 m, about 30.3 m to the shroud's tip.
With the "centaur" kind (`craft_models.ATLAS_CENTAUR_ON`) the user's Atlas-Centaur instead (craft_models.atlas_centaur):
its boosters' exits as the Agena model's, the Centaur's separation plane at 22.0 m, its fairing's tip at 33.7 m. That
fairing is Surveyor's and holds no other payload of ours: `shroud_r` keeps our halves, from the model's fairing seat
(26.9 m), and our adapter on the Centaur's mounting ring carries the payload (its mount at 28.8 m)."""
import math
import os

import bmesh
import bpy

import common
import craft_models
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
if KIND == "mercury":
    ADAPTER = (19.6, 21.0)       # the Atlas's taper to the capsule's adapter
    AGENA = (21.0, 21.0)
    SHROUD = (21.0, 26.0)
if KIND == "redstone":
    R = 0.89
    TANK = (1.6, 17.0)
    TAPER_TOP = 17.0
    ADAPTER = (17.0, 18.0)
    AGENA = (18.0, 18.0)
    SHROUD = (18.0, 23.0)
    LOX = (2.2, 9.0)             # the aft tank, oxygen, frosting (alcohol forward: juno1.py's Redstone-derived tankage)
    CG = 7.0
    VENT = (R, 8.8)
if KIND == "gemini":
    TANK = (0.0, 28.3)
    TAPER_TOP = 28.3
    ADAPTER = (27.6, 28.3)
    AGENA = (28.3, 28.3)
    SHROUD = (28.3, 33.0)
    LOX = (40.0, 41.0)           # (none: storable propellants)
    CG = 11.0
    VENT = (R, 27.0)
if KIND == "titan":
    TANK = (0.0, 29.3)       # the Titan core, its two stages
    TAPER_TOP = 29.3
    ADAPTER = (28.6, 29.3)
    AGENA = (29.3, 38.9)     # the Centaur D-1T
    AGENA_R = R
    SHROUD = (29.0, 46.7)    # the Centaur Standard Shroud, over the Centaur and the spacecraft
    SHROUD_R = 2.135
    LOX = (31.0, 38.0)       # the Centaur's (inside the shroud: no frost shows)
    CG = 12.0
    VENT = (SHROUD_R, 37.5)  # the Centaur's boil-off, through the shroud
    SRB_AT = 3.2
    SRB = (-0.6, 25.3)
TOP = os.environ.get("LW_TITAN_TOP", "centaur")   # the titan kind's top: a lunar Gemini stack (lunar_gemini.py) on a Titan IIIC
if KIND == "titan" and TOP != "centaur":
    import lunar_gemini
    AGENA = (29.3, 29.3)                     # (the stack is the top: the Transtage, if any, is its own)
    SHROUD = (29.3, 29.3)
    LOX = (60.0, 61.0)                       # (none: storable propellants)
    VENT = (R, 28.0)
MODEL = (KIND == "agena" and craft_models.ATLAS_ON) or (KIND == "centaur" and craft_models.ATLAS_CENTAUR_ON) or \
    (KIND == "titan" and TOP == "centaur" and craft_models.TITAN3E_ON) or (KIND == "titan" and TOP != "centaur" and craft_models.TITAN3C_ON)
MODEL_FROST = []                             # the model's ice layer: its materials' `Frost` sockets (atlas.build fills it)
if MODEL and KIND == "agena":                # the model's stations in our frame (craft_models.atlas_agena)
    _z = craft_models.AA_Z
    TANK = (TANK[0], craft_models.AA_TANK[0] + _z)
    TAPER_TOP = craft_models.AA_TANK[1] + _z
    ADAPTER = (TAPER_TOP, craft_models.AA_SEP + _z)
    AGENA = (ADAPTER[1], craft_models.AA_PAYLOAD + craft_models.AA_FIT + _z)
    SHROUD = (AGENA[1] - 0.8, AGENA[1] + 4.0)    # (our halves', for a wider payload: as they sat on our Agena)
    LOX = (craft_models.AA_LOX + _z, TAPER_TOP)
    VENT = (1.03, TAPER_TOP - 0.55)              # (on the cone, near the oxygen tank's top)
if MODEL and KIND == "centaur":              # the Atlas-Centaur model's (craft_models.atlas_centaur)
    _z = craft_models.AC_Z
    TANK = (TANK[0], craft_models.AC_TANK + _z)
    TAPER_TOP = TANK[1]
    ADAPTER = (TAPER_TOP, craft_models.AC_SEP + _z)     # the interstage
    AGENA = (ADAPTER[1], craft_models.AC_MOUNT + _z)    # the Centaur, to our payloads' mount
    SHROUD = (craft_models.AC_FAIRING + _z, AGENA[1] + 6.9)   # (our halves, for a wider payload: its room as on ours)
    LOX = (craft_models.AC_LOX + _z, TAPER_TOP)
    VENT = (R + 0.04, craft_models.AC_FAIRING + _z - 0.3)     # (the Centaur's boil-off, at the panels' top)
if MODEL and KIND == "titan" and TOP != "centaur":     # the Titan IIIC model's (craft_models.titan3c)
    TANK = (TANK[0], craft_models.T3_CORE_TOP)
    TAPER_TOP = TANK[1]
    ADAPTER = (craft_models.T3_SKIRT, TANK[1])        # Stage II's forward skirt
    AGENA = (TANK[1], TANK[1])
    SHROUD = (TANK[1], TANK[1])
if MODEL and KIND == "titan" and TOP == "centaur":     # the Titan IIIE model's (craft_models.titan3e)
    TANK = (TANK[0], craft_models.TC_INTERSTAGE)
    TAPER_TOP = TANK[1]
    ADAPTER = (TANK[1], craft_models.TC_SEP)          # the interstage
    AGENA = (ADAPTER[1], craft_models.TC_PAYLOAD)     # the Centaur, to the payload plane
    SHROUD = craft_models.TC_SHROUD
    SHROUD_R = craft_models.TC_SHROUD_R
    VENT = (SHROUD_R, 37.5)
FROST_FULL = craft_models.AC_FROST if KIND == "centaur" else craft_models.MA_FROST if KIND == "mercury" else craft_models.AA_FROST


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
    if KIND == "titan":
        return _titan(col, name)
    if KIND == "redstone":
        return _redstone(col, name)
    if KIND == "gemini":
        return _titan2(col, name)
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
    if KIND == "mercury":
        return _mercury_top(col, name, m, root, core)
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
    if MODEL and KIND == "centaur":
        MODEL_FROST[:] = craft_models.atlas_centaur(name, shroud=shroud_r is None)
        if shroud_r is not None:                 # our adapter on the Centaur's mounting ring, up to the payload's mount
            fr, fz = craft_models.AC_FLANGE
            common.mesh_object(f"{name}-agena-padapter", common.lathe([(0.0, fz + craft_models.AC_Z - 0.02),
                               (fr, fz + craft_models.AC_Z - 0.02), (0.62, AGENA[1] - 0.03), (0.6, AGENA[1]), (0.0, AGENA[1])], 64),
                               col, m["metal"], ag, smooth_angle=30)
    elif MODEL:
        MODEL_FROST[:] = craft_models.atlas_agena(name, shroud=shroud_r is None)
    return root



def _mercury_top(col, name, m, root, core):
    """The capsule (with its tower) on the Atlas's adapter: `atlas-agena` an empty holding it; empty shroud halves."""
    import mercury
    for o in list(bpy.data.objects):                      # the Agena's parts, built above, aren't the LV-3B's
        if o.name.startswith(f"{name}-agena-") or o.name.startswith(f"{name}-shroud"):
            bpy.data.objects.remove(o, do_unlink=True)
    ag = bpy.data.objects[f"{name}-agena"]
    common.mesh_object(f"{name}-agena-ring", common.lathe([(0.8, ADAPTER[1] - 0.6), (0.95, ADAPTER[1]), (0.0, ADAPTER[1])], 64), col, m["white"],
                       ag, smooth_angle=30)
    pay = bpy.data.objects.get(f"{name}-payload") or common.empty(f"{name}-payload", col, ag, (0, 0, AGENA[1]))
    cap = mercury.build(col, pay, tower=True)
    cap.location = (0, 0, 0.12)
    for half in ("a", "b"):
        common.empty(f"{name}-shroud-{half}", col, ag, (0, 0, SHROUD[0]))
    e = common.mesh_object(f"{name}-agena-chamber", r7._chamber(0.05, 0.1), col, m["nozzle"], ag, smooth_angle=50)   # (a posigrade)
    e.location = (0, 0, AGENA[0] - 0.05)
    e.hide_render = True
    if craft_models.MERCURY_ATLAS_ON:                     # the user's LV-3B (craft_models.mercury_atlas), the capsule on its seat
        cap.location = (0, 0, craft_models.MA_CAPSULE + craft_models.AA_Z - AGENA[1])
        cap.rotation_euler = (0, 0, craft_models.MA_CAPSULE_YAW)
        MODEL_FROST[:] = craft_models.mercury_atlas(name)
    return root


def _redstone(col, name):
    """The Mercury-Redstone: the Redstone's body, its fins and engine, the capsule and tower on its adapter (with
    `craft_models.MERCURY_ON` the user's MR-3: craft_models.mercury_redstone, the capsule on its own seat)."""
    import mercury
    m = _materials()
    if craft_models.MERCURY_ON:
        root = common.empty(name, col)
        core = common.empty(f"{name}-core", col, root)
        craft_models.mercury_redstone(col, core, name)
        common.empty(f"{name}-boosters", col, root)
        ag = common.empty(f"{name}-agena", col, root)
        pay = common.empty(f"{name}-payload", col, ag, (0, 0, AGENA[1]))
        mercury.build(col, pay, tower=True).location = (0, 0, craft_models.MC_SHIELD - AGENA[1])
        for half in ("a", "b"):
            common.empty(f"{name}-shroud-{half}", col, ag, (0, 0, SHROUD[0]))
        common.empty(f"{name}-agena-chamber", col, ag, (0, 0, AGENA[0] - 0.05))
        return root
    root = common.empty(name, col)
    core = common.empty(f"{name}-core", col, root)
    common.mesh_object(f"{name}-core-body", common.lathe([(0.0, 0.8), (R - 0.05, 0.8), (R, 1.4), (R, TANK[1]), (0.0, TANK[1])], 64), col,
                       m["steel"], core, smooth_angle=30)
    for zb in (TANK[0] + 0.6, 9.0):                       # the joints: the tail unit's, between the tanks
        common.mesh_object(f"{name}-core-seam{zb}", common.lathe([(R + 0.006, zb), (R + 0.006, zb + 0.1)], 64), col, m["black"], core,
                           smooth_angle=30)
    for k in range(4):                                     # four fins at the tail, their tips black
        a = math.pi / 4 + k * math.pi / 2
        fin = common.mesh_object(f"{name}-core-fin{k}", common.prism([(R - 0.05, 0.4), (R - 0.05, 2.6), (R + 1.2, 1.1), (R + 1.2, 0.4)], 0.08),
                                 col, m["white"], core)
        fin.rotation_euler = (0, 0, a)
        tip = common.mesh_object(f"{name}-core-fintip{k}", common.prism([(R + 0.9, 0.4), (R + 0.9, 1.25), (R + 1.2, 1.1), (R + 1.2, 0.4)], 0.09),
                                 col, m["black"], core)
        tip.rotation_euler = (0, 0, a)
    s = common.mesh_object(f"{name}-sustainer", r7._chamber(0.45, 1.0), col, m["nozzle"], core, smooth_angle=50)
    s.location = (0, 0, 0.1)
    common.empty(f"{name}-boosters", col, root)            # (none: the Redstone is one stage)
    ag = common.empty(f"{name}-agena", col, root)
    common.mesh_object(f"{name}-adapter", common.lathe([(R, ADAPTER[0]), (0.95, ADAPTER[1]), (0.0, ADAPTER[1]), (0.0, ADAPTER[0])], 64),
                       col, m["white"], ag, smooth_angle=30)
    pay = common.empty(f"{name}-payload", col, ag, (0, 0, AGENA[1]))
    mercury.build(col, pay, tower=True).location = (0, 0, 0.12)
    for half in ("a", "b"):
        common.empty(f"{name}-shroud-{half}", col, ag, (0, 0, SHROUD[0]))
    e = common.mesh_object(f"{name}-agena-chamber", r7._chamber(0.05, 0.1), col, m["nozzle"], ag, smooth_angle=50)
    e.location = (0, 0, AGENA[0] - 0.05)
    e.hide_render = True
    return root


def _titan2(col, name):
    """The Gemini-Titan II: the first stage as the boosters, the second as the core, the spacecraft on top."""
    import gemini
    m = _materials()
    root = common.empty(name, col)
    s1 = common.empty(f"{name}-boosters", col, root)
    common.mesh_object(f"{name}-boosters-body", common.lathe([(0.0, 0.9), (R, 0.9), (R, 21.4), (0.0, 21.4)], 96), col, m["white"], s1,
                       smooth_angle=30)
    common.mesh_object(f"{name}-boosters-band", common.lathe([(R + 0.006, 1.0), (R + 0.006, 3.6)], 96), col, m["black"], s1, smooth_angle=30)
    for k, x in enumerate((0.55, -0.55)):                  # the LR87's two chambers
        e = common.mesh_object(f"{name}-booster{k}", r7._chamber(0.5, 1.3), col, m["nozzle"], s1, smooth_angle=50)
        e.location = (x, 0, 0.0)
    core = common.empty(f"{name}-core", col, root)
    common.mesh_object(f"{name}-core-body", common.lathe([(0.0, 21.4), (R, 21.4), (R, TANK[1]), (0.0, TANK[1])], 96), col, m["white"], core,
                       smooth_angle=30)
    common.mesh_object(f"{name}-core-seam", common.lathe([(R + 0.006, 21.4), (R + 0.006, 22.6)], 96), col, m["black"], core, smooth_angle=30)
    s = common.mesh_object(f"{name}-sustainer", r7._chamber(0.45, 1.0), col, m["nozzle"], core, smooth_angle=50)
    s.location = (0, 0, 21.0)
    ag = common.empty(f"{name}-agena", col, root)
    pay = common.empty(f"{name}-payload", col, ag, (0, 0, AGENA[1]))
    gemini.build(col, pay)
    for half in ("a", "b"):
        common.empty(f"{name}-shroud-{half}", col, ag, (0, 0, SHROUD[0]))
    e = common.mesh_object(f"{name}-agena-chamber", r7._chamber(0.05, 0.1), col, m["nozzle"], ag, smooth_angle=50)
    e.location = (0, 0, AGENA[0] - 0.05)
    e.hide_render = True
    import craft_models
    if craft_models.GEMINI_ON:                           # (2026-12-02) the user's own model's stages (craft_models.py)
        craft_models.titan2(name, lambda z: setattr(pay.location, "z", z))
    return root


def _titan(col, name):
    m = _materials()
    root = common.empty(name, col)
    core = common.empty(f"{name}-core", col, root)
    common.mesh_object(f"{name}-core-body", common.lathe([(0.0, 0.9), (R, 0.9), (R, TANK[1]), (0.0, TANK[1])], 96), col, m["white"], core,
                       smooth_angle=30)
    for zb in (22.2, 22.5):                              # the interstage's dark band
        common.mesh_object(f"{name}-core-seam{zb}", common.lathe([(R + 0.006, zb), (R + 0.006, zb + 0.25)], 96), col, m["black"], core,
                           smooth_angle=30)
    common.mesh_object(f"{name}-core-band", common.lathe([(R + 0.006, 3.0), (R + 0.006, 6.0)], 96), col, m["black"], core, smooth_angle=30)
    s = common.mesh_object(f"{name}-sustainer", r7._chamber(0.62, 1.4), col, m["nozzle"], core, smooth_angle=50)
    s.location = (0, 0, 0.0)
    bst = common.empty(f"{name}-boosters", col, root)
    for k, side in enumerate((1, -1)):
        srb = common.empty(f"{name}-boosters-srb{k}", col, bst, (0, side * SRB_AT, 0))
        prof = [(0.0, SRB[0] + 0.6), (R, SRB[0] + 0.6), (R, SRB[1] - 3.4), (1.2, SRB[1] - 2.0), (0.6, SRB[1] - 0.6), (0.0, SRB[1])]
        common.mesh_object(f"{name}-boosters-body{k}", common.lathe(prof, 64), col, m["white"], srb, smooth_angle=30)
        for zb in (5.0, 9.5, 14.0, 18.5):                # the segments' joints
            common.mesh_object(f"{name}-boosters-joint{k}-{zb}", common.lathe([(R + 0.01, zb), (R + 0.01, zb + 0.15)], 64), col, m["black"],
                               srb, smooth_angle=30)
        e = common.mesh_object(f"{name}-booster{k}", r7._chamber(0.9, 1.6), col, m["nozzle"], srb, smooth_angle=50)
        e.location = (0, 0, SRB[0])
        strut = bmesh.new()
        for z in (4.0, 22.0):
            common.beam((0, -side * (SRB_AT - R), z), (0, -side * 0.0, z), 0.12, strut)
        common.mesh_object(f"{name}-boosters-strut{k}", strut, col, m["metal"], srb)
    ag = common.empty(f"{name}-agena", col, root)
    if TOP != "centaur":                                 # a lunar Gemini stack on the core (the Titan IIIC's Transtage its own)
        seat = (craft_models.T3_TT_EXIT - AGENA[1] if MODEL else 0.7) if "transtage" in TOP else 0.0   # (the model's nests in Stage II)
        lunar_gemini.stack(TOP, col, common.empty(f"{name}-payload", col, ag, (0, 0, AGENA[1] + seat)))
        for half in ("a", "b"):
            common.empty(f"{name}-shroud-{half}", col, ag, (0, 0, SHROUD[0]))
        for nm in ("", "2"):
            e = common.mesh_object(f"{name}-agena-chamber{nm}", r7._chamber(0.05, 0.1), col, m["nozzle"], ag, smooth_angle=50)
            e.location = (0, 0, AGENA[0] - 0.05)
            e.hide_render = True
        if MODEL:
            craft_models.titan3c(name)
        return root
    common.mesh_object(f"{name}-agena-body", common.lathe([(0.0, AGENA[0]), (AGENA_R, AGENA[0]), (AGENA_R, AGENA[1]), (0.0, AGENA[1])], 64),
                       col, m["white"], ag, smooth_angle=30)
    for k, x in enumerate((0.55, -0.55)):
        e = common.mesh_object(f"{name}-agena-chamber" + ("" if k == 0 else "2"), r7._chamber(0.42, 1.2), col, m["nozzle"], ag, smooth_angle=50)
        e.location = (x, 0, AGENA[0] - 0.9)
    common.empty(f"{name}-payload", col, ag, (0, 0, AGENA[1]))
    sr = SHROUD_R
    prof = [(0.0, SHROUD[0]), (R + 0.03, SHROUD[0]), (sr, SHROUD[0] + 0.8), (sr, SHROUD[1] - 4.5), (1.6, SHROUD[1] - 2.6),
            (0.9, SHROUD[1] - 1.1), (0.35, SHROUD[1] - 0.25), (0.0, SHROUD[1])]
    for side, half in ((1, "a"), (-1, "b")):
        bm = common.lathe(prof, 64)
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, 0), plane_no=(side, 0, 0), clear_inner=True)
        common.mesh_object(f"{name}-shroud-{half}", bm, col, m["white"], ag, smooth_angle=35)
    if MODEL:
        craft_models.titan3e(name)
    return root

def lox_levels():
    """[(socket, (bottom, top))]: our frost's level, and the model's ice layer's amount (0 to full)."""
    return [(bpy.data.materials["atlas-steel"].node_tree.nodes["frost_level"].outputs[0], LOX)] + \
        [(s, (0.0, FROST_FULL)) for s in MODEL_FROST]


def frost(u):
    """The model's ice layer `u` of full (the space shots: none; it stays on the pad). Ours untouched."""
    for s in MODEL_FROST:
        s.default_value = FROST_FULL * u


def engine_exits(name="atlas"):
    """(sustainer, boosters, verniers) chamber objects (the Titan's: its core's engine, the solids, none)."""
    if KIND == "redstone":
        return bpy.data.objects[f"{name}-sustainer"], [], []
    return (bpy.data.objects[f"{name}-sustainer"], [bpy.data.objects[f"{name}-booster{k}"] for k in range(2)],
            [bpy.data.objects[f"{name}-vernier{k}"] for k in range(2)] if KIND not in ("titan", "gemini") else [])


if __name__ == "__main__":
    build(common.collection("atlas"))
