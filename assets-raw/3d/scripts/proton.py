"""The Proton-K with the Block D (1967-), as it flew Zond 5 and the Soviet lunar and planetary probes:
a first stage of a central oxidizer tank (4.1 m) ringed by six fuel tanks (1.6 m), each carrying an
RD-253 engine; a second and third stage of 4.1 m; the Block D upper stage; a fairing over the
spacecraft, with the escape tower (SAS) when it carries a Soyuz 7K-L1 (Wikipedia's Proton-K and
Proton (rocket family), russianspaceweb.com's Proton pages). About 58 m with the L1. Hypergolic
propellants (UDMH and nitrogen tetroxide): nothing frosts; the vents and a failure's cloud are the
oxide's reddish brown. The paint: light grey, darker bands *(check against colour photographs)*.

`build(col, payload="l1")` returns the root at the first stage's engine exits. Children: `proton-s1`
(the first stage, its outboard modules and engines), `proton-s2`, `proton-s3`, `proton-blockd`, the
fairing's halves `proton-fairing-a/-b` and the tower `proton-sas` (on the fairing), and the payload's
mount `proton-payload` (an empty at the Block D's top).
"""
import math
import os

import bmesh
import bpy

import common
import r7

S1 = (0.0, 21.2)
S2 = (21.2, 35.2)
S3 = (35.2, 41.7)
BLOCKD = (41.7, 47.4)
FAIRING = (46.6, 54.2)
SAS = (54.2, 58.0)
CORE_R = 2.05
OUT_R = 0.8
OUT_AT = 2.85
CG = 15.0


def _materials():
    grey = r7._painted("proton-grey", (0.7, 0.71, 0.69), frost=None)
    return dict(grey=grey, dark=common.material("proton-dark", (0.12, 0.12, 0.12), roughness=0.55),
                metal=common.material("proton-metal", (0.45, 0.45, 0.43), roughness=0.4, metallic=0.75),
                nozzle=common.material("proton-nozzle", (0.08, 0.06, 0.05), roughness=0.4, metallic=0.9),
                white=r7._painted("proton-white", (0.85, 0.85, 0.83), frost=None))


PAYLOAD = os.environ.get("LW_PROTON", "l1")     # "l1": the Soyuz with its escape tower; else a plain fairing (a Luna)


def build(col, name="proton", payload=None):
    payload = payload or PAYLOAD
    m = _materials()
    root = common.empty(name, col)
    s1 = common.empty(f"{name}-s1", col, root)
    common.mesh_object(f"{name}-s1-core", common.lathe([(0.0, 3.2), (CORE_R, 3.2), (CORE_R, S1[1] - 0.4), (1.95, S1[1]), (0.0, S1[1])], 96),
                       col, m["grey"], s1, smooth_angle=30)
    for k in range(6):
        a = 2 * math.pi * k / 6 + math.pi / 6
        mod = common.empty(f"{name}-s1-module{k}", col, s1, (OUT_AT * math.cos(a), OUT_AT * math.sin(a), 0.0))
        body = common.lathe([(0.0, 1.6), (OUT_R, 1.6), (OUT_R, 18.0), (0.55, 19.8), (0.0, 20.2)], 48)
        common.mesh_object(f"{name}-s1-tank{k}", body, col, m["grey"], mod, smooth_angle=35)
        common.mesh_object(f"{name}-s1-skirt{k}", common.lathe([(0.75, 0.6), (0.9, 1.0), (0.85, 1.7)], 40), col, m["metal"], mod,
                           smooth_angle=40)
        ch = common.mesh_object(f"{name}-s1-chamber{k}", r7._chamber(0.62, 1.4), col, m["nozzle"], mod, smooth_angle=50)
        ch.location = (0, 0, 0.0)
        for zb in (6.0, 13.0):
            common.mesh_object(f"{name}-s1-band{k}-{zb}", common.lathe([(OUT_R + 0.008, zb), (OUT_R + 0.008, zb + 0.35)], 48), col,
                               m["dark"], mod, smooth_angle=35)
    common.mesh_object(f"{name}-s1-tail", common.lathe([(0.0, 1.8), (CORE_R * 0.8, 1.8), (CORE_R, 3.2), (0.0, 3.2)], 64), col, m["metal"],
                       s1, smooth_angle=30)
    s2 = common.empty(f"{name}-s2", col, root, (0, 0, S2[0]))
    common.mesh_object(f"{name}-s2-body", common.lathe([(0.0, 0.0), (CORE_R, 0.0), (CORE_R, S2[1] - S2[0]), (0.0, S2[1] - S2[0])], 96),
                       col, m["grey"], s2, smooth_angle=30)
    truss = bmesh.new()
    for k in range(12):
        a = 2 * math.pi * k / 12
        common.beam((1.95 * math.cos(a), 1.95 * math.sin(a), -0.05), (1.95 * math.cos(a + 0.26), 1.95 * math.sin(a + 0.26), 0.9), 0.06, truss)
    common.mesh_object(f"{name}-s2-truss", truss, col, m["metal"], s2)
    for zb in (0.9, 7.0):
        common.mesh_object(f"{name}-s2-band{zb}", common.lathe([(CORE_R + 0.008, zb), (CORE_R + 0.008, zb + 0.4)], 96), col, m["dark"], s2,
                           smooth_angle=30)
    s3 = common.empty(f"{name}-s3", col, s2, (0, 0, S3[0] - S2[0]))
    common.mesh_object(f"{name}-s3-body", common.lathe([(0.0, 0.0), (CORE_R, 0.0), (CORE_R, S3[1] - S3[0]), (0.0, S3[1] - S3[0])], 96),
                       col, m["grey"], s3, smooth_angle=30)
    common.mesh_object(f"{name}-s3-band", common.lathe([(CORE_R + 0.008, 0.2), (CORE_R + 0.008, 0.6)], 96), col, m["dark"], s3, smooth_angle=30)
    bd = common.empty(f"{name}-blockd", col, s3, (0, 0, BLOCKD[0] - S3[0]))
    common.mesh_object(f"{name}-blockd-body", common.lathe([(0.0, 0.0), (CORE_R, 0.0), (1.85, 0.6), (1.85, BLOCKD[1] - BLOCKD[0]),
                                                             (0.0, BLOCKD[1] - BLOCKD[0])], 96), col, m["white"], bd, smooth_angle=30)
    ch = common.mesh_object(f"{name}-blockd-chamber", r7._chamber(0.45, 1.0), col, m["nozzle"], bd, smooth_angle=50)
    ch.location = (0, 0, -0.6)
    common.empty(f"{name}-payload", col, bd, (0, 0, BLOCKD[1] - BLOCKD[0]))
    prof = [(0.0, 0.0), (1.98, 0.0), (1.98, 3.9), (1.5, 5.6), (0.7, FAIRING[1] - FAIRING[0] - 0.3), (0.0, FAIRING[1] - FAIRING[0])]
    for side, half in ((1, "a"), (-1, "b")):
        bm = common.lathe(prof, 64)
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, 0), plane_no=(side, 0, 0), clear_inner=True)
        h = common.mesh_object(f"{name}-fairing-{half}", bm, col, m["white"], bd, smooth_angle=35)
        h.location = (0, 0, FAIRING[0] - BLOCKD[0])
    if payload == "l1":
        sas = common.empty(f"{name}-sas", col, bd, (0, 0, SAS[0] - BLOCKD[0]))
        common.mesh_object(f"{name}-sas-motor", common.lathe([(0.0, 0.0), (0.45, 0.0), (0.45, 2.6), (0.25, 3.4), (0.0, 3.8)], 32), col,
                           m["white"], sas, smooth_angle=40)
        for k in range(4):
            a = math.pi / 4 + k * math.pi / 2
            fin = common.prism([(0.42, 0.2), (0.42, 1.2), (0.9, 0.3), (0.9, 0.2)], 0.05)
            f = common.mesh_object(f"{name}-sas-fin{k}", fin, col, m["white"], sas)
            f.rotation_euler = (0, 0, a)
    return root


def first_stage_exits(name="proton"):
    return [o for o in bpy.data.objects if o.name.startswith(f"{name}-s1-chamber")]


if __name__ == "__main__":
    build(common.collection("proton"))
