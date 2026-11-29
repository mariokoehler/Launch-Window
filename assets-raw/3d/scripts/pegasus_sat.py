"""Pegasus, the micrometeoroid satellite (1965), on top of the Saturn I's S-IV: a centre section on
the instrument unit and two wings of detector panels, folded accordion-wise inside the boilerplate's
service module for launch and opened by a motor in orbit to a 96 ft (29.3 m) span (NASA's Pegasus
history; the AS-103 accounts). Each wing here: seven panels about 2.1 m by 4.3 m, hinged along their
short edges; the detector surfaces as grids of metal tiles *(check the layout against photographs)*.

`build(col, parent)` puts it at the top of the instrument unit (`parent` in the rocket's space) and
returns (root, wings); `unfold(wings, u, frame)` keys the wings from folded (u = 0) to flat (u = 1);
a wing's own u can lag (the glitch's stalled wing).
"""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector

import common

PANELS = 7
PANEL_W = 2.09           # along the span
PANEL_H = 4.3            # across the span (along the rocket's axis while folded)
THICK = 0.05
CENTRE = (0.7, 2.2, 5.0)  # the centre section: across, deep, tall


def _panel_material():
    """The detector panels: bright metal tiles in a dark frame grid."""
    mat = bpy.data.materials.get("pegasus-panel") or bpy.data.materials.new("pegasus-panel")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    coords = nt.nodes.new("ShaderNodeTexCoord")
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.0
    brick.inputs["Scale"].default_value = 3.0
    brick.inputs["Mortar Size"].default_value = 0.04
    brick.inputs["Brick Width"].default_value = 0.5
    brick.inputs["Row Height"].default_value = 0.35
    brick.inputs["Color1"].default_value = (0.62, 0.64, 0.68, 1)
    brick.inputs["Color2"].default_value = (0.55, 0.58, 0.63, 1)
    brick.inputs["Mortar"].default_value = (0.05, 0.05, 0.06, 1)
    nt.links.new(coords.outputs["Object"], brick.inputs["Vector"])
    nt.links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])
    # half metallic and fairly rough: lit by the sun and the Earth from most angles (a mirror shows
    # only the black sky)
    bsdf.inputs["Metallic"].default_value = 0.45
    bsdf.inputs["Roughness"].default_value = 0.45
    mat.diffuse_color = (0.6, 0.62, 0.66, 1)
    return mat


def build(col, parent, base_z):
    """Pegasus on the instrument unit's top (z = base_z in `parent`'s space). Returns (root, wings):
    wings = [[panel pivots], [panel pivots]] (+X wing, -X wing)."""
    panel = _panel_material()
    frame = common.material("pegasus-frame", (0.7, 0.7, 0.68), roughness=0.4, metallic=0.6)
    gold = common.material("pegasus-canister", (0.75, 0.6, 0.3), roughness=0.3, metallic=1.0)
    root = common.empty("pegasus", col, parent, (0, 0, base_z))
    cx, cy, cz = CENTRE
    body = bmesh.new()
    for x in (-cx / 2, cx / 2):
        for y in (-cy / 2, cy / 2):
            common.beam((x, y, 0), (x, y, cz), 0.08, body)
    for z in (0.05, cz / 2, cz - 0.05):
        for (x0, y0), (x1, y1) in (((-cx / 2, -cy / 2), (cx / 2, -cy / 2)), ((cx / 2, -cy / 2), (cx / 2, cy / 2)),
                                   ((cx / 2, cy / 2), (-cx / 2, cy / 2)), ((-cx / 2, cy / 2), (-cx / 2, -cy / 2))):
            common.beam((x0, y0, z), (x1, y1, z), 0.06, body)
    common.mesh_object("pegasus-centre", body, col, frame, root)
    can = common.lathe([(0.0, 0.3), (0.28, 0.3), (0.28, 1.6), (0.0, 1.6)], 24)
    common.mesh_object("pegasus-canister", can, col, gold, root, smooth_angle=40)
    wings = []
    for side in (1, -1):
        pivots = []
        hinge = common.empty(f"pegasus-wing{side}", col, root, (side * cx / 2, -cy / 2 + 0.1, cz / 2))
        prev = hinge
        for i in range(PANELS):
            p = common.empty(f"pegasus-wing{side}-p{i}", col, prev, (0, 0, 0) if i == 0 else (side * PANEL_W, 0, 0))
            bm = common.box((PANEL_W, THICK, PANEL_H), (side * PANEL_W / 2, 0, 0))
            common.mesh_object(f"pegasus-wing{side}-panel{i}", bm, col, panel, p)
            edge = bmesh.new()
            for zz in (-PANEL_H / 2, PANEL_H / 2):
                common.beam((0, 0, zz), (side * PANEL_W, 0, zz), 0.05, edge)
            common.mesh_object(f"pegasus-wing{side}-edge{i}", edge, col, frame, p)
            pivots.append(p)
            prev = p
        wings.append(pivots)
    return root, wings


def fold_angle(u):
    """Each hinge's angle (radians) at unfolding u: near 180 (panels doubled back flat on each
    other) to 0 (flat out)."""
    return math.radians(172) * (1 - u)


def unfold(wings, u_of, frame):
    """Keys the wings at `frame`: `u_of(side_index)` how far each has opened (0..1). The accordion:
    each panel turns the other way from the one before, so the stack opens like a fan of pages."""
    for w, pivots in enumerate(wings):
        side = 1 if w == 0 else -1
        a = fold_angle(u_of(w))
        for i, p in enumerate(pivots):
            sign = 1 if i % 2 == 0 else -1
            turn = (a / 2 if i == 0 else a) * sign * side
            p.rotation_euler = (0, 0, turn)
            p.keyframe_insert("rotation_euler", frame=frame)
