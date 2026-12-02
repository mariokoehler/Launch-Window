"""The Scout B (1970, the Orbiting Frog Otolith's): four solid stages, Algol, Castor, Antares, Altair,
under a heat shield; four fins at the base with tip control surfaces and jet vanes in the Algol's
exhaust.

Sizes (Wikipedia's Scout family and Algol pages, NASA's Scout fact sheet, designation-systems.net):
the Algol about 9.4 m by 1.01 m; the Castor about 6.1 m and the Antares about 3 m, both 0.76 m
across; the Altair about 1.8 m by 0.46 m, inside the heat shield with the payload; about 23 m in all.
The paint: white with black roll bands *(check against photographs)*.

`build(col)` returns the root at the Algol's nozzle exit. Children: `scout-stage1..4` (each an empty
at its stage's base, the stages above parented in turn so a staging lets go of everything above),
`scout-shield-a/-b` (the heat shield's halves), `scout-payload` (an empty at the payload's base).

With `LW_SCOUT_MODEL` on (craft_models.py), the user's Scout B model (2026-12-02) wears it: its stations replace the
ones below (`MODEL`): 25.1 m in all, each interstage carried by the stage above it (the second and third stages' nozzles
inside their own skirts), the heat shield 0.86 m across from 21.35 m, the umbilical plug on the front (-Y) at 9.6 m.
Our meshes stay, hidden, as the moving parts' holders.
"""
import math

import bmesh
import bpy

import common
import craft_models
import r7

S1 = (0.0, 9.4, 0.505)
S2 = (9.6, 15.7, 0.38)
S3 = (15.9, 18.9, 0.38)
S4 = (19.0, 20.8, 0.23)
SHIELD = (18.95, 23.3, 0.44)
CG = 6.5
EXIT_R = (0.38, 0.28, 0.28, 0.17)       # each motor's flame at its exit
SHIELD_HINGE_R = 0.0                    # where a heat-shield half swings, out from the axis (ours: on it)
PLUG = (-0.5, 0.0, 6.0)                 # the umbilical's plug (the root's frame)
MODEL = craft_models.SCOUT_ON
if MODEL:                               # the model's (craft_models.SB_*; its spec.py)
    S1 = (0.0, 10.8, 0.505)
    S2 = (10.8, 17.7, 0.395)
    S3 = (17.7, 21.1, 0.39)
    S4 = (21.1, craft_models.SB_TOP, 0.25)
    SHIELD = (craft_models.SB_SHIELD[1], craft_models.SB_SHIELD[2], craft_models.SB_SHIELD[0])
    CG = 7.0
    EXIT_R = tuple(r for _, r in craft_models.SB_EXITS)
    SHIELD_HINGE_R = craft_models.SB_SHIELD[0]
    PLUG = craft_models.SB_PLUG


def build(col, name="scout"):
    white = r7._painted("scout-white", (0.84, 0.84, 0.82), frost=None)
    black = common.material("scout-black", (0.03, 0.03, 0.035), roughness=0.5)
    metal = common.material("scout-metal", (0.5, 0.5, 0.48), roughness=0.35, metallic=0.8)
    nozzle = common.material("scout-nozzle", (0.07, 0.06, 0.05), roughness=0.4, metallic=0.9)
    root = common.empty(name, col)
    prev = root
    stages = []
    for k, (z0, z1, r) in enumerate((S1, S2, S3, S4)):
        st = common.empty(f"{name}-stage{k + 1}", col, prev, (0, 0, z0 - (stages[-1][0] if stages else 0.0)))
        stages.append((z0, st))
        body = common.lathe([(0.0, 0.0), (r * 0.8, 0.0), (r, 0.25), (r, z1 - z0), (0.0, z1 - z0)], 64)
        common.mesh_object(f"{name}-stage{k + 1}-body", body, col, white, st, smooth_angle=30)
        for zb in (0.3 * (z1 - z0), 0.75 * (z1 - z0)):
            band = common.lathe([(r + 0.006, zb), (r + 0.006, zb + 0.25)], 64)
            common.mesh_object(f"{name}-stage{k + 1}-band{zb:.1f}", band, col, black, st, smooth_angle=30)
        nz = common.mesh_object(f"{name}-stage{k + 1}-chamber", r7._chamber(r * 0.75, r * 1.6), col, nozzle, st,
                                smooth_angle=50)
        nz.location = (0, 0, -r * 1.5 if k else -0.25)
        if k:                                                     # the interstage transition to the stage below
            below = (S1, S2, S3)[k - 1][2]
            skirt = common.lathe([(below, -0.2), (r, 0.05)], 64)
            common.mesh_object(f"{name}-stage{k + 1}-skirt", skirt, col, white, st, smooth_angle=30)
        prev = st
    s1 = stages[0][1]
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        fin = common.prism([(0.48, 0.2), (0.48, 2.6), (1.55, 0.9), (1.55, 0.2)], 0.08)
        f = common.mesh_object(f"{name}-fin{k}", fin, col, white, s1)
        f.rotation_euler = (0, 0, a)
        tip = common.prism([(1.55, 0.1), (1.55, 1.0), (1.85, 0.95), (1.85, 0.15)], 0.06)
        t = common.mesh_object(f"{name}-fin{k}-tip", tip, col, black, s1)
        t.rotation_euler = (0, 0, a)
    # the heat shield over the Altair and the payload, in two halves
    s4 = stages[3][1]
    prof = [(0.0, SHIELD[0]), (SHIELD[2], SHIELD[0]), (SHIELD[2], SHIELD[1] - 1.3), (0.3, SHIELD[1] - 0.45),
            (0.12, SHIELD[1] - 0.05), (0.0, SHIELD[1])]
    for side, half in ((1, "a"), (-1, "b")):
        bm = common.lathe([(r_, z - S4[0]) for r_, z in prof], 48)
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, 0), plane_no=(side, 0, 0), clear_inner=True)
        common.mesh_object(f"{name}-shield-{half}", bm, col, white, s4, smooth_angle=35)
    common.empty(f"{name}-payload", col, s4, (0, 0, S4[1] - S4[0]))
    if MODEL:
        craft_models.scout_b(name)
    return root


def stage(k, name="scout"):
    return bpy.data.objects[f"{name}-stage{k}"]


if __name__ == "__main__":
    build(common.collection("scout"))
