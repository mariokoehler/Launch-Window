"""The Moon's surface close up, for the clips that come down to it (Ranger's impact, Surveyor's and the
Lunas' landings, Lunokhod, Apollo): a round patch of ground, finest at its centre (the impact or
landing point) and coarser outward, so one mesh serves from tens of kilometres up to a few metres.

Craters follow the Moon's size distribution (many small, few large: the number bigger than D goes
as 1/D^2), each a bowl a fifth as deep as it is wide with a raised rim that falls away outside
(fresh craters' shape; older ones shallower and softer, chosen at random); the small ones are
placed only near the centre, where they can be seen. Rolling relief under them, the Moon's
curvature over the whole patch. Regolith: grey, matt, a little lighter and darker in patches, the
fresh craters' rims lighter (Wikipedia's Lunar regolith, Impact crater; the Apollo and Ranger
photographs for the look). Shapes plausible, not a real site.

`build(col, radius=60e3, seed=1)` returns the ground object, its centre at the origin, +Z up.
`height(x, y)` is the surface's height there (for setting things down on it).
"""
import math
import os
import random

import bmesh
import bpy
import numpy as np
from mathutils import Vector

import common

R_MOON = 1.7374e6
_STATE = {}


def _grid(radius, rings, segments, inner):
    """A polar grid: `rings` rings spaced geometrically from `inner` to `radius`, plus the centre."""
    rs = inner * (radius / inner) ** (np.arange(rings) / (rings - 1))
    a = np.arange(segments) * (2 * np.pi / segments)
    xs = (rs[:, None] * np.cos(a)[None, :]).ravel()
    ys = (rs[:, None] * np.sin(a)[None, :]).ravel()
    return np.concatenate([[0.0], xs]), np.concatenate([[0.0], ys]), rs


def _craters(radius, seed, smallest=2.0, largest=4000.0):
    """(x, y, diameter, depth factor, rim factor) for every crater: in levels of halving size, each
    level's craters inside a disc shrinking with them (a crater D wide only within 150 D of the
    centre: farther off it spans under a pixel from the cameras' heights there), about an eighth of
    each level's disc covered."""
    rnd = random.Random(seed)
    out = []
    d = min(radius / 8.0, largest)
    while d >= smallest:
        reach = min(radius, 150.0 * d)
        n = int(4 * 0.08 * (reach / d) ** 2) + 4
        for _ in range(n):
            r = reach * math.sqrt(rnd.random())
            a = rnd.uniform(0, 2 * math.pi)
            size = d * rnd.uniform(1.0, 2.0)
            fresh = rnd.random()
            out.append((r * math.cos(a), r * math.sin(a), size, 0.1 + 0.1 * fresh, 0.02 + 0.03 * fresh))
        d *= 0.5
    return out


def _relief(x, y, radius, seed, amp=0.002):
    h = np.zeros_like(x)
    rnd = np.random.default_rng(seed)
    for k in range(6):                       # rolling relief: a few broad waves, small against the craters
        kx, ky = rnd.normal(size=2) * (2 * np.pi / (radius * rnd.uniform(0.05, 0.4)))
        ph = rnd.uniform(0, 2 * np.pi)
        h += radius * amp * rnd.uniform(0.3, 1.0) * np.sin(kx * x + ky * y + ph)
    return h - (x * x + y * y) / (2 * R_MOON)       # the curvature: the ground falls away from the centre


def _crater(dx, dy, size, depth, rim):
    rr = size / 2.0
    q = np.sqrt(dx * dx + dy * dy) / rr
    # outside, the rim's ejecta falls away as 1/r^3, eased to nothing at 2.5 radii (a cut there left a
    # cliff tens of metres high round the big ones)
    edge = 2.5 ** -3.0
    out = size * rim * (np.clip(q, 1.0, 2.5) ** -3.0 - edge) / (1.0 - edge)
    return np.where(q < 1.0, size * depth * (q * q - 1.0) + size * rim, out)


def _heights(x, y, craters, radius, seed, amp=0.002):
    """The ground's heights at the points (x, y): relief, curvature and every crater, each crater
    touching only the points a KD-tree finds within its reach."""
    from mathutils import kdtree
    h = _relief(x, y, radius, seed, amp)
    kd = kdtree.KDTree(len(x))
    for i, (a, b) in enumerate(zip(x, y)):
        kd.insert((float(a), float(b), 0.0), i)
    kd.balance()
    for cx, cy, size, depth, rim in craters:
        idx = np.fromiter((i for _, i, _ in kd.find_range((cx, cy, 0.0), size * 1.25)), dtype=np.int64)
        if idx.size:
            h[idx] += _crater(x[idx] - cx, y[idx] - cy, size, depth, rim)
    return h


def material(name="regolith"):
    """Regolith (2026-11-30, more texture): grey and matt, lighter and darker at three scales (broad patches, metre-sized
    blotches, a speckle of grains); its relief in the bump at three scales too (a gentle undulation, the lumpy soil, the fine
    grain) and pocked with tiny craters (a Voronoi's cells, rimmed), so the ground keeps its texture down to the boots."""
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    coords = nt.nodes.new("ShaderNodeTexCoord").outputs["Object"]

    def noise(scale, detail=6.0, rough=0.55):
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = detail
        n.inputs["Roughness"].default_value = rough
        nt.links.new(coords, n.inputs["Vector"])
        return n.outputs["Fac"]

    def op(a, b, kind="ADD"):
        m = nt.nodes.new("ShaderNodeMath")
        m.operation = kind
        for i, v in enumerate((a, b)):
            if isinstance(v, float):
                m.inputs[i].default_value = v
            else:
                nt.links.new(v, m.inputs[i])
        return m.outputs[0]

    broad = nt.nodes.new("ShaderNodeValToRGB")          # the colour: broad patches and metre blotches
    broad.color_ramp.elements[0].position = 0.35
    broad.color_ramp.elements[0].color = (0.1, 0.095, 0.09, 1)
    broad.color_ramp.elements[1].position = 0.7
    broad.color_ramp.elements[1].color = (0.19, 0.18, 0.17, 1)
    shade = op(op(noise(0.0004, 10.0), 0.6, "MULTIPLY"), op(noise(0.25, 4.0), 0.4, "MULTIPLY"))
    nt.links.new(shade, broad.inputs["Fac"])
    grains = nt.nodes.new("ShaderNodeValToRGB")         # a speckle of lighter grains
    grains.color_ramp.elements[0].position = 0.62
    grains.color_ramp.elements[0].color = (1.0, 1.0, 1.0, 1)
    grains.color_ramp.elements[1].position = 0.72
    grains.color_ramp.elements[1].color = (1.35, 1.35, 1.35, 1)
    nt.links.new(noise(18.0, 2.0), grains.inputs["Fac"])
    col = nt.nodes.new("ShaderNodeMix")
    col.data_type = "RGBA"
    col.blend_type = "MULTIPLY"
    col.inputs["Factor"].default_value = 1.0
    nt.links.new(broad.outputs["Color"], col.inputs[6])
    nt.links.new(grains.outputs["Color"], col.inputs[7])
    nt.links.new(col.outputs[2], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 1.0
    bsdf.inputs["Specular IOR Level"].default_value = 0.15
    vor = nt.nodes.new("ShaderNodeTexVoronoi")          # tiny craters: a bowl in each cell, rimmed
    vor.inputs["Scale"].default_value = 1.6
    vor.inputs["Randomness"].default_value = 1.0
    nt.links.new(coords, vor.inputs["Vector"])
    pit = nt.nodes.new("ShaderNodeMapRange")
    pit.inputs["From Min"].default_value = 0.0
    pit.inputs["From Max"].default_value = 0.35
    pit.inputs["To Min"].default_value = -0.6
    pit.inputs["To Max"].default_value = 0.0
    pit.clamp = True
    nt.links.new(vor.outputs["Distance"], pit.inputs["Value"])
    height = op(op(op(noise(0.08, 3.0), 2.0, "MULTIPLY"), op(noise(1.1, 6.0, 0.6), 0.9, "MULTIPLY")),
                op(op(noise(9.0, 8.0, 0.7), 0.35, "MULTIPLY"), op(pit.outputs["Result"], 0.7, "MULTIPLY")))
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.8
    bump.inputs["Distance"].default_value = 0.08
    nt.links.new(height, bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    mat.diffuse_color = (0.15, 0.145, 0.14, 1)
    return mat


def rocks(col, mat, seed, centre_radius=70.0, count=900, boulders=10, name="lunar-rocks"):
    """Stones round the centre: many pebbles and stones (5 to 40 cm, mostly small), a few boulders (0.8 to 2 m) farther
    out, each a lumpy flattened icosphere a little sunk into the regolith (height()); one mesh."""
    rnd = random.Random(seed + 77)
    bm = bmesh.new()

    def one(x, y, size):
        b = bmesh.new()
        bmesh.ops.create_icosphere(b, subdivisions=2, radius=1.0)
        ax, ay, az = rnd.uniform(0.7, 1.3), rnd.uniform(0.7, 1.3), rnd.uniform(0.45, 0.8)
        lumps = [(Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized(), rnd.uniform(-0.18, 0.18))
                 for _ in range(5)]
        yaw = rnd.uniform(0, 2 * math.pi)
        z0 = height(x, y)
        for v in b.verts:
            d = v.co.normalized()
            k = 1.0 + sum(w * max(0.0, d.dot(u)) for u, w in lumps)
            c = Vector((v.co.x * ax, v.co.y * ay, v.co.z * az)) * k * size * 0.5
            c = Vector((c.x * math.cos(yaw) - c.y * math.sin(yaw), c.x * math.sin(yaw) + c.y * math.cos(yaw), c.z))
            v.co = c + Vector((x, y, z0 - size * 0.12))
        tmp = bpy.data.meshes.new("rock-tmp")
        b.to_mesh(tmp)
        b.free()
        bm.from_mesh(tmp)
        bpy.data.meshes.remove(tmp)

    def clear(x, y, size):                               # nothing under a lander's pads (the centre) or in a rover's way
        return math.hypot(x, y) < 6.0 + size or (-16.0 < x < 45.0 and abs(y) < 3.0 + size)

    placed = 0
    while placed < count:
        r = centre_radius * math.sqrt(rnd.random())
        a = rnd.uniform(0, 2 * math.pi)
        x, y, size = r * math.cos(a), r * math.sin(a), 0.08 + 0.55 * rnd.random() ** 3
        if clear(x, y, size):
            continue
        one(x, y, size)
        placed += 1
    for _ in range(boulders):
        r = rnd.uniform(12.0, centre_radius * 1.5)
        a = rnd.uniform(0, 2 * math.pi)
        x, y = r * math.cos(a), r * math.sin(a)
        if not clear(x, y, 2.0):
            one(x, y, rnd.uniform(0.7, 1.8))
    return common.mesh_object(name, bm, col, mat, smooth_angle=50)


def rock_material(name="lunar-rock"):
    m = common.material(name, (0.17, 0.165, 0.16), roughness=0.95)
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 12.0
    n.inputs["Detail"].default_value = 8.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.6
    nt.links.new(n.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def build(col, radius=60e3, seed=1, segments=480, inner=0.6, name="lunar-ground", relief=0.002, stones=True, largest=4000.0,
          site=None):
    """`relief`: the rolling ground's height, as a share of the radius (a landing site wants it low); `stones`: rocks() round
    the centre (where a camera comes down to the surface); `largest`: the biggest craters' size (a mare landing site wants
    them small: Apollo's sites were chosen flat). `site`: a landing site's key (lunar_scan.SITES): BlenderKit's terrain there
    instead of this mesh (2026-12-01: its craters cut away under the landers' pads), unless LW_NO_MOON_SCAN."""
    if site and not os.environ.get("LW_NO_MOON_SCAN"):
        import lunar_scan
        obj = lunar_scan.build(col, site, name)
        _STATE.clear()
        _STATE.update(scan=True)
        if stones:
            rocks(col, rock_material(), seed)
        return obj
    rings = int(math.ceil(math.log(radius / inner) / math.log(1 + 2 * math.pi / segments))) + 1   # square cells
    x, y, rs = _grid(radius, rings, segments, inner)
    craters = _craters(radius, seed, smallest=1.0, largest=largest)
    h = _heights(x, y, craters, radius, seed, relief)
    bm = bmesh.new()
    verts = [bm.verts.new((float(a), float(b), float(c))) for a, b, c in zip(x, y, h)]
    bm.verts.ensure_lookup_table()
    centre = verts[0]
    for j in range(segments):
        bm.faces.new((centre, verts[1 + j], verts[1 + (j + 1) % segments]))
    for i in range(rings - 1):
        base0, base1 = 1 + i * segments, 1 + (i + 1) * segments
        for j in range(segments):
            j1 = (j + 1) % segments
            bm.faces.new((verts[base0 + j], verts[base1 + j], verts[base1 + j1], verts[base0 + j1]))
    obj = common.mesh_object(name, bm, col, material(), smooth_angle=80)
    _STATE.clear()
    _STATE.update(craters=craters, radius=radius, seed=seed, amp=relief)
    if stones:
        rocks(col, rock_material(), seed)
    return obj


def height(px, py):
    """The ground's height at (px, py) (the last `build`'s)."""
    st = _STATE
    if st.get("scan"):                                  # (a landing site's: lunar_scan.py)
        import lunar_scan
        return lunar_scan.height(px, py)
    h = float(_relief(np.array([px], float), np.array([py], float), st["radius"], st["seed"], st["amp"])[0])
    for cx, cy, size, depth, rim in st["craters"]:
        if abs(px - cx) < size * 1.25 and abs(py - cy) < size * 1.25:
            h += float(_crater(np.array([px - cx]), np.array([py - cy]), size, depth, rim)[0])
    return h


if __name__ == "__main__":
    build(common.collection("lunar-ground"))
