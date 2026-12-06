"""Site 81 at Baikonur (1967-), the Proton's pad, for the Proton's clips: built from Site 1's parts (the
steppe, a platform over a flame pit, the rail line), with the Proton's own: a launch table, a ring of
support arms round the rocket's foot, a cable and fuelling mast beside it that swings away before
launch, and the service tower rolled back along its rails (Wikipedia's Baikonur Site 81;
russianspaceweb.com's Proton pad pages). Plausible, not surveyed *(check against photographs)*.

The rocket's axis is at the origin, the platform's top z = 0; `build(col)` returns the root's height
(the engines' exits a little above the opening). Names: `s81-mast` (`swing_mast`), `s81-tower`
(parked), colliders `s1-ground`, `s1-deck`, `s1-pit`.
"""
import math

import bmesh
import bpy
from mathutils import Vector

import common
import pad
import site1
import site81_model

MODEL = site81_model.MODEL     # the user's model of the pad (site81_model.py): `build`, `swing_mast` and COLLIDERS hand over

ROOT_Z = 1.2
TOWER_PARK = Vector((-140.0, 0.0, 0.0))
MAST_AT = Vector((9.0, -6.0, 0.0))
MAST_H = 52.0


def build(col):
    if MODEL:
        return site81_model.build(col)
    m = site1._materials()
    site1._quad_ground(col, m)
    site1._pit(col, m)
    site1._deck(col, m)
    site1._railway(col, m)
    site1._surroundings(col, m)
    arms = bmesh.new()
    for k in range(6):
        a = 2 * math.pi * k / 6 + math.pi / 6
        common.beam((5.8 * math.cos(a), 5.8 * math.sin(a), 0.2), (3.9 * math.cos(a), 3.9 * math.sin(a), ROOT_Z + 1.2), 0.45, arms)
    common.mesh_object("s81-supports", arms, col, m["steel"])
    # the cable and fuelling mast: a tall lattice that swings away before launch, its arms to the stages
    mast = common.empty("s81-mast", col, None, tuple(MAST_AT))
    mast.rotation_euler = (0, 0, math.atan2(-MAST_AT.y, -MAST_AT.x))
    bm = pad.lattice_tower(2.2, 2.2, MAST_H, 20, 0.12)
    for zz in (20.0, 33.0, 44.0):
        reach = MAST_AT.length - 2.3
        common.beam((0, 0, zz), (reach, 0, zz), 0.3, bm)
        common.beam((0, 0, zz + 2.5), (reach * 0.7, 0, zz + 0.1), 0.12, bm)
    common.mesh_object("s81-mast-lattice", bm, col, m["steel"], mast)
    # the service tower parked down the rails (it rolls off the rocket before the clips begin)
    tower = common.empty("s81-tower", col, None, tuple(TOWER_PARK))
    tb = bmesh.new()
    for y in (-9.0, 9.0):
        tb.from_mesh(site1._m(pad.lattice_tower(12.0, 7.0, 72.0, 26, 0.35, origin=(0.0, y))))
    for z in (15.0, 30.0, 45.0, 58.0, 70.0):
        tb.from_mesh(site1._m(common.box((14.0, 26.0, 2.5), (0.0, 0.0, z))))
    common.mesh_object("s81-tower-frame", tb, col, pad._painted("s81-orange", (0.58, 0.2, 0.06), (0.42, 0.14, 0.05)), tower)
    pad._cleanup()
    return ROOT_Z


def swing_mast(start, seconds, n, fps=30, hold=None, to=70.0):
    """Keys the mast swinging away from the rocket (tipping back about its base); `hold`: (when, how
    long) a stall part way."""
    if MODEL:                                             # (no cable mast: the erector's head lowers instead)
        site81_model.lower_erector(start, seconds, n, fps, hold)
        return
    mast = bpy.data.objects["s81-mast"]
    a = mast.rotation_euler.z
    for f in range(n + 1):
        t = f / fps
        if hold is not None and t > hold[0]:
            t = max(hold[0], t - hold[1])
        u = max(0.0, min(1.0, (t - start) / seconds)) if seconds > 0 else 1.0
        mast.rotation_euler = (0, -math.radians(to) * (u * u * (3 - 2 * u)), a)
        mast.keyframe_insert("rotation_euler", frame=f)


COLLIDERS = site81_model.COLLIDERS if MODEL else site1.COLLIDERS


if __name__ == "__main__":
    build(common.collection("site81"))
