"""The lunar Gemini proposals' hardware (never built; drawn from the user's mission art in `assets-raw/Mission Configuration`):
- **the Transtage** (the Titan III's restartable top stage: 3.05 m across, 4.57 m long, two engines; design.md §1.1): a grey
  ribbed cylinder, its two bells at its tail; alone it carries a docking cone on its nose (the Transtage test's target);
- **Gemini on the Transtage** (the circumlunar heat-shield test): the spacecraft's adapter on the stage's nose;
- **Gemini with the lunar propulsion module** (`lpm`): a wide flared module behind the adapter, gold inside its open end,
  one big engine *(its size a guess from the art)*;
- **the direct-ascent craft** (`da`): the capsule on a white two-part trunk (the ascent module, a frustum, and the wider
  landing module), with dark panels and an engine at its base; no adapter *(proportions from the art)*.

`stack(top, col, parent=None)` builds one with its root at its tail (+Z through the nose): `top` "gemini-transtage", "transtage",
"lpm" or "da". `ENGINES[top]` names its engines' bells (each flame's origin, burning along -Z); `LENGTH[top]` its length; `SPLIT`
the Transtage's let-go (the heat-shield test's: its root `tt`).
"""
import math

import bmesh
import bpy

import common
import gemini
import r7
from mathutils import Matrix

TT_R, TT_L = 1.525, 4.57
LPM_H, LPM_R = 2.6, 2.3                  # the propulsion module's height and its open end's radius
ASC_H, LAND_H, DA_R = 2.2, 2.6, 2.1       # the direct-ascent craft's ascent and landing modules

ENGINES = {"gemini-transtage": ["tt-engine0", "tt-engine1"], "transtage": ["tt-engine0", "tt-engine1"], "lpm": ["lpm-engine"],
           "da": ["gd-engine"]}
LENGTH = {"gemini-transtage": TT_L + 5.7, "transtage": TT_L + 1.1, "lpm": LPM_H + 5.7, "da": LAND_H + ASC_H + 3.4}


def transtage(col, parent=None, name="tt", cone=False):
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


def direct(col, parent=None, name="gd"):
    white = common.material(f"{name}-white", (0.86, 0.86, 0.84), roughness=0.5)
    dark = common.material(f"{name}-dark", (0.08, 0.08, 0.09), roughness=0.45)
    nozzle = common.material(f"{name}-nozzle", (0.1, 0.09, 0.08), roughness=0.4, metallic=0.9)
    root = common.empty(name, col, parent)
    land = common.empty(f"{name}-landing", col, root)
    common.mesh_object(f"{name}-landing-shell", common.lathe([(0.0, 0.0), (DA_R + 0.15, 0.0), (DA_R, LAND_H), (0.0, LAND_H)], 64), col, white,
                       land, smooth_angle=30)
    e = common.mesh_object(f"{name}-engine", r7._chamber(0.35, 0.8), col, nozzle, land, smooth_angle=50)
    e.location = (0, 0, 0.1)
    asc = common.empty(f"{name}-ascent", col, root, (0, 0, LAND_H))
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


def stack(top, col, parent=None):
    """The stack in orbit (or on the rocket), its root at its tail."""
    if top in ("gemini-transtage", "transtage"):
        root = common.empty("stack", col, parent)
        transtage(col, root, cone=top == "transtage")
        if top == "gemini-transtage":
            gemini.build(col, root).location = (0, 0, TT_L)
        return root
    if top == "lpm":
        root = common.empty("stack", col, parent)
        lpm(col, root)
        gemini.build(col, root).location = (0, 0, LPM_H)
        return root
    root = common.empty("stack", col, parent)
    direct(col, root)
    return root


if __name__ == "__main__":
    c = common.collection("lg")
    for k, t in enumerate(("gemini-transtage", "transtage", "lpm")):
        stack(t, c).location = (k * 6.0, 0, 0)
