"""The Soyuz in more detail (soyuz.py's `build` hands over to it unless `LW_SOYUZ_SIMPLE` is set): the same dimensions, part names and
anchor points as soyuz.py's, so every clip that moves a Soyuz moves this one, with more on it:
- **the service module:** the flared aft skirt, the ribbed radiator band, the narrower instrument section and the transfer
  compartment's cone up to the descent module, seams between them; four attitude-thruster clusters round the skirt; the main
  engine and its backup nozzle; the panels' roots and hinges (each wing folds about its root: `panels()`, as before);
- **the descent module:** the bell under quilted green thermal blanket, its two windows framed, the Vzor periscope, the
  parachute container's lid outlined, the heat shield's brown rim;
- **the orbital module** (7K-OK, LOK): the quilted sphere, its side hatch (`<name>-om-hatch`, a lid that swings open about
  its hinge: rotate its local X), two windows, the whip antennas, the Igla rendezvous antenna on its boom (7K-OK), the
  handrails, and the docking gear: the active ship's probe (`<name>-om-probe`), the passive one's drogue (a ship named "sb");
- **the solar panels:** frames with cell grids (a procedural texture), four segments a wing on the 7K-OK, two on the L1, on
  chained hinges: folding the root (its pivot's Y, as the clips do) folds them into an accordion (drivers).

Sizes as soyuz.py's (its constants): the service module 2.7 m with the transfer compartment, the descent module 2.24 m tall and
2.2 m across, the orbital module a 2.26 m sphere; the details placed from photographs and NASA's Apollo-Soyuz model (its Soyuz
the 7K-TM, the 7K-OK's successor) as reference only *(positions approximate)*.

    blender -b --python assets-raw/3d/scripts/soyuz_hq.py -- [kind]            (a turntable check: O:/.../previews/soyuz-hq/)
"""
import math
import os
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402

SM, LOK_UNIT, DM_H, DM_R = 2.7, 1.9, 2.24, 1.1           # (soyuz.py's: the other scripts read them from there)
OM_R, OM_C = 1.13, 1.05


# --- materials -----------------------------------------------------------------------------------------

def _principled(mat):
    mat.use_nodes = True
    return next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def quilted(name, color, scale=9.0, strength=0.12):
    """The thermal blankets: a soft colour with a quilted bump (their stitched pads) and a little mottling."""
    m = common.material(name, color, roughness=0.8)
    nt = m.node_tree
    b = _principled(m)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wave1 = nt.nodes.new("ShaderNodeTexWave")
    wave1.inputs["Scale"].default_value = scale
    wave1.wave_type = "BANDS"
    wave1.bands_direction = "X"
    wave2 = nt.nodes.new("ShaderNodeTexWave")
    wave2.inputs["Scale"].default_value = scale
    wave2.wave_type = "BANDS"
    wave2.bands_direction = "Z"
    for w in (wave1, wave2):
        nt.links.new(tc.outputs["Object"], w.inputs["Vector"])
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    nt.links.new(wave1.outputs["Fac"], mul.inputs[0])
    nt.links.new(wave2.outputs["Fac"], mul.inputs[1])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = strength
    nt.links.new(mul.outputs[0], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 3.0
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["Factor"].default_value = 0.12
    mix.inputs[6].default_value = (*color, 1)
    mix.inputs[7].default_value = (color[0] * 0.8, color[1] * 0.8, color[2] * 0.8, 1)
    nt.links.new(noise.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    return m


def cells(name):
    """The solar cells: dark blue squares in a lighter grid (a brick texture), a little sheen."""
    m = common.material(name, (0.04, 0.06, 0.16), roughness=0.25, metallic=0.4)
    nt = m.node_tree
    b = _principled(m)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.inputs["Scale"].default_value = 12.0
    br.inputs["Mortar Size"].default_value = 0.03
    br.offset = 0.0
    br.inputs["Color1"].default_value = (0.04, 0.06, 0.17, 1)
    br.inputs["Color2"].default_value = (0.05, 0.08, 0.2, 1)
    br.inputs["Mortar"].default_value = (0.5, 0.5, 0.52, 1)
    br.inputs["Brick Width"].default_value = 0.5
    br.inputs["Row Height"].default_value = 0.5
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Rotation"].default_value = (math.radians(90), 0, 0)
    nt.links.new(tc.outputs["Object"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    return m


def materials(name):
    import surface
    dark = bool(os.environ.get("LW_DARK"))                # (2026-11-30, being tried) the configuration art's darker, high-contrast
    blanket = (0.11, 0.13, 0.1) if dark else (0.36, 0.42, 0.33)                   # look: dark polished metal, darker blankets
    m = dict(
        green=surface.blanket(f"{name}-hq-green", blanket, pad=0.45, puff=0.3 if dark else 0.55, sheen=0.25 if dark else 0.35),
        green_ball=surface.blanket(f"{name}-hq-green-ball", blanket, pad=0.45, puff=0.3 if dark else 0.55, radius=1.13, sphere=True,
                                   sheen=0.25 if dark else 0.35),      # the blankets' grey-green, quilted (dark: softer)
        grey=(surface.paint(f"{name}-hq-grey", (0.2, 0.21, 0.22), roughness=0.18, metallic=0.85, panel=(0.85, 0.55)) if dark else
              surface.paint(f"{name}-hq-grey", (0.6, 0.61, 0.6), roughness=0.3, metallic=0.15, panel=(0.85, 0.55))),   # (painted: glossy)
        white=surface.paint(f"{name}-hq-white", (0.86, 0.86, 0.84), roughness=0.4, metallic=0.0, panel=(2.0, 2.0), lines=0.004),
        seam=common.material(f"{name}-hq-seam", (0.08, 0.08, 0.08), roughness=0.6),
        shield=common.material(f"{name}-hq-shield", (0.32, 0.24, 0.17), roughness=0.8),
        cells=cells(f"{name}-hq-cells"),
        frame=surface.metal(f"{name}-hq-frame", (0.72, 0.72, 0.7), roughness=0.22),
        nozzle=surface.metal(f"{name}-hq-nozzle", (0.12, 0.1, 0.09), roughness=0.3),
        glass=common.material(f"{name}-hq-glass", (0.02, 0.03, 0.04), roughness=0.05, metallic=0.2, Coat_Weight=0.8),
        gold=common.material(f"{name}-hq-gold", (0.75, 0.55, 0.22), roughness=0.35, metallic=1.0),
    )
    if dark:                                               # the descent and orbital modules as the art has them: satin metal,
        olive = (0.17, 0.19, 0.15)                         # olive-tinted, faint large panels (not the real ships' quilted cloth)
        m["green"] = surface.paint(f"{name}-hq-olive", olive, roughness=0.3, metallic=0.6, panel=(1.6, 1.2), radius=1.0, lines=0.004)
        m["green_ball"] = surface.paint(f"{name}-hq-olive-ball", olive, roughness=0.3, metallic=0.6, panel=(1.6, 1.2), radius=1.13,
                                        lines=0.004)
    if os.environ.get("LW_WEAR"):                          # (2026-11-30, being tried) used, not new: surface.wear
        for k in ("grey", "white") + (("green", "green_ball") if dark else ()):
            surface.wear(m[k], "paint")
        for k in ("frame", "nozzle"):
            surface.wear(m[k], "metal", bare=(0.8, 0.8, 0.78))
        for k in (() if dark else ("green", "green_ball")):
            surface.wear(m[k], "cloth")
    return m


# --- pieces ----------------------------------------------------------------------------------------------

def ring(name, col, mat, parent, r, z, h=0.03, depth=0.012):
    """A seam: a thin dark band standing just proud of the hull."""
    return common.mesh_object(name, common.lathe([(r + depth, z), (r + depth, z + h)], 96), col, mat, parent, smooth_angle=40)


def on_surface(obj, r, az, z, tilt=0.0):
    """Put `obj` (built along its +Z) on a hull of radius `r` at azimuth `az`, height `z`, facing out."""
    out = Vector((math.cos(az), math.sin(az), tilt)).normalized()
    obj.location = (r * math.cos(az), r * math.sin(az), z)
    obj.rotation_euler = Vector((0, 0, 1)).rotation_difference(out).to_euler()
    return obj


def window(name, col, m, parent, r, az, z, size=0.11, tilt=0.0):
    w = common.empty(name, col, parent)
    on_surface(w, r, az, z, tilt)
    common.mesh_object(f"{name}-frame", common.lathe([(size, 0.0), (size + 0.05, 0.0), (size + 0.05, 0.04), (size, 0.05)], 32), col,
                       m["grey"], w, smooth_angle=40)
    common.mesh_object(f"{name}-pane", common.lathe([(0.0, 0.01), (size, 0.01), (size, 0.03), (0.0, 0.03)], 32), col, m["glass"], w,
                       smooth_angle=60)
    return w


def thruster_cluster(name, col, m, parent, r, az, z):
    c = common.empty(name, col, parent)
    on_surface(c, r, az, z)
    common.mesh_object(f"{name}-box", common.box((0.22, 0.3, 0.16), (0, 0, 0.08)), col, m["grey"], c)
    for k, (dx, dy) in enumerate(((0.0, 0.12), (0.0, -0.12), (0.12, 0.0))):
        n = common.mesh_object(f"{name}-n{k}", common.lathe([(0.0, 0.0), (0.03, 0.0), (0.06, -0.09), (0.0, -0.09)], 12), col, m["nozzle"], c,
                               smooth_angle=50)
        n.location = (dx + 0.0, dy, 0.08)
        n.rotation_euler = (math.radians(90) if dy else 0, math.radians(90) if dx else 0, 0)
    return c


def whip(name, col, m, parent, base, direction, length):
    b = bmesh.new()
    common.beam(base, Vector(base) + Vector(direction).normalized() * length, 0.008, b)
    return common.mesh_object(name, b, col, m["frame"], parent)


# --- the ship ----------------------------------------------------------------------------------------------

def build(col, kind="l1", parent=None, name="soyuz"):
    """soyuz.py's `build`: (root, dm, sm, om), the root at the service module's aft end, +Z forward."""
    m = materials(name)
    root = common.empty(name, col, parent)

    # the service module: aft skirt 2.72 m across, the radiators, the instrument section, the transfer compartment's cone
    sm = common.empty(f"{name}-sm", col, root)
    prof = [(0.0, 0.0), (1.3, 0.0), (1.36, 0.06), (1.36, 0.3), (1.3, 0.36), (1.12, 0.5), (1.12, 1.68), (1.1, 1.72),
            (1.1, 2.1), (0.98, 2.2), (0.95, SM - 0.05), (0.9, SM), (0.0, SM)]
    import surface
    surface.bevel(common.mesh_object(f"{name}-sm-body", common.lathe(prof, 96), col, m["grey"], sm, smooth_angle=30))
    rad = bmesh.new()                                     # the radiators: ribs round the instrument section
    for k in range(64):
        a = 2 * math.pi * k / 64
        ca, sa = math.cos(a), math.sin(a)
        common.beam((1.125 * ca, 1.125 * sa, 0.62), (1.125 * ca, 1.125 * sa, 1.6), 0.018, rad)
    common.mesh_object(f"{name}-sm-radiator", rad, col, m["white"], sm)
    for k, z in enumerate((0.36, 0.5, 1.68, 2.1)):
        ring(f"{name}-sm-seam{k}", col, m["seam"], sm, {0.36: 1.3, 0.5: 1.12, 1.68: 1.12, 2.1: 1.1}[z], z - 0.015)
    for k in range(4):                                    # the attitude thrusters' clusters, on the skirt's shoulder
        thruster_cluster(f"{name}-sm-rcs{k}", col, m, sm, 1.24, math.pi / 4 + k * math.pi / 2, 0.42)
    ch = common.lathe([(0.0, 0.1), (0.2, 0.1), (0.25, 0.0), (0.45, -0.6), (0.42, -0.6), (0.0, -0.1)], 48)
    eng = common.mesh_object(f"{name}-engine", ch, col, m["nozzle"], sm, smooth_angle=50)
    bk = common.mesh_object(f"{name}-engine-backup", common.lathe([(0.0, 0.05), (0.09, 0.05), (0.17, -0.3), (0.0, -0.3)], 24), col,
                            m["nozzle"], sm, smooth_angle=50)
    bk.location = (0.75, 0.0, 0.0)
    if kind == "lok":                                     # its own engine unit (the Blok I) aft, its tanks round the waist
        common.mesh_object(f"{name}-unit-body", common.lathe([(0.0, -LOK_UNIT), (1.0, -LOK_UNIT), (1.3, -LOK_UNIT + 0.4), (1.36, -0.15),
                                                              (1.36, 0.0), (0.0, 0.0)], 96), col, m["grey"], sm, smooth_angle=30)
        ring(f"{name}-unit-seam", col, m["seam"], sm, 1.36, -0.2)
        for k in range(4):
            a = math.pi / 4 + k * math.pi / 2
            b = bmesh.new()
            bmesh.ops.create_uvsphere(b, u_segments=32, v_segments=16, radius=0.45)
            o = common.mesh_object(f"{name}-unit-tank{k}", b, col, m["white"], sm, smooth_angle=60)
            o.location = (1.05 * math.cos(a), 1.05 * math.sin(a), -LOK_UNIT * 0.55)
        eng.location = (0, 0, -LOK_UNIT)
        eng.scale = (1.3, 1.3, 1.3)
        bk.location = (0.75, 0.0, -LOK_UNIT + 0.1)

    # the solar panels: a root strut, a hinge, segments in a frame (deployed at rotation 0; rotate the pivot's Y to fold)
    ARM = 0.7                                             # the root strut: the fold's hinge this far out, so the folded stack
    for side in ((1, -1) if kind != "lok" else ()):       # (its 1.24 m height then radial) stands clear of the hull
        base = common.empty(f"{name}-panel{side}-root", col, sm, (side * 1.36, 0, 0.9))
        base.rotation_euler = (0, 0, 0 if side > 0 else math.pi)
        arm = bmesh.new()
        common.beam((0, 0, 0), (ARM, 0, 0), 0.05, arm)
        common.beam((0, 0, -0.25), (ARM, 0, 0), 0.025, arm)
        common.beam((0, 0, 0.25), (ARM, 0, 0), 0.025, arm)
        common.mesh_object(f"{name}-panel{side}-arm", arm, col, m["frame"], base)
        common.mesh_object(f"{name}-panel{side}-hinge", common.box((0.08, 0.12, 0.5), (ARM, 0, 0)), col, m["grey"], base)
        p = common.empty(f"{name}-panel{side}", col, base, (ARM, 0, 0))    # the pivot the clips turn (its Y: 90 deg folded)
        nseg = 4 if kind == "ok" else 2
        prev = p                                          # the segments on chained hinges: an accordion that folds as the
        for i in range(nseg):                             # root does (a driver on each hinge reads the root's fold)
            seg = common.empty(f"{name}-panel{side}-seg{i}", col, prev, (0.05 if i == 0 else 1.0, 0.0 if i == 0 else (0.03 if i % 2 else -0.03), 0))
            if i > 0:
                fold = seg.driver_add("rotation_euler", 2).driver
                fold.type = "SCRIPTED"
                v = fold.variables.new()
                v.name = "fold"
                v.type = "TRANSFORMS"
                v.targets[0].id = p
                v.targets[0].transform_type = "ROT_Y"
                v.targets[0].transform_space = "LOCAL_SPACE"
                fold.expression = "fold * 2.0" if i % 2 else "-fold * 2.0"     # 90 deg at the root: 180 deg here, zigzag
            common.mesh_object(f"{name}-panel{side}-cell{i}", common.box((0.92, 0.025, 1.24), (0.48, 0, 0)), col, m["cells"], seg)
            fr = bmesh.new()
            for (a, b) in (((0.0, -0.64), (0.96, -0.64)), ((0.0, 0.64), (0.96, 0.64)), ((0.0, -0.64), (0.0, 0.64)),
                           ((0.96, -0.64), (0.96, 0.64))):
                common.beam((a[0], 0, a[1]), (b[0], 0, b[1]), 0.018, fr)
            common.mesh_object(f"{name}-panel{side}-frame{i}", fr, col, m["frame"], seg)
            prev = seg

    # the descent module: the bell under its blanket, the heat shield, windows, the periscope, the parachute lid
    dm = common.empty(f"{name}-dm", col, root, (0, 0, SM + 0.05))
    bell = [(0.0, 0.0), (DM_R, 0.0), (DM_R, 0.1), (1.07, 0.3), (1.0, 0.8), (0.88, 1.3), (0.74, 1.75), (0.6, 2.05), (0.45, DM_H),
            (0.0, DM_H)]
    surface.bevel(common.mesh_object(f"{name}-dm-body", common.lathe(bell, 96), col, m["green"], dm, smooth_angle=30))
    common.mesh_object(f"{name}-dm-shield", common.lathe([(0.0, -0.08), (DM_R - 0.02, -0.04), (DM_R + 0.01, 0.02), (DM_R + 0.01, 0.06),
                                                          (0.0, 0.06)], 96), col, m["shield"], dm, smooth_angle=50)
    ring(f"{name}-dm-seam", col, m["seam"], dm, DM_R, 0.1)
    for k, az in enumerate((0.3, 2.4)):
        window(f"{name}-dm-window{k}", col, m, dm, 0.93, az, 1.05, tilt=0.35)
    vz = common.empty(f"{name}-dm-vzor", col, dm)        # the Vzor periscope's hood
    on_surface(vz, 0.95, -0.55, 1.0, tilt=0.35)
    common.mesh_object(f"{name}-dm-vzor-hood", common.lathe([(0.0, 0.0), (0.13, 0.0), (0.12, 0.12), (0.06, 0.18), (0.0, 0.18)], 24), col,
                       m["grey"], vz, smooth_angle=40)
    lid = common.empty(f"{name}-dm-chute-lid", col, dm)   # the parachute container's lid, outlined
    on_surface(lid, 0.99, 3.4, 0.85, tilt=0.25)
    fb = bmesh.new()
    for (a, b) in (((-0.32, -0.25), (0.32, -0.25)), ((-0.32, 0.25), (0.32, 0.25)), ((-0.32, -0.25), (-0.32, 0.25)), ((0.32, -0.25), (0.32, 0.25))):
        common.beam((a[0], a[1], 0.0), (b[0], b[1], 0.0), 0.012, fb)
    common.mesh_object(f"{name}-dm-chute-lid-seam", fb, col, m["seam"], lid)

    om = None
    if kind in ("ok", "lok"):
        # the orbital module: the quilted sphere, the side hatch (-Y), windows, antennas, handrails, the docking gear
        om = common.empty(f"{name}-om", col, dm, (0, 0, DM_H + 0.05))
        b = bmesh.new()
        bmesh.ops.create_uvsphere(b, u_segments=64, v_segments=32, radius=OM_R)
        o = common.mesh_object(f"{name}-om-body", b, col, m["green_ball"], om, smooth_angle=60)
        o.location = (0, 0, OM_C)
        ring(f"{name}-om-equator", col, m["seam"], om, OM_R, OM_C - 0.015)
        h = common.empty(f"{name}-om-hatch-frame", col, om)
        on_surface(h, OM_R - 0.02, -math.pi / 2, OM_C)
        common.mesh_object(f"{name}-om-hatch-ring", common.lathe([(0.32, 0.0), (0.38, 0.0), (0.38, 0.05), (0.32, 0.05)], 48), col, m["grey"], h,
                           smooth_angle=40)
        hinge = common.empty(f"{name}-om-hatch", col, h, (0, 0.33, 0.05))      # the lid swings out about its hinge (local X)
        lidm = common.mesh_object(f"{name}-om-hatch-lid", common.lathe([(0.0, 0.0), (0.33, 0.0), (0.33, 0.04), (0.0, 0.05)], 48), col,
                                  m["grey"], hinge, smooth_angle=40)
        lidm.location = (0, -0.33, 0)
        for k, az in enumerate((0.4, 2.1)):
            window(f"{name}-om-window{k}", col, m, om, OM_R - 0.03, az, OM_C + 0.25, size=0.09)
        for k, az in enumerate((0.9, 2.6, 3.9, 5.4)):     # the whip antennas, swept forward
            whip(f"{name}-om-whip{k}", col, m, om, (OM_R * 0.8 * math.cos(az), OM_R * 0.8 * math.sin(az), OM_C + 0.6),
                 (math.cos(az) * 0.4, math.sin(az) * 0.4, 1.0), 1.2)
        rail = bmesh.new()                                 # handrails beside the hatch and along the sphere
        for side in (-0.42, 0.42):
            for i in range(10):
                th0, th1 = math.radians(-50 + 100 * i / 10), math.radians(-50 + 100 * (i + 1) / 10)
                common.beam((side, -(OM_R + 0.08) * math.cos(th0), OM_C + (OM_R + 0.08) * math.sin(th0)),
                            (side, -(OM_R + 0.08) * math.cos(th1), OM_C + (OM_R + 0.08) * math.sin(th1)), 0.018, rail)
        if kind == "lok":                                  # the LOK's handrail round toward Kontakt (lok_eva.py's route)
            for i in range(12):
                th0, th1 = math.radians(-60 + 120 * i / 12), math.radians(-60 + 120 * (i + 1) / 12)
                common.beam((1.2 * math.cos(th0), 0.0, OM_C + 1.2 * math.sin(th0)), (1.2 * math.cos(th1), 0.0, OM_C + 1.2 * math.sin(th1)),
                            0.025, rail)
        common.mesh_object(f"{name}-om-rail", rail, col, m["frame"], om)
        if kind == "ok":                                   # the Igla antenna on its boom
            boom = bmesh.new()
            common.beam((0.0, OM_R * 0.7, OM_C + 0.75), (0.0, 1.5, OM_C + 1.35), 0.025, boom)
            common.mesh_object(f"{name}-om-igla-boom", boom, col, m["frame"], om)
            ig = common.mesh_object(f"{name}-om-igla", common.lathe([(0.0, 0.0), (0.12, 0.02), (0.22, 0.07), (0.21, 0.08), (0.0, 0.03)], 32),
                                    col, m["white"], om, smooth_angle=40)
            ig.location = (0.0, 1.5, OM_C + 1.35)
            ig.rotation_euler = (math.radians(-60), 0, 0)
        common.mesh_object(f"{name}-om-dock", common.lathe([(0.0, 2.1), (0.42, 2.1), (0.42, 2.18), (0.3, 2.3), (0.25, 2.55), (0.0, 2.55)], 48),
                           col, m["grey"], om, smooth_angle=40)
        if name == "sb":                                   # the passive ship's drogue: a cone to take the probe
            common.mesh_object(f"{name}-om-drogue", common.lathe([(0.12, 2.3), (0.4, 2.62), (0.38, 2.64), (0.1, 2.33)], 48), col, m["grey"], om,
                               smooth_angle=40)
        else:                                              # the active ship's probe (Igla's docking rod)
            probe = bmesh.new()
            common.beam((0, 0, 2.55), (0, 0, 3.2), 0.04, probe)
            common.mesh_object(f"{name}-om-probe", probe, col, m["frame"], om)
            common.mesh_object(f"{name}-om-probe-head", common.lathe([(0.0, 3.15), (0.06, 3.15), (0.0, 3.27)], 16), col, m["frame"], om,
                               smooth_angle=40)
    else:
        # the L1: an adapter ring where the orbital module would be, the high-gain dish on its boom
        common.mesh_object(f"{name}-adapter", common.lathe([(0.0, DM_H), (0.62, DM_H), (0.64, DM_H + 0.05), (0.62, DM_H + 0.35),
                                                            (0.0, DM_H + 0.35)], 64), col, m["grey"], dm, smooth_angle=30)
        ring(f"{name}-adapter-seam", col, m["seam"], dm, 0.62, DM_H + 0.17)
        boom = bmesh.new()
        common.beam((1.36, 0, 2.3), (2.4, 0, 3.4), 0.045, boom)
        common.beam((1.36, 0.1, 2.0), (2.4, 0, 3.4), 0.02, boom)
        common.mesh_object(f"{name}-dish-boom", boom, col, m["frame"], sm)
        dish = common.lathe([(0.0, 0.0), (0.2, 0.01), (0.5, 0.08), (0.62, 0.13), (0.6, 0.15), (0.0, 0.03)], 48)
        d = common.mesh_object(f"{name}-dish", dish, col, m["white"], sm, smooth_angle=40)
        d.location = (2.4, 0, 3.4)
        d.rotation_euler = (0, math.radians(-60), 0)
        whip(f"{name}-dm-whip", col, m, dm, (0.5, 0.2, DM_H), (0.3, 0.2, 1.0), 1.0)
    if os.environ.get("LW_GREEBLES"):
        _greebles(col, name, kind, m, sm, dm, om, prof, bell)
    return root, dm, sm, om


def _greebles(col, name, kind, m, sm, dm, om, sm_prof, bell):
    """(2026-11-30, being tried) small hardware over the hulls (greebles.py): dense on the service module's bands and the LOK's
    engine unit, sparse on the descent module's blanket, a fair amount on the orbital module; bolt heads round the seams."""
    import greebles
    import surface
    # the small parts' own metal and gold, duller than the frames' (a flat face of polished metal mirrors the sun like a lamp)
    gm = surface.metal(f"{name}-hq-greeble-metal", (0.55, 0.55, 0.53), roughness=0.42)
    gg = common.material(f"{name}-hq-greeble-gold", (0.6, 0.45, 0.2), roughness=0.45, metallic=1.0)
    if os.environ.get("LW_WEAR"):
        surface.wear(gm, "metal", bare=(0.75, 0.75, 0.72))
    mats = dict(metal=gm, paint=m["grey"], white=m["white"], dark=m["seam"], gold=gg,
                foil=surface.foil(f"{name}-hq-foil", (0.6, 0.6, 0.58), roughness=0.34))
    greebles.scatter(f"{name}-sm-skirt", col, sm, mats, (0.08, 0.32), 11, density=4.0, profile=sm_prof, pipes=3, rails=0, rows=1,
                     avoid=[(math.pi / 4 + k * math.pi / 2, 0.42, 0.25) for k in range(4)])
    greebles.scatter(f"{name}-sm-upper", col, sm, mats, (1.74, 2.08), 12, density=4.0, profile=sm_prof, pipes=2, rails=0,
                     avoid=[(0.0, 1.9, 0.3), (math.pi, 1.9, 0.3)])
    greebles.scatter(f"{name}-sm-cone", col, sm, mats, (2.22, 2.62), 13, density=4.5, profile=sm_prof, pipes=3, rails=1, rows=1,
                     stringers=24)
    for z, r in ((0.36, 1.3), (2.1, 1.1)):
        greebles.bolts(f"{name}-sm-seam{z}", col, sm, m["frame"], r, z, count=96)
    if kind == "lok":
        unit = [(1.0, -LOK_UNIT), (1.3, -LOK_UNIT + 0.4), (1.36, -0.15)]
        greebles.scatter(f"{name}-unit", col, sm, mats, (-LOK_UNIT + 0.45, -0.25), 14, density=3.5, profile=unit, pipes=6, rails=1,
                         stringers=32,
                         avoid=[(math.pi / 4 + k * math.pi / 2, -LOK_UNIT * 0.55, 0.5) for k in range(4)])
    greebles.scatter(f"{name}-dm", col, dm, mats, (0.25, 1.9), 15, density=1.0, profile=bell, pipes=1, rails=1,
                     avoid=[(0.3, 1.05, 0.22), (2.4, 1.05, 0.22), (-0.55, 1.0, 0.25), (3.4, 0.85, 0.45)],
                     kinds={"box": 3, "plate": 1, "dome": 2, "bottle": 0.5})
    greebles.bolts(f"{name}-dm-seam", col, dm, m["frame"], DM_R, 0.1, count=96)
    if om is not None:
        av = [(-math.pi / 2, OM_C, 0.62), (0.4, OM_C + 0.25, 0.18), (2.1, OM_C + 0.25, 0.18)]
        av += [(az, OM_C + 0.6, 0.12) for az in (0.9, 2.6, 3.9, 5.4)]
        if kind == "lok":
            av += [(0.0, OM_C + dz, 0.16) for dz in (-0.9, -0.6, -0.3, 0.0, 0.3, 0.6, 0.9)]
        if kind == "ok":
            av += [(math.pi / 2, OM_C + 0.75, 0.25)]
        greebles.scatter(f"{name}-om", col, om, mats, (OM_C - 0.7, OM_C + 0.8), 16, density=2.5, sphere=(OM_R, OM_C), pipes=2, rails=1,
                         avoid=av)
        greebles.bolts(f"{name}-om-seam", col, om, m["frame"], OM_R, OM_C, count=120, size=0.01)


# --- a turntable check --------------------------------------------------------------------------------------

def _check(kind):
    import style_tests
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    sc = bpy.context.scene
    style_tests.render_settings(samples=24)
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.01, 0.01, 0.012, 1)
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sc.collection.objects.link(sun)
    sun.data.energy = 4.0
    sun.rotation_euler = (math.radians(55), 0, math.radians(35))
    root = build(common.collection("soyuz"), kind)[0]
    root.rotation_euler = (0, math.radians(90), 0)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.lens = 40
    out = Path("O:/Video/LaunchWindow/replay-3d/previews/soyuz-hq")
    out.mkdir(parents=True, exist_ok=True)
    centre = Vector((3.8, 0, 0))
    for nm, d in (("three_quarter", Vector((0.5, -1.0, 0.45))), ("hatch_side", Vector((0.1, -1.0, 0.1))), ("aft", Vector((-1.0, -0.6, 0.4))),
                  ("front", Vector((1.0, -0.5, 0.3)))):
        loc = centre + d.normalized() * 13.0
        cam.location = loc
        cam.rotation_euler = (centre - loc).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = str(out / f"{kind}_{nm}.png")
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    _check(argv[0] if argv else "ok")
