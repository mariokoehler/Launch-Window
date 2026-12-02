"""Biosatellite (1966-69): the adapter section (the satellite's body in orbit: 1.45 m across at its base)
and the re-entry vehicle on it (a bowl-shaped glass-fibre heat shield 1.02 m across, the blunt cone of
the recovery capsule inside it), about 2.06 m in all (the FAA's re-entry vehicle survey; planet4589's
Biosatellite 1 record; Wikipedia's Biosatellite program). The re-entry vehicle rides heat shield
forward; its retro-rocket sits on the shield's face and is thrown off after firing *(check the
retro-rocket's place)*.

`build(col)` returns (root, rv): the root at the adapter's base on the axis (+Z forward), `rv` the
re-entry vehicle (an empty at the joint, its heat shield along its +Z), with `biosat-retro` on it.

With `LW_DELTA_MODEL` on (craft_models.py) it wears the user's Biosatellite 1 (2026-12-02; `MODEL`), which settles the
retro-rocket's place: the A-45 sits in a thrust cone on the vehicle's base, inside the adapter, its nozzle aft (NASA's
Biosatellite B press kit, 1967: the vehicle spins up, fires the A-45 for ten seconds, despins and drops the burnt-out
cone, then the air turns it heat shield forward). `biosat-retro` is then at the base, the cone under it; the adapter
1.22 m, the vehicle 0.85 m.
"""
import math

import bmesh
import bpy

import common
import craft_models

ADAPTER = (0.0, 1.05)
RV_LEN = 1.0
SHIELD_R = 0.508
MODEL = craft_models.DELTA_ON
RETRO_EXIT = (RV_LEN - 0.04 + 0.5, True)    # the retro's exit on the vehicle's axis, and whether it fires forward (+Z)
if MODEL:                   # the model's (its spec.py: SSM_LEN, RV_LEN; the thrust cone 0.38 m below the base)
    ADAPTER = (0.0, 1.22)
    RV_LEN = 0.85
    RETRO_EXIT = (craft_models.DG_RV_CONE, False)


def build(col, name="biosat"):
    gold = common.material(f"{name}-gold", (0.8, 0.62, 0.3), roughness=0.5, metallic=0.8)
    white = common.material(f"{name}-white", (0.85, 0.85, 0.83), roughness=0.4)
    shield = common.material(f"{name}-shield", (0.42, 0.3, 0.2), roughness=0.75)
    metal = common.material(f"{name}-metal", (0.6, 0.6, 0.58), roughness=0.35, metallic=0.8)
    dark = common.material(f"{name}-dark", (0.06, 0.06, 0.06), roughness=0.5)
    root = common.empty(name, col)
    body = common.lathe([(0.0, 0.0), (0.725, 0.0), (0.725, 0.25), (0.62, ADAPTER[1]), (0.0, ADAPTER[1])], 64)
    common.mesh_object(f"{name}-adapter", body, col, gold, root, smooth_angle=30)
    common.mesh_object(f"{name}-adapter-ring", common.lathe([(0.735, 0.22), (0.735, 0.3)], 64), col, dark, root,
                       smooth_angle=30)
    for k in range(4):                                # antennas and sensors on the adapter
        a = math.pi / 4 + k * math.pi / 2
        rod = bmesh.new()
        common.beam((0.7 * math.cos(a), 0.7 * math.sin(a), 0.15), (1.25 * math.cos(a), 1.25 * math.sin(a), -0.35), 0.015, rod)
        common.mesh_object(f"{name}-whip{k}", rod, col, metal, root)
    rv = common.empty(f"{name}-rv", col, root, (0, 0, ADAPTER[1]))
    cone = common.lathe([(0.0, 0.0), (0.38, 0.0), (0.44, 0.15), (SHIELD_R - 0.02, RV_LEN - 0.25), (0.0, RV_LEN - 0.25)], 64)
    common.mesh_object(f"{name}-capsule", cone, col, white, rv, smooth_angle=30)
    common.mesh_object(f"{name}-heatshield", common.lathe([(0.0, RV_LEN - 0.27), (SHIELD_R, RV_LEN - 0.27),
                                                            (SHIELD_R * 0.92, RV_LEN - 0.17), (SHIELD_R * 0.6, RV_LEN - 0.08),
                                                            (0.0, RV_LEN - 0.04)], 64), col, shield, rv, smooth_angle=45)
    retro = common.empty(f"{name}-retro", col, rv, (0, 0, 0.0 if MODEL else RV_LEN - 0.04))
    motor = common.lathe([(0.0, 0.0), (0.16, 0.0), (0.16, 0.32), (0.11, 0.38), (0.0, 0.38)], 32)
    common.mesh_object(f"{name}-retro-motor", motor, col, metal, retro, smooth_angle=40)
    nz = common.lathe([(0.0, 0.38), (0.05, 0.38), (0.09, 0.5), (0.08, 0.5), (0.0, 0.42)], 24)
    common.mesh_object(f"{name}-retro-nozzle", nz, col, dark, retro, smooth_angle=50)
    for k in range(4):                                # attitude jets round the capsule's base
        a = k * math.pi / 2
        j = common.mesh_object(f"{name}-jet{k}", common.box((0.06, 0.06, 0.08), (0.4 * math.cos(a), 0.4 * math.sin(a), 0.1)),
                               col, metal, rv)
    if MODEL:
        craft_models.biosat_g(name)
    return root, rv


def chute_mount(name="biosat"):
    """The parachute's canister at the capsule's back (the end facing the adapter)."""
    return bpy.data.objects[f"{name}-rv"]


if __name__ == "__main__":
    build(common.collection("biosat"))
