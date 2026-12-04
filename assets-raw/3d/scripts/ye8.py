"""The Ye-8-5 sample-return lander (Luna 15, 16, 20, 23, 24; 1969-76): a descent stage of four spherical
propellant tanks in a square on four legs with round pads, the main engine under them, and the drill on an
arm that swings down to the ground and back up over the return capsule; on top, the ascent stage (three
tanks round its engine, the instruments in a cylinder above) with the return capsule, a sphere about 0.5 m
across, on its nose. About 4 m tall and 4 m across the pads (Wikipedia's Luna 16 and Luna 15; NASA's
NSSDCA pages) *(check the proportions)*.

`build(col, parent=None)` returns the root at the pads' plane, +Z up. Names: `ye8-desc` (the descent stage),
`ye8-engine`, `ye8-arm` (the drill arm's pivot: `set_arm(u)`, 0 stowed up, 1 down at the ground),
`ye8-drill`, `ye8-asc` (the ascent stage: it lifts off from the descent stage), `ye8-asc-engine`,
`ye8-capsule`.
"""
import math
import os

import bmesh
import bpy

import common
import craft_models
import r7

DESC_Z = 1.0                 # the descent stage's tanks' centres above the pads' plane
ASC_Z = 1.9                  # the ascent stage's base
LEG_R = 2.0
PAD_A0 = 0.0                 # the first pad's azimuth (then every 90 degrees)


def model_kind(kind=None):
    """Whether `kind` (default `LW_YE8`) builds with the user's model: Luna 15's for the sampler, Luna 17's (the same
    KT) for the rover."""
    kind = kind or os.environ.get("LW_YE8", "sampler")
    return craft_models.LUNA15_ON if kind == "sampler" else craft_models.LUNA17_ON


MODEL = model_kind()
if MODEL:                    # the model's pads (craft_models.luna15)
    LEG_R, PAD_A0 = craft_models.L15_PAD_R, craft_models.L15_PAD_A0
    ASC_Z = craft_models.L15_GROUND + 1.54


def build(col, parent=None, name="ye8", kind=None):
    """`kind` (default `LW_YE8`): "sampler" (Luna 16's: the drill and the ascent stage) or "rover" (Luna 17's: two
    ramps folded up at the ends, the Lunokhod on the deck: `ye8-ramp0/1`, `set_ramps(u)`)."""
    kind = kind or os.environ.get("LW_YE8", "sampler")
    if model_kind(kind):
        return (craft_models.luna15 if kind == "sampler" else craft_models.luna17)(col, parent, name)
    green = common.material(f"{name}-green", (0.32, 0.36, 0.3), roughness=0.6)
    alu = common.material(f"{name}-alu", (0.75, 0.75, 0.73), roughness=0.3, metallic=1.0)
    gold = common.material(f"{name}-gold", (0.8, 0.62, 0.3), roughness=0.3, metallic=1.0)
    nozzle = common.material(f"{name}-nozzle", (0.08, 0.06, 0.05), roughness=0.4, metallic=0.9)
    shell = common.material(f"{name}-shell", (0.4, 0.33, 0.25), roughness=0.7)
    root = common.empty(name, col, parent)
    desc = common.empty(f"{name}-desc", col, root)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        b = bmesh.new()
        bmesh.ops.create_uvsphere(b, u_segments=32, v_segments=16, radius=0.42)
        o = common.mesh_object(f"{name}-tank{k}", b, col, green, desc, smooth_angle=60)
        o.location = (0.62 * math.cos(a), 0.62 * math.sin(a), DESC_Z)
    common.mesh_object(f"{name}-deck", common.lathe([(0.0, DESC_Z + 0.35), (1.0, DESC_Z + 0.35), (1.0, DESC_Z + 0.45), (0.0, DESC_Z + 0.45)],
                                                    8), col, alu, desc)
    e = common.mesh_object(f"{name}-engine", r7._chamber(0.28, 0.6), col, nozzle, desc, smooth_angle=50)
    e.location = (0, 0, DESC_Z - 0.75)
    legs = bmesh.new()
    for k in range(4):
        a = k * math.pi / 2
        top = (0.9 * math.cos(a), 0.9 * math.sin(a), DESC_Z + 0.3)
        foot = (LEG_R * math.cos(a), LEG_R * math.sin(a), 0.12)
        common.beam(top, foot, 0.045, legs)
        common.beam((0.55 * math.cos(a), 0.55 * math.sin(a), DESC_Z - 0.3), foot, 0.03, legs)
    common.mesh_object(f"{name}-legs", legs, col, alu, desc)
    for k in range(4):
        a = k * math.pi / 2
        pad = common.mesh_object(f"{name}-pad{k}", common.lathe([(0.0, 0.0), (0.28, 0.0), (0.26, 0.12), (0.0, 0.12)], 24), col, alu, desc,
                                 smooth_angle=40)
        pad.location = (LEG_R * math.cos(a), LEG_R * math.sin(a), 0.0)
    if kind == "rover":
        import lunokhod
        for k, side in enumerate((1, -1)):
            r = common.empty(f"{name}-ramp{k}", col, desc, (side * 1.05, 0.0, DESC_Z + 0.42))
            r.rotation_euler = (0, 0, 0 if side > 0 else math.pi)
            for y in (-0.55, 0.55):                       # two tracks
                common.mesh_object(f"{name}-ramp{k}-track{y}", common.box((2.3, 0.4, 0.05), (1.15, y, 0.0)), col, alu, r)
        rover = lunokhod.build(col, root)
        rover.location = (0, 0, DESC_Z + 0.45)
        set_ramps(0.0, name)
        return root
    # the drill arm: pivoted on the deck's edge, swinging down to the ground and up over the capsule
    arm = common.empty(f"{name}-arm", col, desc, (0.95, 0.0, DESC_Z + 0.4))
    bm = bmesh.new()
    common.beam((0, 0, 0), (0.0, 0.0, 1.7), 0.04, bm)
    common.mesh_object(f"{name}-arm-boom", bm, col, alu, arm)
    drill = common.empty(f"{name}-drill", col, arm, (0, 0, 1.7))
    drill.rotation_mode = "ZYX"                    # its spin (Z) about its own axis, before the tilt
    common.mesh_object(f"{name}-drill-head", common.lathe([(0.0, 0.0), (0.07, 0.0), (0.07, 0.35), (0.0, 0.35)], 16), col, gold, drill,
                       smooth_angle=40)
    common.mesh_object(f"{name}-drill-bit", common.lathe([(0.0, 0.35), (0.025, 0.35), (0.025, 0.7), (0.0, 0.75)], 12), col, alu, drill,
                       smooth_angle=40)
    # the ascent stage and the capsule
    asc = common.empty(f"{name}-asc", col, root, (0, 0, ASC_Z))
    for k in range(3):
        a = 2 * math.pi * k / 3
        b = bmesh.new()
        bmesh.ops.create_uvsphere(b, u_segments=24, v_segments=12, radius=0.3)
        o = common.mesh_object(f"{name}-asc-tank{k}", b, col, green, asc, smooth_angle=60)
        o.location = (0.35 * math.cos(a), 0.35 * math.sin(a), 0.3)
    common.mesh_object(f"{name}-asc-body", common.lathe([(0.0, 0.6), (0.5, 0.6), (0.5, 1.4), (0.0, 1.4)], 32), col, green, asc,
                       smooth_angle=40)
    ae = common.mesh_object(f"{name}-asc-engine", r7._chamber(0.12, 0.3), col, nozzle, asc, smooth_angle=50)
    ae.location = (0, 0, -0.05)
    cap = common.empty(f"{name}-capsule", col, asc, (0, 0, 1.68))
    b = bmesh.new()
    bmesh.ops.create_uvsphere(b, u_segments=32, v_segments=16, radius=0.25)
    common.mesh_object(f"{name}-capsule-shell", b, col, shell, cap, smooth_angle=60)
    common.mesh_object(f"{name}-capsule-band", common.lathe([(0.255, -0.03), (0.255, 0.03)], 32), col, alu, cap)
    set_arm(0.0, name)
    return root


def set_arm(u, name="ye8"):
    """The drill arm stowed up beside the ascent stage (0) or swung down (1), the drill then standing straight
    down on the ground beside the pads (it counter-turns as the arm comes down)."""
    if f"{name}-model-LU_DrillHead" in bpy.data.objects:
        craft_models.luna15_arm(u, name)
        return
    a = -8 + 118 * u
    bpy.data.objects[f"{name}-arm"].rotation_euler.y = math.radians(a)
    bpy.data.objects[f"{name}-drill"].rotation_euler.y = math.radians(70 * u)


def key_arm(f, u, name="ye8"):
    if f"{name}-model-LU_DrillHead" in bpy.data.objects:
        craft_models.luna15_arm(u, name, key=f)
        return
    set_arm(u, name)
    bpy.data.objects[f"{name}-arm"].keyframe_insert("rotation_euler", frame=f)
    bpy.data.objects[f"{name}-drill"].keyframe_insert("rotation_euler", frame=f)


def set_ramps(u, name="ye8"):
    """The ramps folded up (0) or down to the ground (1): 1.45 m down over 2.3 m (the model's four rails: 1.70 m
    down at its rails' slope)."""
    if f"{name}-model-L17_Deck" in bpy.data.objects:
        craft_models.luna17_ramps(u, name)
        return
    for k in range(2):
        bpy.data.objects[f"{name}-ramp{k}"].rotation_euler.y = math.radians(-95) * (1 - u) + math.radians(39) * u


if __name__ == "__main__":
    build(common.collection("ye8"))
