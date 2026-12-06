"""The lunar Gemini proposals' hardware (never built; drawn from the user's mission art in `assets-raw/Mission Configuration`):
- **the Transtage** (the Titan III's restartable top stage: 3.05 m across, 4.57 m long, two engines; design.md §1.1): a grey
  ribbed cylinder, its two bells at its tail; alone it carries a docking cone on its nose (the Transtage test's target);
- **Gemini on the Transtage** (the circumlunar heat-shield test): the spacecraft's adapter on the stage's nose;
- **Gemini with the lunar propulsion module** (`lpm`): a wide flared module behind the adapter, gold inside its open end,
  one big engine *(its size a guess from the art)*;
- **the direct-ascent craft** (`da`): the capsule on a white two-part trunk (the ascent module, a frustum, and the wider
  landing module), with dark panels and an engine at its base; no adapter *(proportions from the art)*;
- **the Centaur** (`centaur`; the Saturn IB's third stage, 2026-12-03): lunar-orbit Gemini's stage for the Moon under the
  propulsion module (`lpm-centaur`), 3.05 m across, its aft dome and two RL10s below its aft ring (its root), a cone to its
  payload ring 9.1 m up; the user's Saturn IB model's Centaur with craft_models.SATURN_ON.

`stack(top, col, parent=None)` builds one with its root at its tail (+Z through the nose): `top` "gemini-transtage", "transtage",
"lpm", "lpm-centaur" (its root the Centaur's aft ring) or "da". `ENGINES[top]` names its engines' bells (each flame's origin, burning along -Z); `LENGTH[top]` its length; `SPLIT`
the Transtage's let-go (the heat-shield test's: its root `tt`).
"""
import math

import bmesh
import bpy

import common
import craft_models
import gemini
import r7
from mathutils import Matrix

TT_R, TT_L = 1.525, 4.57
TT_CONE = 1.1                            # the docking cone over its nose
if craft_models.TITAN3C_ON:              # the model's (craft_models.transtage): from its engines' exits to its Sta 77 ring
    TT_L, TT_CONE = craft_models.T3_TT_TOP - craft_models.T3_TT_EXIT, craft_models.T3_CONE
LPM_H, LPM_R = 2.6, 2.3                  # the propulsion module's height and its open end's radius
ASC_H, LAND_H, DA_R = 2.2, 2.6, 2.1       # the direct-ascent craft's ascent and landing modules

CE_R, CE_L, CE_CYL, CE_DOME = 1.524, 9.144, 7.112, 1.067     # the Centaur: its radius, aft ring to payload ring, its tank's
CE_RL10 = (0.762, -2.701, (135.0, 315.0))                      # straight side, its aft dome's depth; its RL10s' exits: out from
#                                                                the axis, height, azimuths (the Saturn IB model's, estimates there)
EOR_SKIRT, EOR_BAY, EOR_SM = (0.0, 2.2), (2.2, 4.2), (4.2, 5.6)     # Gemini EOR's trunk: its flared skirt, the lander's bay, the service module
ENGINES = {"gemini-transtage": ["tt-engine0", "tt-engine1"], "transtage": ["tt-engine0", "tt-engine1"], "lpm": ["lpm-engine"],
           "da": ["gd-engine"], "eor": ["eor-engine"], "da-stack": ["hs-engine0", "hs-engine1"], "da-asc": ["gd-asc-engine"],
           "da-legs": ["gd-engine"], "lpm-centaur": ["ce-engine0", "ce-engine1"]}
LENGTH = {"gemini-transtage": TT_L + 5.7, "transtage": TT_L + TT_CONE, "lpm": LPM_H + 5.7, "da": LAND_H + ASC_H + 3.4,
          "eor": EOR_SM[1] + 5.7 - 1.5, "da-stack": 9.7 + LAND_H + ASC_H + 3.4, "da-asc": ASC_H + 3.4, "da-legs": LAND_H + ASC_H + 3.4,
          "lpm-centaur": CE_L + LPM_H + 5.7}
LPM_MODEL = craft_models.GLP_ON           # the user's lunar propulsion module (`LW_GLP_MODEL=` for ours): its open end 1.65 m above
LPM_AT = craft_models.GLP_AD if LPM_MODEL else 0.0     # the stack's tail (its launch adapter's base), Gemini on its rim
if LPM_MODEL:                             # (no Gemini adapter: the module is its trunk)
    LENGTH["lpm"] = LPM_AT + craft_models.glp_gemini_z("lpm") + gemini.CAPSULE_AT + gemini.CAP_H
    LENGTH["lpm-centaur"] = CE_L + craft_models.GLP_CR + LENGTH["lpm"]
    LENGTH["eor"] = LPM_AT + craft_models.glp_gemini_z("eor") + gemini.CAPSULE_AT + gemini.CAP_H
    LAND_H, ASC_H = craft_models.DA_SPLIT, 2.591           # (the direct-ascent craft's modules, the model's)
    _DA_TOP = craft_models.glp_gemini_z("da") + gemini.CAPSULE_AT + gemini.CAP_H
    LENGTH.update({"da": craft_models.DA_AD + _DA_TOP, "da-stack": craft_models.DA_AD + craft_models.DA_RM + _DA_TOP,
                   "da-asc": _DA_TOP - LAND_H, "da-legs": _DA_TOP})
HS_TOP = craft_models.DA_AD + craft_models.DA_RM if LPM_MODEL else 9.7     # the hydrogen stage's top above the stack's tail


def _lpm_gemini(col, root, z):
    """Gemini on the model's module: its capsule alone (the module replaces its adapter)."""
    g = gemini.build(col, root)
    g.location = (0, 0, z + craft_models.glp_gemini_z("lpm"))
    for nm in ("gm-equipment", "gm-retro"):
        for o in [bpy.data.objects[nm]] + list(bpy.data.objects[nm].children_recursive):
            o.hide_render = True
    return g


def transtage(col, parent=None, name="tt", cone=False):
    if craft_models.TITAN3C_ON:
        return craft_models.transtage(col, parent, name, cone)
    grey = common.material(f"{name}-grey", (0.55, 0.56, 0.57), roughness=0.35, metallic=0.9)
    dark = common.material(f"{name}-dark", (0.12, 0.12, 0.13), roughness=0.5)
    nozzle = common.material(f"{name}-nozzle", (0.08, 0.06, 0.05), roughness=0.4, metallic=0.9)
    root = common.empty(name, col, parent)
    common.mesh_object(f"{name}-body", common.lathe([(0.0, 0.0), (TT_R, 0.0), (TT_R, TT_L), (0.0, TT_L)], 64), col, grey, root,
                       smooth_angle=30)
    for z in (1.4, 2.9):                                  # its tanks' joints
        common.mesh_object(f"{name}-rib{z}", common.lathe([(TT_R + 0.01, z), (TT_R + 0.01, z + 0.12)], 64), col, dark, root,
                           smooth_angle=30)
    common.mesh_object(f"{name}-skirt", common.lathe([(TT_R, 0.0), (1.1, -0.7), (0.0, -0.7)], 48), col, dark, root, smooth_angle=30)
    for k, x in enumerate((0.55, -0.55)):
        e = common.mesh_object(f"{name}-engine{k}", r7._chamber(0.42, 1.2), col, nozzle, root, smooth_angle=50)
        e.location = (x, 0, -0.5)
    if cone:                                              # the docking cone on its nose
        common.mesh_object(f"{name}-cone", common.lathe([(TT_R, TT_L), (1.2, TT_L + 0.4), (0.5, TT_L + 0.5), (0.35, TT_L + 0.6),
                                                          (0.7, TT_L + 1.05), (0.72, TT_L + 1.1), (0.0, TT_L + 1.1)], 48),
                           col, grey, root, smooth_angle=30)
    return root


def centaur(col, parent=None, name="ce"):
    """The Centaur, its root at its aft ring (+Z forward): `-engine0/1` the RL10s' exits."""
    skin = common.material(f"{name}-skin", (0.78, 0.79, 0.8), roughness=0.35, metallic=0.8)
    gold = common.material(f"{name}-gold", (0.75, 0.52, 0.2), roughness=0.4, metallic=1.0)
    nozzle = common.material(f"{name}-nozzle", (0.08, 0.06, 0.05), roughness=0.4, metallic=0.9)
    root = common.empty(name, col, parent)
    prof = [(0.0, -CE_DOME), (0.75, -CE_DOME * 0.87), (1.25, -CE_DOME * 0.55), (CE_R, 0.0), (CE_R, CE_CYL), (CE_R, CE_CYL + 0.55),
            (1.02, CE_L), (0.0, CE_L - 0.2)]
    common.mesh_object(f"{name}-body", common.lathe(prof, 64), col, skin, root, smooth_angle=30)
    common.mesh_object(f"{name}-band", common.lathe([(CE_R + 0.01, CE_CYL + 0.05), (CE_R + 0.01, CE_CYL + 0.55)], 64), col, gold, root,
                       smooth_angle=30)
    r, z, azs = CE_RL10
    for k, a in enumerate(azs):
        a = math.radians(a)
        e = common.mesh_object(f"{name}-engine{k}", r7._chamber(0.5, 1.73), col, nozzle, root, smooth_angle=50)
        e.location = (r * math.cos(a), r * math.sin(a), z)
    if craft_models.SATURN_ON:
        craft_models.centaur(name)
    return root


def lpm(col, parent=None, name="lpm"):
    silver = common.material(f"{name}-silver", (0.8, 0.8, 0.78), roughness=0.45, metallic=0.5)
    gold = common.material(f"{name}-gold", (0.75, 0.42, 0.15), roughness=0.35, metallic=1.0)
    nozzle = common.material(f"{name}-nozzle", (0.1, 0.09, 0.08), roughness=0.4, metallic=0.9)
    root = common.empty(name, col, parent)
    common.mesh_object(f"{name}-shell", common.lathe([(LPM_R, 0.0), (1.525, LPM_H)], 64), col, silver, root, smooth_angle=30)
    common.mesh_object(f"{name}-inner", common.lathe([(LPM_R - 0.03, 0.0), (0.7, 1.2), (0.0, 1.25)], 64), col, gold, root,
                       smooth_angle=30)
    e = common.mesh_object(f"{name}-engine", r7._chamber(0.6, 1.5), col, nozzle, root, smooth_angle=50)
    e.location = (0, 0, 0.3)
    return root


def direct(col, parent=None, name="gd", legs=False, retro=False, holder=None):
    if LPM_MODEL:                                         # (the user's model: craft_models.direct; Gemini's capsule alone on it)
        root = craft_models.direct(col, parent, name, 1.0 if legs else 0.0, retro, holder)
        g = gemini.build(col, root, name="gm")
        g.location = (0, 0, craft_models.glp_gemini_z("da"))
        for nm in ("gm-equipment", "gm-retro"):
            for o in [bpy.data.objects[nm]] + list(bpy.data.objects[nm].children_recursive):
                o.hide_render = True
        return root
    white = common.material(f"{name}-white", (0.86, 0.86, 0.84), roughness=0.5)
    dark = common.material(f"{name}-dark", (0.08, 0.08, 0.09), roughness=0.45)
    nozzle = common.material(f"{name}-nozzle", (0.1, 0.09, 0.08), roughness=0.4, metallic=0.9)
    root = common.empty(name, col, parent)
    land = common.empty(f"{name}-landing", col, root)
    common.mesh_object(f"{name}-landing-shell", common.lathe([(0.0, 0.0), (DA_R + 0.15, 0.0), (DA_R, LAND_H), (0.0, LAND_H)], 64), col, white,
                       land, smooth_angle=30)
    e = common.mesh_object(f"{name}-engine", r7._chamber(0.35, 0.8), col, nozzle, land, smooth_angle=50)
    e.location = (0, 0, 0.1)
    if legs:                                              # the Moon's: four legs out from the landing module's foot
        for k in range(4):
            a = math.pi / 4 + k * math.pi / 2
            leg = bmesh.new()
            top = (1.9 * math.cos(a), 1.9 * math.sin(a), 1.2)
            foot = (3.0 * math.cos(a), 3.0 * math.sin(a), -1.0)
            common.beam(top, foot, 0.07, leg)
            common.beam((DA_R * math.cos(a), DA_R * math.sin(a), 0.2), foot, 0.05, leg)
            common.mesh_object(f"{name}-leg{k}", leg, col, dark, land)
            pad = common.mesh_object(f"{name}-pad{k}", common.lathe([(0.0, 0.0), (0.4, 0.0), (0.36, 0.08), (0.0, 0.1)], 24), col, dark, land,
                                     smooth_angle=40)
            pad.location = (foot[0], foot[1], -1.08)
    asc = common.empty(f"{name}-ascent", col, root, (0, 0, LAND_H))
    ae = common.mesh_object(f"{name}-asc-engine", r7._chamber(0.22, 0.5), col, nozzle, asc, smooth_angle=50)
    ae.location = (0, 0, 0.0)
    common.mesh_object(f"{name}-ascent-shell", common.lathe([(DA_R, 0.0), (1.15, ASC_H), (0.0, ASC_H)], 64), col, white, asc,
                       smooth_angle=30)
    for k in range(8):                                    # the dark panels
        a = 2 * math.pi * k / 8 + math.pi / 8
        for z0, z1, r0, r1, par in ((0.4, 2.0, DA_R + 0.13, DA_R + 0.02, land), (0.3, 1.6, DA_R - 0.18, 1.45, asc)):
            p = common.mesh_object(f"{name}-panel{k}-{z0}", common.box((0.03, 0.55, z1 - z0), (0, 0, 0)), col, dark, par)
            r = (r0 + r1) / 2 + 0.04
            p.matrix_basis = (Matrix.Translation((r * math.cos(a), r * math.sin(a), (z0 + z1) / 2)) @ Matrix.Rotation(a, 4, "Z")
                              @ Matrix.Rotation(-math.atan2(r0 - r1, z1 - z0), 4, "Y"))
    g = gemini.build(col, root, name="gm")
    g.location = (0, 0, LAND_H + ASC_H - gemini.CAPSULE_AT)
    for nm in ("gm-equipment", "gm-retro"):
        for o in [bpy.data.objects[nm]] + list(bpy.data.objects[nm].children_recursive):
            o.hide_render = True
    return root


def langley(col, parent=None, name="ll"):
    """The Langley lander (a one-man open lander, the size of a small car): a round deck on four spherical tanks, the seat and
    its console on top, the engine under it, four legs folded up *(from the art; no drawings)*. With the user's model
    (`LW_GLP_MODEL=` for ours) its legs out (craft_models.langley)."""
    if LPM_MODEL:
        return craft_models.langley(col, parent, name)
    metal = common.material(f"{name}-metal", (0.72, 0.72, 0.7), roughness=0.4, metallic=0.6)
    gold = common.material(f"{name}-gold", (0.72, 0.5, 0.2), roughness=0.4, metallic=1.0)
    dark = common.material(f"{name}-dark", (0.1, 0.1, 0.1), roughness=0.5)
    nozzle = common.material(f"{name}-nozzle", (0.08, 0.06, 0.05), roughness=0.4, metallic=0.9)
    root = common.empty(name, col, parent)
    common.mesh_object(f"{name}-deck", common.lathe([(0.0, 0.5), (1.0, 0.5), (1.0, 0.6), (0.0, 0.6)], 6), col, gold, root)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        b = bmesh.new()
        bmesh.ops.create_uvsphere(b, u_segments=20, v_segments=10, radius=0.3)
        common.mesh_object(f"{name}-tank{k}", b, col, metal, root, smooth_angle=60).location = (0.6 * math.cos(a), 0.6 * math.sin(a), 0.25)
        leg = bmesh.new()
        common.beam((0.95 * math.cos(a), 0.95 * math.sin(a), 0.5), (1.1 * math.cos(a), 1.1 * math.sin(a), 1.4), 0.04, leg)
        common.mesh_object(f"{name}-leg{k}", leg, col, metal, root)
    common.mesh_object(f"{name}-seat", common.box((0.5, 0.5, 0.12), (0.0, 0.0, 0.7)), col, dark, root)
    common.mesh_object(f"{name}-back", common.box((0.1, 0.5, 0.6), (-0.25, 0.0, 1.0)), col, dark, root)
    common.mesh_object(f"{name}-console", common.box((0.12, 0.4, 0.35), (0.45, 0.0, 0.85)), col, metal, root)
    e = common.mesh_object(f"{name}-engine", r7._chamber(0.22, 0.5), col, nozzle, root, smooth_angle=50)
    e.location = (0, 0, 0.1)
    return root


def eor(col, parent=None, name="eor", lander=True, holder=None):
    """Gemini EOR's stack (the user's art): Gemini (its capsule and retro section) on a white service module, the lander's open
    bay behind it, a flared skirt with the engine aft. `eor-trunk` is everything but Gemini (its way home lets it go). With
    the user's model (`LW_GLP_MODEL=` for ours): its open end LPM_AT up, its launch adapter to `holder` (craft_models.eor),
    Gemini's capsule alone on its rim, turned with it."""
    if LPM_MODEL:
        root = craft_models.eor(col, parent, name, lander, holder)
        root.location = (0, 0, LPM_AT)
        g = gemini.build(col, root)
        g.location = (0, 0, craft_models.glp_gemini_z("eor"))
        g.rotation_euler = (0, 0, craft_models.GLP_YAW)
        for nm in ("gm-equipment", "gm-retro"):
            for o in [bpy.data.objects[nm]] + list(bpy.data.objects[nm].children_recursive):
                o.hide_render = True
        return root
    white = common.material(f"{name}-white", (0.86, 0.86, 0.84), roughness=0.5)
    dark = common.material(f"{name}-dark", (0.1, 0.1, 0.11), roughness=0.5)
    nozzle = common.material(f"{name}-nozzle", (0.08, 0.06, 0.05), roughness=0.4, metallic=0.9)
    root = common.empty(name, col, parent)
    trunk = common.empty(f"{name}-trunk", col, root)
    common.mesh_object(f"{name}-skirt", common.lathe([(2.3, EOR_SKIRT[0]), (1.5, EOR_SKIRT[1])], 64), col, white, trunk, smooth_angle=30)
    for k in range(8):                                    # its dark panels
        a = 2 * math.pi * k / 8
        p = common.mesh_object(f"{name}-panel{k}", common.box((0.04, 0.7, 2.0), (0, 0, 0)), col, dark, trunk)
        p.matrix_basis = (Matrix.Translation((1.95 * math.cos(a), 1.95 * math.sin(a), 1.1)) @ Matrix.Rotation(a, 4, "Z")
                          @ Matrix.Rotation(-math.atan2(0.8, 2.2), 4, "Y"))
    e = common.mesh_object(f"{name}-engine", r7._chamber(0.5, 1.1), col, nozzle, trunk, smooth_angle=50)
    e.location = (0, 0, EOR_SKIRT[0] + 0.3)
    bay = bmesh.new()
    for k in range(8):
        a = 2 * math.pi * k / 8 + math.pi / 8
        common.beam((1.5 * math.cos(a), 1.5 * math.sin(a), EOR_BAY[0]), (1.5 * math.cos(a), 1.5 * math.sin(a), EOR_BAY[1]), 0.05, bay)
    common.mesh_object(f"{name}-bay", bay, col, dark, trunk)
    common.mesh_object(f"{name}-bay-floor", common.lathe([(0.0, EOR_BAY[0]), (1.5, EOR_BAY[0]), (1.5, EOR_BAY[0] + 0.08), (0.0, EOR_BAY[0] + 0.08)], 48),
                       col, dark, trunk)
    common.mesh_object(f"{name}-sm", common.lathe([(0.0, EOR_SM[0]), (1.5, EOR_SM[0]), (1.5, EOR_SM[1]), (0.0, EOR_SM[1])], 64), col, white, trunk,
                       smooth_angle=30)
    g = gemini.build(col, root)
    g.location = (0, 0, EOR_SM[1] - gemini.EQUIP[1])
    for o in [bpy.data.objects["gm-equipment"]] + list(bpy.data.objects["gm-equipment"].children_recursive):
        o.hide_render = True
    if lander:
        langley(col, root).location = (0, 0, EOR_BAY[0] + 0.1)
    return root


def stack(top, col, parent=None):
    """The stack in orbit (or on the rocket), its root at its tail."""
    if top in ("gemini-transtage", "transtage"):
        root = common.empty("stack", col, parent)
        transtage(col, root, cone=top == "transtage")
        if top == "gemini-transtage":
            gemini.build(col, root).location = (0, 0, TT_L)
        return root
    if top == "lpm" and LPM_MODEL:                        # (its adapter stays on the rocket: under the stack's holder)
        root = common.empty("stack", col, parent)
        craft_models.lpm(col, root, holder=parent).location = (0, 0, LPM_AT)
        _lpm_gemini(col, root, LPM_AT)
        return root
    if top == "lpm":
        root = common.empty("stack", col, parent)
        lpm(col, root)
        gemini.build(col, root).location = (0, 0, LPM_H)
        return root
    if top == "lpm-centaur" and LPM_MODEL:                # (the spacer ring and the adapter on the Centaur's payload ring)
        root = common.empty("stack", col, parent)
        ce = centaur(col, root)
        z = CE_L + craft_models.GLP_CR + LPM_AT
        craft_models.lpm(col, root, holder=ce, at=(0, 0, CE_L), centaur=True).location = (0, 0, z)
        _lpm_gemini(col, root, z)
        return root
    if top == "lpm-centaur":                              # the module and Gemini on the Centaur (the Saturn IB's third stage)
        root = common.empty("stack", col, parent)
        centaur(col, root)
        lpm(col, root).location = (0, 0, CE_L)
        gemini.build(col, root).location = (0, 0, CE_L + LPM_H)
        return root
    if top == "eor":
        root = common.empty("stack", col, parent)
        eor(col, root, holder=parent)
        return root
    if top == "da-stack" and LPM_MODEL:                   # (the model's retrograde module the stage, its adapter on the rocket)
        root = common.empty("stack", col, parent)
        direct(col, root, retro=True, holder=parent).location = (0, 0, HS_TOP)
        return root
    if top == "da-stack":                                 # the direct-ascent craft on its hydrogen stage (3.05 m, 9.1 m, two engines)
        root = common.empty("stack", col, parent)
        white = common.material("hs-white", (0.86, 0.86, 0.84), roughness=0.5)
        nz = common.material("hs-nozzle", (0.08, 0.06, 0.05), roughness=0.4, metallic=0.9)
        hs = common.empty("hs", col, root)
        common.mesh_object("hs-body", common.lathe([(0.0, 0.0), (1.525, 0.0), (1.525, 9.1), (DA_R + 0.15, 9.7), (0.0, 9.7)], 64), col, white, hs,
                           smooth_angle=30)
        for k, x in enumerate((0.55, -0.55)):
            e = common.mesh_object(f"hs-engine{k}", r7._chamber(0.4, 1.1), col, nz, hs, smooth_angle=50)
            e.location = (x, 0, 0.0)
        direct(col, root).location = (0, 0, 9.7)
        return root
    if top == "da-asc":                                   # the ascent module and the capsule, the landing module left on the Moon
        root = common.empty("stack", col, parent)
        g = direct(col, root)
        g.location = (0, 0, -LAND_H)
        for o in [bpy.data.objects["gd-landing"]] + list(bpy.data.objects["gd-landing"].children_recursive):
            o.hide_render = True
        return root
    if top == "da-legs":
        root = common.empty("stack", col, parent)
        direct(col, root, legs=True)
        return root
    root = common.empty("stack", col, parent)
    if LPM_MODEL:                                         # (its adapter on the rocket, under the landing module)
        direct(col, root, holder=parent).location = (0, 0, craft_models.DA_AD)
        return root
    direct(col, root)
    return root


if __name__ == "__main__":
    c = common.collection("lg")
    for k, t in enumerate(("gemini-transtage", "transtage", "lpm")):
        stack(t, c).location = (k * 6.0, 0, 0)
