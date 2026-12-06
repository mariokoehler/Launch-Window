"""The Soyuz spacecraft (1967-): the descent module (the "headlight" bell, 2.2 m across at its heat
shield), the service module behind it (a cylinder with radiators, the main engine, two solar panels)
and, on the 7K-OK, the spherical orbital module in front; the 7K-L1 (Zond) flew without the orbital
module, an adapter ring in its place and a dish antenna on a boom (Wikipedia's Soyuz (spacecraft),
Soyuz 7K-L1 and Soyuz 7K-OK; russianspaceweb.com's Soyuz pages). Details plausible, not surveyed
*(check the panels' and dish's shape)*.

`build(col, kind="l1"|"ok", parent=None)` returns (root, dm, sm, om): the root at the service module's
aft end, +Z forward; `dm` the descent module (an empty at its heat shield's centre, its +Z its nose),
`sm` the service module, `om` the orbital module (None for the L1). `panels(sm)` lists the solar
panels' pivots (rotate about their local Y to unfold them).

The 7K-L1 is the user's Zond 5 model (craft_models.zond5, `LW_ZOND5_MODEL=` for ours): our empties stay (`dm` lower, at
the model's heat shield, 2.38 m), our meshes go, the model's parts hang from them; its pose craft_models.Z5_POSE.
The 7K-OK is the user's Soyuz 7K-OK model the same way (craft_models.soyuz7k, `LW_SOYUZ7K_MODEL=` for ours): `dm` 2.24 m
over the root, `om` 2.17 m over `dm`; the wings follow our panels' pivots, `<name>-om-hatchpt` marks the side hatch.
"""
import math

import bmesh
import bpy

import common

SM = 2.7
LOK_UNIT = 1.9           # the LOK's engine unit under its service module *(its length a guess: the LOK 10.06 m end to end)*
DM_H = 2.24
DM_R = 1.1


def build(col, kind="l1", parent=None, name="soyuz"):
    out = _build(col, kind, parent, name)
    if kind == "l1":
        import craft_models
        if craft_models.ZOND5_ON:
            craft_models.zond5(out[0], out[1], out[2], name)
    if kind == "ok":
        import craft_models
        if craft_models.SOYUZ7K_ON:
            craft_models.soyuz7k(*out, name)
    if kind == "lok":
        import craft_models
        if craft_models.L3LK_ON:                         # (the user's LOK: craft_models.lok_model)
            craft_models.lok_model(*out, name)
    return out


def _build(col, kind, parent, name):
    import os
    if not os.environ.get("LW_SOYUZ_SIMPLE"):              # the detailed model (soyuz_hq.py), the same parts and anchors: the
                                                          # default since 2026-11-30 (LW_SOYUZ_SIMPLE brings back the plain one)
        import soyuz_hq
        return soyuz_hq.build(col, kind, parent, name)
    green = common.material(f"{name}-green", (0.25, 0.3, 0.22), roughness=0.75)       # the thermal blankets
    grey = common.material(f"{name}-grey", (0.62, 0.62, 0.6), roughness=0.5, metallic=0.4)
    white = common.material(f"{name}-white", (0.85, 0.85, 0.83), roughness=0.45)
    shield = common.material(f"{name}-shield", (0.35, 0.27, 0.2), roughness=0.75)
    cells = common.material(f"{name}-cells", (0.05, 0.07, 0.18), roughness=0.3, metallic=0.5)
    nozzle = common.material(f"{name}-nozzle", (0.08, 0.06, 0.05), roughness=0.4, metallic=0.9)
    glass = common.material(f"{name}-glass", (0.02, 0.03, 0.04), roughness=0.05, metallic=0.2, Coat_Weight=0.8)
    root = common.empty(name, col, parent)
    sm = common.empty(f"{name}-sm", col, root)
    common.mesh_object(f"{name}-sm-body", common.lathe([(0.0, 0.0), (1.36, 0.0), (1.36, 1.7), (1.1, 2.1), (1.1, SM), (0.0, SM)], 64), col,
                       grey, sm, smooth_angle=30)
    common.mesh_object(f"{name}-sm-radiator", common.lathe([(1.37, 0.2), (1.37, 1.55)], 64), col, white, sm, smooth_angle=30)
    ch = common.lathe([(0.0, 0.1), (0.2, 0.1), (0.25, 0.0), (0.45, -0.6), (0.42, -0.6), (0.0, -0.1)], 32)
    eng = common.mesh_object(f"{name}-engine", ch, col, nozzle, sm, smooth_angle=50)
    if kind == "lok":                                    # its own engine unit (the LOK's Blok I) aft, fuel cells for wings
        common.mesh_object(f"{name}-unit-body", common.lathe([(0.0, -LOK_UNIT), (1.0, -LOK_UNIT), (1.3, -LOK_UNIT + 0.4), (1.36, -0.15), (1.36, 0.0),
                                                              (0.0, 0.0)], 64), col, grey, sm, smooth_angle=30)
        for k in range(4):                               # its tanks' domes round the waist
            a = math.pi / 4 + k * math.pi / 2
            b = bmesh.new()
            bmesh.ops.create_uvsphere(b, u_segments=24, v_segments=12, radius=0.45)
            o = common.mesh_object(f"{name}-unit-tank{k}", b, col, white, sm, smooth_angle=60)
            o.location = (1.05 * math.cos(a), 1.05 * math.sin(a), -LOK_UNIT * 0.55)
        eng.location = (0, 0, -LOK_UNIT)
        eng.scale = (1.3, 1.3, 1.3)
    for side in ((1, -1) if kind != "lok" else ()):
        p = common.empty(f"{name}-panel{side}", col, sm, (side * 1.36, 0, 0.9))
        p.rotation_euler = (0, 0, 0 if side > 0 else math.pi)
        arm = bmesh.new()
        common.beam((0, 0, 0), (0.5, 0, 0), 0.06, arm)
        common.mesh_object(f"{name}-panel{side}-arm", arm, col, grey, p)
        for i in range(4 if kind == "ok" else 2):
            seg = common.box((0.95, 0.04, 1.3), (0.5 + 0.5 + i * 1.0, 0, 0))
            common.mesh_object(f"{name}-panel{side}-cell{i}", seg, col, cells, p)
    dm = common.empty(f"{name}-dm", col, root, (0, 0, SM + 0.05))
    bell = [(0.0, 0.0), (DM_R, 0.0), (DM_R, 0.12), (1.0, 0.8), (0.75, 1.75), (0.45, DM_H), (0.0, DM_H)]
    common.mesh_object(f"{name}-dm-body", common.lathe(bell, 64), col, green, dm, smooth_angle=30)
    common.mesh_object(f"{name}-dm-shield", common.lathe([(0.0, -0.08), (DM_R - 0.02, -0.04), (DM_R, 0.02), (0.0, 0.02)], 64), col, shield,
                       dm, smooth_angle=50)
    for k, az in enumerate((0.3, 2.4)):
        w = common.lathe([(0.0, 0.0), (0.1, 0.0), (0.1, 0.03), (0.0, 0.03)], 20)
        o = common.mesh_object(f"{name}-dm-window{k}", w, col, glass, dm, smooth_angle=60)
        from mathutils import Vector
        n = Vector((math.cos(az), math.sin(az), 0.35)).normalized()
        o.location = (0.92 * math.cos(az), 0.92 * math.sin(az), 1.0)
        o.rotation_euler = Vector((0, 0, 1)).rotation_difference(n).to_euler()
    om = None
    if kind in ("ok", "lok"):
        om = common.empty(f"{name}-om", col, dm, (0, 0, DM_H + 0.05))
        b = bmesh.new()
        bmesh.ops.create_uvsphere(b, u_segments=48, v_segments=24, radius=1.13)
        o = common.mesh_object(f"{name}-om-body", b, col, green, om, smooth_angle=60)
        o.location = (0, 0, 1.05)
        common.mesh_object(f"{name}-om-dock", common.lathe([(0.0, 2.1), (0.35, 2.1), (0.25, 2.55), (0.0, 2.55)], 24), col, grey, om,
                           smooth_angle=40)
        if kind == "lok":                                # Kontakt's probe, and the handrail the spacewalker follows
            probe = bmesh.new()
            common.beam((0, 0, 2.55), (0, 0, 3.2), 0.05, probe)
            common.mesh_object(f"{name}-om-probe", probe, col, grey, om)
            rail = bmesh.new()
            for i in range(12):
                th0, th1 = math.radians(-60 + 120 * i / 12), math.radians(-60 + 120 * (i + 1) / 12)
                common.beam((1.2 * math.cos(th0), 0.0, 1.05 + 1.2 * math.sin(th0)), (1.2 * math.cos(th1), 0.0, 1.05 + 1.2 * math.sin(th1)), 0.025, rail)
            common.mesh_object(f"{name}-om-rail", rail, col, grey, om)
    else:
        ring = common.lathe([(0.0, DM_H), (0.62, DM_H), (0.62, DM_H + 0.35), (0.0, DM_H + 0.35)], 48)
        common.mesh_object(f"{name}-adapter", ring, col, grey, dm, smooth_angle=30)
        boom = bmesh.new()
        common.beam((1.36, 0, 2.3), (2.4, 0, 3.4), 0.05, boom)
        common.mesh_object(f"{name}-dish-boom", boom, col, grey, sm)
        dish = common.lathe([(0.0, 0.0), (0.2, 0.01), (0.5, 0.08), (0.62, 0.13), (0.6, 0.15), (0.0, 0.03)], 32)
        d = common.mesh_object(f"{name}-dish", dish, col, white, sm, smooth_angle=40)
        d.location = (2.4, 0, 3.4)
        d.rotation_euler = (0, math.radians(-60), 0)
    return root, dm, sm, om


def panels(name="soyuz"):
    return [bpy.data.objects[f"{name}-panel{s}"] for s in (1, -1)]


if __name__ == "__main__":
    build(common.collection("soyuz"))
