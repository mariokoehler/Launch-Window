"""The Delta G (1966-67, Biosatellite 1 and 2): a Thor first stage (cylindrical below, tapering above,
one main engine and two verniers) with three Castor-1 solid strap-ons, the Delta second stage, and a
fairing over the spacecraft. Delta flew many of the later programs' probes too.

Sizes from the type's descriptions (Encyclopedia Astronautica's Thor Delta G; the Thor and Delta
family pages), rounded: about 28 m overall; the Thor 2.44 m across at its base, tapering forward;
the Castors 0.79 m across and about 6 m long; the second stage and fairing about 1.4 and 1.65 m. The
paint: white, a black band on the Thor's taper *(check against colour photographs)*.

`build(col)` returns the root at the main engine's exit. Children: `delta-thor` (with the engine and
verniers), `delta-castor0..2`, `delta-stage2`, `delta-fairing` (two halves: `-a`, `-b`), and the
payload's mount point `delta-payload` (an empty at the second stage's top, inside the fairing).

`KIND` (`LW_DELTA`, set by a clip script) "thor-able" builds the Thor-Able I instead (1958: Pioneer 0-2):
the same Thor without the Castors, the Able second stage (0.84 m across, about 6 m, an AJ10 engine;
from the Vanguard's second stage), the solid third stage `delta-stage3` (0.46 m, about 1.8 m) with the
probe on it, under a slim fairing *(check the fairing's length)*; about 27 m. Its names are the Delta's
(`delta-stage2` the Able), so the Delta's clips work it as they are.

"delta-e" builds the Delta E (1965-71, Pioneer 6-9): the Delta's Thor, Castors and fairing, with a spinning
solid third stage (the X-258, `delta-stage3`, about 0.46 m by 1.5 m) on the second stage's top inside the
fairing, the probe on it *(check the third stage's size)*.
"""
import math

import os

import bmesh
import bpy

import common
import r7

THOR_R = 1.22
THOR = (1.2, 18.2)       # the Thor's tank section
TAPER_FROM = 8.0
STAGE2 = (18.2, 23.6)
FAIRING = (23.6, 28.2)
CASTOR_AT = 1.65         # the Castors' axes from the rocket's
CASTOR_R = 0.4
CASTOR = (1.4, 7.6)
LOX = (1.6, 8.0)         # the Thor's oxygen tank (aft) frosts
CG = 8.5
KIND = os.environ.get("LW_DELTA", "delta")
ABLE = (18.2, 24.1)       # the Thor-Able's second stage
ABLE_R = 0.42
STAGE3 = (24.6, 26.4)
X258 = 1.5                # the Delta E's third stage's length
ABLE_FAIRING = (23.9, 27.6)


def _materials():
    return dict(
        white=r7._painted("delta-white", (0.82, 0.82, 0.8), frost=None),
        thor=r7._painted("delta-thor-paint", (0.82, 0.82, 0.8), frost=LOX),
        black=common.material("delta-black", (0.03, 0.03, 0.035), roughness=0.5),
        castor=r7._painted("delta-castor-paint", (0.78, 0.78, 0.76), frost=None),
        metal=common.material("delta-metal", (0.5, 0.5, 0.48), roughness=0.35, metallic=0.8),
        nozzle=common.material("delta-nozzle", (0.07, 0.06, 0.05), roughness=0.4, metallic=0.9),
    )


def build(col, name="delta", kind=None):
    kind = kind or KIND
    m = _materials()
    root = common.empty(name, col)
    thor = common.empty(f"{name}-thor", col, root)
    prof = [(0.0, 0.9), (1.0, 0.9), (THOR_R, 1.4), (THOR_R, TAPER_FROM), (0.95, 14.0), (0.8, THOR[1]), (0.0, THOR[1])]
    common.mesh_object(f"{name}-thor-body", common.lathe(prof, 96), col, m["thor"], thor, smooth_angle=30)
    # a black band on the taper (the roll reference)
    band = common.lathe([(1.097, 11.0), (0.984, 13.5)], 96)
    common.mesh_object(f"{name}-thor-black", band, col, m["black"], thor, smooth_angle=30)
    common.mesh_object(f"{name}-thor-ring", common.lathe([(1.235, 7.9), (1.235, 8.2)], 96), col, m["black"], thor,
                       smooth_angle=30)
    e = common.mesh_object(f"{name}-chamber-main", r7._chamber(0.62, 1.3), col, m["nozzle"], thor, smooth_angle=50)
    e.location = (0, 0, 0.0)
    for k, a in enumerate((math.radians(90), math.radians(270))):
        v = common.mesh_object(f"{name}-vernier{k}", r7._chamber(0.12, 0.45), col, m["nozzle"], thor, smooth_angle=50)
        v.location = (1.05 * math.cos(a), 1.05 * math.sin(a), 0.7)
    # three Castors round the Thor's foot, their nozzles canted out
    for k in range(3 if kind in ("delta", "delta-e") else 0):
        a = math.radians(30 + 120 * k)
        c = common.empty(f"{name}-castor{k}", col, root, (CASTOR_AT * math.cos(a), CASTOR_AT * math.sin(a), 0.0))
        c.rotation_euler = (0, 0, a)
        body = common.lathe([(0.0, CASTOR[0]), (CASTOR_R, CASTOR[0]), (CASTOR_R, CASTOR[1] - 0.6),
                             (0.22, CASTOR[1] - 0.1), (0.0, CASTOR[1])], 48)
        common.mesh_object(f"{name}-castor{k}-body", body, col, m["castor"], c, smooth_angle=35)
        nz = common.mesh_object(f"{name}-castor{k}-chamber", r7._chamber(0.26, 0.9), col, m["nozzle"], c, smooth_angle=50)
        nz.location = (0.0, 0.0, CASTOR[0] - 0.9)
        nz.rotation_euler = (0, math.radians(-8), 0)
        common.mesh_object(f"{name}-castor{k}-strut", common.box((0.5, 0.18, 0.3), (-0.5, 0, CASTOR[1] - 1.2)), col,
                           m["metal"], c)
    if kind == "thor-able":
        _able(col, name, m, root)
        return root
    # the second stage on its truss, and the fairing
    s2 = common.empty(f"{name}-stage2", col, root)
    prof2 = [(0.0, STAGE2[0]), (0.8, STAGE2[0]), (0.72, STAGE2[0] + 1.0), (0.72, STAGE2[1]), (0.0, STAGE2[1])]
    common.mesh_object(f"{name}-stage2-body", common.lathe(prof2, 64), col, m["white"], s2, smooth_angle=30)
    common.mesh_object(f"{name}-stage2-band", common.lathe([(0.81, STAGE2[0] + 0.1), (0.81, STAGE2[0] + 0.5)], 64), col,
                       m["black"], s2, smooth_angle=30)
    e2 = common.mesh_object(f"{name}-stage2-chamber", r7._chamber(0.35, 1.0), col, m["nozzle"], s2, smooth_angle=50)
    e2.location = (0, 0, STAGE2[0] - 0.6)
    if kind == "delta-e":
        s3 = common.empty(f"{name}-stage3", col, s2, (0, 0, STAGE2[1] + 0.25))
        common.mesh_object(f"{name}-stage3-body", common.lathe([(0.0, 0.0), (0.23, 0.0), (0.23, X258), (0.0, X258)], 40), col,
                           m["castor"], s3, smooth_angle=35)
        e3 = common.mesh_object(f"{name}-stage3-chamber", r7._chamber(0.14, 0.35), col, m["nozzle"], s3, smooth_angle=50)
        e3.location = (0, 0, -0.3)
        common.mesh_object(f"{name}-stage2-table", common.lathe([(0.0, -0.25), (0.35, -0.25), (0.35, -0.05), (0.0, -0.05)], 40), col,
                           m["metal"], s2, smooth_angle=35).location = (0, 0, STAGE2[1] + 0.25)
        common.empty(f"{name}-payload", col, s3, (0, 0, X258))
    else:
        common.empty(f"{name}-payload", col, s2, (0, 0, STAGE2[1]))
    fair = [(0.0, FAIRING[0]), (0.83, FAIRING[0]), (0.83, FAIRING[1] - 2.0), (0.62, FAIRING[1] - 0.9),
            (0.3, FAIRING[1] - 0.2), (0.0, FAIRING[1])]
    for side, half in ((1, "a"), (-1, "b")):
        bm = common.lathe(fair, 64)
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, 0), plane_no=(side, 0, 0), clear_inner=True)
        common.mesh_object(f"{name}-fairing-{half}", bm, col, m["white"], s2, smooth_angle=35)
    return root


def _able(col, name, m, root):
    """The Able second stage on the Thor's top, the third stage spinning on it with the probe, the fairing."""
    s2 = common.empty(f"{name}-stage2", col, root)
    prof = [(0.0, ABLE[0]), (0.8, ABLE[0]), (ABLE_R + 0.05, ABLE[0] + 0.9), (ABLE_R, ABLE[0] + 1.2), (ABLE_R, ABLE[1]), (0.0, ABLE[1])]
    common.mesh_object(f"{name}-stage2-body", common.lathe(prof, 64), col, m["white"], s2, smooth_angle=30)
    common.mesh_object(f"{name}-stage2-band", common.lathe([(ABLE_R + 0.01, ABLE[0] + 2.0), (ABLE_R + 0.01, ABLE[0] + 2.4)], 64), col,
                       m["black"], s2, smooth_angle=30)
    e2 = common.mesh_object(f"{name}-stage2-chamber", r7._chamber(0.3, 0.9), col, m["nozzle"], s2, smooth_angle=50)
    e2.location = (0, 0, ABLE[0] - 0.5)
    s3 = common.empty(f"{name}-stage3", col, s2, (0, 0, STAGE3[0]))
    common.mesh_object(f"{name}-stage3-body", common.lathe([(0.0, 0.0), (0.23, 0.0), (0.23, STAGE3[1] - STAGE3[0]),
                                                            (0.0, STAGE3[1] - STAGE3[0])], 40), col, m["castor"], s3, smooth_angle=35)
    e3 = common.mesh_object(f"{name}-stage3-chamber", r7._chamber(0.14, 0.35), col, m["nozzle"], s3, smooth_angle=50)
    e3.location = (0, 0, -0.3)
    common.empty(f"{name}-payload", col, s3, (0, 0, STAGE3[1] - STAGE3[0]))
    fair = [(0.0, ABLE_FAIRING[0]), (ABLE_R + 0.04, ABLE_FAIRING[0]), (ABLE_R + 0.04, ABLE_FAIRING[0] + 1.2),
            (0.36, ABLE_FAIRING[1] - 1.2), (0.18, ABLE_FAIRING[1] - 0.3), (0.0, ABLE_FAIRING[1])]
    for side, half in ((1, "a"), (-1, "b")):
        bm = common.lathe(fair, 64)
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, 0), plane_no=(side, 0, 0), clear_inner=True)
        common.mesh_object(f"{name}-fairing-{half}", bm, col, m["white"], s2, smooth_angle=35)


def lox_levels():
    return [(bpy.data.materials["delta-thor-paint"].node_tree.nodes["frost_level"].outputs[0], LOX)]


if __name__ == "__main__":
    build(common.collection("delta"))
