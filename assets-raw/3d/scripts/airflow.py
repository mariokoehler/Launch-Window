"""The air streaming past a rocket plane coming down nose high (the X-15's and the E-154's descent, user, 2026-12-07). No
plasma (the X-15 heated up but made no glowing sheath): a white, cloudy, translucent air that shows where the air comes
from, all along the airflow (from ahead and below, `alpha` under the nose axis):
- trails off the wing tips and the fin's top (the parts the flow leaves clear of the body);
- wisps of the free stream rushing past along the flight path (the motion, with the camera riding along);
- the bow wave: a soft hollow cone of white opening from just ahead of the nose back along the body, tilted toward the flow, its sides bright
  where they're seen edge on (as a vapour cone reads), noisy, fading toward its open end;
- the air packed against the windward faces (the belly, the nose, the leading edges) glowing faintly white: a shell
  over the plane's own meshes, lit where its normal faces into the flow.

`build(plane, alpha, n)`: under `plane` (+X its nose, +Z up, the frame it's keyed in), seeded from its own meshes'
extent; returns (the strength sockets, the objects made, the glow's shells); `key(sockets, f, 0..1)` keys the
strength.
"""
import math
import os
import random

import bpy
from mathutils import Matrix, Vector

import common

COLOUR = (0.86, 0.9, 1.0)
SPEED = 1.0 / 10.0          # the trails' texture running back (their length per frame)
OPACITY = 0.5               # the thickest a trail gets
WISPS, WISP_V = 40, 60.0    # the free stream's wisps, their speed past the plane (m/s, drawn: far slower than Mach 5)
WISP_OPACITY = 0.16
BOW = False                 # (tried 2026-12-07: its silhouette drew hard straight lines; the wisps carry the flow)
BOW_HALF, BOW_TILT, BOW_OPACITY = math.radians(16), math.radians(10), 0.9   # the bow wave: half angle, its axis tilted up
                                                    # from the body's toward the flow (it hugs the windward side), strength
PACKED = 0.8                # the windward glow at full
STRENGTH = "airflow-strength"


def _inv(nt, sock):
    m = nt.nodes.new("ShaderNodeMath")
    m.operation = "SUBTRACT"
    m.inputs[0].default_value = 1.0
    nt.links.new(sock, m.inputs[1])
    return m.outputs[0]


def _mul(nt, *socks):
    a = socks[0]
    for s in socks[1:]:
        m = nt.nodes.new("ShaderNodeMath")
        m.operation = "MULTIPLY"
        nt.links.new(a, m.inputs[0])
        if isinstance(s, (int, float)):
            m.inputs[1].default_value = s
        else:
            nt.links.new(s, m.inputs[1])
        a = m.outputs[0]
    return a


def _new(name):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.surface_render_method = "BLENDED"
    mat.use_backface_culling = False
    nt = mat.node_tree
    nt.nodes.clear()
    v = nt.nodes.new("ShaderNodeValue")
    v.name = STRENGTH
    v.outputs[0].default_value = 0.0
    return mat, nt, v.outputs[0]


def _finish(nt, alpha, strength=1.6):
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*COLOUR, 1)
    em.inputs["Strength"].default_value = strength
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(alpha, mix.inputs["Fac"])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])


def _trail_material(wisp=False):
    """A streamer: a noise stretched along it, run back with the frame; in at the root, thinning to the tail, soft edged.
    `wisp`: a free-stream wisp, in and out at both ends, fainter."""
    mat, nt, s = _new("airflow-wisp" if wisp else "airflow-trail")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])             # (Z: 0 at the root, 1 at the tail)
    run = nt.nodes.new("ShaderNodeValue")
    run.outputs[0].driver_add("default_value").driver.expression = f"-frame * {SPEED}"
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(run.outputs[0], comb.inputs["Z"])
    sc = nt.nodes.new("ShaderNodeVectorMath")
    sc.operation = "MULTIPLY"
    nt.links.new(tc.outputs["Generated"], sc.inputs[0])
    sc.inputs[1].default_value = (3.0, 3.0, 1.2) if wisp else (7.0, 7.0, 1.4)
    add = nt.nodes.new("ShaderNodeVectorMath")
    add.operation = "ADD"
    nt.links.new(sc.outputs[0], add.inputs[0])
    nt.links.new(comb.outputs[0], add.inputs[1])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 1.6
    nz.inputs["Detail"].default_value = 4.0
    nt.links.new(add.outputs[0], nz.inputs["Vector"])
    wisp = nt.nodes.new("ShaderNodeMapRange")
    wisp.interpolation_type = "SMOOTHSTEP"
    wisp.inputs["From Min"].default_value = 0.35
    wisp.inputs["From Max"].default_value = 0.7
    nt.links.new(nz.outputs["Fac"], wisp.inputs["Value"])
    head = nt.nodes.new("ShaderNodeMapRange")
    head.inputs["From Max"].default_value = 0.05
    nt.links.new(sep.outputs["Z"], head.inputs["Value"])
    inv = nt.nodes.new("ShaderNodeMath")
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1.0
    nt.links.new(sep.outputs["Z"], inv.inputs[1])
    tail = nt.nodes.new("ShaderNodeMath")
    tail.operation = "POWER"
    nt.links.new(inv.outputs[0], tail.inputs[0])
    tail.inputs[1].default_value = 1.6
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.5
    soft = nt.nodes.new("ShaderNodeMath")
    soft.operation = "POWER"
    nt.links.new(_inv(nt, lw.outputs["Facing"]), soft.inputs[0])
    soft.inputs[1].default_value = 1.5
    if wisp:
        sine = nt.nodes.new("ShaderNodeMath")             # sin(pi z): 0 at both ends
        sine.operation = "SINE"
        nt.links.new(_mul(nt, sep.outputs["Z"], math.pi), sine.inputs[0])
        _finish(nt, _mul(nt, wisp.outputs["Result"], sine.outputs[0], soft.outputs[0], s, WISP_OPACITY), strength=1.2)
        return mat
    _finish(nt, _mul(nt, wisp.outputs["Result"], head.outputs["Result"], tail.outputs[0], soft.outputs[0], s, OPACITY))
    return mat


def _packed_material(into, name="airflow-packed"):
    """The windward glow: white where the face's normal, in its own object's frame, looks into the oncoming air `into`
    (given in that frame: the shell rides rigidly on the plane); thicker seen edge on (a soft layer, not a paint)."""
    mat, nt, s = _new(name)
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    vt = nt.nodes.new("ShaderNodeVectorTransform")
    vt.vector_type = "NORMAL"
    vt.convert_from, vt.convert_to = "WORLD", "OBJECT"
    nt.links.new(geo.outputs["Normal"], vt.inputs[0])
    dot = nt.nodes.new("ShaderNodeVectorMath")
    dot.operation = "DOT_PRODUCT"
    nt.links.new(vt.outputs[0], dot.inputs[0])
    dot.inputs[1].default_value = tuple(Vector(into).normalized())
    face = nt.nodes.new("ShaderNodeMapRange")
    face.interpolation_type = "SMOOTHSTEP"
    face.inputs["From Min"].default_value = 0.1
    face.inputs["From Max"].default_value = 0.9
    nt.links.new(dot.outputs["Value"], face.inputs["Value"])
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.6
    rim = nt.nodes.new("ShaderNodeMath")
    rim.operation = "MULTIPLY_ADD"
    nt.links.new(lw.outputs["Fresnel"], rim.inputs[0])
    rim.inputs[1].default_value = 0.8
    rim.inputs[2].default_value = 0.35
    f = face.outputs["Result"] if not os.environ.get("LW_AIRFLOW_DEBUG") else 1.0
    _finish(nt, _mul(nt, rim.outputs[0], f, s, PACKED) if not isinstance(f, float) else _mul(nt, rim.outputs[0], s, PACKED),
            strength=1.4)
    return mat


def _bow_material():
    """The bow wave: a shell bright edge on (Layer Weight's Facing), broken by a noise run back along it, strongest at
    the apex and thinning toward the open end."""
    mat, nt, s = _new("airflow-bow")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])             # (Z: 0 at the apex, 1 at the open end)
    run = nt.nodes.new("ShaderNodeValue")
    run.outputs[0].driver_add("default_value").driver.expression = f"-frame * {SPEED * 0.6}"
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(run.outputs[0], comb.inputs["Z"])
    sc = nt.nodes.new("ShaderNodeVectorMath")
    sc.operation = "MULTIPLY"
    nt.links.new(tc.outputs["Generated"], sc.inputs[0])
    sc.inputs[1].default_value = (5.0, 5.0, 2.5)
    add = nt.nodes.new("ShaderNodeVectorMath")
    add.operation = "ADD"
    nt.links.new(sc.outputs[0], add.inputs[0])
    nt.links.new(comb.outputs[0], add.inputs[1])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 2.0
    nz.inputs["Detail"].default_value = 5.0
    nt.links.new(add.outputs[0], nz.inputs["Vector"])
    cloud = nt.nodes.new("ShaderNodeMapRange")
    cloud.interpolation_type = "SMOOTHSTEP"
    cloud.inputs["From Min"].default_value = 0.3
    cloud.inputs["From Max"].default_value = 0.68
    cloud.inputs["To Min"].default_value = 0.25
    nt.links.new(nz.outputs["Fac"], cloud.inputs["Value"])
    inv = nt.nodes.new("ShaderNodeMath")
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1.0
    nt.links.new(sep.outputs["Z"], inv.inputs[1])
    fade = nt.nodes.new("ShaderNodeMath")
    fade.operation = "POWER"
    nt.links.new(inv.outputs[0], fade.inputs[0])
    fade.inputs[1].default_value = 1.8
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    edge = nt.nodes.new("ShaderNodeMath")
    edge.operation = "POWER"
    nt.links.new(lw.outputs["Facing"], edge.inputs[0])
    edge.inputs[1].default_value = 1.4
    _finish(nt, _mul(nt, cloud.outputs["Result"], fade.outputs[0], edge.outputs[0], s, BOW_OPACITY), strength=1.5)
    return mat


def _extent(plane):
    bpy.context.view_layer.update()
    inv = plane.matrix_world.inverted()
    pts = []
    for o in plane.children_recursive:
        if o.type == "MESH" and not o.hide_render:
            m = inv @ o.matrix_world
            pts += [m @ Vector(c) for c in o.bound_box]
    return pts


def _tube(name, col, mat, parent, root, flow, length, r0, r1):
    bm = common.lathe([(0.0, 0.0), (r0, 0.02 * length), (0.5 * (r0 + r1), 0.4 * length), (r1, length), (0.0, length)], 20)
    o = common.mesh_object(name, bm, col, mat, parent, smooth_angle=180)
    o.rotation_mode = "QUATERNION"
    o.location = root
    o.rotation_quaternion = flow.to_track_quat("Z", "Y")
    o.visible_shadow = False
    return o


def build(plane, alpha, n, col=None, fps=30):
    col = col or common.collection("airflow")
    pts = _extent(plane)
    xmax, xmin = max(p.x for p in pts), min(p.x for p in pts)
    zmin, zmax = min(p.z for p in pts), max(p.z for p in pts)
    span = max(abs(p.y) for p in pts)
    L = xmax - xmin
    flow = Vector((-math.cos(alpha), 0.0, math.sin(alpha)))   # the air past the plane: back, and up past its belly
    meshes = [c for c in plane.children_recursive if c.type == "MESH" and not c.hide_render]   # (before ours are added)
    trail_mat, wisp_mat = _trail_material(), _trail_material(wisp=True)
    to_plane = plane.matrix_world.inverted()
    made, shells, packed = [], [], []
    for k, tp in enumerate((max(pts, key=lambda p: p.y), min(pts, key=lambda p: p.y))):
        made.append(_tube(f"air-tip{k}", col, trail_mat, plane, tp + flow * 0.1, flow, 1.2 * L, 0.05, 0.6))
    top = max(pts, key=lambda p: p.z)
    made.append(_tube("air-fin", col, trail_mat, plane, Vector((top.x, 0.0, zmax)) + flow * 0.1, flow, 1.0 * L, 0.04, 0.5))
    # the bow wave: from just ahead of and below the nose (where the air meets it), back along the flow
    nose = max(pts, key=lambda p: p.x)
    axis = Vector((-math.cos(BOW_TILT), 0.0, math.sin(BOW_TILT)))
    apex = Vector((xmax, 0.0, nose.z)) - axis * 0.03 * L - Vector((0, 0, 0.01 * L))
    length = 0.95 * L
    rings = [(0.0, 0.0)] + [(length * u * math.tan(BOW_HALF) * (0.35 + 0.65 * u ** 0.5) / 1.0, length * u)
                            for u in (0.02, 0.06, 0.12, 0.2, 0.32, 0.46, 0.62, 0.8, 1.0)]
    bm = common.lathe(rings, 48)
    bow_mat = _bow_material()
    if not BOW:
        bm.free()
    bow = None if not BOW else common.mesh_object("air-bow", bm, col, bow_mat, plane, smooth_angle=180)
    if bow is not None:
        bow.rotation_mode = "QUATERNION"
        bow.location = apex
        bow.rotation_quaternion = axis.to_track_quat("Z", "Y")
        bow.visible_shadow = False
        made.append(bow)
    # the windward glow: a shell over each of the plane's meshes, its own object on the same mesh, pushed out a little
    for o in meshes:
        if len(o.data.vertices) < 8:
            continue
        sh = bpy.data.objects.new(f"air-packed-{o.name}", o.data)
        col.objects.link(sh)
        sh.parent = o
        sh.matrix_parent_inverse = Matrix()
        rot = (to_plane @ o.matrix_world).to_3x3().normalized()     # the plane's frame -> this object's
        pm = _packed_material(rot.inverted() @ -flow, f"airflow-packed-{o.name}")
        packed.append(pm)
        for slot in sh.material_slots:
            slot.link = "OBJECT"
            slot.material = pm
        d = sh.modifiers.new("out", "DISPLACE")
        d.strength = 0.03 * L / 15.0
        d.mid_level = 0.0
        sh.visible_shadow = False
        shells.append(sh)
    made += shells
    # the free stream's wisps, rushing past along the flow and coming round again
    rnd = random.Random(23)
    reach = 3.0 * L
    centre = Vector(((xmax + xmin) / 2, 0.0, (zmax + zmin) / 2))
    wisps = []
    for k in range(WISPS):
        a = rnd.uniform(-0.6 * math.pi, 0.6 * math.pi)            # (round the plane but for the camera's side, -Y: y = cos a)
        r = rnd.uniform(0.2, 1.0) * max(span, 0.3 * L) + 0.1 * L
        side = Vector((0.0, math.cos(a), math.sin(a)))
        side = (side - flow * side.dot(flow)).normalized() * r
        w = _tube(f"air-wisp{k}", col, wisp_mat, plane, Vector(), flow, rnd.uniform(0.3, 0.6) * L, 0.04 * L, 0.08 * L)
        wisps.append((w, side, rnd.uniform(0, reach), rnd.uniform(0.8, 1.25)))
        made.append(w)
    for f in range(n + 1):
        t = f / fps
        for w, side, ph, v in wisps:
            s = (ph + WISP_V * v * t) % reach - 0.5 * reach
            w.location = centre + side + flow * (s - 0.5 * L)
            w.keyframe_insert("location", frame=f)
    sockets = [m.node_tree.nodes[STRENGTH].outputs[0] for m in [trail_mat, wisp_mat, bow_mat] + packed]
    return sockets, made, shells


def key(sockets, f, value):
    for s in sockets:
        s.default_value = value
        s.id_data.keyframe_insert(s.path_from_id("default_value"), frame=f)

