"""A capsule coming home, for every capsule clip from Biosatellite on: the open ocean (from the air
and at the surface), parachutes (a drogue and a main: striped canopies with their rigging), and the
recovery aircraft of the 1960s mid-air catches (a generic four-engine high-wing transport, its ramp
open, trailing the catch line and its loop: the Air Force's JC-130s did this *(check the rig's
details)*). No markings.

`ocean(col)` makes the sea; `parachute(col, name, radius, gores)` returns (root, canopy) with the
canopy at the root's +Z; `aircraft(col)` returns its root (nose along +X).
"""
import math
import os

import bmesh
import bpy
from mathutils import Vector

import common
import pad


def _m(bm):
    me = bpy.data.meshes.new("tmp")
    bm.to_mesh(me)
    bm.free()
    pad._TMP.append(me)
    return me


def ocean(col, size=500000.0):
    """Deep blue water, its waves in the normal (several scales of noise), glossy."""
    mat = bpy.data.materials.get("ocean") or bpy.data.materials.new("ocean")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    coords = nt.nodes.new("ShaderNodeTexCoord")
    bump_in = None
    for scale, strength in ((0.08, 0.6), (0.6, 0.35), (3.0, 0.15)):
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = scale
        noise.inputs["Detail"].default_value = 6.0
        nt.links.new(coords.outputs["Object"], noise.inputs["Vector"])
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = strength
        bump.inputs["Distance"].default_value = 0.4
        nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        if bump_in is not None:
            nt.links.new(bump_in, bump.inputs["Normal"])
        bump_in = bump.outputs["Normal"]
    nt.links.new(bump_in, bsdf.inputs["Normal"])
    bsdf.inputs["Base Color"].default_value = (0.012, 0.045, 0.075, 1)
    bsdf.inputs["Roughness"].default_value = 0.12
    bsdf.inputs["IOR"].default_value = 1.33
    mat.diffuse_color = (0.02, 0.06, 0.1, 1)
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=size)
    return common.mesh_object("ocean", bm, col, mat)


def _canopy_material(name, colors):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    coords = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(coords.outputs["Object"], sep.inputs[0])
    atan = nt.nodes.new("ShaderNodeMath")
    atan.operation = "ARCTAN2"
    nt.links.new(sep.outputs["Y"], atan.inputs[0])
    nt.links.new(sep.outputs["X"], atan.inputs[1])
    gores = nt.nodes.new("ShaderNodeMath")
    gores.operation = "MULTIPLY"
    gores.inputs[1].default_value = 12 / (2 * math.pi)
    nt.links.new(atan.outputs[0], gores.inputs[0])
    wrap = nt.nodes.new("ShaderNodeMath")
    wrap.operation = "PINGPONG"
    wrap.inputs[1].default_value = 1.0
    nt.links.new(gores.outputs[0], wrap.inputs[0])
    step = nt.nodes.new("ShaderNodeMath")
    step.operation = "GREATER_THAN"
    step.inputs[1].default_value = 0.5
    nt.links.new(wrap.outputs[0], step.inputs[0])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    nt.links.new(step.outputs[0], mix.inputs["Factor"])
    mix.inputs[6].default_value = (*colors[0], 1)
    mix.inputs[7].default_value = (*colors[1], 1)
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.8
    bsdf.inputs["Subsurface Weight"].default_value = 0.0
    mat.diffuse_color = (*colors[0], 1)
    mat.use_backface_culling = False
    return mat


def parachute(col, name, radius, lines_down=None, colors=((0.95, 0.4, 0.08), (0.92, 0.92, 0.88))):
    """A canopy (a shallow dome with a vent hole, scalloped hem) and its rigging lines gathered to the
    root's origin `lines_down` below the canopy (default 1.3 radius). Returns (root, canopy): scale
    the canopy for inflation."""
    lines_down = lines_down if lines_down is not None else 1.3 * radius
    root = common.empty(name, col)
    canopy = common.empty(f"{name}-canopy", col, root, (0, 0, lines_down))
    prof = []
    for i in range(13):
        a = math.radians(8 + 82 * i / 12)
        prof.append((radius * math.sin(a), radius * 0.55 * math.cos(a)))
    prof = prof[::-1]
    bm = common.lathe(prof, 48)
    for v in bm.verts:
        r = math.hypot(v.co.x, v.co.y)
        if r > radius * 0.97:
            a = math.atan2(v.co.y, v.co.x)
            v.co.z += 0.05 * radius * abs(math.sin(a * 6))      # the hem's scallops between gores
    mat = _canopy_material(f"{name}-cloth", colors)
    common.mesh_object(f"{name}-dome", bm, col, mat, canopy, smooth_angle=60)
    lines = bmesh.new()
    for k in range(16):
        a = 2 * math.pi * k / 16
        common.beam((0, 0, 0), (radius * 0.98 * math.cos(a), radius * 0.98 * math.sin(a), lines_down + 0.02), 0.01 * radius ** 0.5, lines)
    common.mesh_object(f"{name}-lines", lines, col, common.material("chute-line", (0.85, 0.85, 0.8), roughness=0.7), root)
    return root, canopy


# --- a cloth canopy -------------------------------------------------------------------------------
#
# The rigid dome (`parachute`) scaled to show it filling looked like a toy (user, 2026-11-29). This one is
# Blender's cloth: a dome of fabric whose hem and vent rim are held (the rigging), opening from a gathered
# bag to the full canopy as `key_fill` says, pushed up by a wind from below so it billows and breathes.
# Cloth simulates in world space, and the canopy falls at up to 60 m/s: the simulation runs on a still
# copy far below the scene (out of the cameras' sight), and the canopy that's seen takes its shape through
# geometry nodes (Object Info), riding with the rigging. Call `preroll(n)` once every key is set: it steps
# the clip's frames so the cache holds them all (each render process starts part way through).

CLOTH_AT = (0.0, 0.0, -60000.0)
CLOSED = 0.12                # the gathered hem's radius, of the full one
VIKING_CHUTE = bool(os.environ.get("LW_VIKING_CHUTE", "1"))   # the user's Viking parachute's canopy (empty: the cloth)
VK_CANOPY = "lw-viking-canopy"
MC_CANOPY = "lw-mercury-canopy"
REAL_CHUTE = os.environ.get("LW_REAL_CHUTE", "1") == "1"   # the mains as real cloth (real_chute.py; user, 2026-12-13)
TRIPLE = False                 # cloth_canopy makes a cluster of three (Apollo's mains), with REAL_CHUTE
DROGUE = False                 # no drogues: the cloth main alone (user, 2026-12-14)
CANOPY = None                  # "mercury": the Mercury model's own main instead (mercury_space's splash sets it)


def _viking_canopy_mesh():
    """The user's Viking model's parachute canopy (its lines and riser left off: each clip rigs its own), once per file:
    a mesh of unit radius (its disk's rim), its skirt's plane at z 0 (`skirt` its radius), its basis the canopy full and a key `closed` its streaming shape
    (the model's own `inflate` and `stream`); the gathered hem's share of the full radius in its `closed_hem`."""
    me = bpy.data.meshes.get(VK_CANOPY)
    if me is not None:
        return me
    import craft_models
    objs0, meshes0 = set(bpy.data.objects), set(bpy.data.meshes)
    with bpy.data.libraries.load(str(craft_models.VIKING), link=False) as (src, dst):
        dst.objects = ["VK_Parachute"]
    chute = bpy.data.objects["VK_Parachute"]
    src_me = chute.data
    bm = bmesh.new()
    bm.from_mesh(src_me)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index != 0], context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    li, ls = bm.verts.layers.shape["inflate"], bm.verts.layers.shape["stream"]
    low = min(v[li].z for v in bm.verts)                    # the band's skirt, where the lines meet it (a disk-gap-band:
    hem = [v for v in bm.verts if v[li].z < low + 0.02]      # its disk's rim is wider and higher)
    hz = sum(v[li].z for v in hem) / len(hem)
    full_r = max(v[li].xy.length for v in bm.verts)          # (the disk's rim: the canopy's radius, as the cloth's)
    skirt = sum(v[li].xy.length for v in hem) / len(hem) / full_r
    off = Vector((0.0, 0.0, hz))
    inflated = [(v[li] - off) / full_r for v in bm.verts]
    streaming = [(v[ls] - off) / full_r for v in bm.verts]
    closed_hem = sum(((v[ls] - off) / full_r).xy.length for v in hem) / len(hem)
    for lay in list(bm.verts.layers.shape):
        bm.verts.layers.shape.remove(lay)
    for v, c in zip(bm.verts, inflated):
        v.co = c
    me = bpy.data.meshes.new(VK_CANOPY)
    bm.to_mesh(me)
    bm.free()
    me["closed_hem"] = closed_hem / skirt                    # (of the skirt's full radius, where the lines meet it)
    me["skirt"] = skirt
    tmp = bpy.data.objects.new(VK_CANOPY, me)
    tmp.shape_key_add(name="Basis")
    k = tmp.shape_key_add(name="closed")
    for i, c in enumerate(streaming):
        k.data[i].co = c
    bpy.data.objects.remove(tmp)
    for o in set(bpy.data.objects) - objs0:                 # (the chute and the parents it brought along)
        bpy.data.objects.remove(o, do_unlink=True)
    for m in set(bpy.data.meshes) - meshes0:
        if m is not me and m.users == 0:
            bpy.data.meshes.remove(m)
    return me


def _mercury_canopy_mesh():
    """The user's Mercury model's ring-sail main (its canopy only, in its own orange and white), as _viking_canopy_mesh's:
    unit radius, its skirt's plane at z 0, a key `closed` gathering it (the model has no streaming shape: the cloth's
    gathered bag, narrowed to CLOSED and drawn out 2.5 times)."""
    me = bpy.data.meshes.get(MC_CANOPY)
    if me is not None:
        return me
    import craft_models
    objs0, meshes0 = set(bpy.data.objects), set(bpy.data.meshes)
    with bpy.data.libraries.load(str(craft_models.MERCURY), link=False) as (src, dst):
        dst.objects = ["MC_Main"]
    chute = dst.objects[0]
    bm = bmesh.new()
    bm.from_mesh(chute.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index not in (0, 1)], context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    low = min(v.co.z for v in bm.verts)
    full_r = max(v.co.xy.length for v in bm.verts)
    hem = [v for v in bm.verts if v.co.z < low + 0.02 * full_r]
    skirt = sum(v.co.xy.length for v in hem) / len(hem) / full_r
    for v in bm.verts:
        v.co = (v.co - Vector((0.0, 0.0, low))) / full_r
    gathered = [Vector((v.co.x * CLOSED, v.co.y * CLOSED, v.co.z * 2.5)) for v in bm.verts]
    me = bpy.data.meshes.new(MC_CANOPY)
    bm.to_mesh(me)
    bm.free()
    for m in chute.data.materials[:2]:
        me.materials.append(m)
    me["closed_hem"] = CLOSED
    me["skirt"] = skirt
    tmp = bpy.data.objects.new(MC_CANOPY, me)
    tmp.shape_key_add(name="Basis")
    k = tmp.shape_key_add(name="closed")
    for i, c in enumerate(gathered):
        k.data[i].co = c
    bpy.data.objects.remove(tmp)
    for o in set(bpy.data.objects) - objs0:
        bpy.data.objects.remove(o, do_unlink=True)
    for m in set(bpy.data.meshes) - meshes0:
        if m is not me and m.users == 0:
            bpy.data.meshes.remove(m)
    return me


def model_canopy(col, name, radius, lines_down=None):
    """cloth_canopy's drop-in with the Mercury model's own main, in its own colours (`CANOPY` "mercury")."""
    lines_down = lines_down if lines_down is not None else 1.3 * radius
    root = common.empty(name, col)
    canopy = common.empty(f"{name}-canopy", col, root, (0, 0, lines_down))
    me = _mercury_canopy_mesh().copy()
    dome = bpy.data.objects.new(f"{name}-dome", me)
    col.objects.link(dome)
    dome.parent = canopy
    dome.scale = (radius,) * 3
    lines = bmesh.new()
    r = radius * me["skirt"] * 0.99
    for k in range(16):
        a = 2 * math.pi * k / 16
        common.beam((0, 0, 0), (r * math.cos(a), r * math.sin(a), lines_down + 0.02), 0.01 * radius ** 0.5, lines)
    common.mesh_object(f"{name}-lines", lines, col, common.material("chute-line", (0.85, 0.85, 0.8), roughness=0.7), root)
    return root, canopy, dome


def viking_canopy(col, name, radius, lines_down=None, colors=((0.95, 0.4, 0.08), (0.92, 0.92, 0.88))):
    """cloth_canopy's drop-in with the user's Viking parachute's canopy (user, 2026-12-04: "the parachute looks awesome,
    we should use that in our descent and splashdown clips"), in the clip's own colours, on the clip's own rigging.
    Returns (root, canopy, dome): key the dome's opening with `key_fill`, as the cloth's sim."""
    lines_down = lines_down if lines_down is not None else 1.3 * radius
    mat = _canopy_material(f"{name}-cloth", colors)
    root = common.empty(name, col)
    canopy = common.empty(f"{name}-canopy", col, root, (0, 0, lines_down))
    me = _viking_canopy_mesh().copy()                       # (its own keys)
    me.materials.clear()
    me.materials.append(mat)
    dome = bpy.data.objects.new(f"{name}-dome", me)
    col.objects.link(dome)
    dome.parent = canopy
    dome.scale = (radius,) * 3
    lines = bmesh.new()
    r = radius * me["skirt"] * 0.99                          # (to the skirt)
    for k in range(16):
        a = 2 * math.pi * k / 16
        common.beam((0, 0, 0), (r * math.cos(a), r * math.sin(a), lines_down + 0.02), 0.01 * radius ** 0.5, lines)
    common.mesh_object(f"{name}-lines", lines, col, common.material("chute-line", (0.85, 0.85, 0.8), roughness=0.7), root)
    return root, canopy, dome


def cloth_canopy(col, name, radius, lines_down=None, colors=((0.95, 0.4, 0.08), (0.92, 0.92, 0.88)), gores=24, rings=14):
    """A parachute whose canopy is cloth. Returns (root, canopy, sim): `root` at the rigging's foot (place
    it like `parachute`'s), `canopy` the shown canopy's empty (`lines_down` above the root; tilt or squash
    it as before), `sim` the simulated copy (key its opening with `key_fill`). With `VIKING_CHUTE`, the Viking
    model's canopy instead (`viking_canopy`)."""
    if CANOPY == "mercury":
        return model_canopy(col, name, radius, lines_down)
    if REAL_CHUTE:
        import real_chute
        return real_chute.make(col, name, radius, colors, count=3 if TRIPLE else 1)
    if VIKING_CHUTE:
        return viking_canopy(col, name, radius, lines_down, colors)
    lines_down = lines_down if lines_down is not None else 1.3 * radius
    mat = _canopy_material(f"{name}-cloth", colors)
    bm = bmesh.new()
    rows = []
    hem_z = radius * 0.6 * math.cos(math.radians(80))
    for i in range(rings + 1):
        th = math.radians(10 + 70 * i / rings)               # from the vent's rim to the hem
        rows.append([bm.verts.new((radius * math.sin(th) * math.cos(2 * math.pi * j / (2 * gores)),
                                   radius * math.sin(th) * math.sin(2 * math.pi * j / (2 * gores)),
                                   radius * 0.6 * math.cos(th) - hem_z)) for j in range(2 * gores)])
    for i in range(rings):
        for j in range(2 * gores):
            j1 = (j + 1) % (2 * gores)
            bm.faces.new((rows[i][j], rows[i + 1][j], rows[i + 1][j1], rows[i][j1]))
    me = bpy.data.meshes.new(f"{name}-sim")
    bm.to_mesh(me)
    bm.free()
    for poly in me.polygons:
        poly.use_smooth = True
    me.materials.append(mat)
    sim = bpy.data.objects.new(f"{name}-sim", me)
    col.objects.link(sim)
    sim.location = CLOTH_AT
    sim.visible_camera = sim.visible_shadow = False
    pin = sim.vertex_groups.new(name="pin")
    held = [v.index for v in me.vertices if v.index < 2 * gores or v.index >= rings * 2 * gores]
    pin.add(held, 1.0, "REPLACE")
    sim.shape_key_add(name="Basis")
    closed = sim.shape_key_add(name="closed")
    for v in me.vertices:
        c = v.co
        closed.data[v.index].co = Vector((c.x * CLOSED, c.y * CLOSED, c.z * 2.5))      # (the hem stays on the rigging)
    mod = sim.modifiers.new("cloth", "CLOTH")
    st = mod.settings
    st.quality = 6
    st.mass = 0.08
    st.air_damping = 2.0
    st.tension_stiffness = st.compression_stiffness = 15
    st.shear_stiffness = 5
    st.bending_stiffness = 0.05
    st.vertex_group_mass = "pin"
    st.use_dynamic_mesh = True                 # its rest shape follows the opening (else the gathered bag's)
    st.effector_weights.gravity = 0.0
    mod.point_cache.frame_start = 0
    mod.point_cache.frame_end = 1000
    # the air from below
    bpy.ops.object.effector_add(type="WIND", location=(CLOTH_AT[0], CLOTH_AT[1], CLOTH_AT[2] - radius))
    wind = bpy.context.active_object               # (an empty made through bpy.data has no field)
    wind.name = f"{name}-wind"
    for c in list(wind.users_collection):
        c.objects.unlink(wind)
    col.objects.link(wind)
    wind.field.strength = 60.0 * radius / 5.5
    wind.field.flow = 0.0
    wind.field.noise = 2.0
    # what's seen: the simulated shape through geometry nodes, on the rigging
    root = common.empty(name, col)
    canopy = common.empty(f"{name}-canopy", col, root, (0, 0, lines_down))
    show = bpy.data.objects.new(f"{name}-dome", bpy.data.meshes.new(f"{name}-dome"))
    col.objects.link(show)
    show.parent = canopy
    show.data.materials.append(mat)
    gn = show.modifiers.new("cloth-shape", "NODES")
    tree = bpy.data.node_groups.new(f"{name}-cloth-shape", "GeometryNodeTree")
    tree.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    out = tree.nodes.new("NodeGroupOutput")
    info = tree.nodes.new("GeometryNodeObjectInfo")
    info.transform_space = "ORIGINAL"
    info.inputs["Object"].default_value = sim
    tree.links.new(info.outputs["Geometry"], out.inputs[0])
    gn.node_group = tree
    lines = bmesh.new()
    for k in range(16):
        a = 2 * math.pi * k / 16
        common.beam((0, 0, 0), (radius * 0.98 * math.cos(a), radius * 0.98 * math.sin(a), lines_down + 0.02), 0.01 * radius ** 0.5, lines)
    common.mesh_object(f"{name}-lines", lines, col, common.material("chute-line", (0.85, 0.85, 0.8), roughness=0.7), root)
    return root, canopy, sim


def key_fill(sim, f, fill):
    """The canopy `fill` open (0 gathered, 1 full) at frame f; returns the hem's radius as a share of the full
    one (scale the rigging's lines by it)."""
    import real_chute
    ch = real_chute.of(sim)
    if ch:                                                     # (recorded: preroll turns the fills into the cloth's controls)
        ch.fills[f] = fill
        return 1.0
    k = sim.data.shape_keys.key_blocks["closed"]
    k.value = max(0.0, min(1.0, 1.0 - fill))
    k.keyframe_insert("value", frame=f)
    closed = sim.data.get("closed_hem", CLOSED)
    return closed + (1.0 - closed) * (1.0 - k.value)


def preroll(n):
    """Steps the clip's frames in order, so every cloth cache holds them (call it last)."""
    import real_chute
    if real_chute.bake(n):
        return
    sc = bpy.context.scene
    for f in range(0, n + 1):
        sc.frame_set(f)
    sc.frame_set(0)


def aircraft(col, name="aircraft"):
    """A four-engine high-wing transport, about 30 m long and 40 m across, grey, ramp down, trailing
    the catch rig: two long poles from the ramp holding a nylon loop, the winch line behind."""
    grey = common.material(f"{name}-skin", (0.55, 0.57, 0.58), roughness=0.45, metallic=0.4)
    dark = common.material(f"{name}-dark", (0.08, 0.08, 0.09), roughness=0.4, metallic=0.3)
    glass = common.material(f"{name}-glass", (0.05, 0.07, 0.09), roughness=0.05, metallic=0.3, Coat_Weight=0.8)
    root = common.empty(name, col)
    body = common.lathe([(0.0, -14.0), (0.6, -13.6), (1.6, -12.2), (2.1, -9.5), (2.1, 6.5), (1.7, 10.0), (1.0, 13.0),
                         (0.45, 15.5), (0.0, 16.0)], 32)
    # the lathe runs along Z: lay it along +X, nose forward
    b = common.mesh_object(f"{name}-fuselage", body, col, grey, root, smooth_angle=40)
    b.rotation_euler = (0, math.radians(90), 0)
    b.location = (0, 0, 0)
    common.mesh_object(f"{name}-cockpit", common.box((1.6, 2.6, 0.6), (11.5, 0, 1.75)), col, glass, root)
    for side in (1, -1):
        wing = common.prism([(-2.2, 0), (2.0, 0), (1.3, 20.0), (-1.1, 20.0)], 0.5)  # a planform in XZ, thick in Y
        w = common.mesh_object(f"{name}-wing{side}", wing, col, grey, root)
        w.rotation_euler = (math.radians(-90 * side), 0, 0)
        w.location = (2.0, 0, 2.0)
        for k, span in enumerate((5.5, 10.5)):
            nac = common.lathe([(0.0, -2.5), (0.6, -2.0), (0.65, 1.5), (0.4, 3.2), (0.0, 3.4)], 20)
            o = common.mesh_object(f"{name}-nacelle{side}{k}", nac, col, grey, root, smooth_angle=40)
            o.rotation_euler = (0, math.radians(90), 0)
            o.location = (3.8, side * span, 1.6)
            prop = bmesh.new()
            bmesh.ops.create_circle(prop, cap_ends=True, segments=32, radius=2.0)
            p = common.mesh_object(f"{name}-prop{side}{k}", prop, col,
                                   common.material(f"{name}-disc", (0.2, 0.2, 0.2), roughness=0.5, Alpha=0.25), root)
            p.rotation_euler = (0, math.radians(90), 0)
            p.location = (7.1, side * span, 1.6)
            p.data.materials[0].surface_render_method = "BLENDED"
    tail = common.prism([(-13.5, 2.0), (-9.5, 2.0), (-12.0, 9.0), (-14.2, 9.0)], 0.4)
    common.mesh_object(f"{name}-fin", tail, col, grey, root)
    for side in (1, -1):
        h = common.prism([(-13.8, 0), (-10.5, 0), (-11.3, 7.0), (-13.6, 7.0)], 0.3)
        o = common.mesh_object(f"{name}-tailplane{side}", h, col, grey, root)
        o.rotation_euler = (math.radians(-90 * side), 0, 0)
        o.location = (0, 0, 2.6)
    # the ramp down, the catch poles and loop, the line
    common.mesh_object(f"{name}-ramp", common.box((4.0, 3.0, 0.2), (-13.0, 0, -1.6)), col, dark, root)
    rig = bmesh.new()
    for side in (1, -1):
        common.beam((-12.5, side * 1.2, -1.4), (-23.0, side * 3.0, -7.0), 0.12, rig)
    common.beam((-23.0, 3.0, -7.0), (-23.0, -3.0, -7.0), 0.04, rig)
    common.mesh_object(f"{name}-rig", rig, col, common.material(f"{name}-pole", (0.7, 0.7, 0.68), roughness=0.4, metallic=0.6), root)
    return root


if __name__ == "__main__":
    col = common.collection("recovery")
    ocean(col)
    parachute(col, "main", 6.0)
    aircraft(col).location = (0, 30, 20)
