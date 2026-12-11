"""The Saturn I (Block II) as it flew Pegasus in 1965 (SA-8, 9, 10): the S-I first stage, the S-IV
second stage, the instrument unit, the adapter, a boilerplate Apollo CSM and its escape tower.

Sizes (Spaceline's Saturn I Block II fact sheet, This Day in Aviation's AS-103 page, Wikipedia's Saturn I
and S-IV, Encyclopedia Astronautica): 57.3 m overall with the boilerplate and tower; the S-I 24.5 m long
and 6.52 m across, its eight outer tanks (70 in) round a central one (105 in), eight H-1 engines, four
large fins reaching about 2.7 m out and four stubby ones between; the S-IV 5.49 m across. The rest is
from drawings of the time, plausible rather than surveyed. The paint: the S-I's outer tanks white with
black upper bands on every other one, the S-IV and the boilerplate white *(check against colour
photographs)*.

`build(col)` returns the root at the engines' exits. Children named for the clips: `s1-stage`
(the first stage with its engines and fins), `s4-stage` (the S-IV with its six RL10s), `s1-iu`
(instrument unit), `s1-adapter` (the adapter, Pegasus folded inside it), `s1-csm` (the boilerplate),
`s1-les` (the escape tower).

With `craft_models.SATURN_ON` (`LW_SATURN_MODEL`, default on) the parts are the user's Saturn IB model's
(craft_models.saturn): every kind flies an S-IB and an S-IVB with its one J-2 (Pegasus too: the model is the Saturn IB,
about 11 m taller than SA-8 to 10 were), Pegasus's boilerplate is the model's Apollo (its SLA, service module, command
module and escape tower), Apollo 5's the SLA under our nose cone; the stations below follow the model.

The lunar Gemini stacks on the three-stage Saturn IB (2026-12-03; shots/lunar-gemini.md, 13): "1b-lpm" (lunar-orbit
Gemini: the Centaur adapter on the S-IVB, on it lunar_gemini.py's "lpm-centaur" stack, the Centaur with the propulsion
module and Gemini, no shroud) and "1b-transtage" (circumlunar Gemini's Transtage on the adapter in the Centaur's place,
under the shroud: `-fairing-a` on -Y and `-fairing-b` on +Y, each half under its hinge at the shroud's base, opening
about X). The stack hangs from `-payload`, at the adapter's top. "1b-eor" (the user's, 2026-12-11: Gemini EOR's stack, about
18.3 t, is past the Titan IIIC's 14.5): an open cone from the IU (6.6 m) to the stack's skirt (4.6 m), the EOR stack on it
(lunar_gemini.eor, its Titan adapter left out), no shroud *(its cone's height ours)*.
"""
import math
import os

import bmesh
import bpy

import common
import craft_models
import r7

S1_TOP = 24.5          # the S-I's top (its interstage's top)
TANKS = (2.9, 21.0)    # the tanks' straight sides
S4 = (24.5, 36.7)
IU = (36.7, 37.6)
ADAPTER = (37.6, 41.6)
SM = (41.6, 45.5)
CM = (45.5, 48.7)
LES = (48.7, 57.3)
OUTER_AT = 2.37        # the outer tanks' axes from the rocket's
OUTER_R = 0.89
CENTRE_R = 1.33
LOX_OUTER = (0, 2, 4, 6)   # which outer tanks carry oxygen (they frost; the others hold kerosene)
CG = 17.0
KIND = os.environ.get("LW_SATURN", "1")   # "1b-tug": the Saturn IB, the S-IVB on it Gemini EOR's tug (its nose a cone over its
S4_R = 2.745                              # docking ring), no Apollo, no tower *(the tug's nose a guess)*
J2 = KIND != "1"
CENTAUR_KINDS = ("1b-lpm", "1b-transtage")     # the three-stage variant's adapter, a lunar Gemini stack on it
EOR_CONE = 2.6                            # "1b-eor": the open cone's height (the stack's engine hangs 1.0 m below its skirt)
if KIND in ("1b-tug", "1b-lm", "1b-eor") + CENTAUR_KINDS:
    S4 = (24.5, 42.3)                     # the S-IVB: 6.6 m across, 17.8 m long
    IU = (42.3, 43.2)
    ADAPTER = (43.2, 46.6)
    SM = CM = (46.6, 46.6)
    LES = (46.6, 46.6)
    S4_R = 3.3
if KIND == "1b-lm":                       # Apollo 5's: the adapter with the LM inside (unseen), a nose cone in the CSM's place
    ADAPTER = (43.2, 54.4)                # (the adapter 8.5 m, 6.6 to 3.9 m across; the cone about 2.7 m *(a guess)*)
if KIND == "1b-eor":
    ADAPTER = (43.2, 43.2 + EOR_CONE)
if KIND in CENTAUR_KINDS:
    ADAPTER = (43.2, 43.2 + 2.312)        # (the model's Centaur adapter: a cone 6.5 to 3.1 m across)
EOR_SKIRT_R = 2.30                        # the EOR stack's skirt's open end (the model's LPM_R_OPEN)
CENTAUR_RING = 1.564                      # the adapter's top radius (the Centaur's, and the Transtage's, aft ring)
SHROUD_CYL, SHROUD_OGIVE = 8.865, 8.534   # the shroud: 6.6 m across to its ogive nose (the model's: 260 in to STA 2048, tip 2384)
SHROUD_HINGE = 3.32                       # its halves' hinges, out from the axis at its base (the model's)
HAS_LES = KIND == "1"
CHAMBER_R = 0.5                           # an H-1's exit
MODEL = craft_models.SATURN_ON
MODEL_FROST = []                          # (the model's frost sockets and bands, set by `build`)
LM_CONE = None
if MODEL:                                 # the model's stations (craft_models.SAT_*)
    J2 = True
    S1_TOP = craft_models.SAT_S4_Z
    TANKS = craft_models.SAT_TANKS
    S4 = (craft_models.SAT_S4_Z, craft_models.SAT_IU[0])
    IU = craft_models.SAT_IU
    S4_R = 3.3
    CHAMBER_R = craft_models.SAT_H1_R
    CG = 19.0
    if KIND == "1":
        ADAPTER = craft_models.SAT_SLA
        SM = (craft_models.SAT_SM_Z, craft_models.SAT_CM_Z)
        CM = (craft_models.SAT_CM_Z, craft_models.SAT_CM_TOP)
        LES = (craft_models.SAT_CM_TOP, craft_models.SAT_LES_TOP)
    else:
        top = craft_models.SAT_SLA[1]
        ADAPTER = (IU[1], IU[1] + 3.4) if KIND == "1b-tug" else (IU[1], top + 2.7)
        if KIND in CENTAUR_KINDS:
            ADAPTER = (IU[1], craft_models.SAT_CEN_SEP)
        if KIND == "1b-eor":
            ADAPTER = (IU[1], IU[1] + EOR_CONE)
        SM = CM = LES = (ADAPTER[1], ADAPTER[1])
        LM_CONE = [(0.0, top), (1.96, top), (1.5, top + 1.2), (0.7, top + 2.3), (0.0, ADAPTER[1])]


SHROUD = (ADAPTER[0], ADAPTER[0] + SHROUD_CYL + SHROUD_OGIVE) if KIND == "1b-transtage" else None


def _materials():
    white = r7._painted("sat1-white", (0.82, 0.82, 0.8), frost=None)
    return dict(
        white=white,
        lox=r7._painted("sat1-lox", (0.82, 0.82, 0.8), frost=(TANKS[0], TANKS[1])),
        lox_band=r7._painted("sat1-lox-band", (0.04, 0.04, 0.045), frost=(TANKS[0], TANKS[1])),
        black=common.material("sat1-black", (0.03, 0.03, 0.035), roughness=0.5),
        s4=r7._painted("sat1-s4", (0.84, 0.84, 0.82), frost=(S4[0] + 1.5, S4[1] - 1.0)),
        metal=common.material("sat1-metal", (0.55, 0.55, 0.53), roughness=0.35, metallic=0.8),
        nozzle=common.material("sat1-nozzle", (0.07, 0.06, 0.05), roughness=0.4, metallic=0.9),
        cm=common.material("sat1-cm", (0.86, 0.86, 0.85), roughness=0.3, metallic=0.5),
    )


def _tank(r, z0, z1):
    dome = [(r * math.cos(a), z1 + r * 0.55 * math.sin(a)) for a in [math.radians(d) for d in (0, 30, 55, 75, 90)]]
    prof = [(0.0, z0 - r * 0.4), (r * 0.7, z0 - r * 0.3), (r, z0)] + dome[:-1] + [(0.0, dome[-1][1])]
    return common.lathe(prof, 48)


def _shroud(col, m, parent, name):
    """The shroud's two halves (split in the XZ plane), each under its hinge empty at the shroud's base (`-fairing-a` on
    -Y, `-fairing-b` on +Y): turning a hinge about X swings its half open (a by +, b by -)."""
    r, ln = S4_R, SHROUD_OGIVE
    rho = (r * r + ln * ln) / (2 * r)
    z0, z1 = SHROUD[0], SHROUD[0] + SHROUD_CYL
    prof = [(r, z0), (r, z1)] + [(max(0.0, math.sqrt(rho * rho - x * x) + r - rho), z1 + x)
                                 for x in [ln * k / 12 for k in range(1, 13)]]
    prof[-1] = (0.0, SHROUD[1])
    for half, side in (("a", -1), ("b", 1)):
        hinge = common.empty(f"{name}-fairing-{half}", col, parent, (0, side * SHROUD_HINGE, z0))
        bm = common.lathe(prof, 96)
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, 0), plane_no=(0, side, 0), clear_inner=True)
        bmesh.ops.translate(bm, verts=bm.verts, vec=(0, -side * SHROUD_HINGE, -z0))
        common.mesh_object(f"{name}-fairing-{half}-shell", bm, col, m["white"], hinge, smooth_angle=35)


def build(col, name="sat1"):
    global MODEL_FROST
    root = _build(col, name)
    MODEL_FROST = craft_models.saturn(name, KIND, LM_CONE) if MODEL else []
    return root


def _build(col, name):
    m = _materials()
    root = common.empty(name, col)
    stage1 = common.empty(f"{name}-s1-stage", col, root)

    # the tail: thrust structure and heat shield, the engines below
    tail = common.lathe([(0.0, 1.9), (2.9, 1.9), (3.05, 2.4), (3.05, 3.1), (2.6, 3.4), (0.0, 3.4)], 64)
    common.mesh_object(f"{name}-s1-tail", tail, col, m["metal"], stage1, smooth_angle=30)
    for k in range(4):                                             # inboard engines, fixed
        a = math.pi / 4 + k * math.pi / 2
        e = common.mesh_object(f"{name}-s1-chamber-in{k}", r7._chamber(0.5, 1.9), col, m["nozzle"], stage1,
                               smooth_angle=50)
        e.location = (1.0 * math.cos(a), 1.0 * math.sin(a), 0.0)
    for k in range(4):                                             # outboard, gimballed, with shrouds
        a = k * math.pi / 2
        e = common.mesh_object(f"{name}-s1-chamber-out{k}", r7._chamber(0.5, 1.9), col, m["nozzle"], stage1,
                               smooth_angle=50)
        e.location = (2.25 * math.cos(a), 2.25 * math.sin(a), 0.0)
        shroud = common.lathe([(0.75, 1.9), (0.8, 2.6), (0.7, 3.2)], 32)
        sh = common.mesh_object(f"{name}-s1-shroud{k}", shroud, col, m["metal"], stage1, smooth_angle=40)
        sh.location = (2.4 * math.cos(a), 2.4 * math.sin(a), 0.0)
    for k in range(8):                                             # four large fins, four stubby
        a = k * math.pi / 4 + math.pi / 8
        big = k % 2 == 0
        reach = 2.75 if big else 1.1
        fin = [(3.0, 2.0), (3.0, 6.5 if big else 4.2), (3.0 + reach, 3.6 if big else 2.9), (3.0 + reach, 2.0)]
        f = common.mesh_object(f"{name}-s1-fin{k}", common.prism(fin, 0.18), col, m["white"], stage1)
        f.rotation_euler = (0, 0, a)
    # the tanks: the central one, eight round it (oxygen ones banded black, every other)
    common.mesh_object(f"{name}-s1-centre", _tank(CENTRE_R, TANKS[0], TANKS[1] - 0.6), col, m["lox"], stage1,
                       smooth_angle=35)
    for k in range(8):
        a = k * math.pi / 4
        lox = k in LOX_OUTER
        t = common.mesh_object(f"{name}-s1-tank{k}", _tank(OUTER_R, TANKS[0], TANKS[1]), col,
                               m["lox"] if lox else m["white"], stage1, smooth_angle=35)
        t.location = (OUTER_AT * math.cos(a), OUTER_AT * math.sin(a), 0.0)
        if lox:
            band = common.lathe([(OUTER_R + 0.01, TANKS[1] - 6.0), (OUTER_R + 0.01, TANKS[1])], 48)
            b = common.mesh_object(f"{name}-s1-band{k}", band, col, m["lox_band"], stage1, smooth_angle=35)
            b.location = t.location
    # the spider beam and the interstage up to the S-IV
    inter = common.lathe([(3.15, TANKS[1] + 0.3), (3.15, TANKS[1] + 1.4), (2.78 if not J2 else 3.25, S1_TOP)], 64)
    common.mesh_object(f"{name}-s1-interstage", inter, col, m["white"], stage1, smooth_angle=30)
    ring = common.lathe([(3.2, TANKS[1] + 0.25), (3.2, TANKS[1] + 0.45)], 64)
    common.mesh_object(f"{name}-s1-spider", ring, col, m["black"], stage1, smooth_angle=30)

    # the S-IV: one long white cylinder, its six RL10s inside the interstage
    stage4 = common.empty(f"{name}-s4-stage", col, root)
    common.mesh_object(f"{name}-s4", common.lathe([(0.0, S4[0]), (S4_R, S4[0]), (S4_R, S4[1]), (0.0, S4[1])], 96),
                       col, m["s4"], stage4, smooth_angle=30)
    for k in range(6):                                             # (the S-IVB's one J-2 as chamber0; the rest hidden)
        a = k * math.pi / 3
        e = common.mesh_object(f"{name}-s4-chamber{k}", r7._chamber(0.5 if not J2 else 1.0, 1.2 if not J2 else 2.2), col, m["nozzle"],
                               stage4, smooth_angle=50)
        e.location = (1.3 * math.cos(a), 1.3 * math.sin(a), S4[0] - 1.2) if not J2 else (0, 0, S4[0] - 1.6)
        e.hide_render = J2 and k > 0
    common.mesh_object(f"{name}-s4-band", common.lathe([(S4_R + 0.01, S4[1] - 1.2), (S4_R + 0.01, S4[1] - 0.6)], 96), col,
                       m["black"], stage4, smooth_angle=30)
    iu_prof = [(0.0, IU[0]), (S4_R, IU[0]), (S4_R, IU[1]), (0.0, IU[1])]
    if KIND in CENTAUR_KINDS:                                      # a ring: the stage's engines hang into it
        iu_prof = [(S4_R - 0.3, IU[0]), (S4_R, IU[0]), (S4_R, IU[1]), (S4_R - 0.3, IU[1])]
    iu = common.mesh_object(f"{name}-iu", common.lathe(iu_prof, 96), col, m["metal"], stage4, smooth_angle=30)
    prof = [(0.0, ADAPTER[0]), (S4_R, ADAPTER[0]), (1.96 if not J2 else 0.9, ADAPTER[1]), (0.0, ADAPTER[1])]
    if KIND in CENTAUR_KINDS:                                      # an open cone (the stage's engines inside it)
        prof = [(S4_R - 0.07, ADAPTER[0]), (CENTAUR_RING, ADAPTER[1])]
    if KIND == "1b-eor":                                           # open: the stack's engine inside it
        prof = [(S4_R - 0.07, ADAPTER[0]), (S4_R - 0.07, ADAPTER[0] + 0.3), (EOR_SKIRT_R, ADAPTER[1])]
    if KIND == "1b-lm":
        top = ADAPTER[0] + 8.5
        prof = [(0.0, ADAPTER[0]), (S4_R, ADAPTER[0]), (1.96, top), (1.5, top + 1.2), (0.7, top + 2.3), (0.0, ADAPTER[1])]
    adapter = common.mesh_object(f"{name}-adapter", common.lathe(prof, 96), col, m["white"], stage4, smooth_angle=30)
    if KIND in CENTAUR_KINDS:                                      # the stack on the adapter (the Transtage under the shroud)
        import lunar_gemini
        sink = craft_models.T3_CORE_TOP - craft_models.T3_TT_EXIT if KIND == "1b-transtage" and craft_models.TITAN3C_ON else 0.0
        lunar_gemini.stack("lpm-centaur" if KIND == "1b-lpm" else "transtage", col,     # (the model's Transtage: its ring on the
                           common.empty(f"{name}-payload", col, stage4, (0, 0, ADAPTER[1] - sink)))   # cone's, its engines inside)
        if SHROUD:
            _shroud(col, m, stage4, name)
        csm = common.empty(f"{name}-csm", col, stage4)
        common.empty(f"{name}-les", col, csm)
        return root
    if KIND == "1b-eor":                                           # the EOR stack on the cone, its Titan adapter left out
        import lunar_gemini
        pay = common.empty(f"{name}-payload", col, stage4, (0, 0, ADAPTER[1] - lunar_gemini.LPM_AT))
        lunar_gemini.eor(col, common.empty("stack", col, pay), holder=None)
        csm = common.empty(f"{name}-csm", col, stage4)
        common.empty(f"{name}-les", col, csm)
        return root
    if KIND == "1b-lm":
        csm = common.empty(f"{name}-csm", col, stage4)
        common.empty(f"{name}-les", col, csm)
        return root
    if KIND == "1b-tug":                                           # the tug's docking ring under the nose cone, and no Apollo
        common.mesh_object(f"{name}-tug-ring", common.lathe([(0.0, IU[1]), (1.0, IU[1]), (1.0, IU[1] + 0.6), (0.7, IU[1] + 0.6),
                                                             (0.0, IU[1] + 0.3)], 48), col, m["metal"], stage4, smooth_angle=30)
        if craft_models.GLP_ON:                                    # (the user's tug nose: craft_models.tug)
            craft_models.tug(col, stage4, IU[1], name)
        csm = common.empty(f"{name}-csm", col, stage4)
        common.empty(f"{name}-les", col, csm)
        return root
    csm = common.empty(f"{name}-csm", col, stage4)
    common.mesh_object(f"{name}-sm", common.lathe([(0.0, SM[0]), (1.96, SM[0]), (1.96, SM[1]), (0.0, SM[1])], 96),
                       col, m["cm"], csm, smooth_angle=30)
    common.mesh_object(f"{name}-cm", common.lathe([(0.0, CM[0]), (1.96, CM[0]), (1.9, CM[0] + 0.25), (0.42, CM[1]),
                                                   (0.0, CM[1])], 96), col, m["cm"], csm, smooth_angle=30)
    les = common.empty(f"{name}-les", col, csm)
    tower = bmesh.new()
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        common.beam((0.42 * math.cos(a), 0.42 * math.sin(a), CM[1]), (0.3 * math.cos(a), 0.3 * math.sin(a), CM[1] + 3.0),
                    0.06, tower)
    for i in range(4):
        z = CM[1] + 0.75 * i
        for k in range(4):
            a, b = math.pi / 4 + k * math.pi / 2, math.pi / 4 + (k + 1) * math.pi / 2
            common.beam((0.38 * math.cos(a), 0.38 * math.sin(a), z + 0.37), (0.38 * math.cos(b), 0.38 * math.sin(b), z), 0.04, tower)
    common.mesh_object(f"{name}-les-tower", tower, col, m["metal"], les)
    motor = common.lathe([(0.0, CM[1] + 3.0), (0.33, CM[1] + 3.0), (0.33, LES[1] - 1.4), (0.18, LES[1] - 0.5),
                          (0.06, LES[1] - 0.1), (0.0, LES[1])], 32)
    common.mesh_object(f"{name}-les-motor", motor, col, m["cm"], les, smooth_angle=40)
    return root


def lox_levels():
    """The frost sockets and their bands, to key the tanks filling."""
    out = []
    for name, band in (("sat1-lox", TANKS), ("sat1-lox-band", TANKS), ("sat1-s4", (S4[0] + 1.5, S4[1] - 1.0))):
        out.append((bpy.data.materials[name].node_tree.nodes["frost_level"].outputs[0], band))
    return out + list(MODEL_FROST)


def first_stage_exits(name="sat1"):
    return [o for o in bpy.data.objects if o.name.startswith(f"{name}-s1-chamber")]


def s4_exits(name="sat1"):
    return [o for o in bpy.data.objects if o.name.startswith(f"{name}-s4-chamber")]


if __name__ == "__main__":
    build(common.collection("sat1"))
