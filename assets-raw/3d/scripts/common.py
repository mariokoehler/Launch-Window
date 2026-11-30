"""Shared helpers for the 3D replay scenes: meshes turned from a profile, simple solids, materials.

Every script here runs in Blender's Python, live through the MCP or headless:
    blender -b --python assets-raw/3d/scripts/<scene>.py -- <args>
Nothing is hand-edited in a .blend: a scene is rebuilt from these scripts.
"""
import math
from pathlib import Path

import bmesh
import bpy

SCRIPTS = Path(__file__).resolve().parent
ROOT = SCRIPTS.parent                      # assets-raw/3d
TEXTURES = ROOT / "textures"


# --- collections and objects ------------------------------------------------------------------

def collection(name, parent=None, clear=True):
    """A collection under `parent` (default the scene's), emptied first when it exists."""
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        (parent or bpy.context.scene.collection).children.link(col)
    elif clear:
        for obj in list(col.all_objects):
            bpy.data.objects.remove(obj, do_unlink=True)
        for child in list(col.children_recursive):
            bpy.data.collections.remove(child)
    return col


def link(obj, col, parent=None):
    col.objects.link(obj)
    if parent is not None:
        obj.parent = parent
    return obj


def empty(name, col, parent=None, location=(0, 0, 0)):
    obj = bpy.data.objects.new(name, None)
    obj.location = location
    obj.empty_display_size = 0.5
    return link(obj, col, parent)


def mesh_object(name, bm, col, material=None, parent=None, smooth_angle=None):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth_angle is not None:
        for poly in me.polygons:
            poly.use_smooth = True
        me.set_sharp_from_angle(angle=math.radians(smooth_angle))
    if material is not None:
        me.materials.append(material)
    obj = bpy.data.objects.new(name, me)
    return link(obj, col, parent)


# --- geometry ---------------------------------------------------------------------------------

def lathe(profile, segments=96):
    """A solid of revolution round Z from (radius, z) points, bottom to top. A point with
    radius 0 closes the end. Returns a bmesh."""
    bm = bmesh.new()
    rings = []
    for r, z in profile:
        if r <= 1e-6:
            rings.append([bm.verts.new((0.0, 0.0, z))])
            continue
        ring = []
        for i in range(segments):
            a = 2 * math.pi * i / segments
            ring.append(bm.verts.new((r * math.cos(a), r * math.sin(a), z)))
        rings.append(ring)
    for lo, hi in zip(rings, rings[1:]):
        if len(lo) == 1 and len(hi) == 1:
            continue
        if len(lo) == 1:
            for i in range(segments):
                bm.faces.new((lo[0], hi[i], hi[(i + 1) % segments]))
        elif len(hi) == 1:
            for i in range(segments):
                bm.faces.new((lo[i], hi[0], lo[(i + 1) % segments]))
        else:
            for i in range(segments):
                j = (i + 1) % segments
                bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def prism(outline, thickness):
    """A flat polygon in the XZ plane (list of (x, z)), thickened along Y and centred on it."""
    bm = bmesh.new()
    h = thickness / 2
    front = [bm.verts.new((x, -h, z)) for x, z in outline]
    back = [bm.verts.new((x, h, z)) for x, z in outline]
    bm.faces.new(front)
    bm.faces.new(list(reversed(back)))
    n = len(outline)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((front[i], front[j], back[j], back[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def box(size, center=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    sx, sy, sz = size
    cx, cy, cz = center
    for v in bm.verts:
        v.co.x = v.co.x * sx + cx
        v.co.y = v.co.y * sy + cy
        v.co.z = v.co.z * sz + cz
    return bm


def beam(a, b, width, bm=None):
    """A square beam from point a to point b, added to bm (or a new bmesh)."""
    from mathutils import Vector
    bm = bm or bmesh.new()
    a, b = Vector(a), Vector(b)
    axis = b - a
    length = axis.length
    if length < 1e-6:
        return bm
    geom = bmesh.ops.create_cube(bm, size=1.0)
    verts = geom["verts"]
    rot = axis.normalized().to_track_quat("Z", "Y").to_matrix().to_4x4()
    for v in verts:
        v.co.x *= width
        v.co.y *= width
        v.co.z = (v.co.z + 0.5) * length
        v.co = rot @ v.co + a
    return bm


# --- materials --------------------------------------------------------------------------------

def _principled(mat):
    return next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def material(name, color, roughness=0.5, metallic=0.0, **inputs):
    """A plain Principled material. Extra inputs by their socket names (Coat Weight, ...)."""
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = _principled(mat)
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    for key, value in inputs.items():
        bsdf.inputs[key.replace("_", " ")].default_value = value
    mat.diffuse_color = (*color, 1.0)
    return mat


def image(path):
    path = str(path)
    for img in bpy.data.images:
        if bpy.path.abspath(img.filepath) == path:
            img.reload()
            return img
    return bpy.data.images.load(path)


def cylinder_mapped(name, texture, height, roughness=0.45, coat=0.25, grime=0.0, frost=None):
    """Paint from a cylindrical map round the object's Z axis: u = atan2(y, x) / 2pi + 0.5,
    v = z / height (the texture's top row at the object's top). The object's origin must be on
    its axis at its base. `grime` (0..1) darkens and roughens it a little with noise.

    `frost` = (bottom, top) in metres: a cryogenic tank's band, which frosts over as it fills (white,
    rough, crystalline, its edge ragged). How far up it has frosted is the value node named
    `frost_level` (metres; `top` by default, a full tank): key it to show the tank filling."""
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
    u = nt.nodes.new("ShaderNodeMath")
    u.operation = "MULTIPLY_ADD"
    nt.links.new(atan.outputs[0], u.inputs[0])
    u.inputs[1].default_value = 1 / (2 * math.pi)
    u.inputs[2].default_value = 0.5
    v = nt.nodes.new("ShaderNodeMath")
    v.operation = "DIVIDE"
    nt.links.new(sep.outputs["Z"], v.inputs[0])
    v.inputs[1].default_value = height
    uv = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(u.outputs[0], uv.inputs["X"])
    nt.links.new(v.outputs[0], uv.inputs["Y"])
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = image(texture)
    tex.extension = "REPEAT"
    tex.interpolation = "Cubic"
    nt.links.new(uv.outputs[0], tex.inputs["Vector"])

    color = tex.outputs["Color"]
    if grime > 0:
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 3.0
        noise.inputs["Detail"].default_value = 8.0
        nt.links.new(coords.outputs["Object"], noise.inputs["Vector"])
        ramp = nt.nodes.new("ShaderNodeMapRange")
        ramp.inputs["To Min"].default_value = 1.0 - grime * 0.25
        ramp.inputs["To Max"].default_value = 1.0
        nt.links.new(noise.outputs["Fac"], ramp.inputs["Value"])
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        mix.inputs["Factor"].default_value = 1.0
        nt.links.new(color, mix.inputs[6])
        comb = nt.nodes.new("ShaderNodeCombineColor")
        for s in ("Red", "Green", "Blue"):
            nt.links.new(ramp.outputs[0], comb.inputs[s])
        nt.links.new(comb.outputs[0], mix.inputs[7])
        color = mix.outputs[2]
        rough = nt.nodes.new("ShaderNodeMapRange")
        rough.inputs["To Min"].default_value = roughness + grime * 0.2
        rough.inputs["To Max"].default_value = roughness - grime * 0.1
        nt.links.new(noise.outputs["Fac"], rough.inputs["Value"])
        nt.links.new(rough.outputs[0], bsdf.inputs["Roughness"])
    else:
        bsdf.inputs["Roughness"].default_value = roughness
    if frost is not None:
        color = _frost(nt, coords, sep, bsdf, color, frost, roughness)
    nt.links.new(color, bsdf.inputs["Base Color"])
    bsdf.inputs["Coat Weight"].default_value = coat
    mat.diffuse_color = (0.9, 0.9, 0.88, 1.0)
    return mat


def _frost(nt, coords, sep, bsdf, color, band, roughness):
    """Frost over the band (bottom, top) up to the `frost_level` node: returns the new colour and
    sets the roughness and the bump."""
    bottom, top = band

    def math(op, a, b=None):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation = op
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                nt.links.new(v, n.inputs[i])
        return n.outputs[0]

    level = nt.nodes.new("ShaderNodeValue")
    level.name = level.label = "frost_level"
    level.outputs[0].default_value = top
    # a ragged edge: the level wanders +-0.3 m round the tank
    edge = nt.nodes.new("ShaderNodeTexNoise")
    edge.inputs["Scale"].default_value = 1.6
    edge.inputs["Detail"].default_value = 6
    nt.links.new(coords.outputs["Object"], edge.inputs["Vector"])
    ragged = math("ADD", level.outputs[0], math("MULTIPLY", math("SUBTRACT", edge.outputs["Fac"], 0.5), 0.6))
    under = math("MINIMUM", math("MULTIPLY", math("SUBTRACT", ragged, sep.outputs["Z"]), 1 / 0.12), 1.0)
    under = math("MAXIMUM", under, 0.0)
    above = math("GREATER_THAN", sep.outputs["Z"], bottom)
    below_top = math("LESS_THAN", sep.outputs["Z"], top)
    f = math("MULTIPLY", math("MULTIPLY", under, above), below_top)
    # frost: white with a cold blue cast, mottled; rough; crystals in the bump
    fine = nt.nodes.new("ShaderNodeTexNoise")
    fine.inputs["Scale"].default_value = 60.0
    fine.inputs["Detail"].default_value = 8
    nt.links.new(coords.outputs["Object"], fine.inputs["Vector"])
    # streaks: noise stretched along the body, where ice has run down
    stretch = nt.nodes.new("ShaderNodeVectorMath")
    stretch.operation = "MULTIPLY"
    stretch.inputs[1].default_value = (6.0, 6.0, 0.5)
    nt.links.new(coords.outputs["Object"], stretch.inputs[0])
    mottle = nt.nodes.new("ShaderNodeTexNoise")
    mottle.inputs["Scale"].default_value = 1.5
    mottle.inputs["Detail"].default_value = 6
    nt.links.new(stretch.outputs[0], mottle.inputs["Vector"])
    tone = nt.nodes.new("ShaderNodeMix")
    tone.data_type = "RGBA"
    nt.links.new(mottle.outputs["Fac"], tone.inputs["Factor"])
    tone.inputs[6].default_value = (0.66, 0.72, 0.80, 1)
    tone.inputs[7].default_value = (0.98, 0.99, 1.0, 1)
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    nt.links.new(math("MULTIPLY", f, 0.95), mix.inputs["Factor"])
    nt.links.new(color, mix.inputs[6])
    nt.links.new(tone.outputs[2], mix.inputs[7])
    rough_in = bsdf.inputs["Roughness"]
    base_rough = rough_in.links[0].from_socket if rough_in.is_linked else None
    rmix = nt.nodes.new("ShaderNodeMix")
    rmix.data_type = "FLOAT"
    nt.links.new(f, rmix.inputs["Factor"])
    if base_rough is not None:
        nt.links.new(base_rough, rmix.inputs[2])
    else:
        rmix.inputs[2].default_value = roughness
    rmix.inputs[3].default_value = 0.85
    nt.links.new(rmix.outputs[0], rough_in)
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.9
    bump.inputs["Distance"].default_value = 0.02
    nt.links.new(math("MULTIPLY", fine.outputs["Fac"], f), bump.inputs["Height"])
    if bsdf.inputs["Normal"].is_linked:                  # (on top of the paint's own bump: its panel lines)
        nt.links.new(bsdf.inputs["Normal"].links[0].from_socket, bump.inputs["Normal"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    # frost is matte: no clear coat where it lies
    coat = nt.nodes.new("ShaderNodeMix")
    coat.data_type = "FLOAT"
    nt.links.new(f, coat.inputs["Factor"])
    coat.inputs[2].default_value = bsdf.inputs["Coat Weight"].default_value or 0.2
    coat.inputs[3].default_value = 0.0
    nt.links.new(coat.outputs[0], bsdf.inputs["Coat Weight"])
    return mix.outputs[2]


def stripes_z(name, colors, period, roughness=0.4, metallic=0.0):
    """Horizontal bands along the object's Z, alternating the two colours every period/2."""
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
    wrap = nt.nodes.new("ShaderNodeMath")
    wrap.operation = "PINGPONG"
    wrap.inputs[1].default_value = period / 2
    nt.links.new(sep.outputs["Z"], wrap.inputs[0])
    step = nt.nodes.new("ShaderNodeMath")
    step.operation = "GREATER_THAN"
    step.inputs[1].default_value = period / 4
    nt.links.new(wrap.outputs[0], step.inputs[0])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    nt.links.new(step.outputs[0], mix.inputs["Factor"])
    mix.inputs[6].default_value = (*colors[0], 1)
    mix.inputs[7].default_value = (*colors[1], 1)
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    mat.diffuse_color = (*colors[0], 1)
    return mat
