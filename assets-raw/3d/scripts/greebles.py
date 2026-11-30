"""Small hardware scattered over a hull, so a model reads as a machine rather than a smooth shape: boxes (electronics, junction
boxes, sensors' housings), bottles on standoffs, sensor domes, handrails, cover plates, pipe runs following the hull, and bolt
heads round its seams. The arrangement is plausible, not any spacecraft's real layout (2026-11-30, after the user's comparison
with the in-game configuration art: dense small detail was the biggest thing our models lacked).

`scatter(name, col, parent, profile, mats, z_range, seed, density, avoid=(), ...)` places them on a surface of revolution about
the parent's +Z: `profile` is a lathe point list [(radius, z), ...] (or `sphere=(r, zc)`), `mats` a dict of materials by kind
(metal, paint, white, dark, gold); everything is merged into one mesh per material, children of `parent`. Seeded: the same
arguments always give the same parts, so a clip's variants match.
"""
import math
import random

import bmesh
from mathutils import Matrix, Vector

import common


def _radius_fn(profile=None, sphere=None):
    if sphere is not None:
        r0, zc = sphere

        def f(z):
            d = z - zc
            return math.sqrt(max(r0 * r0 - d * d, 1e-6))
        return f
    pts = sorted([(z, r) for r, z in profile if r > 0.0])

    def f(z):
        if z <= pts[0][0]:
            return pts[0][1]
        for (z0, r0), (z1, r1) in zip(pts, pts[1:]):
            if z0 <= z <= z1:
                return r0 + (r1 - r0) * (z - z0) / max(z1 - z0, 1e-9)
        return pts[-1][1]
    return f


def frame(rf, az, z, lift=0.0):
    """The surface's frame at (az, z): a matrix whose X is the outward normal, Y the tangent round the hull, Z the tangent
    along it, its origin on the surface lifted `lift` along the normal."""
    r = rf(z)
    s = (rf(z + 0.01) - rf(z - 0.01)) / 0.02
    er = Vector((math.cos(az), math.sin(az), 0.0))
    et = Vector((-math.sin(az), math.cos(az), 0.0))
    ez = Vector((0.0, 0.0, 1.0))
    n = (er - s * ez).normalized()
    u = (ez + s * er).normalized()
    p = r * er + z * ez + lift * n
    return Matrix(((n.x, et.x, u.x, p.x), (n.y, et.y, u.y, p.y), (n.z, et.z, u.z, p.z), (0.0, 0.0, 0.0, 1.0)))


def _box(bm, m, centre, size):
    bmesh.ops.create_cube(bm, size=1.0, matrix=m @ Matrix.Translation(centre) @ Matrix.Diagonal((*size, 1.0)))


def _cyl(bm, m, centre, r, length, axis="Z", segs=12, r2=None):
    rot = {"Z": Matrix(), "X": Matrix.Rotation(math.pi / 2, 4, "Y"), "Y": Matrix.Rotation(math.pi / 2, 4, "X")}[axis]
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r, radius2=r if r2 is None else r2, depth=length,
                          matrix=m @ Matrix.Translation(centre) @ rot)


def _tube(bm, a, b, r, segs=8):
    """A round tube from a to b (world points in the parent's space)."""
    a, b = Vector(a), Vector(b)
    d = b - a
    if d.length < 1e-6:
        return
    rot = Vector((0.0, 0.0, 1.0)).rotation_difference(d.normalized()).to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=False, cap_tris=False, segments=segs, radius1=r, radius2=r, depth=d.length,
                          matrix=Matrix.Translation((a + b) / 2) @ rot)


def _dome(bm, m, r):
    res = bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=6, radius=r, matrix=m)
    for v in res["verts"]:                               # flatten the inner half against the hull
        local = m.inverted() @ v.co
        if local.x < 0:
            v.co = m @ Vector((0.0, local.y, local.z))


def scatter(name, col, parent, mats, z_range, seed, density=3.0, profile=None, sphere=None, avoid=(), az_range=(0.0, 2 * math.pi),
            pipes=4, rails=2, kinds=None, rows=2, stringers=0):
    """Scatter parts over the band z_range (and az_range) of the hull. `avoid`: (az, z, clearance m) spots to keep clear (windows,
    hatches, existing fittings). `density`: parts per square metre. `pipes`/`rails`: how many pipe runs and handrails. `rows`: the
    heights most parts line up along (equipment belts round the hull, as on real spacecraft), the rest anywhere. `stringers`: thin
    ribs standing off the hull along its length, evenly round it (a structural cage)."""
    rnd = random.Random(seed)
    rf = _radius_fn(profile, sphere)
    z0, z1 = z_range
    a0, a1 = az_range
    rmean = sum(rf(z0 + (z1 - z0) * i / 8) for i in range(9)) / 9
    area = rmean * (a1 - a0) * (z1 - z0)
    bms = {k: bmesh.new() for k in mats}
    placed = []

    def clear(az, z, size):
        for (aa, zz, c) in list(avoid) + placed:
            da = math.atan2(math.sin(az - aa), math.cos(az - aa)) * rf(z)
            if da * da + (z - zz) ** 2 < (c + size) ** 2:
                return False
        return True

    def pick(weights):
        keys = [k for k in weights if k in mats]
        return rnd.choices(keys, [weights[k] for k in keys])[0]

    kinds = kinds or {"box": 5, "plate": 1.0, "bottle": 1.6, "dome": 1.0, "connector": 1.2, "sensor": 1.0, "foilbox": 1.0}
    n = int(area * density)
    belts = [rnd.uniform(z0 + 0.12 * (z1 - z0), z1 - 0.12 * (z1 - z0)) for _ in range(rows)]
    tries = 0
    while n > 0 and tries < n * 30:
        tries += 1
        az, z = rnd.uniform(a0, a1), rnd.uniform(z0, z1)
        if belts and rnd.random() < 0.65:
            z = rnd.choice(belts) + rnd.uniform(-0.02, 0.02)
        kind = rnd.choices(list(kinds), list(kinds.values()))[0]
        if kind == "box":
            w, h, d = rnd.uniform(0.05, 0.2), rnd.uniform(0.08, 0.38), rnd.uniform(0.03, 0.1)
            size = 0.5 * max(w, h)
            if not clear(az, z, size):
                continue
            m = frame(rf, az, z)
            mk = pick({"paint": 4, "white": 0.6, "metal": 3, "dark": 3, "gold": 0.4})
            _box(bms[mk], m, (d / 2, 0, 0), (d, w, h))
            if rnd.random() < 0.4:                       # a lid or a connector on top
                _box(bms[pick({"metal": 2, "dark": 1})], m, (d + 0.008, rnd.uniform(-w / 4, w / 4), rnd.uniform(-h / 4, h / 4)),
                     (0.016, w * 0.4, h * 0.35))
        elif kind == "plate":
            w, h = rnd.uniform(0.15, 0.55), rnd.uniform(0.15, 0.6)
            size = 0.5 * max(w, h)
            if not clear(az, z, size * 0.6):
                continue
            m = frame(rf, az, z)
            _box(bms[pick({"paint": 3, "dark": 2})], m, (0.004, 0, 0), (0.008, w, h))     # (never white or bare metal: flat, they glare)
            size *= 0.6
        elif kind == "bottle":
            r, length = rnd.uniform(0.04, 0.09), rnd.uniform(0.18, 0.5)
            size = 0.5 * length
            if not clear(az, z, size):
                continue
            m = frame(rf, az, z)
            mk = pick({"white": 1, "metal": 3, "paint": 2})
            _cyl(bms[mk], m, (r + 0.03, 0, 0), r, length, "Z", 14)
            for e in (-0.3, 0.3):                        # its standoffs
                _box(bms[pick({"metal": 1})], m, (0.015, 0, e * length), (0.03, r * 0.8, 0.02))
        elif kind == "dome":
            r = rnd.uniform(0.035, 0.09)
            size = r
            if not clear(az, z, size):
                continue
            m = frame(rf, az, z)
            _cyl(bms[pick({"metal": 1, "dark": 1})], m, (0.01, 0, 0), r * 1.15, 0.02, "X", 16)
            _dome(bms[pick({"white": 0.6, "metal": 2, "dark": 1, "gold": 0.4})], m @ Matrix.Translation((0.02, 0, 0)), r)
        elif kind == "connector":                        # a connector panel: a plate with rows of round plugs
            w, h = rnd.uniform(0.12, 0.26), rnd.uniform(0.08, 0.16)
            size = 0.5 * max(w, h)
            if not clear(az, z, size):
                continue
            m = frame(rf, az, z)
            _box(bms[pick({"dark": 2, "paint": 1})], m, (0.008, 0, 0), (0.016, w, h))
            cols, rws = max(2, int(w / 0.05)), max(1, int(h / 0.05))
            pr = rnd.uniform(0.011, 0.017)
            for i in range(cols):
                for j in range(rws):
                    _cyl(bms[pick({"metal": 1})], m, (0.03, -w / 2 + w * (i + 0.5) / cols, -h / 2 + h * (j + 0.5) / rws), pr, 0.03, "X", 10)
        elif kind == "sensor":                           # a sensor head: a short cylinder standing out, a dark lens in a hood
            r, length = rnd.uniform(0.035, 0.065), rnd.uniform(0.06, 0.14)
            size = r * 1.4
            if not clear(az, z, size):
                continue
            m = frame(rf, az, z)
            _cyl(bms[pick({"white": 1, "paint": 2, "metal": 1})], m, (length / 2, 0, 0), r, length, "X", 16)
            _cyl(bms[pick({"metal": 1})], m, (length + 0.01, 0, 0), r * 1.05, 0.02, "X", 16)
            _cyl(bms[pick({"dark": 1})], m, (length + 0.012, 0, 0), r * 0.7, 0.022, "X", 16)
            _box(bms[pick({"metal": 1})], m, (0.01, 0, 0), (0.02, r * 2.6, r * 2.6))      # its mounting flange
        elif kind == "foilbox":                          # a box wrapped in foil
            w, h, d = rnd.uniform(0.1, 0.28), rnd.uniform(0.1, 0.32), rnd.uniform(0.05, 0.12)
            size = 0.5 * max(w, h)
            if not clear(az, z, size) or "foil" not in mats:
                continue
            m = frame(rf, az, z)
            _box(bms[pick({"foil": 3, "gold": 1})], m, (d / 2, 0, 0), (d, w, h))
        placed.append((az, z, size))
        n -= 1

    pm = "metal" if "metal" in bms else next(iter(bms))
    for i in range(stringers):                           # the cage: thin ribs along the hull on little feet
        az = a0 + (a1 - a0) * (i + 0.5) / stringers
        steps = max(2, int((z1 - z0) / 0.1))
        prev = None
        for j in range(steps + 1):
            z = z0 + (z1 - z0) * j / steps
            p = frame(rf, az, z, lift=0.035).translation
            if prev is not None:
                common.beam(tuple(prev), tuple(p), 0.022, bms[pm])
            prev = p
        for z in (z0 + 0.03, z1 - 0.03):
            _box(bms[pm], frame(rf, az, z), (0.018, 0, 0), (0.036, 0.03, 0.03))
    for _ in range(pipes):                               # pipe runs along the hull, standing a little off it
        az = rnd.uniform(a0, a1)
        za, zb = sorted((rnd.uniform(z0, z1), rnd.uniform(z0, z1)))
        if zb - za < 0.3:
            continue
        harness = rnd.random() < 0.35 and "dark" in bms     # a cable bundle: thicker, dark, clamped often
        r = rnd.uniform(0.018, 0.03) if harness else rnd.uniform(0.006, 0.014)
        lift = r + 0.012
        tk = "dark" if harness else pm
        steps = max(3, int((zb - za) / 0.06))
        prev = None
        for i in range(steps + 1):
            z = za + (zb - za) * i / steps
            p = frame(rf, az, z, lift=lift).translation
            if prev is not None:
                _tube(bms[tk], prev, p, r, 10 if harness else 8)
            prev = p
        for i in range(1, steps, 2 if harness else 3):   # its clamps
            z = za + (zb - za) * i / steps
            _box(bms[pm], frame(rf, az, z), (lift / 2 + 0.004, 0, 0), (lift + 0.008, r * 2.6, 0.018))
    rm = "metal" if "metal" in bms else pm
    for _ in range(rails):                               # handrails: a bar on two posts
        az = rnd.uniform(a0, a1)
        za = rnd.uniform(z0, z1 - 0.4)
        zb = min(z1, za + rnd.uniform(0.35, 0.8))
        if not clear(az, (za + zb) / 2, (zb - za) / 2):
            continue
        ends = [frame(rf, az, z) for z in (za, zb)]
        tops = [e @ Vector((0.08, 0, 0)) for e in ends]
        for e, t in zip(ends, tops):
            common.beam(tuple(e.translation), tuple(t), 0.012, bms[rm])
        steps = 6
        prev = tops[0]
        for i in range(1, steps + 1):
            z = za + (zb - za) * i / steps
            p = frame(rf, az, z, lift=0.08).translation
            common.beam(tuple(prev), tuple(p), 0.012, bms[rm])
            prev = p
        placed.append((az, (za + zb) / 2, (zb - za) / 2))
    out = []
    for k, bm in bms.items():
        if len(bm.verts) == 0:
            bm.free()
            continue
        o = common.mesh_object(f"{name}-greebles-{k}", bm, col, mats[k], parent, smooth_angle=35)
        if k != "foil":                                  # rounded edges, so they catch the light (and the wear finds them)
            import surface
            surface.bevel(o, 0.003, 1)
        out.append(o)
    return out


def bolts(name, col, parent, mat, r, z, count=72, size=0.012):
    """Bolt heads round a seam: `count` small hexagonal studs at radius `r`, height `z` (parent's space)."""
    bm = bmesh.new()
    rf = _radius_fn([(r, z - 1.0), (r, z + 1.0)])
    for i in range(count):
        m = frame(rf, 2 * math.pi * i / count, z)
        _cyl(bm, m, (size * 0.4, 0, 0), size, size * 0.8, "X", 6)
    return common.mesh_object(f"{name}-bolts", bm, col, mat, parent, smooth_angle=20)
