"""Launch Complex 26 at Cape Canaveral, 1958 (Explorer 1 flew from its pad A), for every clip on a pad.

From the complex's descriptions (the Air Force Space & Missile Museum's, the 1984 landmark listing):
two pads, 26A and 26B, served by one mobile service gantry that rolls between them on rails running
through both; one blockhouse for both, about 120 m (400 ft) off, explosion-proof; cableways under
steel plates from the blockhouse to the pads. The gantry is red-orange, open lattice below and
enclosed work rooms with windows higher up, a crane on top (the photos of Explorer 1 in it). The
rest is plausible rather than surveyed: proportions right, details simplified so the rocket reads
first.

Pad A's stand is at the origin. `build(col)` returns the stand's top height (where the rocket's base
sits) and the floodlights' positions (for a night scene). Names the clips rely on: `pad-ground`,
`pad-apron`, `pad-slab`, `pad-stand`, `pad-stand-ring`, `pad-deflector`, `pad-mast` (Bullet's
colliders), `pad-lox-coupling` (from `lox_service`).
"""
import math
import random

import bmesh
import bpy
from mathutils import Matrix, Vector

import common

STAND_TOP = 1.6                 # metres: the launch stand's ring, where the tail sits
PAD_B = Vector((-38.0, 62.0, 0.0))   # pad 26B, along the rails
RAIL_DIR = PAD_B.normalized()   # the rails run from pad A through pad B
GANTRY_PARK = 50.0              # the gantry, rolled back from pad A towards B (metres along the rails)
RAIL_GAUGE = 10.0               # between the gantry's two rails
BLOCKHOUSE = Vector((98.0, 38.0, 0.0))   # about 105 m from pad A, off to the side of the cameras' views


# --- materials --------------------------------------------------------------------------------

def _materials():
    m = dict(
        concrete=_hardstand(),
        ground=_ground(),
        steel=common.material("pad-steel", (0.16, 0.16, 0.16), roughness=0.55, metallic=0.7),
        gantry=_painted("pad-gantry", (0.55, 0.15, 0.05), (0.38, 0.11, 0.05)),
        panel=_corrugated("pad-gantry-panel", (0.46, 0.12, 0.04)),
        sash=common.material("pad-sash", (0.75, 0.74, 0.7), roughness=0.5),
        glass=common.material("pad-glass", (0.08, 0.1, 0.12), roughness=0.08, metallic=0.2,
                              Coat_Weight=0.6),
        grating=common.material("pad-grating", (0.28, 0.27, 0.25), roughness=0.7, metallic=0.5),
        grey=_noise_mix("pad-blockhouse", (0.22, 0.215, 0.2), (0.32, 0.31, 0.29), 0.8, 0.9),
        sand=_noise_mix("pad-sand", (0.3, 0.27, 0.19), (0.4, 0.36, 0.26), 0.5, 0.95),
        rail=common.material("pad-rail", (0.3, 0.28, 0.26), roughness=0.4, metallic=0.9),
        plates=_noise_mix("pad-plates", (0.18, 0.15, 0.12), (0.3, 0.27, 0.23), 1.8, 0.6),
        asphalt=_noise_mix("pad-asphalt", (0.09, 0.09, 0.09), (0.16, 0.16, 0.15), 1.5, 0.85),
        van=_corrugated("pad-van", (0.42, 0.43, 0.4)),
        wood=common.material("pad-wood", (0.32, 0.22, 0.13), roughness=0.8),
    )
    return m


def _noise_mix(name, a, b, scale, roughness, detail=6.0, stains=None):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    coords = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = detail
    nt.links.new(coords.outputs["Object"], noise.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[0].color = (*a, 1)
    ramp.color_ramp.elements[1].position = 0.7
    ramp.color_ramp.elements[1].color = (*b, 1)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    color = ramp.outputs["Color"]
    if stains:
        color = _scorch(nt, coords, noise, color, stains)
    nt.links.new(color, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = roughness
    mat.diffuse_color = (*a, 1)
    return mat


def _scorch(nt, coords, noise, color, stains, at=(0, 0, 0)):
    """Burn marks round a flame deflector: darker towards it, broken up by noise."""
    sub = nt.nodes.new("ShaderNodeVectorMath")
    sub.operation = "DISTANCE"
    nt.links.new(coords.outputs["Object"], sub.inputs[0])
    sub.inputs[1].default_value = at
    fall = nt.nodes.new("ShaderNodeMapRange")
    fall.inputs["From Min"].default_value = stains[0]
    fall.inputs["From Max"].default_value = stains[1]
    fall.inputs["To Min"].default_value = 0.85
    fall.inputs["To Max"].default_value = 0.0
    nt.links.new(sub.outputs["Value"], fall.inputs["Value"])
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    nt.links.new(fall.outputs[0], mul.inputs[0])
    nt.links.new(noise.outputs["Fac"], mul.inputs[1])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    nt.links.new(mul.outputs[0], mix.inputs["Factor"])
    nt.links.new(color, mix.inputs[6])
    mix.inputs[7].default_value = (0.05, 0.045, 0.04, 1)
    return mix.outputs[2]


def _hardstand():
    """Concrete in poured slabs: 6 m squares with dark joints, weathered, scorched round both
    deflectors."""
    mat = _noise_mix("pad-concrete", (0.27, 0.255, 0.23), (0.39, 0.37, 0.33), 0.6, 0.85)
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    coords = next(n for n in nt.nodes if n.type == "TEX_COORD")
    noise = next(n for n in nt.nodes if n.type == "TEX_NOISE")
    color = bsdf.inputs["Base Color"].links[0].from_socket
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(coords.outputs["Object"], sep.inputs[0])

    def joint(axis):
        div = nt.nodes.new("ShaderNodeMath")
        div.operation = "DIVIDE"
        nt.links.new(sep.outputs[axis], div.inputs[0])
        div.inputs[1].default_value = 6.0
        fr = nt.nodes.new("ShaderNodeMath")
        fr.operation = "FRACT"
        nt.links.new(div.outputs[0], fr.inputs[0])
        dist = nt.nodes.new("ShaderNodeMath")
        dist.operation = "PINGPONG"
        dist.inputs[1].default_value = 0.5
        nt.links.new(fr.outputs[0], dist.inputs[0])
        line = nt.nodes.new("ShaderNodeMath")
        line.operation = "LESS_THAN"
        line.inputs[1].default_value = 0.006
        nt.links.new(dist.outputs[0], line.inputs[0])
        return line.outputs[0]
    both = nt.nodes.new("ShaderNodeMath")
    both.operation = "MAXIMUM"
    nt.links.new(joint("X"), both.inputs[0])
    nt.links.new(joint("Y"), both.inputs[1])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    nt.links.new(both.outputs[0], mix.inputs["Factor"])
    nt.links.new(color, mix.inputs[6])
    mix.inputs[7].default_value = (0.45, 0.45, 0.45, 1)
    out = _scorch(nt, coords, noise, mix.outputs[2], (2.0, 14.0))
    out = _scorch(nt, coords, noise, out, (2.0, 11.0), at=tuple(PAD_B))
    nt.links.new(out, bsdf.inputs["Base Color"])
    return mat


def _ground():
    """Sandy scrubland: big patches of grass and bare sand, and a fine grain of tufts in them."""
    mat = _noise_mix("pad-ground", (0.08, 0.1, 0.04), (0.36, 0.32, 0.21), 0.09, 0.95, detail=12.0)
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    coords = next(n for n in nt.nodes if n.type == "TEX_COORD")
    color = bsdf.inputs["Base Color"].links[0].from_socket
    fine = nt.nodes.new("ShaderNodeTexNoise")
    fine.inputs["Scale"].default_value = 3.0
    fine.inputs["Detail"].default_value = 10
    nt.links.new(coords.outputs["Object"], fine.inputs["Vector"])
    shade = nt.nodes.new("ShaderNodeMapRange")
    shade.inputs["To Min"].default_value = 0.65
    shade.inputs["To Max"].default_value = 1.25
    nt.links.new(fine.outputs["Fac"], shade.inputs["Value"])
    comb = nt.nodes.new("ShaderNodeCombineColor")
    for c in ("Red", "Green", "Blue"):
        nt.links.new(shade.outputs[0], comb.inputs[c])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    nt.links.new(color, mix.inputs[6])
    nt.links.new(comb.outputs[0], mix.inputs[7])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.4
    nt.links.new(fine.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def _painted(name, color, worn):
    """Paint weathered by the sea air: patches of a darker, duller shade."""
    mat = _noise_mix(name, worn, color, 2.5, 0.55)
    nt = mat.node_tree
    ramp = next(n for n in nt.nodes if n.type == "VALTORGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[1].position = 0.45
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Metallic"].default_value = 0.25
    return mat


def _corrugated(name, color):
    """Corrugated sheet: vertical ribs in the bump."""
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = 0.5
    bsdf.inputs["Metallic"].default_value = 0.35
    coords = nt.nodes.new("ShaderNodeTexCoord")
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "X"
    wave.inputs["Scale"].default_value = 6.0
    nt.links.new(coords.outputs["Object"], wave.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.6
    bump.inputs["Distance"].default_value = 0.02
    nt.links.new(wave.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    mat.diffuse_color = (*color, 1)
    return mat


# --- structures --------------------------------------------------------------------------------

def lattice_tower(width, depth, height, bays, w, bm=None, origin=(0, 0)):
    """Four corner posts, a ring of girts at each bay, an X brace on each face of each bay."""
    bm = bm or bmesh.new()
    ox, oy = origin
    hx, hy = width / 2, depth / 2
    corners = [(ox - hx, oy - hy), (ox + hx, oy - hy), (ox + hx, oy + hy), (ox - hx, oy + hy)]
    for x, y in corners:
        common.beam((x, y, 0), (x, y, height), w * 1.6, bm)
    for i in range(bays + 1):
        zz = height * i / bays
        for k in range(4):
            (x0, y0), (x1, y1) = corners[k], corners[(k + 1) % 4]
            common.beam((x0, y0, zz), (x1, y1, zz), w, bm)
        if i == bays:
            continue
        z1 = height * (i + 1) / bays
        for k in range(4):
            (x0, y0), (x1, y1) = corners[k], corners[(k + 1) % 4]
            common.beam((x0, y0, zz), (x1, y1, z1), w * 0.7, bm)
            common.beam((x1, y1, zz), (x0, y0, z1), w * 0.7, bm)
    return bm


def _place(obj, at, heading):
    obj.location = at
    obj.rotation_euler.z = heading
    return obj


def stand(col, m, at=(0, 0, 0), prefix="pad"):
    """The launch stand: a ring on four legs between the fins, a flame deflector under it, on a
    raised slab."""
    common.mesh_object(f"{prefix}-slab", common.box((9, 9, 0.3), (at[0], at[1], 0.15)), col, m["concrete"])
    ring = common.lathe([(1.15, STAND_TOP - 0.25), (1.75, STAND_TOP - 0.25), (1.75, STAND_TOP),
                         (1.15, STAND_TOP), (1.15, STAND_TOP - 0.25)], 64)
    common.mesh_object(f"{prefix}-stand-ring", ring, col, m["steel"]).location = at
    legs = bmesh.new()
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        x, y = 1.45 * math.cos(a), 1.45 * math.sin(a)
        X, Y = 2.4 * math.cos(a), 2.4 * math.sin(a)
        common.beam((X, Y, 0.3), (x, y, STAND_TOP - 0.25), 0.22, legs)
        common.beam((X, Y, 0.3), (X, Y, 0.6), 0.5, legs)
        # bracing between the legs
        b = math.pi / 4 + (k + 1) * math.pi / 2
        common.beam((X, Y, 0.7), (2.4 * math.cos(b), 2.4 * math.sin(b), 0.7), 0.12, legs)
    common.mesh_object(f"{prefix}-stand", legs, col, m["steel"]).location = at
    d = common.mesh_object(f"{prefix}-deflector", common.prism([(-1.4, 0.3), (0, 1.1), (1.4, 0.3)], 2.2),
                           col, m["steel"])
    _place(d, at, math.pi / 2)


def mast(col, m, at, aim, prefix="pad"):
    """The cable mast beside the rocket: a tapered lattice with ladder rungs, its boom reaching to
    the instrument section."""
    bm = lattice_tower(1.2, 1.2, 17.0, 8, 0.08)
    for i in range(1, 34):
        common.beam((0.6, -0.25, i * 0.5), (0.6, 0.25, i * 0.5), 0.03, bm)       # ladder
    dx, dy = aim[0] - at[0], aim[1] - at[1]
    reach = math.hypot(dx, dy) - 1.0
    ux, uy = dx / math.hypot(dx, dy), dy / math.hypot(dx, dy)
    common.beam((0, 0, 15.0), (ux * reach, uy * reach, 15.0), 0.18, bm)
    common.beam((0, 0, 16.8), (ux * reach, uy * reach, 15.1), 0.07, bm)
    common.beam((ux * reach, uy * reach, 15.0), (ux * reach, uy * reach, 14.2), 0.12, bm)
    o = common.mesh_object(f"{prefix}-mast", bm, col, m["steel"])
    o.location = (at[0], at[1], 0.3)
    return o


def gantry(col, m, at, heading, name="pad-gantry"):
    """The mobile service structure: two lattice towers either side of a slot the rocket stands in
    (open towards the pad it serves, +Y), joined at the back; open work decks low down, enclosed
    work rooms with window bands higher up, the machinery house and a hammerhead crane on top, on
    four trucks on the rails."""
    root = common.empty(name, col)
    _place(root, at, heading)
    frame, decks, panels, glass, trucks, sash = (bmesh.new() for _ in range(6))
    H = 30.0
    for side in (-1, 1):
        lattice_tower(4.0, 9.0, H, 10, 0.2, frame, origin=(side * 4.5, 0))
    # the back: a braced wall joining the towers behind the slot
    for i in range(11):
        zz = H * i / 10
        common.beam((-2.5, -4.5, zz), (2.5, -4.5, zz), 0.18, frame)
        if i < 10:
            common.beam((-2.5, -4.5, zz), (2.5, -4.5, H * (i + 1) / 10), 0.12, frame)
    # decks at every bay, the low ones open grating reaching into the slot
    for i in range(1, 10):
        zz = H * i / 10
        for side in (-1, 1):
            decks.from_mesh(_bm_to_mesh(common.box((4.2, 9.2, 0.12), (side * 4.5, 0, zz))))
            # handrails along the slot's edge
            common.beam((side * 2.5, -4.5, zz + 1.0), (side * 2.5, 4.5, zz + 1.0), 0.05, frame)
        if i in (3, 6):
            decks.from_mesh(_bm_to_mesh(common.box((5.0, 3.0, 0.12), (0, -3.0, zz))))
    # enclosed rooms from 15 m up: sheeted outer walls with a window band per storey
    def windows(a, b, z):
        """A window band from a to b (world-ish points in the gantry's space), with its sash: a
        frame round it and a mullion every 1.2 m."""
        a, b = Vector(a), Vector(b)
        common.beam((a.x, a.y, z - 0.45), (b.x, b.y, z - 0.45), 0.08, sash)
        common.beam((a.x, a.y, z + 0.45), (b.x, b.y, z + 0.45), 0.08, sash)
        n = max(2, int((b - a).length / 1.2))
        for k in range(n + 1):
            p = a.lerp(b, k / n)
            common.beam((p.x, p.y, z - 0.45), (p.x, p.y, z + 0.45), 0.07, sash)
    for lo, hi in ((15.0, 18.0), (18.0, 21.0), (21.0, 24.0), (24.0, 27.0)):
        for side in (-1, 1):
            x = side * 6.6
            panels.from_mesh(_bm_to_mesh(common.box((0.1, 9.2, hi - lo - 1.0), (x, 0, lo + 0.45))))
            glass.from_mesh(_bm_to_mesh(common.box((0.12, 8.6, 0.9), (x, 0, hi - 0.6))))
            windows((x + side * 0.08, -4.3, 0), (x + side * 0.08, 4.3, 0), hi - 0.6)
            for y in (-4.6, 4.6):
                panels.from_mesh(_bm_to_mesh(common.box((4.2, 0.1, hi - lo - 1.0), (side * 4.5, y, lo + 0.45))))
                glass.from_mesh(_bm_to_mesh(common.box((3.6, 0.12, 0.9), (side * 4.5, y, hi - 0.6))))
                yy = y + (0.08 if y > 0 else -0.08)
                windows((side * 4.5 - 1.8, yy, 0), (side * 4.5 + 1.8, yy, 0), hi - 0.6)
        panels.from_mesh(_bm_to_mesh(common.box((5.0, 0.1, hi - lo - 0.2), (0, -4.6, (lo + hi) / 2))))
    # the machinery house across the top, the crane's mast and its jib out over the slot
    panels.from_mesh(_bm_to_mesh(common.box((13.4, 9.4, 3.0), (0, 0, H + 1.5))))
    glass.from_mesh(_bm_to_mesh(common.box((13.5, 9.5, 0.7), (0, 0, H + 2.0))))
    common.beam((0, -2.0, H + 3.0), (0, -2.0, H + 9.0), 0.6, frame)
    common.beam((0, -6.0, H + 8.6), (0, 9.0, H + 8.6), 0.5, frame)
    common.beam((0, -2.0, H + 9.0), (0, 9.0, H + 8.7), 0.12, frame)
    common.beam((0, -2.0, H + 9.0), (0, -6.0, H + 8.7), 0.12, frame)
    trucks.from_mesh(_bm_to_mesh(common.box((1.2, 2.0, 1.4), (0, -5.0, H + 8.0))))    # counterweight
    common.beam((0, 8.5, H + 8.5), (0, 8.5, H + 3.0), 0.04, frame)                     # hook line
    # a stair zigzagging up the left tower's outside
    for i in range(10):
        z0, z1 = H * i / 10, H * (i + 1) / 10
        y0, y1 = (-4.0, 4.0) if i % 2 == 0 else (4.0, -4.0)
        common.beam((-7.0, y0, z0), (-7.0, y1, z1), 0.14, frame)
    # the trucks on the rails, and the portal beam that carries the towers
    for x in (-RAIL_GAUGE / 2, RAIL_GAUGE / 2):
        for y in (-3.6, 3.6):
            trucks.from_mesh(_bm_to_mesh(common.box((1.0, 2.6, 1.0), (x, y, 0.55))))
        common.beam((x, -4.5, 1.1), (x, 4.5, 1.1), 0.5, frame)
    for bm, mat, part in ((frame, m["gantry"], "frame"), (decks, m["grating"], "decks"),
                          (panels, m["panel"], "panels"), (glass, m["glass"], "glass"),
                          (trucks, m["steel"], "trucks"), (sash, m["sash"], "sash")):
        common.mesh_object(f"{name}-{part}", bm, col, mat, root)
    return root


def blockhouse(col, m, at, facing):
    """The blockhouse: thick concrete walls leaning in, a heavy roof, banked with sand on three
    sides; the blast door, periscopes and an antenna mast on the roof."""
    root = common.empty("pad-blockhouse", col)
    _place(root, at, facing)
    body = common.box((26.0, 18.0, 6.0), (0, 0, 3.0))
    for v in body.verts:
        if v.co.z > 3:
            v.co.x *= 0.85
            v.co.y *= 0.78
    common.mesh_object("pad-blockhouse-body", body, col, m["grey"], root)
    roof = common.box((23.0, 14.6, 0.8), (0, 0, 6.3))
    common.mesh_object("pad-blockhouse-roof", roof, col, m["grey"], root)
    berm = bmesh.new()
    for x, y, w, d in ((0, -11.5, 34, 7), (-16.5, 0, 7, 26), (16.5, 0, 7, 26)):
        b = common.box((w, d, 4.5), (x, y, 2.25))
        for v in b.verts:
            if v.co.z > 2:
                # slope away from the walls
                v.co.x = v.co.x * 0.55 + x * 0.45
                v.co.y = v.co.y * 0.55 + y * 0.45
        berm.from_mesh(_bm_to_mesh(b))
    common.mesh_object("pad-blockhouse-berm", berm, col, m["sand"], root, smooth_angle=30)
    door = common.box((3.2, 0.6, 3.0), (6.0, 9.3, 1.5))
    common.mesh_object("pad-blockhouse-door", door, col, m["steel"], root)
    gear = bmesh.new()
    for x in (-5.0, -1.0):
        common.beam((x, 2.0, 6.7), (x, 2.0, 8.2), 0.35, gear)
        common.beam((x, 2.0, 8.2), (x, 2.6, 8.2), 0.45, gear)
    common.beam((8.0, -4.0, 6.7), (8.0, -4.0, 16.0), 0.18, gear)
    for zz in (13.0, 14.5, 15.8):
        common.beam((6.8, -4.0, zz), (9.2, -4.0, zz), 0.06, gear)
    common.mesh_object("pad-blockhouse-gear", gear, col, m["steel"], root)
    return root


def cableway(col, m, start, end, name):
    """A cable trench under a row of steel plates, from a pad to the blockhouse."""
    start, end = Vector(start), Vector(end)
    run = end - start
    length = run.length
    ux = run.normalized()
    bm = bmesh.new()
    n = int(length / 1.25)
    for i in range(n):
        c = start + ux * (i * 1.25 + 0.6)
        plate = common.box((1.2, 1.5, 0.05), (0, 0, 0))
        rot = Matrix.Rotation(math.atan2(ux.y, ux.x), 4, "Z")
        bmesh.ops.transform(plate, matrix=Matrix.Translation((c.x, c.y, 0.04)) @ rot, verts=plate.verts)
        bm.from_mesh(_bm_to_mesh(plate))
    common.mesh_object(name, bm, col, m["plates"])


def road(col, m, points, width, name):
    bm = bmesh.new()
    for a, b in zip(points, points[1:]):
        a, b = Vector(a), Vector(b)
        d = (b - a)
        seg = common.box((d.length + width * 0.5, width, 0.04), (0, 0, 0))
        rot = Matrix.Rotation(math.atan2(d.y, d.x), 4, "Z")
        mid = (a + b) / 2
        bmesh.ops.transform(seg, matrix=Matrix.Translation((mid.x, mid.y, 0.01)) @ rot, verts=seg.verts)
        bm.from_mesh(_bm_to_mesh(seg))
    common.mesh_object(name, bm, col, m["asphalt"])


def equipment(col, m):
    """Ground equipment round the hardstand: instrument vans, cable reels, an air-conditioning
    unit."""
    for i, (x, y, h) in enumerate(((26.0, 4.0, 1.75), (-27.0, 12.0, 0.4), (-14.0, 26.0, 2.6))):
        van = common.empty(f"pad-van{i}", col)
        _place(van, (x, y, 0), h)
        common.mesh_object(f"pad-van{i}-box", common.box((7.0, 2.4, 2.4), (0, 0, 2.0)), col, m["van"], van)
        chassis = bmesh.new()
        common.beam((-3.4, 0, 0.75), (4.6, 0, 0.6), 0.6, chassis)
        for wx in (-2.4, -1.4):
            for wy in (-1.0, 1.0):
                w = common.box((0.9, 0.3, 0.9), (wx, wy, 0.45))
                chassis.from_mesh(_bm_to_mesh(w))
        common.mesh_object(f"pad-van{i}-chassis", chassis, col, m["steel"], van)
    for i, (x, y) in enumerate(((7.5, -2.0), (8.0, 0.2), (-30.0, 58.0))):
        reel = common.lathe([(0.0, -0.55), (1.0, -0.55), (1.0, -0.45), (0.45, -0.45), (0.45, 0.45),
                             (1.0, 0.45), (1.0, 0.55), (0.0, 0.55)], 32)
        r = common.mesh_object(f"pad-reel{i}", reel, col, m["wood"], smooth_angle=40)
        r.rotation_euler = (math.pi / 2, 0, i * 0.7)
        r.location = (x, y, 1.0)


def distant_complexes(col, m):
    """Other launch complexes along the Cape, far off: their gantries on the horizon."""
    rnd = random.Random(14)
    bm = bmesh.new()
    for a, dist, h in ((1.35, 1500, 46), (1.6, 1900, 52), (1.95, 1300, 40), (2.25, 2300, 58),
                       (0.95, 2100, 44), (2.6, 1700, 38)):
        x, y = dist * math.cos(a), dist * math.sin(a)
        lattice_tower(9.0, 7.0, h, 8, 0.6, bm, origin=(x, y))
        bm.from_mesh(_bm_to_mesh(common.box((9.6, 7.6, 3.0), (x, y, h + 1.5))))
    common.mesh_object("pad-distant", bm, col, m["gantry"])


def build(col):
    m = _materials()
    rails_from = -RAIL_DIR * 14.0
    rails_to = PAD_B + RAIL_DIR * 14.0

    ground = bmesh.new()
    bmesh.ops.create_grid(ground, x_segments=1, y_segments=1, size=1500)
    common.mesh_object("pad-ground", ground, col, m["ground"]).location.z = -0.02

    # the hardstand: round each pad and a strip along the rails between them
    apron = bmesh.new()
    bmesh.ops.create_circle(apron, cap_ends=True, segments=96, radius=30)
    b2 = bmesh.new()
    bmesh.ops.create_circle(b2, cap_ends=True, segments=96, radius=24)
    bmesh.ops.translate(b2, verts=b2.verts, vec=(PAD_B.x, PAD_B.y, 0.004))
    apron.from_mesh(_bm_to_mesh(b2))
    strip = common.box(((rails_to - rails_from).length, 24.0, 0.01), (0, 0, 0))
    mid = (rails_from + rails_to) / 2
    bmesh.ops.transform(strip, matrix=Matrix.Translation((mid.x, mid.y, 0.002))
                        @ Matrix.Rotation(math.atan2(RAIL_DIR.y, RAIL_DIR.x), 4, "Z"), verts=strip.verts)
    apron.from_mesh(_bm_to_mesh(strip))
    common.mesh_object("pad-apron", apron, col, m["concrete"])

    stand(col, m)
    stand(col, m, at=tuple(PAD_B), prefix="pad-b")
    mast(col, m, (5.5, 3.0), (0.0, 0.0))
    mast(col, m, (PAD_B.x + 5.5, PAD_B.y + 3.0), tuple(PAD_B), prefix="pad-b")

    # the rails, through both pads, and the gantry parked between them
    side = Vector((-RAIL_DIR.y, RAIL_DIR.x, 0))
    rails = bmesh.new()
    for off in (-RAIL_GAUGE / 2, RAIL_GAUGE / 2):
        a, b = rails_from + side * off, rails_to + side * off
        common.beam((a.x, a.y, 0.06), (b.x, b.y, 0.06), 0.22, rails)
    common.mesh_object("pad-rails", rails, col, m["rail"])
    park = RAIL_DIR * GANTRY_PARK
    gantry(col, m, (park.x, park.y, 0.0), math.atan2(-RAIL_DIR.y, -RAIL_DIR.x) - math.pi / 2)

    # the blockhouse, its cableways to both pads, the road
    blockhouse(col, m, tuple(BLOCKHOUSE), math.atan2(-BLOCKHOUSE.y, -BLOCKHOUSE.x) + math.pi / 2)
    front = BLOCKHOUSE - BLOCKHOUSE.normalized() * 12.0
    cableway(col, m, (4.5, 4.5, 0), front, "pad-cableway-a")
    cableway(col, m, (PAD_B.x + 4.5, PAD_B.y + 4.0, 0), front + Vector((-6, 2, 0)), "pad-cableway-b")
    road(col, m, [(400.0, -60.0, 0), (90.0, 60.0, 0), (front.x + 8, front.y - 6, 0), (24.0, 12.0, 0)],
         7.0, "pad-road")

    equipment(col, m)

    # floodlight poles round pad A (their lamps are the night scene's lights)
    lamps = []
    poles = bmesh.new()
    for k, a in enumerate((-0.4, 0.9, 2.75, 3.4)):
        x, y = 24 * math.cos(a), 24 * math.sin(a)
        common.beam((x, y, 0), (x, y, 14), 0.3, poles)
        common.beam((x - 1.4, y, 14), (x + 1.4, y, 14), 0.25, poles)
        for lx in (-1.1, -0.4, 0.4, 1.1):
            poles.from_mesh(_bm_to_mesh(common.box((0.45, 0.45, 0.45), (x + lx, y, 14.4))))
        lamps.append((x, y, 14.3))
    common.mesh_object("pad-poles", poles, col, m["steel"])

    distant_complexes(col, m)

    # scrub: a tree line on the horizon and low palmetto clumps on the flats, as flattened blobs
    rnd = random.Random(26)
    scrub = bmesh.new()
    for ring, count, (w0, w1), (h0, h1) in (((380, 900), 700, (12, 34), (4, 11)),
                                            ((70, 300), 450, (1.5, 5), (0.6, 1.8))):
        for _ in range(count):
            a = rnd.uniform(0, 2 * math.pi)
            dist = rnd.uniform(*ring)
            x, y = dist * math.cos(a), dist * math.sin(a)
            if (Vector((x, y, 0)) - BLOCKHOUSE).length < 25 or (Vector((x, y, 0)) - PAD_B).length < 30:
                continue
            blob = bmesh.new()
            bmesh.ops.create_icosphere(blob, subdivisions=2, radius=0.5)
            w, h = rnd.uniform(w0, w1), rnd.uniform(h0, h1)
            for v in blob.verts:
                v.co.x *= w * rnd.uniform(0.95, 1.05)
                v.co.y *= w * rnd.uniform(0.6, 1.0)
                v.co.z = (v.co.z + 0.1) * h
                v.co.x += x
                v.co.y += y
            scrub.from_mesh(_bm_to_mesh(blob))
    sm = _noise_mix("pad-scrub", (0.05, 0.07, 0.03), (0.14, 0.16, 0.08), 0.4, 0.9)
    common.mesh_object("pad-scrub", scrub, col, sm, smooth_angle=80)
    _cleanup()
    return STAND_TOP, lamps


def _bm_to_mesh(bm):
    me = bpy.data.meshes.new("tmp")
    bm.to_mesh(me)
    bm.free()
    _TMP.append(me)
    return me


_TMP = []


def _cleanup():
    while _TMP:
        bpy.data.meshes.remove(_TMP.pop())


TRAILER_AT = (15.0, -14.0)    # the LOX trailer, at the apron's edge on the camera's side


def lox_service(col, plug):
    """The oxygen supply: a road trailer with its insulated tank, and the fill hose across the pad
    to the coupling at the rocket's tail (`plug`, world). The coupling is the pad's, so it stays
    behind when the rocket lifts off (the tail plug pulls out of it). Returns the coupling's object
    (a leak sprays from it)."""
    import math as m
    from mathutils import Vector
    alu = common.material("pad-alu", (0.72, 0.72, 0.70), roughness=0.35, metallic=0.85)
    rubber = common.material("pad-hose", (0.03, 0.03, 0.03), roughness=0.6)
    tyre = common.material("pad-tyre", (0.02, 0.02, 0.02), roughness=0.8)
    paint = common.material("pad-trailer", (0.78, 0.76, 0.70), roughness=0.5)
    tx, ty = TRAILER_AT
    heading = m.atan2(-ty, -tx)                 # nose towards the pad
    trailer = common.empty("pad-lox-trailer", col)
    trailer.location = (tx, ty, 0)
    trailer.rotation_euler.z = heading
    # the tank: a long insulated cylinder with domed ends, on a chassis with two axles and a tow bar
    tank = common.lathe([(0.0, -4.4), (0.6, -4.3), (1.05, -3.9), (1.1, -3.6), (1.1, 3.6), (1.05, 3.9),
                         (0.6, 4.3), (0.0, 4.4)], 48)
    t = common.mesh_object("pad-lox-tank", tank, col, alu, trailer, smooth_angle=40)
    t.rotation_euler = (0, m.pi / 2, 0)
    t.location = (0, 0, 2.05)
    chassis = bmesh.new()
    for y in (-0.55, 0.55):
        common.beam((-4.6, y, 0.85), (4.2, y, 0.85), 0.22, chassis)
    for x in (-3.0, 0.0, 3.0):
        common.beam((x, -0.75, 0.85), (x, 0.75, 0.85), 0.16, chassis)
        common.beam((x, 0.0, 0.95), (x, 0.0, 1.1), 0.5, chassis)
    common.beam((4.2, 0, 0.85), (6.2, 0, 0.7), 0.14, chassis)     # tow bar
    common.mesh_object("pad-lox-chassis", chassis, col, paint, trailer)
    for x in (-3.4, -2.2):
        for y in (-0.95, 0.95):
            w = common.lathe([(0.0, -0.15), (0.48, -0.15), (0.48, 0.15), (0.0, 0.15)], 24)
            wo = common.mesh_object(f"pad-lox-wheel{x}{y}", w, col, tyre, trailer)
            wo.rotation_euler = (m.pi / 2, 0, 0)
            wo.location = (x, y, 0.48)
    # valves and the outlet at the rear, piping up the end
    valves = bmesh.new()
    common.beam((-4.4, 0, 2.05), (-5.0, 0, 2.05), 0.2, valves)
    common.beam((-5.0, 0, 2.05), (-5.0, 0, 0.6), 0.14, valves)
    common.beam((-5.0, 0, 1.2), (-5.0, 0.35, 1.2), 0.3, valves)
    common.mesh_object("pad-lox-valves", valves, col, alu, trailer)
    bpy.context.view_layer.update()
    outlet = trailer.matrix_world @ Vector((-5.0, 0, 0.6))

    # the hose: down from the outlet, across the apron, onto the stand, up to the coupling
    plug = Vector(plug)
    stand = Vector((plug.x * 2.6, plug.y * 2.6, 0.25))
    pts = [outlet, outlet.lerp(stand, 0.08) + Vector((0, 0, -0.45)), outlet.lerp(stand, 0.5),
           stand, Vector((plug.x * 1.6, plug.y * 1.6, STAND_TOP - 0.15)), plug]
    pts[2].z = 0.12
    curve = bpy.data.curves.new("pad-lox-hose", "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = 0.085
    curve.bevel_resolution = 4
    spline = curve.splines.new("BEZIER")
    spline.bezier_points.add(len(pts) - 1)
    for bp, p in zip(spline.bezier_points, pts):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    curve.materials.append(rubber)
    hose = bpy.data.objects.new("pad-lox-hose", curve)
    col.objects.link(hose)
    # the coupling the tail plug sits in
    cup = common.lathe([(0.0, -0.25), (0.16, -0.25), (0.16, 0.2), (0.12, 0.25), (0.0, 0.25)], 24)
    coupling = common.mesh_object("pad-lox-coupling", cup, col, alu, smooth_angle=50)
    coupling.location = plug
    return coupling


if __name__ == "__main__":
    build(common.collection("pad"))
