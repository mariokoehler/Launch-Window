"""The Soviet E-1 Moon probe (Luna 1 and Luna 2, 1959): a polished sphere of aluminium-magnesium alloy
about 1.2 m across *(check)*, four whip antennas from one hemisphere and a rigid one, a magnetometer
on a boom; inside, the instruments and (Luna 2) the pennants of the Soviet coat of arms, never shown
here (Wikipedia's Luna 1 and Luna 2; NASA's NSSDCA pages).

`build(col, parent=None)` returns the root at the sphere's centre, +Z its antennas' side, the whips out;
`set_open(u)` folds them (0: swept back down along the sphere, under the fairing) or opens them (1).
"""
import math

import bmesh
import bpy

import common

R = 0.6
OPEN = math.radians(35)          # the whips out from the antennas' side
FOLDED = math.radians(168)       # swept back down along the sphere, under the fairing


def build(col, parent=None, name="luna"):
    shell = common.material(f"{name}-shell", (0.85, 0.84, 0.82), roughness=0.38, metallic=1.0)   # polished, but not a mirror of black space
    rod = common.material(f"{name}-rod", (0.7, 0.7, 0.68), roughness=0.3, metallic=1.0)
    dark = common.material(f"{name}-dark", (0.08, 0.08, 0.08), roughness=0.5)
    root = common.empty(name, col, parent)
    b = bmesh.new()
    bmesh.ops.create_uvsphere(b, u_segments=64, v_segments=32, radius=R)
    common.mesh_object(f"{name}-sphere", b, col, shell, root, smooth_angle=80)
    common.mesh_object(f"{name}-ring", common.lathe([(R + 0.01, -0.03), (R + 0.01, 0.03)], 64), col, dark, root)
    common.mesh_object(f"{name}-hatch", common.lathe([(0.0, R - 0.02), (0.18, R - 0.02), (0.15, R + 0.05), (0.0, R + 0.06)], 32), col,
                       rod, root, smooth_angle=40)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        h = common.empty(f"{name}-whip{k}", col, root, (0.42 * math.cos(a), 0.42 * math.sin(a), 0.42))
        h.rotation_euler = (0, 0, a)
        bm = bmesh.new()
        common.beam((0, 0, 0), (0, 0, 2.2), 0.012, bm)
        common.mesh_object(f"{name}-whip{k}-rod", bm, col, rod, h)
        common.mesh_object(f"{name}-whip{k}-base", common.lathe([(0.0, 0.0), (0.03, 0.0), (0.03, 0.08), (0.0, 0.08)], 12), col, dark, h)
    stiff = bmesh.new()
    common.beam((0, 0, R), (0, 0, R + 1.0), 0.02, stiff)
    common.mesh_object(f"{name}-mast", stiff, col, rod, root)
    boom = bmesh.new()
    common.beam((R * 0.7, 0, -R * 0.7), (R + 0.9, 0, -R - 0.6), 0.015, boom)
    common.mesh_object(f"{name}-boom", boom, col, rod, root)
    common.mesh_object(f"{name}-magnetometer", common.lathe([(0.0, 0.0), (0.05, 0.0), (0.05, 0.25), (0.0, 0.25)], 16), col, dark, root) \
        .location = (R + 0.9, 0, -R - 0.85)
    set_open(1.0, name)
    return root


def whips(name="luna"):
    return [bpy.data.objects[f"{name}-whip{k}"] for k in range(4)]


def set_open(u, name="luna"):
    """The whips folded back along the sphere (0, for the fairing) or swung out (1)."""
    for w in whips(name):
        w.rotation_euler.y = FOLDED * (1 - u) + OPEN * u          # (about the hinge's Y: + tips the rod outward)


if __name__ == "__main__":
    build(common.collection("luna"))
