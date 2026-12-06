"""Launch Complex 17 at Cape Canaveral, 1966-67 (the Delta's pads), for the Delta's pad clips.

Built from LC-26's parts (pad.py), scaled to the Delta: a launch stand, an umbilical mast, the mobile
service tower rolled back along its rails, a blockhouse, the Cape's scrub. LC-17's towers were
taller and its layout differed *(check against photographs)*: proportions right, details shared.

The rocket's axis is at the origin; `build(col)` returns the stand's top. Names: `lc17-gantry`
(`roll_gantry`), colliders `pad-ground`, `pad-apron`, `pad-slab`, `pad-stand`, `pad-stand-ring`,
`pad-deflector`, `pad-mast`.
"""
import math
import random

import bmesh
import bpy
from mathutils import Matrix, Vector

import common
import lc17_model
import pad

MODEL = lc17_model.MODEL     # the user's model of the pad (lc17_model.py): `build`, `roll_gantry` and COLLIDERS hand over

SCALE = 1.4                 # the stand and mast, LC-26's to the Delta's size
GANTRY_SCALE = 1.25
RAILS = Vector((0.0, 1.0, 0.0))
PARK = 55.0
STAND_TOP = pad.STAND_TOP * SCALE


def build(col, standin=False):
    """`standin`: this stand-in whatever MODEL says (lc12.py's scaled copy)."""
    if MODEL and not standin:
        return lc17_model.build(col)
    m = pad._materials()
    ground = bmesh.new()
    bmesh.ops.create_grid(ground, x_segments=1, y_segments=1, size=1500)
    common.mesh_object("pad-ground", ground, col, m["ground"]).location.z = -0.02
    apron = bmesh.new()
    bmesh.ops.create_circle(apron, cap_ends=True, segments=96, radius=32)
    strip = common.box((22.0, PARK + 30, 0.01), (0, (PARK + 30) / 2 - 6, 0.002))
    apron.from_mesh(pad._bm_to_mesh(strip))
    common.mesh_object("pad-apron", apron, col, m["concrete"])
    holder = common.empty("lc17-stand", col)
    pad.stand(col, m)
    pad.mast(col, m, (6.0, 2.5), (0.0, 0.0))
    for o in list(col.objects):
        if o.name.startswith("pad-") and o.name not in ("pad-ground", "pad-apron") and o.parent is None:
            o.parent = holder
    holder.scale = (SCALE,) * 3
    rails = bmesh.new()
    for x in (-5.0, 5.0):
        common.beam((x, -12.0, 0.06), (x, PARK + 25, 0.06), 0.22, rails)
    common.mesh_object("lc17-rails", rails, col, m["rail"])
    pad.gantry(col, m, (0, 0, 0), math.pi, name="lc17-gantry")     # its slot towards the rocket
    g = bpy.data.objects["lc17-gantry"]
    g.scale = (GANTRY_SCALE,) * 3
    g.location = RAILS * PARK
    pad.blockhouse(col, m, (110.0, -60.0, 0.0), math.atan2(60.0, -110.0) + math.pi / 2)
    pad.distant_complexes(col, m)
    rnd = random.Random(17)
    scrub = bmesh.new()
    for ring, count, (w0, w1), (h0, h1) in (((380, 900), 700, (12, 34), (4, 11)), ((60, 300), 450, (1.5, 5), (0.6, 1.8))):
        for _ in range(count):
            a = rnd.uniform(0, 2 * math.pi)
            dist = rnd.uniform(*ring)
            x, y = dist * math.cos(a), dist * math.sin(a)
            if abs(x) < 20 and -15 < y < PARK + 30:
                continue
            b = bmesh.new()
            bmesh.ops.create_icosphere(b, subdivisions=1, radius=0.5)
            w, h = rnd.uniform(w0, w1), rnd.uniform(h0, h1)
            for v in b.verts:
                v.co.x = v.co.x * w + x
                v.co.y = v.co.y * w + y
                v.co.z = (v.co.z + 0.2) * h
            scrub.from_mesh(pad._bm_to_mesh(b))
    common.mesh_object("lc17-scrub", scrub, col, common.material("lc17-bush", (0.06, 0.08, 0.04), roughness=0.9),
                       smooth_angle=60)
    pad._cleanup()
    return STAND_TOP


def standin_roll_gantry(start, seconds, n, fps=30, from_pad=True, last=None):
    """Keys the service tower rolling back from round the rocket to its park (or keeps it parked). `last`:
    the clip opens with it that many metres short of its park, already rolling, and it eases in over
    `seconds` (a tower this size moves slowly: user, 2026-11-29)."""
    g = bpy.data.objects["lc17-gantry"]
    for f in range(n + 1):
        t = f / fps
        u = 1.0 if not from_pad else max(0.0, min(1.0, (t - start) / seconds))
        if last is not None:
            g.location = RAILS * (PARK - last * (1 - u) ** 2)
        else:
            g.location = RAILS * (PARK * (u * u * (3 - 2 * u)))
        g.keyframe_insert("location", frame=f)


STANDIN_COLLIDERS = ("pad-ground", "pad-apron", "pad-slab", "pad-stand", "pad-stand-ring", "pad-deflector", "pad-mast")
COLLIDERS = lc17_model.COLLIDERS if MODEL else STANDIN_COLLIDERS
roll_gantry = lc17_model.roll_gantry if MODEL else standin_roll_gantry


if __name__ == "__main__":
    build(common.collection("lc17"))
