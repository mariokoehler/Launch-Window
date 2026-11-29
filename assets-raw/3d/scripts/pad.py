"""A 1950s Cape Canaveral pad, loosely LC-26A (Explorer 1's): a concrete apron with a launch stand
and flame deflector, a cable mast, the service gantry rolled back on its rails, the blockhouse,
floodlight poles, and flat scrubland to the horizon.

Not a survey of LC-26: proportions are plausible, details simplified so the rocket reads first.
`build(col)` returns the stand's top height (where the rocket's base sits) and the floodlights'
positions (for a night scene).
"""
import math

import bmesh
import bpy

import common

STAND_TOP = 1.6          # metres: the launch stand's ring, where the tail sits
GANTRY_AT = (-12.0, 66.0)  # rolled back along its rails, behind and to the left


def _materials():
    concrete = _concrete()
    ground = _ground()
    steel = common.material("pad-steel", (0.16, 0.16, 0.16), roughness=0.55, metallic=0.7)
    gantry = common.material("pad-gantry", (0.42, 0.14, 0.08), roughness=0.6, metallic=0.3)
    grey = common.material("pad-grey", (0.5, 0.5, 0.48), roughness=0.7)
    rail = common.material("pad-rail", (0.3, 0.28, 0.26), roughness=0.4, metallic=0.9)
    return dict(concrete=concrete, ground=ground, steel=steel, gantry=gantry, grey=grey, rail=rail)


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
        # Burn marks round the deflector: darker towards the centre, broken up by noise.
        dist = nt.nodes.new("ShaderNodeVectorMath")
        dist.operation = "LENGTH"
        nt.links.new(coords.outputs["Object"], dist.inputs[0])
        fall = nt.nodes.new("ShaderNodeMapRange")
        fall.inputs["From Min"].default_value = stains[0]
        fall.inputs["From Max"].default_value = stains[1]
        fall.inputs["To Min"].default_value = 0.85
        fall.inputs["To Max"].default_value = 0.0
        nt.links.new(dist.outputs["Value"], fall.inputs["Value"])
        mul = nt.nodes.new("ShaderNodeMath")
        mul.operation = "MULTIPLY"
        nt.links.new(fall.outputs[0], mul.inputs[0])
        nt.links.new(noise.outputs["Fac"], mul.inputs[1])
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        nt.links.new(mul.outputs[0], mix.inputs["Factor"])
        nt.links.new(color, mix.inputs[6])
        mix.inputs[7].default_value = (0.05, 0.045, 0.04, 1)
        color = mix.outputs[2]
    nt.links.new(color, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = roughness
    mat.diffuse_color = (*a, 1)
    return mat


def _concrete():
    return _noise_mix("pad-concrete", (0.26, 0.245, 0.22), (0.38, 0.36, 0.32), 0.6, 0.85,
                      stains=(2.0, 14.0))


def _ground():
    return _noise_mix("pad-ground", (0.07, 0.09, 0.04), (0.30, 0.27, 0.17), 0.12, 0.95,
                      detail=12.0)


def lattice_tower(width, depth, height, bays, w, bm=None):
    """Four corner posts, a ring of girts at each bay, an X brace on each face of each bay."""
    bm = bm or bmesh.new()
    hx, hy = width / 2, depth / 2
    corners = [(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)]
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


def build(col):
    m = _materials()

    ground = bmesh.new()
    bmesh.ops.create_grid(ground, x_segments=1, y_segments=1, size=1500)
    common.mesh_object("pad-ground", ground, col, m["ground"]).location.z = -0.02
    apron = bmesh.new()
    bmesh.ops.create_circle(apron, cap_ends=True, segments=96, radius=30)
    bmesh.ops.translate(apron, verts=apron.verts, vec=(0, 0, 0.0))
    common.mesh_object("pad-apron", apron, col, m["concrete"])
    # A raised slab under the stand.
    common.mesh_object("pad-slab", common.box((9, 9, 0.3), (0, 0, 0.15)), col, m["concrete"])

    # The launch stand: a ring on four legs between the fins, a flame deflector below.
    stand = bmesh.new()
    ring = [(0.0, STAND_TOP - 0.25), (1.7, STAND_TOP - 0.25), (1.7, STAND_TOP),
            (1.15, STAND_TOP), (1.15, STAND_TOP - 0.25)]
    ringbm = common.lathe([(1.15, STAND_TOP - 0.25), (1.75, STAND_TOP - 0.25),
                           (1.75, STAND_TOP), (1.15, STAND_TOP), (1.15, STAND_TOP - 0.25)], 64)
    common.mesh_object("pad-stand-ring", ringbm, col, m["steel"])
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        x, y = 1.45 * math.cos(a), 1.45 * math.sin(a)
        X, Y = 2.4 * math.cos(a), 2.4 * math.sin(a)
        common.beam((X, Y, 0.3), (x, y, STAND_TOP - 0.25), 0.22, stand)
        common.beam((X, Y, 0.3), (X, Y, 0.6), 0.5, stand)
    common.mesh_object("pad-stand", stand, col, m["steel"])
    deflector = common.prism([(-1.4, 0.3), (0, 1.1), (1.4, 0.3)], 2.2)
    d = common.mesh_object("pad-deflector", deflector, col, m["steel"])
    d.rotation_euler.z = math.pi / 2

    # The cable mast beside the rocket, its boom reaching the instrument section.
    mast_at = (5.5, 3.0)
    mast = lattice_tower(1.2, 1.2, 17.0, 8, 0.08)
    common.beam((0, 0, 15.0), (-4.2, -2.3, 15.0), 0.18, mast)
    common.beam((0, 0, 16.5), (-4.2, -2.3, 15.0), 0.08, mast)
    mo = common.mesh_object("pad-mast", mast, col, m["steel"])
    mo.location = (*mast_at, 0.3)

    # The service gantry, rolled back on its rails.
    gx, gy = GANTRY_AT
    gantry = lattice_tower(10.0, 8.0, 32.0, 16, 0.2)
    inner = lattice_tower(6.0, 8.0, 32.0, 16, 0.12)
    gantry.from_mesh(_bm_to_mesh(inner))
    for i in range(2, 16, 3):           # work platforms, decked
        zz = 2.0 * i
        common.beam((-5.0, 0, zz), (5.0, 0, zz), 0.0, gantry)
        gantry_deck = common.box((10.6, 8.6, 0.25), (0, 0, zz))
        gantry.from_mesh(_bm_to_mesh(gantry_deck))
    # The machinery house on top and the trucks it rolls on.
    gantry.from_mesh(_bm_to_mesh(common.box((10.4, 8.4, 3.2), (0, 0, 33.6))))
    for x in (-4.0, 4.0):
        gantry.from_mesh(_bm_to_mesh(common.box((1.4, 9.4, 1.2), (x, 0, 0.1))))
    go = common.mesh_object("pad-gantry", gantry, col, m["gantry"])
    go.location = (gx, gy, 0.5)
    go.rotation_euler.z = math.atan2(gy, gx) + math.pi / 2
    rails = bmesh.new()
    for off in (-4.0, 4.0):
        nx, ny = -gy / math.hypot(gx, gy), gx / math.hypot(gx, gy)
        common.beam((nx * off, ny * off, 0.05), (gx * 1.4 + nx * off, gy * 1.4 + ny * off, 0.05),
                    0.25, rails)
    common.mesh_object("pad-rails", rails, col, m["rail"])

    # The blockhouse: a low concrete dome some way off.
    dome = common.lathe([(14.0, 0.0), (13.5, 2.0), (11.0, 4.5), (7.0, 6.2), (0.0, 6.8)], 64)
    do = common.mesh_object("pad-blockhouse", dome, col, m["grey"], smooth_angle=50)
    do.location = (95.0, 20.0, 0.0)

    # Floodlight poles round the apron (their lamps are the night scene's lights).
    lamps = []
    poles = bmesh.new()
    for k, a in enumerate((-0.4, 0.9, 2.75, 3.4)):
        x, y = 24 * math.cos(a), 24 * math.sin(a)
        common.beam((x, y, 0), (x, y, 14), 0.3, poles)
        common.beam((x - 1.2, y, 14), (x + 1.2, y, 14), 0.25, poles)
        lamps.append((x, y, 14.3))
    common.mesh_object("pad-poles", poles, col, m["steel"])

    # Scrub: a tree line on the horizon and low palmetto clumps on the flats, as flattened blobs.
    import random
    rnd = random.Random(26)
    scrub = bmesh.new()
    for ring, count, (w0, w1), (h0, h1) in (((380, 900), 700, (12, 34), (4, 11)),
                                            ((70, 300), 450, (1.5, 5), (0.6, 1.8))):
        for _ in range(count):
            a = rnd.uniform(0, 2 * math.pi)
            dist = rnd.uniform(*ring)
            blob = bmesh.new()
            bmesh.ops.create_icosphere(blob, subdivisions=2, radius=0.5)
            w, h = rnd.uniform(w0, w1), rnd.uniform(h0, h1)
            for v in blob.verts:
                v.co.x *= w * rnd.uniform(0.95, 1.05)
                v.co.y *= w * rnd.uniform(0.6, 1.0)
                v.co.z = (v.co.z + 0.1) * h
                v.co.x += dist * math.cos(a)
                v.co.y += dist * math.sin(a)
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


if __name__ == "__main__":
    build(common.collection("pad"))
