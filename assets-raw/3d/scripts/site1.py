"""Site 1 at Tyuratam (Baikonur), 1957: the R-7's pad, for every clip of the R-7 family on the ground.

From the accounts (russianspaceweb.com's Site 1 and R-7 pages; GlobalSecurity's R-7 page): a
ferroconcrete platform over a huge flame pit dug into the steppe (about 45 m deep, one secondary
source); the rocket hangs in an opening in the platform, held by **four support trusses** at
load points near the tops of its strap-ons; at lift-off they swing back on counterweights (the
"tulip"). Two service masts beside the rocket (cables and fuelling) are lowered before launch. The
rocket arrives lying down on a rail transporter-erector from the assembly building and is raised
onto the pad. Flat steppe to the horizon. The rest is plausible rather than surveyed (proportions
right, details simplified so the rocket reads first).

The rocket's axis is at the origin; the platform's top is z = 0; the pit runs off along +X.
`build(col)` returns the rocket root's height (its exits sit below the platform, in the opening).
Names the clips rely on: `s1-truss<k>` (pivots at the hinge: `swing_trusses`), `s1-mast<k>`
(`lower_masts`), and Bullet's colliders `s1-ground`, `s1-deck`, `s1-pit`.
"""
import math
import random

import bmesh
import bpy
from mathutils import Matrix, Vector

import common
import craft_models
import pad

MODEL = craft_models.BAIKONUR_ON     # the user's model of the pad (baikonur.py) in place of ours: `build` and the moving
                                     # parts below hand over to it (site81 and others still use the builders here)
CLIP_END = __import__("baikonur").CLIP_END if MODEL else 6000.0   # the cameras' reach (the user's steppe to 31 km)

ROOT_Z = -2.4            # the rocket's exits below the platform
OPENING = 6.2            # half the opening's width
TRUSS_HINGE = 6.9        # the trusses' hinges, out from the axis
TRUSS_TOP = (2.5, 13.1)  # where a truss holds its strap-on: radius, height
PIT = dict(x0=-7.0, x1=150.0, half=24.0, depth=38.0)
MAST_AT = 10.5
MAST_H = 26.0


def _materials():
    return dict(
        deck=pad._noise_mix("s1-deck", (0.16, 0.158, 0.15), (0.23, 0.225, 0.21), 0.6, 0.9),
        steppe=_steppe(),
        earth=pad._noise_mix("s1-earth", (0.3, 0.25, 0.18), (0.42, 0.36, 0.26), 0.08, 0.95, detail=8.0),
        pitwall=pad._noise_mix("s1-pitwall", (0.2, 0.19, 0.18), (0.29, 0.28, 0.26), 0.25, 0.9),
        steel=common.material("s1-steel", (0.36, 0.39, 0.37), roughness=0.5, metallic=0.55),
        dark=common.material("s1-dark", (0.12, 0.12, 0.12), roughness=0.6, metallic=0.4),
        rail=common.material("s1-rail", (0.3, 0.28, 0.26), roughness=0.4, metallic=0.9),
        wood=common.material("s1-sleeper", (0.22, 0.17, 0.12), roughness=0.85),
        building=pad._noise_mix("s1-building", (0.55, 0.53, 0.48), (0.66, 0.64, 0.58), 0.4, 0.85),
        roof=common.material("s1-roof", (0.24, 0.24, 0.23), roughness=0.7),
    )


def _steppe():
    """Dry steppe: dusty ochre ground, patches of pale dead grass and darker scrub at two scales."""
    mat = pad._noise_mix("s1-steppe", (0.2, 0.17, 0.11), (0.3, 0.26, 0.17), 0.012, 0.95, detail=12.0)
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    base = bsdf.inputs["Base Color"].links[0].from_socket
    coords = next(n for n in nt.nodes if n.type == "TEX_COORD")
    fine = nt.nodes.new("ShaderNodeTexNoise")
    fine.inputs["Scale"].default_value = 0.9
    fine.inputs["Detail"].default_value = 10.0
    nt.links.new(coords.outputs["Object"], fine.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.4
    ramp.color_ramp.elements[0].color = (0.13, 0.12, 0.08, 1)
    ramp.color_ramp.elements[1].position = 0.62
    ramp.color_ramp.elements[1].color = (0.36, 0.31, 0.2, 1)
    nt.links.new(fine.outputs["Fac"], ramp.inputs["Fac"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "OVERLAY"
    mix.inputs["Factor"].default_value = 0.7
    nt.links.new(base, mix.inputs[6])
    nt.links.new(ramp.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    return mat


def _quad_ground(col, m):
    """The steppe with the pit's mouth cut out of it."""
    x0, x1, h = PIT["x0"], PIT["x1"], PIT["half"]
    big = 4000.0
    rects = [(-big, big, h, big), (-big, big, -big, -h), (-big, x0, -h, h), (x1, big, -h, h)]
    bm = bmesh.new()
    for ax, bx, ay, by in rects:
        vs = [bm.verts.new((ax, ay, 0)), bm.verts.new((bx, ay, 0)), bm.verts.new((bx, by, 0)),
              bm.verts.new((ax, by, 0))]
        bm.faces.new(vs)
    o = common.mesh_object("s1-ground", bm, col, m["steppe"])
    o.location.z = -0.03
    return o


def _pit(col, m):
    """The flame pit: vertical concrete walls near the pad, a floor that runs down under the rocket
    and climbs back to the steppe at the far end (where the exhaust leaves it)."""
    x0, x1, h, d = PIT["x0"], PIT["x1"], PIT["half"], PIT["depth"]
    floor = [(x0, -d), (18.0, -d), (60.0, -d * 0.7), (x1, -1.0)]
    bm = bmesh.new()
    left, right = [], []
    for x, z in floor:
        left.append(bm.verts.new((x, -h, z)))
        right.append(bm.verts.new((x, h, z)))
    for i in range(len(floor) - 1):
        bm.faces.new((left[i], left[i + 1], right[i + 1], right[i]))
    # the walls: the two long sides and the end under the platform
    tl = [bm.verts.new((x, -h, 0.0)) for x, _ in floor]
    tr = [bm.verts.new((x, h, 0.0)) for x, _ in floor]
    for i in range(len(floor) - 1):
        bm.faces.new((left[i], tl[i], tl[i + 1], left[i + 1]))
        bm.faces.new((right[i + 1], tr[i + 1], tr[i], right[i]))
    bm.faces.new((left[0], right[0], tr[0], tl[0]))
    pit = common.mesh_object("s1-pit", bm, col, m["pitwall"])
    # the deflector: a concrete wedge on the floor under the rocket, turning the flame down the pit
    wedge = common.prism([(-6.0, -d), (-6.0, -d + 14.0), (14.0, -d)], 2 * h - 2)
    w = common.mesh_object("s1-deflector", wedge, col, m["pitwall"])
    return pit


def _deck(col, m):
    """The platform: a slab cantilevered over the pit's head, the opening for the rocket, the
    launch system's ring round it, and a parapet."""
    bm = bmesh.new()
    o = OPENING
    slabs = [(-26.0, 22.0, o, 26.0), (-26.0, 22.0, -26.0, -o), (-26.0, -o, -o, o), (o, 22.0, -o, o)]
    for ax, bx, ay, by in slabs:
        bm.from_mesh(_m(common.box((bx - ax, by - ay, 2.5), ((ax + bx) / 2, (ay + by) / 2, -1.25))))
    deck = common.mesh_object("s1-deck", bm, col, m["deck"])
    ring = common.lathe([(8.6, 0.0), (8.6, 0.45), (o * 1.05, 0.45), (o * 1.05, 0.0)], 96)
    common.mesh_object("s1-ring", ring, col, m["steel"])
    rail = bmesh.new()
    for y in (-26.0, 26.0):
        common.beam((-26.0, y, 1.0), (22.0, y, 1.0), 0.08, rail)
        for x in range(-26, 23, 3):
            common.beam((x, y, 0.0), (x, y, 1.0), 0.06, rail)
    common.mesh_object("s1-parapet", rail, col, m["steel"])
    return deck


def _m(bm):
    me = bpy.data.meshes.new("tmp")
    bm.to_mesh(me)
    bm.free()
    pad._TMP.append(me)
    return me


def _boom(length, width, bays, w):
    """A lattice boom up its local Z from the origin, tapering a little to its head."""
    bm = bmesh.new()
    corners = lambda z, s: [(-s, -s, z), (s, -s, z), (s, s, z), (-s, s, z)]
    rings = []
    for i in range(bays + 1):
        z = length * i / bays
        s = width / 2 * (1 - 0.35 * i / bays)
        rings.append(corners(z, s))
    for i in range(bays):
        lo, hi = rings[i], rings[i + 1]
        for k in range(4):
            common.beam(lo[k], hi[k], w * 1.7, bm)
            common.beam(lo[k], lo[(k + 1) % 4], w, bm)
            common.beam(lo[k], hi[(k + 1) % 4], w * 0.7, bm)
    for k in range(4):
        common.beam(rings[-1][k], rings[-1][(k + 1) % 4], w, bm)
    return bm


def truss_lean():
    """A truss's lean while it holds the rocket (radians, its head in towards the axis)."""
    r, z = TRUSS_TOP
    return math.atan2(TRUSS_HINGE - r, z - 0.6)


def _trusses(col, m):
    r, z = TRUSS_TOP
    length = math.hypot(TRUSS_HINGE - r, z - 0.6)
    out = []
    for k in range(4):
        a = k * math.pi / 2
        pivot = common.empty(f"s1-truss{k}", col, None, (TRUSS_HINGE * math.cos(a), TRUSS_HINGE * math.sin(a), 0.6))
        pivot.rotation_euler = (0, -truss_lean(), a)
        common.mesh_object(f"s1-truss{k}-boom", _boom(length, 1.5, 9, 0.07), col, m["steel"], pivot)
        # the head: a saddle that takes the strap-on's load point
        head = common.box((0.5, 1.3, 0.7), (-0.25, 0, length - 0.1))
        common.mesh_object(f"s1-truss{k}-head", head, col, m["dark"], pivot)
        # the counterweight on its short arm below and behind the hinge
        cw = bmesh.new()
        common.beam((0, 0, 0), (1.6, 0, -1.6), 0.4, cw)
        cw.from_mesh(_m(common.box((1.6, 1.8, 1.4), (1.9, 0, -2.0))))
        common.mesh_object(f"s1-truss{k}-weight", cw, col, m["dark"], pivot)
        # the hinge's pedestal on the platform
        common.mesh_object(f"s1-truss{k}-pedestal", common.box((1.4, 2.2, 0.8),
                           (TRUSS_HINGE * math.cos(a), TRUSS_HINGE * math.sin(a), 0.4)), col, m["steel"])
        out.append(pivot)
    return out


def swing_trusses(trusses, start, frames, fps=30, release=None):
    """Keys the trusses swinging back: held until `start` (seconds), then out over `frames`
    seconds to 32 degrees past vertical, easing out as their counterweights take them."""
    if MODEL:
        import baikonur
        return baikonur.swing_trusses(trusses, start, frames, fps, release)
    lean = truss_lean()
    for p in trusses:
        a = p.rotation_euler.z
        for f in (0, int(round(start * fps))):
            p.rotation_euler = (0, -lean, a)
            p.keyframe_insert("rotation_euler", frame=f)
        steps = max(2, int(frames * fps))
        for i in range(1, steps + 1):
            u = i / steps
            k = 1 - (1 - u) ** 2.2          # fast off the rocket, slowing at the end
            ang = -lean + (lean + math.radians(32)) * k
            p.rotation_euler = (0, ang, a)
            p.keyframe_insert("rotation_euler", frame=int(round(start * fps)) + i)


def _masts(col, m):
    """The two service masts (cables and fuelling), each with two arms to the core."""
    out = []
    for k, a in enumerate((math.radians(135), math.radians(-45))):
        pivot = common.empty(f"s1-mast{k}", col, None, (MAST_AT * math.cos(a), MAST_AT * math.sin(a), 0.0))
        pivot.rotation_euler = (0, 0, a)
        bm = pad.lattice_tower(1.6, 1.6, MAST_H, 12, 0.08)
        for zz in (16.0, 20.5):     # the arms reach in to the core (relative to the platform)
            reach = MAST_AT - 1.7
            common.beam((0, 0, zz), (-reach, 0, zz), 0.22, bm)
            common.beam((0, 0, zz + 1.6), (-reach * 0.7, 0, zz + 0.1), 0.08, bm)
            bm.from_mesh(_m(common.box((0.5, 0.9, 0.6), (-reach, 0, zz))))
        for i in range(1, int(MAST_H / 0.5)):
            common.beam((0.8, -0.25, i * 0.5), (0.8, 0.25, i * 0.5), 0.03, bm)
        common.mesh_object(f"s1-mast{k}-tower", bm, col, m["steel"], pivot)
        out.append(pivot)
    return out


def lower_masts(masts, start, frames, fps=30, to=78.0, hold=None, n=None):
    """Keys the masts lowering away from the rocket (outwards, to `to` degrees) from `start` over
    `frames` seconds. `hold`: (when, how long) a pause part-way (the countdown's glitch). Keyed
    every frame up to `n` (default: until they're down)."""
    if MODEL:
        import baikonur
        return baikonur.lower_masts(masts, start, frames, fps, to, hold, n)
    def angle(t):
        if hold is not None and t > hold[0]:
            t = max(hold[0], t - hold[1])
        u = max(0.0, min(1.0, (t - start) / frames))
        return math.radians(to) * (u * u * (3 - 2 * u))
    last = n if n is not None else int(round((start + frames + (hold[1] if hold else 0)) * fps)) + 1
    for p in masts:
        a = p.rotation_euler.z
        for f in range(last + 1):
            p.rotation_euler = (0, angle(f / fps), a)
            p.keyframe_insert("rotation_euler", frame=f)


def _railway(col, m):
    """The rail line the rocket rolls out on, from the assembly building, ending at the platform."""
    bm = bmesh.new()
    sl = bmesh.new()
    for y in (-0.76, 0.76):
        common.beam((-26.0, y, 0.15), (-1800.0, y, 0.15), 0.12, bm)
    for x in range(-27, -1800, -1):
        if x % 2:
            continue
        sl.from_mesh(_m(common.box((0.25, 2.6, 0.12), (x, 0, 0.06))))
    common.mesh_object("s1-rails", bm, col, m["rail"])
    common.mesh_object("s1-sleepers", sl, col, m["wood"])


def _surroundings(col, m):
    """What stands on the steppe: the assembly building far off along the rails, low service
    buildings, power poles, a road; dry grass tufts near the pad."""
    bm = bmesh.new()
    roofs = bmesh.new()
    for (x, y, w, d, h) in ((-1500, 30, 160, 60, 28), (-1350, -90, 60, 30, 10), (-420, 160, 40, 18, 6),
                            (-300, -220, 26, 14, 5), (180, -330, 50, 20, 7), (240, 300, 18, 10, 4)):
        bm.from_mesh(_m(common.box((w, d, h), (x, y, h / 2))))
        roofs.from_mesh(_m(common.box((w + 1, d + 1, 0.6), (x, y, h + 0.3))))
    common.mesh_object("s1-buildings", bm, col, m["building"])
    common.mesh_object("s1-roofs", roofs, col, m["roof"])
    poles = bmesh.new()
    for i in range(30):
        x = -60.0 - i * 60.0
        for y in (-40.0,):
            common.beam((x, y, 0), (x, y, 9), 0.25, poles)
            common.beam((x, y - 1.2, 8.5), (x, y + 1.2, 8.5), 0.15, poles)
    common.mesh_object("s1-poles", poles, col, m["wood"])
    common.mesh_object("s1-road", common.box((2200, 7, 0.04), (-1300, -60, 0.0)), col,
                       pad._noise_mix("s1-asphalt", (0.16, 0.15, 0.14), (0.24, 0.23, 0.21), 1.5, 0.85))
    # dry grass tufts on the steppe round the pad (not on the platform or in the pit)
    rnd = random.Random(57)
    tufts = bmesh.new()
    for _ in range(9000):
        a = rnd.uniform(0, 2 * math.pi)
        dist = 34 + 380 * rnd.random() ** 1.6
        x, y = dist * math.cos(a), dist * math.sin(a)
        if PIT["x0"] - 4 < x < PIT["x1"] + 4 and abs(y) < PIT["half"] + 4:
            continue
        if abs(y) < 3 and x < 0:
            continue
        b = bmesh.new()
        bmesh.ops.create_icosphere(b, subdivisions=1, radius=0.5)
        w, hh = rnd.uniform(0.2, 0.5), rnd.uniform(0.06, 0.14)
        for v in b.verts:
            v.co.x = v.co.x * w + x
            v.co.y = v.co.y * w + y
            v.co.z = (v.co.z + 0.2) * hh
        tufts.from_mesh(_m(b))
    common.mesh_object("s1-tufts", tufts, col, common.material("s1-grass", (0.12, 0.11, 0.07), roughness=0.95),
                       smooth_angle=60)


def build(col):
    if MODEL:
        import baikonur
        return baikonur.build(col)
    m = _materials()
    _quad_ground(col, m)
    _pit(col, m)
    _deck(col, m)
    _trusses(col, m)
    _masts(col, m)
    _railway(col, m)
    _surroundings(col, m)
    pad._cleanup()
    return ROOT_Z


def trusses():
    if MODEL:
        import baikonur
        return baikonur.trusses()
    return [bpy.data.objects[f"s1-truss{k}"] for k in range(4)]


def masts():
    if MODEL:
        import baikonur
        return baikonur.masts()
    return [bpy.data.objects[f"s1-mast{k}"] for k in range(2)]


def set_masts(masts, to=78.0):
    """The masts held lowered (`to` degrees) for the whole clip."""
    if MODEL:
        import baikonur
        return baikonur.set_masts(masts, to)
    for p in masts:
        p.rotation_euler = (0, math.radians(to), p.rotation_euler.z)


COLLIDERS = ("s1-ground", "s1-deck", "s1-pit", "s1-deflector", "s1-ring")    # (site81's too; the model's: baikonur.COLLIDERS)


if __name__ == "__main__":
    build(common.collection("site1"))
