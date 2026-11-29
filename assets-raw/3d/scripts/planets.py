"""Planets for the deep-space clips: Venus (a pale, faintly banded cloud ball), Mercury (the Moon's far side drawn
darker: a stand-in, cratered without maria), and a flyby past one (`build_flyby`: Luna 3's, timed to the drawn
flyby sidecars) with any probe; `venus_behind()` swaps the Earth of Ranger's coast for Venus; the Earth departure
(`build_departure`: a probe parting from its upper stage and unfolding) and an orbit round Venus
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


def mercury(col, centre, toward, scale):
    m = moon.build(col, centre, toward, turn=180.0)          # the Moon's far side: craters, hardly any maria
    m.scale = (scale,) * 3
    for mat in {s.material for o in [m] + list(m.children_recursive) if o.type == "MESH" for s in o.material_slots if s.material}:
        bsdf = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if mat.node_tree else None
        if bsdf is not None and not bsdf.inputs["Base Color"].is_linked:
            c = bsdf.inputs["Base Color"].default_value
            bsdf.inputs["Base Color"].default_value = (c[0] * 0.8, c[1] * 0.78, c[2] * 0.75, 1.0)
    return m


def build_flyby(variant, n, planet, ship):
    """`ship(col)` builds the probe, open, its cameras (or instruments) along its -Z."""
    rs.fresh()
    launch_clip.VOLUME_RANGE = (0.1, 120.0)
    rs.black_space(sun_elev=10, sun_rot=200)
    cam = style_tests.camera(location=(-7.0, -9.5, 2.0), target=(10.0, 3.0, 0.0), lens=35)
    cam.data.clip_start, cam.data.clip_end = 0.1, 5.0e6
    dist = 2.6e5
    centre = Vector((dist, dist * 0.25, 0))
    if planet == "venus":
        body = venus(common.collection("planet"), centre, 6.0e4)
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
        cam_keys(cam, f, Vector((-7.0, -9.5, 2.0)) + Vector((0.06, 0.04, 0)) * t, Vector((10.0, 3.0, 0.0)))
    if variant != "success":
        vostok_flight.jets(pcol, "jet", Vector((0.5, 0.9, 0.3)), int(round(FB_JETS * FPS)), n, Vector((0, 1, 0)), 81)
    rs.blur(0.2)


def venus_behind():
    """After Ranger's coast: Venus where the Earth was (a cloud ball the globe's size, carried by the globe's keys)."""
    globe = next(o for o in bpy.data.objects if o.name.startswith("earth") and o.type == "MESH" and "atmos" not in o.name)
    v = venus(common.collection("planet"), Vector(), earth.R * 0.95)
    v.parent = globe
    v.matrix_parent_inverse = Matrix()
    v.location = (0, 0, 0)
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name.startswith("earth"):
            o.hide_render = True
    return v



def build_venus_approach(variant, n):
    """Ranger's approach with Venus ahead where the Moon was (a cloud ball half again the drawn Moon's size)."""
    rs.build_approach(variant, n)
    meshes = [o for o in bpy.data.collections["moona"].all_objects if o.type == "MESH"]
    root = next(o for o in bpy.data.collections["moona"].all_objects if o.parent is None)
    v = venus(common.collection("planet"), Vector(), moon.R * 1.5)
    v.parent = root
    v.matrix_parent_inverse = Matrix()
    v.location = (0, 0, 0)
    for o in meshes:
        o.hide_render = True

# --- Earth departure: the probe parts from its upper stage, high over the Earth, and unfolds -------------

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


def build_departure(variant, n, ship, key_open, stage=None, spin=0.0, over=(10.0, -40.0), view=1.0):
    """High over the Earth, the probe on its spent upper stage: a puff of the stage's jets (0.63 s), the probe let go
    (1.2 s), then its boom or antenna unfolding (2.2 s). Glitch: it is held until a second release (2.5 s) and
    unfolds late (3.1 s). Failure: it starts to unfold at 3.0 s, sticks part way, and the probe begins to tumble
    (silent at 5.5 s). `ship(col)` builds the probe folded along +Z; `key_open(f, u)` keys its unfolding; `stage(col)`
    the stage (upper_stage() if None); `spin` the probe's turns a second once free; `view` the camera's distance
    (for a bigger or smaller craft)."""
    rs.fresh()
    launch_clip.VOLUME_RANGE = (0.3, 200.0)
    globe, air = rs.space(3.0e6, over)
    biosat_return.earth_turn(globe, air, n, math.radians(0.02) * 6)
    st = (stage or upper_stage)(common.collection("stage"))
    p = ship(common.collection("probe"))
    along = Matrix.Rotation(math.radians(90), 4, "Y")            # +Z along +X
    s0, p0 = along.copy(), along.copy()
    pcol = common.collection("puffs")
    free = DP_LATCH if variant == "glitch" else DP_SEP
    rot = 0.0
    for f in range(n + 1):
        t = f / FPS
        w = max(0.0, t - free)
        x = 0.3 * w + 0.05 * w * w
        keyed(st, f, Matrix.Translation((-0.08 * max(0.0, t - DP_SEP), 0, 0)) @ s0)
        rot += 2 * math.pi * spin * smooth(w / 0.8) / FPS
        wob = Matrix()
        if variant == "failure" and t > DP_JAM + 0.6:
            a = math.radians(40) * smooth((t - DP_JAM - 0.6) / 2.5)
            wob = Matrix.Rotation(a, 4, Vector((0.2, 1.0, 0.3)).normalized())
        keyed(p, f, Matrix.Translation((x, 0, 0)) @ wob @ p0 @ Matrix.Rotation(rot, 4, "Z"))
        if variant == "success":
            u = smooth((t - DP_OPEN) / 1.0)
        elif variant == "glitch":
            u = smooth((t - DP_LATE) / 1.0)
        else:
            u = 0.4 * smooth((t - DP_JAM) / 0.5)
        key_open(f, u)
    vostok_flight.jets(pcol, "puff", Vector((-0.5, 1.6, 0.6)), int(round(DP_PUFF * FPS)), n, Vector((0, 1, 0)), 21)
    space_fx.gas(pcol, "sep", Vector((0.1, 0, 0)), int(round(DP_SEP * FPS)), n, count=6, reach=0.6, size=0.15)
    if variant == "glitch":
        space_fx.gas(pcol, "sep2", Vector((0.1, 0, 0)), int(round(DP_LATCH * FPS)), n, count=6, reach=0.6, size=0.15)
    a0 = Vector((1.0 + 1.5 * (view - 1.0), 0, -1.5))
    c0 = a0 + (Vector((1.5, -9.0, 7.5)) - Vector((1.0, 0, -1.5))) * view        # looking down: the Earth below the stack
    cam = style_tests.camera(location=tuple(c0), target=tuple(a0), lens=30)
    cam.data.clip_start, cam.data.clip_end = 0.2, 2.0e7
    for f in range(n + 1):
        t = f / FPS
        cam_keys(cam, f, c0 + Vector((0.18, 0.08, 0.02)) * t, a0 + Vector((0.25, 0, 0)) * t)
    rs.blur(0.2)


# --- in orbit round Venus ----------------------------------------------------------------------------

VO_FORK = 3.1
VENUS_SCALE = 0.05


def build_venus_orbit(variant, n, ship, spin=0.25, attitude=None):
    """The probe over Venus's clouds (drawn at a twentieth of its size and height), spinning (`spin` turns a second; 0
    for one that holds its attitude), Venus turning below. Glitch: it wobbles (safe mode) and settles. Failure: it
    tumbles and drifts away (data lost). `attitude`: its rest attitude (a slight tilt if None)."""
    rs.fresh()
    launch_clip.VOLUME_RANGE = (0.05, 80.0)
    rs.black_space(sun_elev=30, sun_rot=150)              # from behind the camera
    c0, a0 = Vector((6.5, -10.5, 2.6)), Vector((0.0, 0.0, -0.2))
    cam = style_tests.camera(location=tuple(c0), target=tuple(a0), lens=30)
    cam.data.clip_start, cam.data.clip_end = 0.1, 5.0e6
    r = 6.05e6 * VENUS_SCALE
    h = 3.0e5 * VENUS_SCALE
    c = Vector((0, 0, -(r + h)))
    v = venus(common.collection("planet"), c, r)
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
        rot += 2 * math.pi * spin / FPS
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


def build_venus_entry(variant, n, probe, radius, front, view=1.0):
    """High over Venus's clouds, the probe (`probe(col)`: its heat shield along +Z, `front` metres ahead of its
    origin, `radius` across) plunging in heat shield first: the glow and the plasma trail (1.17-3.8 s). Glitch: it
    oscillates (2.75 s) and steadies. Failure: the oscillation grows and it bursts (3.2 s)."""
    rs.fresh()
    launch_clip.VOLUME_RANGE = (0.3, 150.0)
    rs.black_space(sun_elev=35, sun_rot=150)
    r = 6.05e6 * VENUS_SCALE
    c = Vector((0, 0, -(r + 1.2e3)))
    venus(common.collection("planet"), c, r)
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
    fb = int(round(EN_BREAK * FPS))
    for f in range(n + 1):
        t = f / FPS
        g = smooth((t - EN_GLOW[0]) / (EN_GLOW[1] - EN_GLOW[0])) * (1 - smooth((t - EN_GLOW[2]) / (EN_GLOW[3] - EN_GLOW[2])))
        osc = 0.0
        if variant != "success" and t > EN_OSC:
            amp = math.radians(14) * smooth((t - EN_OSC) / 0.3)
            if variant == "glitch":
                amp *= 1 - smooth((t - 3.6) / 0.8)
            else:
                amp = math.radians(14 + 40 * smooth((t - 2.95) / 0.25))
            osc = amp * math.sin(2 * math.pi * 1.8 * (t - EN_OSC))
        rv.matrix_world = Quaternion(Vector((0, 1, 0)), osc).to_matrix().to_4x4() @ base
        rv.keyframe_insert("location", frame=f)
        rv.keyframe_insert("rotation_quaternion", frame=f)
        live = variant != "failure" or f < fb
        sheath.default_value = 3.0 * g * (0.85 + 0.3 * rnd.random()) if live else 0.0
        sheath.keyframe_insert("default_value", frame=f)
        light.energy = 900 * g * radius if live else 0.0
        light.keyframe_insert("energy", frame=f)
        if g < 0.05 or not live:
            continue
        for j in range(1 + int(3 * g)):
            side = Vector((0, rnd.uniform(-0.5, 0.5), rnd.uniform(-0.5, 0.5))) + Vector((0, 0, 0.6 * math.sin(osc)))
            at = way * front + side * 0.6 * radius
            puffs.emit(pcol, plasma, f"plasma-{f:03d}-{j}", f, range(f, n + 1),
                       lambda age, at=at: at - way * (12.0 * age),
                       lambda age, g=g: (0.08 + (0.18 + 0.3 * g) * math.sqrt(min(age, 0.5) / 0.5)) * radius / 0.6,
                       lambda age, g=g: min(1.0, age / 0.02) * max(0.0, (0.2 + 0.4 * g) * (1 - age / 0.5)),
                       None, lambda age, g=g: max(0.0, g * (1.0 - age / 0.45)))
    if variant == "failure":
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


def build_cloud_descent(variant, n, probe, chute=None, size=1.0, flip=True):
    """Down through Venus's clouds with the probe (`probe(col)`, its top +Z), under a canopy (`chute`: its radius, or
    None for a probe that falls free), cloud wisps streaming up past it. Glitch: it swings hard (2.85 s) and the
    signal drops for a moment. Failure: it sinks away from the camera into the darker murk below (data lost). `flip`:
    the probe built nose (heat shield) up is hung the other way, its shield down."""
    rs.fresh()
    sc = bpy.context.scene
    style_tests.render_settings(samples=24)
    style_tests.clear_lights()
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
    if chute:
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
    mist = puffs.material("puff-venus", density=1.2, white=(0.95, 0.78, 0.45), dark=(0.5, 0.36, 0.16), noise_scale=0.6)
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
        if variant == "glitch" and t > DS_FORK:
            sway += math.radians(35) * smooth((t - DS_FORK) / 0.3) * (1 - smooth((t - 4.2) / 1.2)) * math.sin(2 * math.pi * 0.9 * (t - DS_FORK))
        if variant == "failure" and t > DS_FORK:
            drop = 1.6 * (t - DS_FORK) ** 2 * size
        m = Matrix.Translation((0, 0, -drop)) @ Matrix.Rotation(sway, 4, Vector((1, 0.3, 0)).normalized()) \
            @ Matrix.Rotation(2 * math.pi * 0.08 * t, 4, "Z")
        keyed(root, f, m)
    reach = 1.0 if chute else 0.45                                   # the camera nearer a probe without a canopy
    c0 = Vector((7.0, -11.0, 3.2)) * size * reach
    a0 = Vector((0, 0, 2.4 if chute else 0.5)) * size
    cam = style_tests.camera(location=tuple(c0), target=tuple(a0), lens=35)
    cam.data.clip_start, cam.data.clip_end = 0.05, 2000.0
    for f in range(n + 1):
        t = f / FPS
        cam_keys(cam, f, c0 + Vector((-0.1, 0.06, 0.0)) * t * size * reach, a0)
    rs.blur(0.2)

