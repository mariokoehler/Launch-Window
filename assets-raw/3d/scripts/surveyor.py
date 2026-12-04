"""Surveyor (1966-68, seven landers, five down safely): a triangular frame of thin aluminium tubes on three
hinged legs with crushable footpads, about 4.3 m across the pads; a mast in the middle carrying the solar
panel and the flat planar antenna; the TV camera on the frame's side under its turning mirror hood; two
white thermal boxes; three vernier engines under the frame for the last of the descent, and the solid
retro motor (a sphere about 0.9 m across) in the middle, fired and dropped high above the Moon
(Wikipedia's Surveyor program and Surveyor 1; NASA's NSSDCA pages). About 3 m tall *(check the
proportions)*.

`build(col, parent=None)` returns the root at the footpads' plane, +Z up; `set_open(u)` folds the legs up
(0, under the fairing) or opens them (1); `retro()` the retro motor's object (to drop it); `mirror()` the
camera's mirror hood (rotate about local Z to turn it); `verniers()` the three vernier chambers.
With `LW_SURVEYOR_MODEL` on (craft_models.py) these are the user's Surveyor 3 (2026-12-04); `key_open`, `key_mirror`
and `key_collapse` key its hinges (and ours).
"""
import math

import bmesh
import bpy

import common
import craft_models
import r7

MODEL = craft_models.SURVEYOR_ON
FRAME_Z = 0.85               # the frame's foot above the pads' plane (legs open)
LEG_R = craft_models.SV_LEG_R if MODEL else 2.15    # the pads from the axis (legs open)


def build(col, parent=None, name="sv"):
    if MODEL:
        root = craft_models.surveyor(col, parent, name)
        set_open(1.0, name)
        return root
    alu = common.material(f"{name}-alu", (0.78, 0.78, 0.76), roughness=0.3, metallic=1.0)
    white = common.material(f"{name}-white", (0.88, 0.88, 0.86), roughness=0.45)
    cells = common.material(f"{name}-cells", (0.04, 0.06, 0.2), roughness=0.3, metallic=0.5)
    dark = common.material(f"{name}-dark", (0.06, 0.06, 0.06), roughness=0.5)
    nozzle = common.material(f"{name}-nozzle", (0.08, 0.06, 0.05), roughness=0.4, metallic=0.9)
    root = common.empty(name, col, parent)
    body = common.empty(f"{name}-body", col, root, (0, 0, FRAME_Z))
    frame = bmesh.new()
    corners = [(0.75 * math.cos(2 * math.pi * k / 3), 0.75 * math.sin(2 * math.pi * k / 3)) for k in range(3)]
    for k in range(3):
        x0, y0 = corners[k]
        x1, y1 = corners[(k + 1) % 3]
        common.beam((x0, y0, 0.0), (x1, y1, 0.0), 0.025, frame)                    # the base triangle
        common.beam((x0, y0, 0.0), (0.0, 0.0, 1.3), 0.025, frame)                  # up to the mast's foot
        common.beam((x0, y0, 0.0), ((x1 + x0) * 0.3, (y1 + y0) * 0.3, 0.9), 0.02, frame)
    common.beam((0, 0, 1.3), (0, 0, 2.3), 0.035, frame)                               # the mast
    common.mesh_object(f"{name}-frame", frame, col, alu, body)
    for k, (bx, by) in enumerate(((0.35, 0.25), (-0.3, -0.3))):                    # the thermal boxes
        common.mesh_object(f"{name}-box{k}", common.box((0.45, 0.35, 0.3), (bx, by, 0.45)), col, white, body)
    # the solar panel and the planar antenna, on the mast's top
    top = common.empty(f"{name}-top", col, body, (0, 0, 2.3))
    common.mesh_object(f"{name}-panel", common.box((0.9, 0.95, 0.03), (0.45, 0.0, 0.0)), col, cells, top).rotation_euler = (0, math.radians(-30), 0)
    common.mesh_object(f"{name}-antenna", common.box((0.04, 1.0, 0.4), (-0.35, 0.0, 0.15)), col, white, top)
    # the TV camera under its mirror hood, on the frame's side
    cam = common.empty(f"{name}-camera", col, body, (0.55, -0.45, 0.35))
    common.mesh_object(f"{name}-camera-body", common.lathe([(0.0, 0.0), (0.11, 0.0), (0.11, 0.55), (0.0, 0.55)], 20), col, white, cam,
                       smooth_angle=40)
    mirror = common.empty(f"{name}-mirror", col, cam, (0, 0, 0.55))
    common.mesh_object(f"{name}-mirror-hood", common.lathe([(0.0, 0.0), (0.13, 0.0), (0.13, 0.18), (0.0, 0.25)], 20), col, alu, mirror,
                       smooth_angle=40)
    common.mesh_object(f"{name}-mirror-face", common.box((0.18, 0.02, 0.14), (0.0, -0.13, 0.1)), col, dark, mirror)
    # three verniers under the frame, the retro sphere in the middle
    for k in range(3):
        a = 2 * math.pi * k / 3 + math.pi / 3
        v = common.mesh_object(f"{name}-vernier{k}", r7._chamber(0.09, 0.28), col, nozzle, body, smooth_angle=50)
        v.location = (0.45 * math.cos(a), 0.45 * math.sin(a), -0.32)
    rb = bmesh.new()
    bmesh.ops.create_uvsphere(rb, u_segments=32, v_segments=16, radius=0.46)
    retro = common.mesh_object(f"{name}-retro", rb, col, white, body, smooth_angle=60)
    retro.location = (0, 0, -0.05)
    rn = common.mesh_object(f"{name}-retro-nozzle", r7._chamber(0.22, 0.45), col, nozzle, retro, smooth_angle=50)
    rn.location = (0, 0, -0.9)
    # the legs: hinged at the frame's corners, footpads at their ends
    for k in range(3):
        x0, y0 = corners[k]
        a = math.atan2(y0, x0)
        hinge = common.empty(f"{name}-leg{k}", col, body, (x0, y0, 0.0))
        hinge.rotation_euler = (0, 0, a)
        reach = LEG_R - 0.75
        leg = bmesh.new()
        common.beam((0, 0, 0), (reach, 0, -FRAME_Z + 0.08), 0.04, leg)
        common.beam((0, 0, 0.5), (reach * 0.65, 0, -FRAME_Z * 0.6), 0.03, leg)          # the shock strut
        common.mesh_object(f"{name}-leg{k}-tube", leg, col, alu, hinge)
        pad = common.mesh_object(f"{name}-leg{k}-pad", common.lathe([(0.0, 0.0), (0.15, 0.0), (0.12, 0.1), (0.0, 0.1)], 20), col, white,
                                 hinge, smooth_angle=40)
        pad.location = (reach, 0, -FRAME_Z)
    set_open(1.0, name)
    return root


def set_open(u, name="sv"):
    """The legs folded up along the frame (0) or open (1)."""
    if MODEL:
        craft_models.surveyor_open(u, name)
        return
    for k in range(3):
        bpy.data.objects[f"{name}-leg{k}"].rotation_euler.y = -math.radians(125) * (1 - u)      # (folded up and in, inside the fairing)


def key_open(f, u, name="sv"):
    if MODEL:
        craft_models.surveyor_open(u, name, frame=f)
        return
    set_open(u, name)
    for k in range(3):
        bpy.data.objects[f"{name}-leg{k}"].keyframe_insert("rotation_euler", frame=f)


def key_mirror(f, u, name="sv"):
    """The camera's mirror turned through its look about (0 to 1)."""
    if MODEL:
        craft_models.surveyor_mirror(u, name, frame=f)
        return
    mir = mirror(name)
    mir.rotation_euler.z = math.radians(100) * u
    mir.keyframe_insert("rotation_euler", frame=f)


def key_collapse(f, u, name="sv"):
    """A leg (the one on +X, alone) folding as it tips over (0 to 1)."""
    if MODEL:
        craft_models.surveyor_collapse(u, name, frame=f)
        return
    leg = bpy.data.objects[f"{name}-leg0"]
    leg.rotation_euler.y = -math.radians(40) * u
    leg.keyframe_insert("rotation_euler", frame=f)


def retro(name="sv"):
    return bpy.data.objects[f"{name}-retro"]


def mirror(name="sv"):
    return bpy.data.objects[f"{name}-mirror"]


def verniers(name="sv"):
    return [bpy.data.objects[f"{name}-vernier{k}"] for k in ((1, 2, 3) if MODEL else range(3))]


if __name__ == "__main__":
    build(common.collection("sv"))
