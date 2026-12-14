"""Planets for the deep-space clips: Venus (a pale, faintly banded cloud ball), Mercury (the Moon's map as crater detail
only, mottled, warmer and darker: `mercury_material`), and a flyby past one (`build_flyby`: Luna 3's, timed to the drawn
flyby sidecars) with any probe; `venus_behind()` swaps the Earth of Ranger's coast for Venus; the Earth departure
(`build_departure`: the probe alone after the TPI's separation, unfolding or turning to its cruise attitude) and an orbit round Venus
(`build_venus_orbit`). Used by
mariner10_space.py and mariner5_space.py.
"""
import math
import random

import bmesh
import bpy
from mathutils import Matrix, Quaternion, Vector

import biosat_return
import common
import earth
import launch_clip
import moon
import puffs
import r7
import ranger_space as rs
import space_fx
import style_tests
import vostok_flight

FPS = 30
smooth = launch_clip.smooth
keyed, cam_keys = rs.keyed, rs.cam_keys

FB_TURN, FB_FORK, FB_JETS = (0.6, 2.4), 3.5, 4.033


def venus_material(name="venus"):
    """A pale cream cloud deck, faintly banded (stretched noise), the limb darkening by the shading alone."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = 1.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, 1.0, 6.0)          # bands across the latitudes
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 3.0
    nz.inputs["Detail"].default_value = 6.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.66, 0.57, 0.42, 1.0)
    ramp.color_ramp.elements[1].color = (0.94, 0.9, 0.78, 1.0)
    ramp.color_ramp.elements[0].position = 0.38                # (noise sits near 0.5: spread it)
    ramp.color_ramp.elements[1].position = 0.62
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])        # (0-1 across it: the bands at any size)
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    fine = nt.nodes.new("ShaderNodeTexNoise")                    # finer swirls, for the close views
    fine.inputs["Scale"].default_value = 40.0
    fine.inputs["Detail"].default_value = 8.0
    mix = nt.nodes.new("ShaderNodeMath")
    mix.operation = "MULTIPLY_ADD"
    mix.inputs[1].default_value = 0.65
    nt.links.new(mp.outputs["Vector"], fine.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], mix.inputs[0])
    fadd = nt.nodes.new("ShaderNodeMath")
    fadd.operation = "MULTIPLY"
    fadd.inputs[1].default_value = 0.35
    nt.links.new(fine.outputs["Fac"], fadd.inputs[0])
    nt.links.new(fadd.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    return m


def venus(col, centre, radius):
    o = bpy.data.objects.new("venus", bpy.data.meshes.new("venus"))
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=128, v_segments=64, radius=radius)
    bm.to_mesh(o.data)
    bm.free()
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(venus_material())
    col.objects.link(o)
    o.visible_shadow = False                                     # at its size its shadow map swallows the probe
    o.location = centre
    o.rotation_euler = (math.radians(15), 0, 0)
    return o



def mars_material(name="mars"):
    """Rust with darker markings (low-frequency noise past a threshold), white polar caps, a faint crater bump."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = 0.95
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 2.5
    nz.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Generated"], nz.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.42
    ramp.color_ramp.elements[0].color = (0.16, 0.07, 0.035, 1.0)               # the dark markings
    ramp.color_ramp.elements[1].position = 0.55
    ramp.color_ramp.elements[1].color = (0.55, 0.24, 0.1, 1.0)                 # the rusty plains
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    cap = nt.nodes.new("ShaderNodeMapRange")                                     # 1 near either pole
    cap.inputs["From Min"].default_value = 0.487
    cap.inputs["From Max"].default_value = 0.495
    sub = nt.nodes.new("ShaderNodeMath")
    sub.operation = "SUBTRACT"
    sub.inputs[1].default_value = 0.5
    ab = nt.nodes.new("ShaderNodeMath")
    ab.operation = "ABSOLUTE"
    nt.links.new(sep.outputs["Z"], sub.inputs[0])
    nt.links.new(sub.outputs[0], ab.inputs[0])
    nt.links.new(ab.outputs[0], cap.inputs["Value"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["B"].default_value = (0.9, 0.88, 0.85, 1.0)
    nt.links.new(cap.outputs["Result"], mix.inputs["Factor"])
    nt.links.new(ramp.outputs["Color"], mix.inputs["A"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    vor = nt.nodes.new("ShaderNodeTexVoronoi")                                    # craters, faintly, for the close views
    vor.inputs["Scale"].default_value = 60.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.15
    nt.links.new(tc.outputs["Generated"], vor.inputs["Vector"])
    nt.links.new(vor.outputs["Distance"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def mars(col, centre, radius):
    o = bpy.data.objects.new("mars", bpy.data.meshes.new("mars"))
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=128, v_segments=64, radius=radius)
    bm.to_mesh(o.data)
    bm.free()
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(mars_material())
    col.objects.link(o)
    o.visible_shadow = False
    o.location = centre
    o.rotation_euler = (math.radians(25), 0, 0)
    return o


def banded_material(name, colours, spot=None, bands=9.0):
    """A gas giant's bands: noise stretched along its axis (generated coordinates), so the bands vary in width and their
    edges waver; `colours` four (r, g, b) from dark to light; `spot` an (r, g, b) for Jupiter's red spot, south of the
    equator on the side the clips see (-Y)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = 1.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.35, 0.35, bands)
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 1.2
    nz.inputs["Detail"].default_value = 5.0
    nz.inputs["Distortion"].default_value = 0.4
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.32, (*colours[0], 1)
    els[1].position, els[1].color = 0.68, (*colours[3], 1)
    e = els.new(0.45)
    e.color = (*colours[1], 1)
    e = els.new(0.56)
    e.color = (*colours[2], 1)
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    col_out = ramp.outputs["Color"]
    if spot:
        d = nt.nodes.new("ShaderNodeVectorMath")
        d.operation = "DISTANCE"
        sm = nt.nodes.new("ShaderNodeMapping")
        sm.inputs["Scale"].default_value = (1.0, 1.0, 2.0)                 # an oval, long along the bands
        nt.links.new(tc.outputs["Generated"], sm.inputs["Vector"])
        nt.links.new(sm.outputs["Vector"], d.inputs[0])
        d.inputs[1].default_value = (0.4, 0.04, 0.36 * 2.0)
        cut = nt.nodes.new("ShaderNodeMapRange")
        cut.inputs["From Min"].default_value = 0.0
        cut.inputs["From Max"].default_value = 0.12
        cut.inputs["To Min"].default_value = 1.0
        cut.inputs["To Max"].default_value = 0.0
        nt.links.new(d.outputs["Value"], cut.inputs["Value"])
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.inputs["B"].default_value = (*spot, 1)
        nt.links.new(cut.outputs["Result"], mix.inputs["Factor"])
        nt.links.new(col_out, mix.inputs["A"])
        col_out = mix.outputs["Result"]
    nt.links.new(col_out, bsdf.inputs["Base Color"])
    return m


def _sphere(name, col, centre, radius, mat, tilt=0.0):
    o = bpy.data.objects.new(name, bpy.data.meshes.new(name))
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=128, v_segments=64, radius=radius)
    bm.to_mesh(o.data)
    bm.free()
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(mat)
    col.objects.link(o)
    o.visible_shadow = False
    o.location = centre
    o.rotation_euler = (math.radians(tilt), 0, 0)
    return o


def jupiter(col, centre, radius):
    mat = banded_material("jupiter", [(0.36, 0.23, 0.14), (0.62, 0.45, 0.3), (0.86, 0.76, 0.6), (0.96, 0.93, 0.86)], spot=(0.66, 0.28, 0.14))
    return _sphere("jupiter", col, centre, radius, mat, tilt=8.0)


def saturn(col, centre, radius):
    """Saturn, pale and softly banded, its rings (an annulus from 1.24 to 2.27 radii, banded and partly clear, the
    Cassini division dark) round its equator; the globe the root."""
    mat = banded_material("saturn", [(0.62, 0.52, 0.36), (0.78, 0.69, 0.5), (0.88, 0.81, 0.62), (0.95, 0.91, 0.78)], bands=6.0)
    o = _sphere("saturn", col, centre, radius, mat, tilt=25.0)
    o.rotation_euler = (math.radians(25), math.radians(-25), 0)        # the rings open to the clips' cameras (they look along +X)
    ring = bpy.data.objects.new("saturn-rings", bpy.data.meshes.new("saturn-rings"))
    bm = bmesh.new()
    segs, r0, r1 = 192, 1.24 * radius, 2.27 * radius
    inner = [bm.verts.new((r0 * math.cos(2 * math.pi * k / segs), r0 * math.sin(2 * math.pi * k / segs), 0)) for k in range(segs)]
    outer = [bm.verts.new((r1 * math.cos(2 * math.pi * k / segs), r1 * math.sin(2 * math.pi * k / segs), 0)) for k in range(segs)]
    for k in range(segs):
        bm.faces.new((inner[k], inner[(k + 1) % segs], outer[(k + 1) % segs], outer[k]))
    bm.to_mesh(ring.data)
    bm.free()
    rm = bpy.data.materials.new("saturn-rings")
    rm.use_nodes = True
    try:
        rm.surface_render_method = "DITHERED"
    except (AttributeError, TypeError):
        pass
    nt = rm.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ln = nt.nodes.new("ShaderNodeVectorMath")
    ln.operation = "LENGTH"
    nt.links.new(tc.outputs["Object"], ln.inputs[0])
    nrm = nt.nodes.new("ShaderNodeMapRange")
    nrm.inputs["From Min"].default_value = r0
    nrm.inputs["From Max"].default_value = r1
    nt.links.new(ln.outputs["Value"], nrm.inputs["Value"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")                  # the rings' density out from the planet (alpha)
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.0, (0.15, 0.15, 0.15, 1)       # the faint C ring
    els[1].position, els[1].color = 1.0, (0.0, 0.0, 0.0, 1)
    for pos, v in ((0.2, 0.25), (0.25, 0.85), (0.55, 0.95), (0.58, 0.05), (0.62, 0.05), (0.66, 0.7), (0.92, 0.6), (0.96, 0.0)):
        e = els.new(pos)
        e.color = (v, v, v, 1)
    nt.links.new(nrm.outputs["Result"], ramp.inputs["Fac"])
    bsdf.inputs["Base Color"].default_value = (0.85, 0.78, 0.62, 1)
    bsdf.inputs["Roughness"].default_value = 1.0
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(ramp.outputs["Color"], mix.inputs["Fac"])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(bsdf.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    ring.data.materials.append(rm)
    col.objects.link(ring)
    ring.parent = o
    ring.visible_shadow = False
    return o


BODIES = {"venus": lambda col, c, r: venus(col, c, r), "mars": lambda col, c, r: mars(col, c, r),
          "jupiter": lambda col, c, r: jupiter(col, c, r), "saturn": lambda col, c, r: saturn(col, c, r)}

MERCURY_TINT = (0.5, 0.45, 0.39)    # warmer and darker than the Moon's grey (Mercury's albedo ~0.09-0.14 to the Moon's ~0.12,
#                                       its colour browner in the MESSENGER mosaics)
MERCURY_TURN, MERCURY_TILT = 150.0, 38.0   # an unfamiliar longitude of the map, tilted off its axis


def mercury_material():
    """The Moon's map as crater detail only (its contrast cut, so no maria or far-side pattern reads), a procedural
    mottling of Mercury's own plains and smooth patches over it, warmer and darker (user, 2026-12-07: the old
    stand-in read as the Moon)."""
    mat = moon.material().copy()
    mat.name = "mercury"
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    gain = next(n for n in nt.nodes if n.type == "BRIGHTCONTRAST")
    tex = next(n for n in nt.nodes if n.type == "TEX_IMAGE")
    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(tex.outputs["Color"], bw.inputs[0])
    flat = nt.nodes.new("ShaderNodeMapRange")          # the map's brightness squeezed: craters stay, maria fade
    nt.links.new(bw.outputs[0], flat.inputs["Value"])
    flat.inputs["From Min"].default_value = 0.0
    flat.inputs["From Max"].default_value = 0.6
    flat.inputs["To Min"].default_value = 0.45
    flat.inputs["To Max"].default_value = 1.0
    gen = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")            # broad plains and darker, bluer-grey patches
    nz.inputs["Scale"].default_value = 3.5
    nz.inputs["Detail"].default_value = 6.0
    nz.inputs["Roughness"].default_value = 0.55
    nt.links.new(gen.outputs["Generated"], nz.inputs["Vector"])
    mot = nt.nodes.new("ShaderNodeMapRange")
    nt.links.new(nz.outputs["Fac"], mot.inputs["Value"])
    mot.inputs["From Min"].default_value = 0.35
    mot.inputs["From Max"].default_value = 0.65
    mot.inputs["To Min"].default_value = 0.62
    mot.inputs["To Max"].default_value = 1.15
    k = nt.nodes.new("ShaderNodeMath")
    k.operation = "MULTIPLY"
    nt.links.new(flat.outputs["Result"], k.inputs[0])
    nt.links.new(mot.outputs["Result"], k.inputs[1])
    tint = nt.nodes.new("ShaderNodeMix")
    tint.data_type = "RGBA"
    tint.blend_type = "MULTIPLY"
    tint.inputs["Factor"].default_value = 1.0
    nt.links.new(k.outputs[0], tint.inputs["A"])
    tint.inputs["B"].default_value = (*MERCURY_TINT, 1.0)
    nt.links.new(tint.outputs["Result"], bsdf.inputs["Base Color"])
    nt.nodes.remove(gain)
    bump = next(n for n in nt.nodes if n.type == "BUMP")
    bump.inputs["Strength"].default_value = 0.6          # (the Moon's 0.35: the craters carry it now)
    mat.diffuse_color = (*MERCURY_TINT, 1.0)
    return mat


def mercury(col, centre, toward, scale):
    m = moon.build(col, centre, toward, turn=MERCURY_TURN)
    m.name = "mercury"
    m.matrix_world = m.matrix_world @ Matrix.Rotation(math.radians(MERCURY_TILT), 4, "X")
    m.scale = (scale,) * 3
    m.data.materials.clear()
    m.data.materials.append(mercury_material())
    return m


def build_flyby(variant, n, planet, ship, view=1.0):
    """`ship(col)` builds the probe, open, its cameras (or instruments) along its -Z."""
    rs.fresh()
    launch_clip.VOLUME_RANGE = (0.1, 120.0)
    rs.black_space(sun_elev=10, sun_rot=200)
    c0 = Vector((-7.0, -9.5, 2.0)) * view
    cam = style_tests.camera(location=tuple(c0), target=(10.0, 3.0, 0.0), lens=35)
    cam.data.clip_start, cam.data.clip_end = 0.1, 5.0e6
    dist = 2.6e5
    centre = Vector((dist, dist * 0.25, 0))
    if planet == "venus":
        body = venus(common.collection("planet"), centre, 6.0e4)
    elif planet == "mars":
        body = mars(common.collection("planet"), centre, 3.4e4)
    elif planet == "jupiter":
        body = jupiter(common.collection("planet"), centre, 9.0e4)
    elif planet == "saturn":
        body = saturn(common.collection("planet"), centre, 5.0e4)
    else:
        body = mercury(common.collection("planet"), centre, Vector((-1, -0.25, 0)).normalized(), 0.035)
    bpy.context.view_layer.update()                  # (a new object's matrix_world is stale until then)
    base = body.matrix_world.copy()
    p = ship(common.collection("probe"))
    toward = Vector((1, 0.25, 0)).normalized()
    pcol = common.collection("puffs")
    for f in range(n + 1):
        t = f / FPS
        slide = Vector((0, -dist * 0.05 * (t / 6.4), 0))
        if variant == "failure" and t > FB_FORK:
            slide += Vector((0, -dist * 0.35 * smooth((t - FB_FORK) / 2.5), dist * 0.1 * smooth((t - FB_FORK) / 2.5)))
        body.matrix_world = Matrix.Translation(slide) @ base
        body.keyframe_insert("location", frame=f)
        # its cameras (under the bus, -Z) turning to the planet, then holding there
        aim = Vector((0, -1, 0.3)).normalized().lerp(toward, smooth((t - FB_TURN[0]) / (FB_TURN[1] - FB_TURN[0]))).normalized()
        off = 0.0
        if variant == "glitch" and t > FB_FORK:
            off = math.radians(30) * smooth((t - FB_FORK) / 0.4) * (1 - smooth((t - FB_JETS - 0.1) / 0.8))
        if variant == "failure" and t > FB_FORK:
            off = math.radians(70) * smooth((t - FB_FORK) / 2.0)
        att = Matrix.Rotation(off, 4, "Z") @ Vector((0, 0, -1)).rotation_difference(aim).to_matrix().to_4x4()
        keyed(p, f, att)
        cam_keys(cam, f, c0 + Vector((0.06, 0.04, 0)) * t * view, Vector((10.0, 3.0, 0.0)))
    if variant != "success":
        vostok_flight.jets(pcol, "jet", Vector((0.5, 0.9, 0.3)), int(round(FB_JETS * FPS)), n, Vector((0, 1, 0)), 81)
    rs.blur(0.2)


def venus_behind(planet="venus"):
    """After Ranger's coast: Venus (or Jupiter, `planet`) where the Earth was (carried by the globe's keys)."""
    globe = next(o for o in bpy.data.objects if o.name.startswith("earth") and o.type == "MESH" and "atmos" not in o.name)
    v = BODIES[planet](common.collection("planet"), Vector(), earth.R * (0.95 if planet == "venus" else 1.6))
    v.parent = globe
    bpy.context.view_layer.update()
    v.matrix_parent_inverse = globe.matrix_world.to_quaternion().inverted().to_matrix().to_4x4()   # its own axis up, not the Earth's
    v.location = (0, 0, 0)
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name.startswith("earth"):
            o.hide_render = True
    return v



def build_venus_approach(variant, n, planet="venus"):
    """Ranger's approach with Venus (or Mars, `planet`) ahead where the Moon was (half again the drawn Moon's size;
    Mars the Moon's)."""
    rs.build_approach(variant, n)
    meshes = [o for o in bpy.data.collections["moona"].all_objects if o.type == "MESH"]
    root = next(o for o in bpy.data.collections["moona"].all_objects if o.parent is None)
    size = {"venus": 1.5, "mars": 1.1, "jupiter": 2.6, "saturn": 1.0}[planet]
    v = BODIES[planet](common.collection("planet"), Vector(), moon.R * size)
    v.parent = root
    bpy.context.view_layer.update()
    v.matrix_parent_inverse = root.matrix_world.to_quaternion().inverted().to_matrix().to_4x4()     # its own axis up, not the Moon's
    v.location = (0, 0, 0)
    for o in meshes:
        o.hide_render = True

# --- Earth departure: the probe alone, high over the Earth, unfolds or turns to its cruise attitude -------------

DP_PUFF, DP_SEP, DP_OPEN, DP_LATCH, DP_LATE, DP_JAM = 0.633, 1.2, 2.2, 2.5, 3.1, 3.0


def upper_stage(col, radius=1.5, length=9.0, name="stage"):
    """A plain upper stage along +Z (its top at the origin): the probe's adapter on top, its nozzle below."""
    skin = common.material(f"{name}-skin", (0.8, 0.8, 0.78), roughness=0.4, metallic=0.6)
    nozzle = common.material(f"{name}-nozzle", (0.08, 0.06, 0.05), roughness=0.4, metallic=0.9)
    root = common.empty(name, col)
    common.mesh_object(f"{name}-body", common.lathe([(0.0, -length), (radius, -length), (radius, -0.6), (radius * 0.5, 0.0), (0.0, 0.0)], 48),
                       col, skin, root, smooth_angle=35)
    e = common.mesh_object(f"{name}-chamber", r7._chamber(radius * 0.35, radius * 0.7), col, nozzle, root, smooth_angle=50)
    e.location = (0, 0, -length - radius * 0.1)
    return root


def build_departure(variant, n, ship, key_open, stage=None, spin=0.0, over=(10.0, -40.0), view=1.0, opened=False, slew=25.0):
    """High over the Earth, the probe alone and going (the TPI parted it from its stage: user, 2026-12-07; this clip
    used to part it again, from a stand-in stage): its jets puff (0.63 s), a pyro frees what it has to unfold (1.2 s,
    in every variant), then it unfolds its boom or antenna, or, already open as the TPI left it (`opened`), turns
    `slew` degrees to its cruise attitude (2.2 s). Glitch: the latch holds until a second firing (2.5 s) and it
    unfolds, or turns, late (3.1 s). Failure: it starts at 3.0 s, sticks part way, and the probe begins to tumble
    (silent at 5.5 s). `ship(col)` builds the probe folded along +Z; `key_open(f, u)` keys its unfolding; `stage` is
    no longer drawn (kept for the callers); `spin` the probe's turns a second, spun up from the pyro (the TPI lets it go without a spin); `view` the
    camera's distance (for a bigger or smaller craft). The drawn timings and cues are kept."""
    rs.fresh()
    launch_clip.VOLUME_RANGE = (0.3, 200.0)
    globe, air = rs.space(3.0e6, over)
    biosat_return.earth_turn(globe, air, n, math.radians(0.02) * 6)
    p = ship(common.collection("probe"))
    p0 = Matrix.Rotation(math.radians(90), 4, "Y")               # +Z along +X
    pcol = common.collection("puffs")
    rot = 0.0
    turn_axis = Vector((0.0, 0.3, 1.0)).normalized()             # (the slew: nose up and round a little)

    def x_at(t):
        return 0.3 * t + 0.02 * t * t                            # still drifting off as the TPI left it

    for f in range(n + 1):
        t = f / FPS
        rot += 2 * math.pi * spin * smooth((t - DP_SEP) / 0.8) / FPS
        wob = Matrix()
        if variant == "failure" and t > DP_JAM + 0.6:
            a = math.radians(40) * smooth((t - DP_JAM - 0.6) / 2.5)
            wob = Matrix.Rotation(a, 4, Vector((0.2, 1.0, 0.3)).normalized())
        if variant == "success":
            u = smooth((t - DP_OPEN) / 1.0)
        elif variant == "glitch":
            u = smooth((t - DP_LATE) / 1.0)
        else:
            u = 0.4 * smooth((t - DP_JAM) / 0.5)
        turn = Matrix.Rotation(math.radians(slew) * u, 4, turn_axis) if opened else Matrix()
        keyed(p, f, Matrix.Translation((x_at(t), 0, 0)) @ wob @ turn @ p0 @ Matrix.Rotation(rot, 4, "Z"))
        key_open(f, 1.0 if opened else u)
    vostok_flight.jets(pcol, "puff", Vector((x_at(DP_PUFF) + 0.6, 0.9, 0.5)), int(round(DP_PUFF * FPS)), n, Vector((0, 1, 0)), 21)
    space_fx.gas(pcol, "pyro", Vector((x_at(DP_SEP) + 0.5, -0.3, 0.6)), int(round(DP_SEP * FPS)), n, count=4, reach=0.4, size=0.1)
    if variant == "glitch":                                           # the latch's second firing, at the probe
        space_fx.gas(pcol, "pyro2", Vector((x_at(DP_LATCH) + 0.5, -0.3, 0.6)), int(round(DP_LATCH * FPS)), n, count=4, reach=0.4,
                     size=0.1)
    a0 = Vector((1.6 + 1.5 * (view - 1.0), 0, -1.2))
    c0 = a0 + Vector((0.2, -8.0, 6.2)) * view                  # looking down: the Earth below the probe
    cam = style_tests.camera(location=tuple(c0), target=tuple(a0), lens=30)
    cam.data.clip_start, cam.data.clip_end = 0.2, 2.0e7
    for f in range(n + 1):
        t = f / FPS
        cam_keys(cam, f, c0 + Vector((0.3, 0.08, 0.02)) * t, a0 + Vector((0.3, 0, 0)) * t)
    rs.blur(0.2)


# --- in orbit round Venus ----------------------------------------------------------------------------

VO_FORK = 3.1
VENUS_SCALE = 0.05


def build_venus_orbit(variant, n, ship, spin=0.25, attitude=None, planet="venus"):
    """The probe over Venus's clouds (drawn at a twentieth of its size and height), spinning (`spin` turns a second; 0
    for one that holds its attitude), Venus turning below. Glitch: it wobbles (safe mode) and settles. Failure: it
    tumbles and drifts away (data lost). `attitude`: its rest attitude (a slight tilt if None)."""
    rs.fresh()
    launch_clip.VOLUME_RANGE = (0.05, 80.0)
    rs.black_space(sun_elev=30, sun_rot=150)              # from behind the camera
    c0, a0 = Vector((6.5, -10.5, 2.6)), Vector((0.0, 0.0, -0.2))
    cam = style_tests.camera(location=tuple(c0), target=tuple(a0), lens=30)
    cam.data.clip_start, cam.data.clip_end = 0.1, 5.0e6
    r = (6.05e6 if planet == "venus" else 3.39e6) * VENUS_SCALE
    h = 3.0e5 * VENUS_SCALE
    c = Vector((0, 0, -(r + h)))
    v = (venus if planet == "venus" else mars)(common.collection("planet"), c, r)
    if planet == "mars":
        v.rotation_euler = (math.radians(75), 0, 0)              # the equator below, not the polar cap
    bpy.context.view_layer.update()
    base = v.matrix_world.copy()
    p = ship(common.collection("probe"))
    p0 = attitude if attitude is not None else Matrix.Rotation(math.radians(20), 4, "X")
    rot = 0.0
    for f in range(n + 1):
        t = f / FPS
        v.matrix_world = Matrix.Translation(c) @ Matrix.Rotation(math.radians(-1.2) * t, 4, "Y") @ Matrix.Translation(-c) @ base
        v.keyframe_insert("location", frame=f)
        v.keyframe_insert("rotation_euler", frame=f)
        rot += 2 * math.pi * spin * smooth((t - DP_SEP) / 0.8) / FPS
        wob = 0.0
        if variant == "glitch" and t > VO_FORK:
            wob = math.radians(20) * smooth((t - VO_FORK) / 0.5) * (1 - smooth((t - 4.6) / 1.2))
        if variant == "failure" and t > VO_FORK:
            wob = math.radians(75) * smooth((t - VO_FORK) / 1.8)
        nut = Matrix.Rotation(wob, 4, Vector((math.cos(rot * 0.5 + 0.3), math.sin(rot * 0.5 + 0.3), 0.0)))
        drift = Vector((-0.2, -0.1, 0.05)) * max(0.0, t - VO_FORK) ** 2 if variant == "failure" else Vector()
        keyed(p, f, Matrix.Translation(drift) @ nut @ p0 @ Matrix.Rotation(rot, 4, "Z"))
        cam_keys(cam, f, c0 + Vector((-0.05, 0.04, 0.0)) * t, a0)
    rs.blur(0.15)


# --- into Venus's air: the entry, then down through the clouds ---------------------------------------

EN_GLOW = (1.167, 2.0, 3.0, 3.8)     # the glow starts, its peak from, to, gone (the drawn sidecars' plasma)
EN_OSC, EN_BREAK = 2.75, 3.2         # the variants part 0.45 s before the failure's reveal; it bursts at 3.2 s


def _sheath_material():
    mat = bpy.data.materials.get("sheath") or bpy.data.materials.new("sheath")
    mat.use_nodes = True
    try:
        mat.surface_render_method = "BLENDED"
    except (AttributeError, TypeError):
        pass
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (1.0, 0.33, 0.06, 1)
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.4
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    nt.links.new(lw.outputs["Facing"], mul.inputs[0])
    strength = nt.nodes.new("ShaderNodeValue")
    strength.outputs[0].default_value = 0.0
    nt.links.new(strength.outputs[0], mul.inputs[1])
    nt.links.new(mul.outputs[0], em.inputs["Strength"])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    add = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(tr.outputs[0], add.inputs[0])
    nt.links.new(em.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], out.inputs["Surface"])
    return mat, strength.outputs[0]


def build_venus_entry(variant, n, probe, radius, front, view=1.0, glow=EN_GLOW, osc=EN_OSC, brk=EN_BREAK, breaks=("failure",),
                      damp=3.6, planet="venus"):
    """High over Venus's clouds, the probe (`probe(col)`: its heat shield along +Z, `front` metres ahead of its
    origin, `radius` across) plunging in heat shield first: the glow and the plasma trail (`glow`: starts, peak from,
    to, gone; the Multiprobe's 1.17-3.8 s). Glitch: it oscillates (`osc`) and steadies (`damp`). Failure: the
    oscillation grows and it bursts (`brk`). `breaks`: the variants that burst (a bus with no heat shield: all)."""
    rs.fresh()
    launch_clip.VOLUME_RANGE = (0.3, 150.0)
    rs.black_space(sun_elev=35, sun_rot=150)
    r = (6.05e6 if planet == "venus" else 3.39e6) * VENUS_SCALE
    c = Vector((0, 0, -(r + 1.2e3)))
    body = (venus if planet == "venus" else mars)(common.collection("planet"), c, r)
    if planet == "mars":
        body.rotation_euler = (math.radians(75), 0, 0)
    rv = probe(common.collection("probe"))
    way = Vector((math.cos(math.radians(-25)), 0, math.sin(math.radians(-25))))
    base = Vector((0, 0, 1)).rotation_difference(way).to_matrix().to_4x4()
    rv.rotation_mode = "QUATERNION"
    pcol = common.collection("puffs")
    excol = common.collection("exhaust")
    mat, sheath = _sheath_material()
    cap = [(0.0, front + 0.05 * radius), (radius * 0.6, front - 0.05 * radius), (radius * 1.05, front - 0.3 * radius),
           (radius * 1.08, front - 0.45 * radius)]
    common.mesh_object("sheath", common.lathe(cap, 48), excol, mat, rv, smooth_angle=60)
    plasma = puffs.material("puff-plasma", density=3.0, white=(0.9, 0.5, 0.25), dark=(0.2, 0.1, 0.06), heat=10.0, heat_color=(1.0, 0.45, 0.12))
    light = bpy.data.lights.new("plasma-light", "POINT")
    light.color = (1.0, 0.5, 0.2)
    lo = bpy.data.objects.new("plasma-light", light)
    excol.objects.link(lo)
    lo.location = way * (front + 0.5)
    rnd = random.Random(12)
    fb = int(round(brk * FPS))
    bursts = variant in breaks
    for f in range(n + 1):
        t = f / FPS
        g = smooth((t - glow[0]) / (glow[1] - glow[0])) * (1 - smooth((t - glow[2]) / (glow[3] - glow[2])))
        ang = 0.0
        if variant != "success" and t > osc:
            amp = math.radians(14) * smooth((t - osc) / 0.3)
            if variant == "glitch":
                amp *= 1 - smooth((t - damp) / 0.8)
            else:
                amp = math.radians(14 + 40 * smooth((t - (brk - 0.25)) / 0.25))
            ang = amp * math.sin(2 * math.pi * 1.8 * (t - osc))
        rv.matrix_world = Quaternion(Vector((0, 1, 0)), ang).to_matrix().to_4x4() @ base
        rv.keyframe_insert("location", frame=f)
        rv.keyframe_insert("rotation_quaternion", frame=f)
        live = not bursts or f < fb
        sheath.default_value = 3.0 * g * (0.85 + 0.3 * rnd.random()) if live else 0.0
        sheath.keyframe_insert("default_value", frame=f)
        light.energy = 900 * g * radius if live else 0.0
        light.keyframe_insert("energy", frame=f)
        if g < 0.05 or not live:
            continue
        for j in range(1 + int(3 * g)):
            side = Vector((0, rnd.uniform(-0.5, 0.5), rnd.uniform(-0.5, 0.5))) + Vector((0, 0, 0.6 * math.sin(ang)))
            at = way * front + side * 0.6 * radius
            puffs.emit(pcol, plasma, f"plasma-{f:03d}-{j}", f, range(f, n + 1),
                       lambda age, at=at: at - way * (12.0 * age),
                       lambda age, g=g: (0.08 + (0.18 + 0.3 * g) * math.sqrt(min(age, 0.5) / 0.5)) * radius / 0.6,
                       lambda age, g=g: min(1.0, age / 0.02) * max(0.0, (0.2 + 0.4 * g) * (1 - age / 0.5)),
                       None, lambda age, g=g: max(0.0, g * (1.0 - age / 0.45)))
    if bursts:
        parts = [o for o in rv.children_recursive if o.type == "MESH" and o.name != "sheath"]
        space_fx.break_apart({o.name: [o] for o in parts}, Vector((0, 0, 0)), fb, n, excol, pcol, speed=(1.5, 4.0), flash=0.1)
        bpy.data.objects["sheath"].hide_render = True
        bpy.data.objects["sheath"].keyframe_insert("hide_render", frame=fb)
        bpy.data.objects["sheath"].hide_render = False
        bpy.data.objects["sheath"].keyframe_insert("hide_render", frame=fb - 1)
    cam = style_tests.camera(location=(3.4, -7.5, -0.6), target=(0.0, 0, -0.7), lens=32)
    cam.data.clip_start, cam.data.clip_end = 0.1, 5.0e6
    for f in range(n + 1):
        t = f / FPS
        loc = (Vector((3.4, -7.5, -0.6)) + Vector((0.3, 0.2, 0.05)) * t) * view
        cam_keys(cam, f, loc, Vector((0.0, 0, -0.7)) * view)
    bpy.context.scene.render.use_motion_blur = True
    bpy.context.scene.render.motion_blur_shutter = 0.3


DS_FORK = 2.85        # 0.5 s before the first reveal (3.35 s; the success's 3.2 shows nothing new)


def clouds_world(colour=(0.78, 0.6, 0.32), strength=1.2, name="venus-clouds"):
    """Inside Venus's clouds: a sulphur-yellow murk, brighter above, darker below."""
    world = bpy.data.worlds.get(name) or bpy.data.worlds.new(name)
    bpy.context.scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (colour[0] * 0.35, colour[1] * 0.3, colour[2] * 0.25, 1.0)
    ramp.color_ramp.elements[1].color = (min(1.0, colour[0] * 1.25), min(1.0, colour[1] * 1.25), min(1.0, colour[2] * 1.2), 1.0)
    mapr = nt.nodes.new("ShaderNodeMapRange")
    mapr.inputs["From Min"].default_value = -1.0
    mapr.inputs["From Max"].default_value = 1.0
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], mapr.inputs["Value"])
    nt.links.new(mapr.outputs["Result"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength
    nt.links.new(bg.outputs[0], out.inputs["Surface"])
    return world


def _real():
    import recovery
    return recovery.REAL_CHUTE


def build_cloud_descent(variant, n, probe, chute=None, size=1.0, flip=True, world="venus", fork=None, draw_chute=True, look=None):
    """Down through Venus's clouds with the probe (`probe(col)`, its top +Z), under a canopy (`chute`: its radius, or
    None for a probe that falls free), cloud wisps streaming up past it. Glitch: it swings hard (2.85 s) and the
    signal drops for a moment. Failure: it sinks away from the camera into the darker murk below (data lost). `flip`:
    the probe built nose (heat shield) up is hung the other way, its shield down. `world` "mars": Mars's thin,
    butterscotch sky, a little dust drifting past; `fork` where the variants part (DS_FORK if None). `draw_chute` False:
    the probe brings its own canopy (`chute` then only frames it); `look`: the camera's (start, target) instead."""
    fork = DS_FORK if fork is None else fork
    rs.fresh()
    sc = bpy.context.scene
    style_tests.render_settings(samples=24)
    style_tests.clear_lights()
    if world == "mars":
        mars_world()
        style_tests.sun(elevation=40, rotation=150, strength=3.0)
    else:
        clouds_world()
        style_tests.sun(elevation=70, rotation=150, strength=1.6)
    sc.view_settings.exposure = -0.2
    launch_clip.VOLUME_RANGE = (0.2, 80.0)
    root = common.empty("descender", common.collection("descender"))     # (a second collection("probe") call would empty it)
    p = probe(common.collection("probe"))
    p.parent = root
    if flip:
        p.rotation_euler = (math.pi, 0, 0)
        p.location = (0, 0, 0.8 * size)
    canopy_col = common.collection("chute")
    if chute and draw_chute:
        white = common.material("chute-cloth", (0.88, 0.86, 0.82), roughness=0.8)
        dome = common.lathe([(0.0, 0.0), (chute * 0.6, -0.12 * chute), (chute, -0.45 * chute)], 32)
        c = common.mesh_object("chute", dome, canopy_col, white, root, smooth_angle=60)
        c.location = (0, 0, 3.2 * chute)
        c.modifiers.new("solid", "SOLIDIFY").thickness = 0.02
        lines = bmesh.new()
        for k in range(12):
            a = 2 * math.pi * k / 12
            common.beam((0, 0, 0.5 * size), (chute * math.cos(a), chute * math.sin(a), 3.2 * chute - 0.45 * chute), 0.006, lines)
        common.mesh_object("chute-lines", lines, canopy_col, white, root)
    mist = puffs.material("puff-venus", density=1.2, white=(0.95, 0.78, 0.45), dark=(0.5, 0.36, 0.16), noise_scale=0.6) if world != "mars"         else puffs.material("puff-mhaze", density=0.5, white=(0.85, 0.66, 0.5), dark=(0.5, 0.34, 0.24), noise_scale=0.6)
    rnd = random.Random(23)
    pcol = common.collection("puffs")
    for j in range(70):                        # wisps rising past (the probe falling through them)
        x, y = rnd.uniform(-25, 25) * size, rnd.uniform(-20, 30) * size
        z0 = rnd.uniform(-40, 10) * size
        born = rnd.randint(-int(4 * FPS), n)
        rise = rnd.uniform(5.0, 9.0) * size
        big = rnd.uniform(2.0, 6.0) * size
        puffs.emit(pcol, mist, f"wisp-{j}", max(0, born), range(max(0, born), n + 1),
                   lambda age, x=x, y=y, z0=z0, rise=rise, born=born: Vector((x, y, z0 + rise * (age + max(0, -born) / FPS))),
                   lambda age, big=big: big,
                   lambda age: 0.35)
    for f in range(n + 1):
        t = f / FPS
        sway = math.radians(6) * math.sin(2 * math.pi * 0.35 * t)
        drop = 0.0
        if variant == "glitch" and t > fork:
            sway += math.radians(35) * smooth((t - fork) / 0.3) * (1 - smooth((t - 4.2) / 1.2)) * math.sin(2 * math.pi * 0.9 * (t - fork))
        if variant == "failure" and t > fork:
            drop = 1.6 * (t - fork) ** 2 * size
        m = Matrix.Translation((0, 0, -drop)) @ Matrix.Rotation(sway, 4, Vector((1, 0.3, 0)).normalized()) \
            @ Matrix.Rotation(2 * math.pi * 0.08 * t, 4, "Z")
        keyed(root, f, m)
    reach = 1.0 if chute else 0.45                                   # the camera nearer a probe without a canopy
    c0 = Vector((7.0, -11.0, 3.2)) * size * reach
    a0 = Vector((0, 0, 2.4 if chute else 0.5)) * size
    if look is not None:
        c0, a0 = Vector(look[0]), Vector(look[1])
    cam = style_tests.camera(location=tuple(c0), target=tuple(a0), lens=35)
    cam.data.clip_start, cam.data.clip_end = 0.05, 2000.0
    for f in range(n + 1):
        t = f / FPS
        cam_keys(cam, f, c0 + Vector((-0.1, 0.06, 0.0)) * t * size * reach, a0)
    rs.blur(0.2)
    if chute and draw_chute and _real():                            # the cloth instead (user, 2026-12-14)
        import real_chute
        fk = int(round(fork * FPS))
        real_chute.swap([c, bpy.data.objects["chute-lines"]], n, radius=chute,
                        foot=lambda f: root.matrix_world @ Vector((0, 0, 0.5 * size)),
                        fill=(lambda f: 0.2 if f > fk else 1.0) if variant == "failure" else None)


# --- a lander let go of its bus, and on the ground ----------------------------------------------------

def build_probe_release(variant, n, craft, lander, push=0.6, late=1.8, spin=0.0, view=1.0):
    """The bus (`craft(col)`, its +Z the lander's way) over Venus, the lander (the object named `lander`, on it) pushed
    off along +Z (`push` s). Glitch: it hangs on until a second firing (`late`). Failure: it never parts."""
    rs.fresh()
    launch_clip.VOLUME_RANGE = (0.2, 150.0)
    rs.black_space(sun_elev=25, sun_rot=150)
    r = 6.05e6 * VENUS_SCALE
    venus(common.collection("planet"), Vector((r * 0.9, r * 2.6, -r * 0.6)), r)
    b = craft(common.collection("craft"))
    along = Matrix.Rotation(math.radians(90), 4, "Y")
    b.matrix_world = along
    bpy.context.view_layer.update()
    lo = bpy.data.objects[lander]
    rel = along.inverted() @ rs.unparent(lo)
    when = late if variant == "glitch" else push + 0.1      # (it moves a tenth after the bang, at the fork: keycheck.py)
    pcol = common.collection("puffs")
    for f in range(n + 1):
        t = f / FPS
        turn = Matrix.Rotation(2 * math.pi * spin * t, 4, "Z")
        keyed(b, f, along @ turn)
        if variant == "failure" or t < when:
            keyed(lo, f, along @ turn @ rel)
            continue
        w = t - when
        at = along @ Matrix.Rotation(2 * math.pi * spin * when, 4, "Z") @ rel
        keyed(lo, f, Matrix.Translation((0.5 * w + 0.08 * w * w, 0, 0)) @ at)
    sc = bpy.context.scene
    for i, tw in enumerate([push] + ([late] if variant != "success" else [])):
        sc.frame_set(int(round(tw * FPS)))
        space_fx.gas(pcol, f"rel-{i}", lo.matrix_world.translation.copy(), int(round(tw * FPS)), n, count=5, reach=0.5, size=0.12)
    c0, a0 = Vector((-2.0, -9.5, 2.5)) * view, Vector((2.2, 0, 0.0)) * view
    cam = style_tests.camera(location=tuple(c0), target=tuple(a0), lens=32)
    cam.data.clip_start, cam.data.clip_end = 0.1, 5.0e6
    for f in range(n + 1):
        t = f / FPS
        cam_keys(cam, f, c0 + Vector((0.12, 0.05, 0.0)) * t * view, a0 + Vector((0.2, 0, 0)) * t * view)
    rs.blur(0.2)


def surface_world():
    """On Venus's ground: a dim, orange-brown light under the cloud deck, no sky to speak of."""
    world = clouds_world(colour=(0.62, 0.38, 0.16), strength=0.9, name="venus-ground")
    return world



GROUND_FLAT_R = 3.0            # (m) the landing spot's level ground round the origin (Venus's and Mars's plains)


def venus_ground(col, size=400.0, seed=4, edge=(0.12, 0.085, 0.06), face=(0.3, 0.22, 0.15), slabs=0.6, stones=40):
    """Venus's plain as the Veneras photographed it: flat, dark basalt slabs and stones, gently undulating (a noise
    displacement), lit orange by the murk overhead."""
    o = bpy.data.objects.new("venus-ground", bpy.data.meshes.new("venus-ground"))
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=200, y_segments=200, size=size / 2)
    bm.to_mesh(o.data)
    bm.free()
    col.objects.link(o)
    tex = bpy.data.textures.new("venus-relief", "CLOUDS")
    tex.noise_scale = 6.0
    vg = o.vertex_groups.new(name="relief")                     # the relief fades out round the landing spot: level at z 0
    for v in o.data.vertices:                                    # within GROUND_FLAT_R, full from 6 m beyond
        u = max(0.0, min(1.0, (math.hypot(v.co.x, v.co.y) - GROUND_FLAT_R) / 6.0))
        vg.add([v.index], u * u * (3 - 2 * u), "REPLACE")
    d = o.modifiers.new("relief", "DISPLACE")
    d.texture = tex
    d.strength = 0.5
    d.mid_level = 0.5
    d.vertex_group = "relief"
    mat = bpy.data.materials.new("venus-basalt")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(nd for nd in nt.nodes if nd.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = 0.95
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi")                   # slabs: cells, their edges dark
    vor.feature = "DISTANCE_TO_EDGE"
    vor.inputs["Scale"].default_value = slabs
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (*edge, 1)
    ramp.color_ramp.elements[1].position = 0.08
    ramp.color_ramp.elements[1].color = (*face, 1)
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    nt.links.new(vor.outputs["Distance"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.4
    nt.links.new(vor.outputs["Distance"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    o.data.materials.append(mat)
    for p in o.data.polygons:
        p.use_smooth = True
    bpy.context.view_layer.update()
    ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get())

    def height(x, y):                                            # the displaced ground's z under (x, y)
        ok, loc, _n, _i = ev.ray_cast(Vector((x, y, 50.0)), Vector((0, 0, -1)))
        return loc.z if ok else 0.0

    rnd = random.Random(seed)
    for j in range(stones):                                      # stones scattered about
        b = bmesh.new()
        rad = rnd.uniform(0.08, 0.35)
        bmesh.ops.create_icosphere(b, subdivisions=1, radius=rad)
        for v in b.verts:
            v.co.z *= 0.45
        s = common.mesh_object(f"stone{j}", b, col, mat)
        r = rnd.uniform(2.0, 30.0)
        a = rnd.uniform(0, 2 * math.pi)
        x, y = r * math.cos(a), r * math.sin(a)
        s.location = (x, y, height(x, y) + 0.45 * rad * 0.3)     # (bedded in it: a little over half showing)
        s.rotation_euler = (0, 0, rnd.uniform(0, 6.3))
    # (the ground stays at z 0: the displacement's middle is zero (mid_level 0.5) and it fades out round the landing spot.
    # It was lowered 0.25 m besides, and the landers and stones floated that far over it: user, 2026-12-07)
    return o

LD_DOWN = {"success": 2.6, "glitch": 3.2, "failure": 3.2}
LD_LETS = {"success": 2.8, "glitch": 2.8, "failure": None}
LD_FORK = 2.1                  # 0.5 s before the first reveal (2.6 s): every variant falls alike until then
TIP_T, TIP_REBOUND, TIP_SINK = 0.9, 3.0, 0.03   # (tip "rim") the fall over the rim (s), its bounce (deg), how deep it may bed in (m)


def _tip_over(lander):
    """A lander's tip over its foot's rim on -Y (the turn about +X): (the rim's y, the foot's z, the angle in radians at
    which it first lies on the ground, beds in TIP_SINK), from its meshes as built, in the root's frame."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    inv = lander.parent.matrix_world.inverted() if lander.parent else Matrix()
    pts = []
    for o in [lander] + list(lander.children_recursive):
        if o.type != "MESH" or o.hide_render:
            continue
        ev = o.evaluated_get(dg)
        m = inv @ ev.matrix_world
        pts += [m @ v.co for v in ev.data.vertices]
    zmin = min(p.z for p in pts)
    ry = min(p.y for p in pts if p.z < zmin + 0.05)
    stop = math.radians(150)
    for k in range(1, 301):
        a = math.radians(k * 0.5)
        s, c = math.sin(a), math.cos(a)
        if min((p.y - ry) * s + (p.z - zmin) * c for p in pts) < -TIP_SINK:
            stop = math.radians((k - 1) * 0.5)
            break
    return ry, zmin, stop


def build_venus_landing(variant, n, lander, chute=1.2, size=1.0, rest=0.5, down=None, lets=None, fork=LD_FORK, world="venus",
                        canopy=None, tip=None):
    """Down onto Venus's rocky plain in the orange murk (or Mars's, `world`), the lander (`lander(col)`) under a small
    canopy, every variant on the same path until `fork`. Success: it settles (`down`, 2.6 s), the canopy let go
    (`lets`, 2.8 s). Glitch: a hard landing (3.2 s), it rocks. Failure: it hits (3.2 s), rolls over, and nothing more
    comes (the probe lost). `chute` None: no canopy (the 4V-1's landers came down under their disc brakes); `rest`: the
    lander's origin above the ground once down; `lets[variant]` None: the canopy goes at the landing. `canopy(col)`: the
    lander's own canopy instead of ours, (the object, its place in the lander's frame). `tip` "rim": the failure tips
    over the rim of the lander's foot (its lowest ring) until it lies on the ground (_tip_over), instead of turning about
    its origin (which suits a ball, not a lander on a ring)."""
    down_v = (down or LD_DOWN)[variant]
    down_s = (down or LD_DOWN)["success"]
    let_v = (lets or LD_LETS)[variant]
    rs.fresh()
    sc = bpy.context.scene
    style_tests.render_settings(samples=24)
    style_tests.clear_lights()
    if world == "mars":
        mars_world()
        style_tests.sun(elevation=35, rotation=150, strength=3.2)
    else:
        surface_world()
        style_tests.sun(elevation=65, rotation=150, strength=1.2)
        lamp = next(o for o in bpy.data.objects if o.type == "LIGHT")
        lamp.data.color = (1.0, 0.72, 0.42)
    sc.view_settings.exposure = 0.0
    launch_clip.VOLUME_RANGE = (0.2, 120.0)
    (mars_ground if world == "mars" else venus_ground)(common.collection("ground"))
    g0 = 0.0
    root = common.empty("lander-root", common.collection("descender"))
    p = lander(common.collection("lander"))
    p.parent = root
    c = c_off = None
    if canopy is not None:
        c, c_off = canopy(common.collection("chute"))
    elif chute:
        canopy_col = common.collection("chute")
        white = common.material("chute-cloth", (0.88, 0.86, 0.82), roughness=0.8)
        c = common.mesh_object("chute", common.lathe([(0.0, 0.0), (chute * 0.6, -0.12 * chute), (chute, -0.45 * chute)], 32), canopy_col,
                               white)
        c.modifiers.new("solid", "SOLIDIFY").thickness = 0.02
        lines = bmesh.new()
        for k in range(10):
            a = 2 * math.pi * k / 10
            common.beam((0, 0, -3.0 * chute + 0.45 * chute), (chute * math.cos(a), chute * math.sin(a), -0.45 * chute), 0.006, lines)
        common.mesh_object("chute-lines", lines, canopy_col, white, c)
    tip_rim = _tip_over(p) if tip == "rim" and variant == "failure" else None
    v0 = 2.0 * size
    rest_z = g0 + rest
    rnd = random.Random(7)
    pcol = common.collection("puffs")
    dust = puffs.material("puff-vdust", density=1.4, white=(0.55, 0.38, 0.22), dark=(0.2, 0.13, 0.08), noise_scale=2.0)
    def height(t):
        if variant == "success" or t < fork:
            return rest_z + v0 * max(0.0, down_s - t)
        zf = rest_z + v0 * max(0.0, down_s - fork)
        return rest_z + (zf - rest_z) * max(0.0, 1 - (t - fork) / (down_v - fork))

    free = let_v if let_v is not None else down_v
    for f in range(n + 1):
        t = f / FPS
        att = Matrix()
        if t < down_v:
            z = height(t)
            sway = math.radians(4) * math.sin(2 * math.pi * 0.4 * t)
            att = Matrix.Rotation(sway, 4, "X")
        else:
            b = t - down_v
            z = rest_z
            if variant == "glitch":
                z = rest_z + 0.25 * size * math.exp(-b * 3.0) * abs(math.sin(b * 7.0))
                att = Matrix.Rotation(math.radians(10) * math.exp(-b * 1.5) * math.sin(b * 5.0), 4, "X")
            elif variant == "failure" and tip_rim is not None:              # over its ring's rim, onto its side
                ry, zmin, stop = tip_rim
                u = min(1.0, b / TIP_T)
                a = stop * u * u - math.radians(TIP_REBOUND) * math.exp(-max(0.0, b - TIP_T) * 6.0) * \
                    abs(math.sin(max(0.0, b - TIP_T) * 9.0))                   # (accelerating over, a little bounce)
                att = Matrix.Translation((0, ry, zmin)) @ Matrix.Rotation(a, 4, "X") @ Matrix.Translation((0, -ry, -zmin))
            elif variant == "failure":
                att = Matrix.Rotation(math.radians(95) * smooth(b / 0.6), 4, "X")         # it rolls onto its side
                z = rest_z - 0.1 * size * smooth(b / 0.6)
        keyed(root, f, Matrix.Translation((0, 0, z)) @ att)
        # the canopy: over the lander until let go (or the landing), then drifting off and settling
        if c is None:
            continue
        if c_off is not None:                                       # (the lander's own canopy, on its riser)
            if t < free:
                cm = Matrix.Translation((0, 0, z)) @ att @ c_off
            else:
                w = t - free
                o_ = c_off.translation
                cm = Matrix.Translation((o_.x + 1.2 * w, o_.y + 0.4 * w, max(g0 + 0.2, height(free) + o_.z - 1.2 * w * w))) \
                    @ Matrix.Rotation(math.radians(50) * smooth(w / 1.5), 4, "Y")
        elif t < free:
            cm = Matrix.Translation((0, 0, z + 3.0 * chute)) @ att
        else:
            w = t - free
            zc = height(free) + 3.0 * chute
            cm = Matrix.Translation((1.2 * w, 0.4 * w, max(g0 + 0.2, zc - 1.2 * w * w))) @ Matrix.Rotation(math.radians(50) * smooth(w / 1.5), 4, "Y")
        keyed(c, f, cm)
    fd = int(round(down_v * FPS))
    for j in range(16):
        a = rnd.uniform(0, 2 * math.pi)
        d = Vector((math.cos(a), math.sin(a), rnd.uniform(0.1, 0.4))).normalized()
        sp = rnd.uniform(0.8, 2.0) * (1.8 if variant != "success" else 1.0) * size
        puffs.emit(pcol, dust, f"touch-{j}", fd, range(fd, n + 1),
                   lambda age, d=d, sp=sp: Vector((0, 0, g0 + 0.1)) + d * sp * age,
                   lambda age: (0.2 + 0.5 * math.sqrt(min(age, 1.5) / 1.5)) * size,
                   lambda age: min(1.0, age / 0.05) * max(0.0, 0.5 * (1 - age / 2.0)))
    c0, a0 = Vector((5.5, -8.5, 1.6)) * size + Vector((0, 0, g0)), Vector((0, 0, 1.6 * size + g0))
    cam = style_tests.camera(location=tuple(c0), target=tuple(a0), lens=35)
    cam.data.clip_start, cam.data.clip_end = 0.05, 3000.0
    for f in range(n + 1):
        t = f / FPS
        cam_keys(cam, f, c0 + Vector((-0.08, 0.05, 0.0)) * t * size, a0 - Vector((0, 0, 0.12 * size)) * min(t, 3.0))
    rs.blur(0.2)
    if c is not None and _real():                                   # the cloth instead (user, 2026-12-14)
        import real_chute
        ff, fk = int(round(free * FPS)), int(round(fork * FPS))
        held = {}
        riser = bpy.data.objects.get(c.name + "_Riser") if c_off is not None else None
        if riser is not None:                                       # the model's static riser hidden: the cloth's lines
            for x in [riser] + list(riser.children_recursive):      # run to the lander itself (user, 2026-12-14)
                x.hide_render = x.hide_viewport = True
            ff = n + 1                                              # (on the lander to the end: laid down at the landing)
            sc.frame_set(min(n, int(round(free * FPS)) + 2))         # (measured once down: the riser sits there)
            lo, hi = real_chute._bbox([riser])
            held["eye"] = root.matrix_world.inverted() @ Vector((0.5 * (lo.x + hi.x), 0.5 * (lo.y + hi.y), lo.z))
            free = min(free, (down or LD_DOWN)[variant])
        def foot(f):                                                # the riser's foot; held where it was let go
            if f > ff and "p" in held:
                return held["p"]
            if riser is not None:                                   # (its bottom, carried in the lander root's frame)
                return root.matrix_world @ held["eye"]
            if c_off is None:
                p_ = c.matrix_world @ Vector((0, 0, -2.55 * chute))
            else:
                lo, hi = real_chute._bbox([c] + [x for x in c.children_recursive])
                p_ = Vector((0.5 * (lo.x + hi.x), 0.5 * (lo.y + hi.y), lo.z))
            held["p"] = p_
            return p_
        real_chute.swap([c], n, radius=chute if (c_off is None or riser is not None) else None, foot=foot,
                        touch=(free, g0) if free < n / FPS else None,
                        fill=(lambda f: 0.4 if f > fk else 1.0) if variant != "success" else None)


def build_mars_approach(variant, n):
    build_venus_approach(variant, n, planet="mars")


# --- braking into orbit --------------------------------------------------------------------------------

OI_FIRE, OI_CUT, OI_END = 1.0, 3.3, 3.7     # the variants part 0.45 s before the first reveal (3.75 s)


def build_orbit_insertion(variant, n, ship, engine, nozzle_r=0.12, planet="mars", view=1.0):
    """Coming up on the planet (drawn near), the probe turned to fire its engine (the object named `engine`, its nozzle
    along local -Z) ahead along its way: lit at 1.0 s in every variant. Success: it burns to 3.7 s. Glitch: it cuts out
    at 3.3 s (a short burn). Failure: it sputters and cuts out at 3.3 s, the probe turning off (the burn failed)."""
    import exhaust
    rs.fresh()
    launch_clip.VOLUME_RANGE = (0.1, 120.0)
    rs.black_space(sun_elev=20, sun_rot=150)
    r = 3.39e6 * VENUS_SCALE if planet == "mars" else 6.05e6 * VENUS_SCALE
    body = (mars if planet == "mars" else venus)(common.collection("planet"), Vector((r * 0.5, r * 1.6, -r * 1.1)), r)
    bpy.context.view_layer.update()
    base = body.matrix_world.copy()
    p = ship(common.collection("probe"))
    att0 = Matrix.Rotation(math.radians(-90), 4, "Y")              # its +Z (the engine's way) along -X: braking against +X travel
    excol = common.collection("exhaust")
    e = common.empty("oi-exit", excol, bpy.data.objects[engine], (0, 0, 0))
    exhaust.flame(e, excol, nozzle_r=nozzle_r, length=2.0, name="oi-flame")
    rnd = random.Random(19)
    for f in range(n + 1):
        t = f / FPS
        body.matrix_world = Matrix.Translation((-r * 0.02 * t, 0, 0)) @ base
        body.keyframe_insert("location", frame=f)
        end = OI_CUT if variant != "success" else OI_END
        on = OI_FIRE <= t < end
        k = min(1.0, (t - OI_FIRE) / 0.1) * (1 + 0.05 * math.sin(f * 3.1)) if on else 0.0
        if variant == "failure" and t > OI_CUT - 0.45 and on:
            k *= 0.5 + 0.5 * rnd.random()                                # it sputters
        rs.key_flame(e, f, k, 1.0)
        turn = math.radians(25) * smooth((t - OI_CUT) / 1.5) if variant == "failure" else 0.0
        keyed(p, f, Matrix.Rotation(turn, 4, Vector((0.2, 0.3, 1)).normalized()) @ att0)
    c0, a0 = Vector((3.0, -6.5, 1.6)) * view, Vector((-0.8, 0, 0.3)) * view
    cam = style_tests.camera(location=tuple(c0), target=tuple(a0), lens=32)
    cam.data.clip_start, cam.data.clip_end = 0.05, 5.0e6
    for f in range(n + 1):
        t = f / FPS
        cam_keys(cam, f, c0 + Vector((-0.05, 0.04, 0.0)) * t * view, a0)
    rs.blur(0.2)


def mars_world(name="mars-sky"):
    """Mars's sky by day: butterscotch, paler toward the horizon."""
    return clouds_world(colour=(0.66, 0.48, 0.34), strength=1.0, name=name)


def mars_ground(col, size=600.0, seed=6):
    """Mars's plain: rusty soil, the slabs' edges faint, more stones (the Viking landers' rock-strewn sites)."""
    return venus_ground(col, size=size, seed=seed, edge=(0.28, 0.14, 0.07), face=(0.5, 0.26, 0.13), slabs=0.15, stones=120)


# --- a lander's capsule off its orbiter, and its de-orbit burn ----------------------------------------------------------

SP_LET, SP_BURN, SP_SHORT, SP_AGAIN = 0.8, 2.3, 2.6, 2.967


def build_separation(variant, n, craft, capsule, view=1.0):
    """Over Mars, the lander's capsule (the object named `capsule`, on `craft(col)` along its +Z) let go (0.8 s), its
    thrusters firing for the de-orbit burn (2.3 s). Glitch: the burn stops short and goes again (2.97 s). Failure: it
    puffs once and nothing more. (Viking's and Mars 2's drawn sidecars.)"""
    rs.fresh()
    launch_clip.VOLUME_RANGE = (0.2, 150.0)
    rs.black_space(sun_elev=25, sun_rot=150)
    r = 3.39e6 * VENUS_SCALE
    mars(common.collection("planet"), Vector((r * 0.4, r * 1.9, -r * 1.0)), r)
    o = craft(common.collection("craft"))
    along = Matrix.Rotation(math.radians(90), 4, "Y")              # the orbiter's +Z (the capsule's way) along +X
    o.matrix_world = along
    bpy.context.view_layer.update()
    cap = bpy.data.objects[capsule]
    c0 = rs.unparent(cap)
    pcol = common.collection("puffs")
    x, v = 0.0, 0.0
    for f in range(n + 1):
        t = f / FPS
        keyed(o, f, along)
        a = 0.0
        if t >= SP_LET:
            v = max(v, 0.3)
        burning = (variant == "success" and SP_BURN <= t < SP_BURN + 1.6) or \
                  (variant == "glitch" and (SP_BURN <= t < SP_SHORT or SP_AGAIN <= t < SP_AGAIN + 1.0)) or \
                  (variant == "failure" and SP_BURN <= t < SP_BURN + 0.15)
        if burning:
            a = 1.2
        v += a / FPS
        x += v / FPS if t >= SP_LET else 0.0
        turn = math.radians(20) * smooth((t - SP_BURN) / 1.5) if variant != "failure" else math.radians(3) * smooth((t - SP_BURN) / 1.5)
        keyed(cap, f, Matrix.Translation((x, 0, 0)) @ c0 @ Matrix.Rotation(turn, 4, "X"))
        if burning and f % 2 == 0:
            bpy.context.scene.frame_set(f)
            at = cap.matrix_world.translation.copy()
            for side in (1, -1):
                vostok_flight.jets(pcol, f"burn-{f:03d}-{side}", at + Vector((-0.9, side * 1.2, 0.3)), f, min(n, f + 12),
                                   Vector((-1, side * 0.4, 0)).normalized(), 31 + f)
    space_fx.gas(pcol, "let", Vector((3.0, 0, 0)), int(round(SP_LET * FPS)), n, count=6, reach=0.6, size=0.15)
    c0v, a0 = Vector((2.0, -14.0, 3.0)) * view, Vector((4.0, 0, 0.0)) * view
    cam = style_tests.camera(location=tuple(c0v), target=tuple(a0), lens=30)
    cam.data.clip_start, cam.data.clip_end = 0.1, 5.0e6
    for f in range(n + 1):
        t = f / FPS
        cam_keys(cam, f, c0v + Vector((0.3, 0.1, 0.0)) * t * view, a0 + Vector((0.45, 0, 0)) * t * view)
    rs.blur(0.2)


def build_planet_approach(variant, n, planet):
    build_venus_approach(variant, n, planet=planet)

