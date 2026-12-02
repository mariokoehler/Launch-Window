"""The Orbiting Frog Otolith spacecraft (1970): about 0.76 m across and 1.2 m long, an octagonal lower
section holding the electronics, a cylindrical upper section holding the Frog Otolith Experiment
Package (a sealed water-filled cylinder 0.46 m across with the centrifuge inside), four booms that
swing out after the yo-yo despin (to raise the spacecraft's inertia and keep its acceleration low),
and the two despin weights on their cables (Wikipedia's OFO; David Darling's encyclopedia; the
catalogue's two "OFO despin weight" objects). Details plausible, not surveyed.

`build(col)` returns (root, booms, weights): root at the base, +Z up the spacecraft; booms are pivots
at the octagon's top (rotate about their local Y to swing them out); weights are the yo-yo masses.
`package(col)` builds the experiment package alone (for the cutaway): (root, rotor).

With `LW_SCOUT_MODEL` on (craft_models.py), the user's OFO (2026-12-02) wears it: its four whip antennas are the booms
(hinged at the octagon's foot, stowed hanging down beside the fourth stage, swung up to 10 degrees below the horizontal);
the yo-yo masses stay ours, on the octagon's side.
"""
import math

import bmesh
import bpy

import common
import craft_models

R = 0.38
FOLD = (8.0, 90.0)          # the booms' swing (degrees from hanging down): folded, out
YOYO = (R, 0.3)             # the yo-yo masses' anchors: out from the axis, up from the base
MODEL = craft_models.SCOUT_ON
if MODEL:
    FOLD = (0.0, craft_models.SB_ANT[2])
    YOYO = (0.42, 0.12)


def build(col, name="ofo"):
    gold = common.material(f"{name}-gold", (0.78, 0.62, 0.3), roughness=0.45, metallic=0.85)
    cells = common.material(f"{name}-cells", (0.05, 0.07, 0.16), roughness=0.25, metallic=0.4)
    white = common.material(f"{name}-white", (0.85, 0.85, 0.83), roughness=0.45)
    metal = common.material(f"{name}-metal", (0.62, 0.62, 0.6), roughness=0.35, metallic=0.8)
    root = common.empty(name, col)
    octo = common.lathe([(0.0, 0.0), (R, 0.0), (R, 0.55), (0.0, 0.55)], 8)
    o = common.mesh_object(f"{name}-octagon", octo, col, cells, root)
    o.rotation_euler.z = math.pi / 8
    common.mesh_object(f"{name}-octagon-rims", common.lathe([(R + 0.01, 0.0), (R + 0.01, 0.04)], 8), col, gold, root)
    common.mesh_object(f"{name}-upper", common.lathe([(0.0, 0.55), (0.32, 0.55), (0.3, 1.05), (0.18, 1.2), (0.0, 1.2)], 48),
                       col, white, root, smooth_angle=35)
    common.mesh_object(f"{name}-band", common.lathe([(0.325, 0.6), (0.325, 0.72)], 48), col, gold, root, smooth_angle=35)
    booms = []
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        hr, hz = (craft_models.SB_ANT[0], craft_models.SB_ANT[1]) if MODEL else (R, 0.55)
        p = common.empty(f"{name}-boom{k}", col, root, (hr * math.cos(a), hr * math.sin(a), hz))
        p.rotation_euler = (0, 0, a)
        rod = bmesh.new()
        common.beam((0, 0, 0), (0, 0, -1.3), 0.025, rod)
        common.mesh_object(f"{name}-boom{k}-rod", rod, col, metal, p)
        common.mesh_object(f"{name}-boom{k}-end", common.box((0.07, 0.07, 0.1), (0, 0, -1.33)), col, gold, p)
        booms.append(p)
    weights = []
    for k in range(2):
        a = k * math.pi
        w = common.empty(f"{name}-yoyo{k}", col, root, (YOYO[0] * math.cos(a), YOYO[0] * math.sin(a), YOYO[1]))
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=0.05)
        common.mesh_object(f"{name}-yoyo{k}-mass", bm, col, metal, w, smooth_angle=60)
        weights.append(w)
    if MODEL:
        craft_models.ofo_b(name)
    return root, booms, weights


def fold(booms, frame, out=0.0):
    """Keys the booms: folded down along the octagon (out = 0) to straight out sideways (out = 1; the model's antennas
    to 10 degrees below)."""
    for p in booms:
        p.rotation_euler = (0, -math.radians(FOLD[0] + (FOLD[1] - FOLD[0]) * out), p.rotation_euler.z)
        p.keyframe_insert("rotation_euler", frame=frame)


def package(col, name="foep"):
    """The experiment package: a sealed cylinder of water, the centrifuge inside (a rotor with two
    small capsules for the frogs, seen as dark shapes through the water)."""
    glass = common.material(f"{name}-water", (0.55, 0.7, 0.8), roughness=0.05, Transmission_Weight=0.85,
                            Alpha=0.55)
    glass.surface_render_method = "BLENDED"
    metal = common.material(f"{name}-metal", (0.6, 0.6, 0.58), roughness=0.35, metallic=0.8)
    dark = common.material(f"{name}-frog", (0.06, 0.08, 0.05), roughness=0.6)
    root = common.empty(name, col)
    common.mesh_object(f"{name}-shell", common.lathe([(0.0, 0.0), (0.228, 0.0), (0.228, 0.457), (0.0, 0.457)], 48), col,
                       glass, root, smooth_angle=35)
    for z in (0.0, 0.43):
        common.mesh_object(f"{name}-cap{z}", common.lathe([(0.0, z), (0.235, z), (0.235, z + 0.03), (0.0, z + 0.03)], 48),
                           col, metal, root, smooth_angle=35)
    rotor = common.empty(f"{name}-rotor", col, root, (0, 0, 0.23))
    arm = bmesh.new()
    common.beam((-0.17, 0, 0), (0.17, 0, 0), 0.03, arm)
    common.beam((0, 0, -0.2), (0, 0, 0.2), 0.03, arm)
    common.mesh_object(f"{name}-arm", arm, col, metal, rotor)
    for side in (1, -1):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=8, radius=0.05)
        for v in bm.verts:
            v.co.x = v.co.x * 1.5 + side * 0.15
        common.mesh_object(f"{name}-frog{side}", bm, col, dark, rotor, smooth_angle=60)
    return root, rotor


if __name__ == "__main__":
    build(common.collection("ofo"))
