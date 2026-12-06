"""The LK, the Soviet lunar lander (1970-71's T2K tests in Earth orbit; design.md §1.1): about 5.2 m tall, 4.5 m across on its
legs. The landing unit (LPU): a cross-braced frame with its tanks and, on the Moon, four legs with round pads (the T2K flew
without them: `legs=False`); on it the Blok E (the engine unit: one main nozzle and the backup's two either side, which served
both the landing and the lift-off) and on that the cabin, a squashed sphere about 2.3 m across with its big window, its hatch,
the attitude thrusters on short booms and the Kontakt docking plate on top *(shapes from the user's mission art and the facts;
not surveyed)*.

`build(col, parent=None, name="lk", legs=False)` returns the root at the landing unit's base, +Z up. Names: `lk-lpu` (the landing
unit, left behind at the lift-off), `lk-asc` (the ascent stage: the Blok E and the cabin), `lk-main`, `lk-backup0`/`1` (the
nozzles' exits, burning along -Z). `H_LPU` the ascent stage's base above the root.
"""
import math

import bmesh
import bpy
from mathutils import Matrix

import common
import r7

H_LPU = 1.4
import craft_models  # noqa: E402
if craft_models.L3LK_ON:     # (the user's LK: craft_models.lk_model; its Block E's base, the separation plane)
    H_LPU = craft_models.LKM_SEP
H_E = 1.0                # the Blok E
CAB_R = 1.15


def build(col, parent=None, name="lk", legs=False):
    metal = common.material(f"{name}-metal", (0.74, 0.74, 0.72), roughness=0.45, metallic=0.45)      # (less mirror: it read black)
    gold = common.material(f"{name}-gold", (0.72, 0.5, 0.2), roughness=0.4, metallic=1.0)
    grey = common.material(f"{name}-grey", (0.5, 0.5, 0.5), roughness=0.5, metallic=0.5)
    dark = common.material(f"{name}-dark", (0.08, 0.08, 0.09), roughness=0.5)
    glass = common.material(f"{name}-glass", (0.02, 0.03, 0.05), roughness=0.05, metallic=0.2, Coat_Weight=0.8)
    nozzle = common.material(f"{name}-nozzle", (0.08, 0.06, 0.05), roughness=0.4, metallic=0.9)
    import surface
    if surface.ART:                      # (2026-11-30) the configuration art's: the cabin and tanks satin-polished silver, gold foil,
        metal = surface.metal(f"{name}-metal", (0.84, 0.84, 0.82), roughness=0.1)          # a blue-tinted window
        gold = surface.foil(f"{name}-gold", (0.78, 0.56, 0.22), roughness=0.3)
        grey = surface.paint(f"{name}-grey", (0.5, 0.5, 0.5), roughness=0.35, metallic=0.6, panel=(0.6, 0.6), radius=1.0, lines=0.004)
        glass = common.material(f"{name}-glass", (0.04, 0.09, 0.22), roughness=0.04, metallic=0.2, Coat_Weight=0.8)
    if surface.WEAR:
        surface.wear(metal, "metal", bare=(0.92, 0.92, 0.9))
        surface.wear(grey, "paint", bare=(0.8, 0.8, 0.78))
    root = common.empty(name, col, parent)
    lpu = common.empty(f"{name}-lpu", col, root)
    frame = bmesh.new()
    for k in range(4):                                    # a square frame top and bottom, its uprights and diagonals
        a, b = math.pi / 4 + k * math.pi / 2, math.pi / 4 + (k + 1) * math.pi / 2
        for z in (0.15, H_LPU - 0.1):
            common.beam((1.3 * math.cos(a), 1.3 * math.sin(a), z), (1.3 * math.cos(b), 1.3 * math.sin(b), z), 0.05, frame)
        common.beam((1.3 * math.cos(a), 1.3 * math.sin(a), 0.15), (1.3 * math.cos(a), 1.3 * math.sin(a), H_LPU - 0.1), 0.05, frame)
        common.beam((1.3 * math.cos(a), 1.3 * math.sin(a), 0.15), (1.3 * math.cos(b), 1.3 * math.sin(b), H_LPU - 0.1), 0.035, frame)
    common.mesh_object(f"{name}-lpu-frame", frame, col, grey, lpu)
    common.mesh_object(f"{name}-lpu-deck", common.lathe([(0.0, H_LPU - 0.12), (1.2, H_LPU - 0.12), (1.2, H_LPU - 0.04), (0.0, H_LPU - 0.04)], 4),
                       col, gold, lpu).rotation_euler = (0, 0, math.pi / 4)
    for k in range(4):                                    # its tanks and equipment boxes in the frame
        a = k * math.pi / 2
        b = bmesh.new()
        bmesh.ops.create_uvsphere(b, u_segments=20, v_segments=10, radius=0.38)
        o = common.mesh_object(f"{name}-lpu-tank{k}", b, col, metal, lpu, smooth_angle=60)
        o.location = (0.75 * math.cos(a), 0.75 * math.sin(a), 0.75)
    if legs:
        for k in range(4):
            a = math.pi / 4 + k * math.pi / 2
            leg = bmesh.new()
            top = (1.3 * math.cos(a), 1.3 * math.sin(a), H_LPU - 0.2)
            foot = (2.2 * math.cos(a), 2.2 * math.sin(a), -0.3)
            common.beam(top, foot, 0.07, leg)
            common.beam((1.3 * math.cos(a), 1.3 * math.sin(a), 0.2), foot, 0.05, leg)
            common.mesh_object(f"{name}-leg{k}", leg, col, grey, lpu)
            pad = common.mesh_object(f"{name}-pad{k}", common.lathe([(0.0, 0.0), (0.42, 0.0), (0.38, 0.08), (0.0, 0.1)], 24), col, grey, lpu,
                                     smooth_angle=40)
            pad.location = (foot[0], foot[1], -0.38)
    asc = common.empty(f"{name}-asc", col, root, (0, 0, H_LPU))
    common.mesh_object(f"{name}-blocke", common.lathe([(0.0, 0.0), (0.75, 0.0), (0.85, 0.35), (0.85, H_E), (0.0, H_E)], 32), col, metal, asc,
                       smooth_angle=30)
    for nm, x, r in (("main", 0.0, 0.32), ("backup0", 0.55, 0.16), ("backup1", -0.55, 0.16)):
        e = common.mesh_object(f"{name}-{nm}", r7._chamber(r, r * 2.4), col, nozzle, asc, smooth_angle=50)
        e.location = (x, 0, 0.05)
    cab = common.empty(f"{name}-cabin", col, asc, (0, 0, H_E + CAB_R * 0.85))
    b = bmesh.new()
    bmesh.ops.create_uvsphere(b, u_segments=48, v_segments=24, radius=CAB_R)
    body = common.mesh_object(f"{name}-cabin-body", b, col, metal, cab, smooth_angle=60)
    body.scale = (1.0, 1.0, 0.88)
    w = common.mesh_object(f"{name}-window", common.lathe([(0.0, 0.0), (0.32, 0.0), (0.32, 0.04), (0.0, 0.04)], 32), col, glass, cab,
                           smooth_angle=60)
    w.matrix_basis = Matrix.Rotation(math.radians(-60), 4, "Y") @ Matrix.Translation((0, 0, CAB_R * 0.93))
    w.matrix_basis = Matrix.Rotation(math.radians(-25), 4, "Z") @ Matrix.Rotation(math.radians(75), 4, "Y") @ Matrix.Translation((0, 0, CAB_R * 0.9))
    h = common.mesh_object(f"{name}-hatch", common.lathe([(0.0, 0.0), (0.4, 0.0), (0.4, 0.04), (0.0, 0.04)], 32), col, dark, cab,
                           smooth_angle=60)
    h.matrix_basis = Matrix.Rotation(math.radians(70), 4, "Z") @ Matrix.Rotation(math.radians(80), 4, "Y") @ Matrix.Translation((0, 0, CAB_R * 0.9))
    common.mesh_object(f"{name}-kontakt", common.lathe([(0.0, 0.0), (0.55, 0.0), (0.55, 0.05), (0.0, 0.05)], 6), col, gold, cab).location = \
        (0, 0, CAB_R * 0.88)
    bay = common.mesh_object(f"{name}-bay", common.lathe([(0.0, 0.0), (0.5, 0.0), (0.5, 1.0), (0.0, 1.0)], 24), col, grey, cab, smooth_angle=30)
    bay.matrix_basis = Matrix.Rotation(math.radians(200), 4, "Z") @ Matrix.Translation((CAB_R * 0.75, 0, -0.6))
    for k in range(4):                                    # the attitude thrusters' pods on their booms
        a = k * math.pi / 2 + math.pi / 4
        boom = bmesh.new()
        common.beam((0.9 * math.cos(a), 0.9 * math.sin(a), -0.4), (1.22 * math.cos(a), 1.22 * math.sin(a), -0.4), 0.04, boom)
        common.mesh_object(f"{name}-boom{k}", boom, col, grey, cab)
        pod = common.mesh_object(f"{name}-pod{k}", common.box((0.18, 0.18, 0.22), (0, 0, 0)), col, grey, cab)
        pod.location = (1.25 * math.cos(a), 1.25 * math.sin(a), -0.4)       # (inside the fairing)
    if craft_models.L3LK_ON:
        craft_models.lk_model(root, name, legs)
    return root


if __name__ == "__main__":
    build(common.collection("lk"), legs=True)
