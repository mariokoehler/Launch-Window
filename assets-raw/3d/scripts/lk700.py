"""The LK-700 (Chelomei's direct-ascent lunar craft, 1964-, never built; design.md §1.1), as the user's mission art draws it
for its Earth-orbit tests: the capsule in front (a cone, from the LK-1's return capsule: its heat shield at its base, two
windows, an antenna on its nose), the return stage behind it (a white cylinder), a dark lattice interstage, and the landing
stage aft (a wider cylinder, its six legs folded along it as rails) *(proportions from the art; no drawings)*.

`build(col, parent=None, name="lk7")` returns the root at the landing stage's aft end, +Z forward. Names: `lk7-capsule` (an empty
at its heat shield, +Z its nose), `lk7-return`, `lk7-landing` (with the interstage: the retro pack the jettison lets go),
`lk7-engine` (the landing stage's engine, its exit at the root). `CAPSULE_AT` the heat shield above the root.
"""
import math

import bmesh

import common
import r7

LAND, TRUSS, RET = (0.0, 3.8), (3.8, 4.8), (4.8, 8.0)
CAPSULE_AT = 8.0
CAP_H, CAP_R = 2.5, 1.4

import craft_models  # noqa: E402
if craft_models.LK700_ON:                                 # (the user's model: its capsule's seat and size)
    CAPSULE_AT, CAP_H, CAP_R = craft_models.LK7M_CAP_AT, craft_models.LK7M_CAP_H, craft_models.LK7M_CAP_R


def build(col, parent=None, name="lk7", lunar=False):
    white = common.material(f"{name}-white", (0.86, 0.86, 0.84), roughness=0.5)
    dark = common.material(f"{name}-dark", (0.1, 0.1, 0.12), roughness=0.5, metallic=0.3)
    shield = common.material(f"{name}-shield", (0.35, 0.27, 0.2), roughness=0.75)
    glass = common.material(f"{name}-glass", (0.02, 0.03, 0.05), roughness=0.05, metallic=0.2, Coat_Weight=0.8)
    nozzle = common.material(f"{name}-nozzle", (0.08, 0.06, 0.05), roughness=0.4, metallic=0.9)
    band = dark
    import surface
    if surface.ART:                      # (2026-11-30) the configuration art's: white tiles with fine seams, navy bands, a blue window
        white = surface.paint(f"{name}-white", (0.84, 0.84, 0.82), roughness=0.38, metallic=0.1, panel=(0.75, 0.55), radius=1.5,
                              lines=0.005, grime=0.06)
        band = common.material(f"{name}-navy", (0.035, 0.05, 0.13), roughness=0.35, metallic=0.3)
        glass = common.material(f"{name}-glass", (0.04, 0.09, 0.22), roughness=0.04, metallic=0.2, Coat_Weight=0.8)
    if surface.WEAR:
        surface.wear(white, "paint", bare=(0.62, 0.62, 0.6))
    root = common.empty(name, col, parent)
    land = common.empty(f"{name}-landing", col, root)
    common.mesh_object(f"{name}-landing-body", common.lathe([(0.0, LAND[0]), (1.55, LAND[0]), (1.55, LAND[1]), (0.0, LAND[1])], 64), col, white,
                       land, smooth_angle=30)
    for k in range(6):                                    # the folded legs
        a = 2 * math.pi * k / 6
        leg = bmesh.new()
        common.beam((1.65 * math.cos(a), 1.65 * math.sin(a), 0.3), (1.65 * math.cos(a), 1.65 * math.sin(a), LAND[1] + 0.6), 0.06, leg)
        common.mesh_object(f"{name}-leg{k}", leg, col, dark, land)
    t = bmesh.new()
    for k in range(10):
        a, b = 2 * math.pi * k / 10, 2 * math.pi * (k + 1) / 10
        common.beam((1.4 * math.cos(a), 1.4 * math.sin(a), TRUSS[0]), (1.4 * math.cos(b), 1.4 * math.sin(b), TRUSS[1]), 0.05, t)
        common.beam((1.4 * math.cos(b), 1.4 * math.sin(b), TRUSS[0]), (1.4 * math.cos(a), 1.4 * math.sin(a), TRUSS[1]), 0.05, t)
    common.mesh_object(f"{name}-truss", t, col, dark, land)
    e = common.mesh_object(f"{name}-engine", r7._chamber(0.45, 1.0), col, nozzle, land, smooth_angle=50)
    e.location = (0, 0, 0.0)
    ret = common.empty(f"{name}-return", col, root)
    common.mesh_object(f"{name}-return-body", common.lathe([(0.0, RET[0]), (1.5, RET[0]), (1.5, RET[1]), (0.0, RET[1])], 64), col, white, ret,
                       smooth_angle=30)
    common.mesh_object(f"{name}-return-band", common.lathe([(1.51, RET[1] - 0.25), (1.51, RET[1] - 0.12)], 64), col, band, ret, smooth_angle=30)
    if surface.ART:                                       # (the art's double stripe round the landing stage)
        for z in (LAND[1] - 1.3, LAND[1] - 1.1):
            common.mesh_object(f"{name}-landing-band{z:.1f}", common.lathe([(1.56, z), (1.56, z + 0.1)], 64), col, band, land,
                               smooth_angle=30)
    re = common.mesh_object(f"{name}-return-engine", r7._chamber(0.3, 0.6), col, nozzle, ret, smooth_angle=50)
    re.location = (0, 0, RET[0])
    cap = common.empty(f"{name}-capsule", col, root, (0, 0, CAPSULE_AT))
    common.mesh_object(f"{name}-capsule-shield", common.lathe([(0.0, -0.08), (CAP_R - 0.02, -0.05), (CAP_R, 0.02), (0.0, 0.02)], 64), col, shield,
                       cap, smooth_angle=50)
    common.mesh_object(f"{name}-capsule-body", common.lathe([(CAP_R, 0.02), (CAP_R, 0.5), (0.45, CAP_H), (0.0, CAP_H)], 64), col, white, cap,
                       smooth_angle=25)
    for k, az in enumerate((0.4, -0.4)):
        w = common.mesh_object(f"{name}-window{k}", common.lathe([(0.0, 0.0), (0.16, 0.0), (0.16, 0.03), (0.0, 0.03)], 20), col, glass, cap,
                               smooth_angle=60)
        from mathutils import Vector
        n = Vector((math.cos(az), math.sin(az), 0.55)).normalized()
        w.location = (1.05 * math.cos(az), 1.05 * math.sin(az), 1.0)
        w.rotation_euler = Vector((0, 0, 1)).rotation_difference(n).to_euler()
    ant = bmesh.new()
    common.beam((0, 0, CAP_H), (0, 0, CAP_H + 0.6), 0.04, ant)
    common.mesh_object(f"{name}-antenna", ant, col, dark, cap)
    dish = common.mesh_object(f"{name}-dish", common.lathe([(0.0, 0.0), (0.3, 0.06), (0.32, 0.08), (0.0, 0.02)], 24), col, white, cap,
                              smooth_angle=40)
    dish.location = (0, 0, CAP_H + 0.6)
    if craft_models.LK700_ON:                             # (the user's model: craft_models.lk700_model; `lunar` its legs out)
        craft_models.lk700_model(root, name, parent, lunar)
    return root


if __name__ == "__main__":
    build(common.collection("lk7"))
