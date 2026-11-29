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
import random

import bmesh
import bpy
import numpy as np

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


def _craters(radius, seed, smallest=2.0):
    """(x, y, diameter, depth factor, rim factor) for every crater: in levels of halving size, each
    level's craters inside a disc shrinking with them (a crater D wide only within 150 D of the
    centre: farther off it spans under a pixel from the cameras' heights there), about an eighth of
    each level's disc covered."""
    rnd = random.Random(seed)
    out = []
    d = min(radius / 8.0, 4000.0)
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
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    coords = nt.nodes.new("ShaderNodeTexCoord")
    big = nt.nodes.new("ShaderNodeTexNoise")
    big.inputs["Scale"].default_value = 0.0004
    big.inputs["Detail"].default_value = 10.0
    nt.links.new(coords.outputs["Object"], big.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[0].color = (0.11, 0.105, 0.1, 1)
    ramp.color_ramp.elements[1].position = 0.7
    ramp.color_ramp.elements[1].color = (0.2, 0.19, 0.18, 1)
    nt.links.new(big.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 1.0
    bsdf.inputs["Specular IOR Level"].default_value = 0.2
    # fine grain in the normal: the surface's texture below the mesh's cells
    grain = nt.nodes.new("ShaderNodeTexNoise")
    grain.inputs["Scale"].default_value = 0.6
    grain.inputs["Detail"].default_value = 8.0
    nt.links.new(coords.outputs["Object"], grain.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.35
    nt.links.new(grain.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    mat.diffuse_color = (0.15, 0.145, 0.14, 1)
    return mat


def build(col, radius=60e3, seed=1, segments=480, inner=0.6, name="lunar-ground", relief=0.002):
    """`relief`: the rolling ground's height, as a share of the radius (a landing site wants it low)."""
    rings = int(math.ceil(math.log(radius / inner) / math.log(1 + 2 * math.pi / segments))) + 1   # square cells
    x, y, rs = _grid(radius, rings, segments, inner)
    craters = _craters(radius, seed)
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
    _STATE.update(craters=craters, radius=radius, seed=seed, amp=relief)
    return obj


def height(px, py):
    """The ground's height at (px, py) (the last `build`'s)."""
    st = _STATE
    h = float(_relief(np.array([px], float), np.array([py], float), st["radius"], st["seed"], st["amp"])[0])
    for cx, cy, size, depth, rim in st["craters"]:
        if abs(px - cx) < size * 1.25 and abs(py - cy) < size * 1.25:
            h += float(_crater(np.array([px - cx]), np.array([py - cy]), size, depth, rim)[0])
    return h


if __name__ == "__main__":
    build(common.collection("lunar-ground"))
