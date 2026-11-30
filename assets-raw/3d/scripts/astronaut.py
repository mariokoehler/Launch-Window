"""A spacewalker in a white 1960s pressure suit (Gemini's G4C): a torso with its chest pack, a helmet with a gold visor, arms
and legs that bend a little; drawn simply *(no one in particular)*.

`build(col, parent=None, name="eva")` returns the root at the waist, +Z up the body, +X the way it faces. `pose(name, f, t,
mode)` keys its limbs: "work" (arms reaching forward), "float" (limbs loose, swaying), "climb" (arms up).
"""
import math

import bmesh
import bpy

import common


def _limb(col, name, parent, length, r, mat, at):
    h = common.empty(name, col, parent, at)
    b = bmesh.new()
    common.beam((0, 0, 0), (0, 0, -length), r, b)
    common.mesh_object(f"{name}-seg", b, col, mat, h)
    ball = bmesh.new()
    bmesh.ops.create_uvsphere(ball, u_segments=12, v_segments=8, radius=r * 1.15)
    common.mesh_object(f"{name}-end", ball, col, mat, h).location = (0, 0, -length)
    return h


def build(col, parent=None, name="eva"):
    suit = common.material(f"{name}-suit", (0.88, 0.88, 0.85), roughness=0.75)
    visor = common.material(f"{name}-visor", (0.8, 0.6, 0.2), roughness=0.15, metallic=1.0)
    grey = common.material(f"{name}-grey", (0.45, 0.45, 0.45), roughness=0.5)
    root = common.empty(name, col, parent)
    torso = bmesh.new()
    bmesh.ops.create_cube(torso, size=1.0)
    for v in torso.verts:
        v.co = (v.co.x * 0.3, v.co.y * 0.45, v.co.z * 0.6 + 0.3)
    common.mesh_object(f"{name}-torso", torso, col, suit, root)
    common.mesh_object(f"{name}-pack", common.box((0.12, 0.3, 0.25), (0.2, 0, 0.35)), col, grey, root)
    head = bmesh.new()
    bmesh.ops.create_uvsphere(head, u_segments=24, v_segments=12, radius=0.19)
    common.mesh_object(f"{name}-helmet", head, col, suit, root, smooth_angle=60).location = (0, 0, 0.78)
    v = bmesh.new()
    bmesh.ops.create_uvsphere(v, u_segments=24, v_segments=12, radius=0.16)
    vo = common.mesh_object(f"{name}-visor", v, col, visor, root, smooth_angle=60)
    vo.location = (0.07, 0, 0.78)
    vo.scale = (0.7, 1, 0.8)
    for side in (1, -1):
        _limb(col, f"{name}-arm{side}", root, 0.55, 0.085, suit, (0.0, side * 0.29, 0.52))
        _limb(col, f"{name}-leg{side}", root, 0.8, 0.1, suit, (0.0, side * 0.13, 0.0))
    return root


def _angles(mode, w, side):
    if mode == "work":
        arm = (side * math.radians(10), math.radians(-70 - 12 * math.sin(2 * math.pi * 0.7 * w + side)), 0)
    elif mode == "climb":
        arm = (side * math.radians(15), math.radians(-150 + 10 * math.sin(2 * math.pi * 0.5 * w + side)), 0)
    else:
        arm = (side * math.radians(25 + 10 * math.sin(2 * math.pi * 0.3 * w)), math.radians(-25), 0)
    leg = (side * math.radians(6), math.radians(8 * math.sin(2 * math.pi * 0.25 * w + side)), 0)
    return arm, leg


def pose(name, f, t, mode="float", phase=0.0, toward=None, mix=0.0):
    """Keys the limbs in `mode`, blended `mix` (0 to 1) toward the mode `toward` (a pose changes over time, not in a frame)."""
    w = t + phase
    for side in (1, -1):
        arm = bpy.data.objects[f"{name}-arm{side}"]
        leg = bpy.data.objects[f"{name}-leg{side}"]
        a0, l0 = _angles(mode, w, side)
        if toward and mix > 0:
            a1, l1 = _angles(toward, w, side)
            a0 = tuple(x + (y - x) * mix for x, y in zip(a0, a1))
            l0 = tuple(x + (y - x) * mix for x, y in zip(l0, l1))
        arm.rotation_euler = a0
        leg.rotation_euler = l0
        arm.keyframe_insert("rotation_euler", frame=f)
        leg.keyframe_insert("rotation_euler", frame=f)

if __name__ == "__main__":
    build(common.collection("eva"))
