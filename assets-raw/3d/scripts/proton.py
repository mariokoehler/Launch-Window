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

With `LW_PROTON_MODEL` (default on) the user's Proton-K (craft_models.proton_k) in place of our meshes, the stations
its own. The halves' `open_dir` says which way each opens (ours along +-X, the model's along +-Y). `PLAIN` picks the
plain fairing's head with the model: "ours" (our halves, for payloads wider than its fairing: the Lunas' footpads,
the Mars craft) or "model" (its planetary fairing: the Veneras, the pad).
"""
import math
import os

import bmesh
import bpy

import common
import craft_models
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
MODEL = craft_models.PROTON_ON
if MODEL:                                       # the model's stations (the fairing's length ours, for our halves)
    S1, S2, S3 = (0.0, craft_models.PK_S2), (craft_models.PK_S2, craft_models.PK_S3), (craft_models.PK_S3, craft_models.PK_S3_TOP)
    BLOCKD = (craft_models.PK_BD, craft_models.PK_TOP)
    FAIRING = (craft_models.PK_FAIRING, craft_models.PK_FAIRING + FAIRING[1] - FAIRING[0])
    SAS = (craft_models.PK_SAS, craft_models.PK_SAS_TIP)
    OUT_AT = craft_models.PK_TANK_C
PLAIN = "ours"                                  # the plain fairing with the model: "ours" or "model" (its planetary one)


def _blockd_detail(col, bd, m, name):
    """The Block D in more detail (2026-11-30; the same outline): its shell open at the aft end, where the toroidal fuel tank,
    the oxidizer sphere's lower dome and the engine's thrust frame show inside the skirt; rings at the shell's joints, the two
    attitude-control pods (SOZ) on the sides with their small nozzles, a cable tunnel along the shell, a pair of whip antennas
    (russianspaceweb.com's Block D page and photographs for the arrangement; the details plausible, not measured)."""
    import surface
    top = BLOCKD[1] - BLOCKD[0]
    common.mesh_object(f"{name}-blockd-body", common.lathe([(CORE_R, 0.0), (1.85, 0.6), (1.85, top), (0.0, top)], 96), col, m["white"], bd,
                       smooth_angle=30)
    inner = common.material(f"{name}-blockd-inner", (0.05, 0.05, 0.05), roughness=0.7)
    common.mesh_object(f"{name}-blockd-inside", common.lathe([(1.84, 2.4), (1.84, 0.62), (CORE_R - 0.01, 0.01)], 96), col, inner, bd,
                       smooth_angle=30)                    # the shell's inner face, dark
    tank = surface.paint(f"{name}-blockd-tank", (0.62, 0.62, 0.6), roughness=0.4, metallic=0.4, panel=(0.6, 0.9), radius=1.2)
    dome = common.lathe([(0.0, 1.05)] + [(1.75 * math.sin(math.radians(a)), 2.4 - 1.35 * math.cos(math.radians(a))) for a in range(10, 91, 10)],
                        64)
    common.mesh_object(f"{name}-blockd-dome", dome, col, tank, bd, smooth_angle=60)
    tor = bmesh.new()                                       # the toroidal fuel tank round the engine
    bmesh.ops.create_circle(tor, cap_ends=False, segments=24, radius=0.38)
    for v in tor.verts:
        v.co = (v.co.x + 1.05, 0.0, v.co.y + 0.85)
    bmesh.ops.spin(tor, geom=tor.verts[:] + tor.edges[:], cent=(0, 0, 0), axis=(0, 0, 1), angle=2 * math.pi, steps=48, use_duplicate=False)
    bmesh.ops.remove_doubles(tor, verts=tor.verts[:], dist=1e-4)
    common.mesh_object(f"{name}-blockd-torus", tor, col, tank, bd, smooth_angle=60)
    frame = bmesh.new()                                     # the thrust frame: struts from the torus' inner side to the engine's top
    for k in range(8):
        a = 2 * math.pi * k / 8
        common.beam((0.72 * math.cos(a), 0.72 * math.sin(a), 0.85), (0.3 * math.cos(a + 0.4), 0.3 * math.sin(a + 0.4), 0.35), 0.035, frame)
        common.beam((1.82 * math.cos(a), 1.82 * math.sin(a), 0.7), (1.4 * math.cos(a), 1.4 * math.sin(a), 0.95), 0.03, frame)
    common.mesh_object(f"{name}-blockd-frame", frame, col, m["metal"], bd)
    common.mesh_object(f"{name}-blockd-mount", common.lathe([(0.32, 0.3), (0.32, 0.45), (0.0, 0.45)], 32), col, m["metal"], bd, smooth_angle=40)
    for z in (0.6, 2.4, top - 0.12):                        # rings at the joints
        common.mesh_object(f"{name}-blockd-ring{z:.1f}", common.lathe([(1.865, z - 0.05), (1.87, z), (1.865, z + 0.05)], 96), col, m["metal"],
                           bd, smooth_angle=60)
    for k, side in enumerate((1, -1)):                      # the SOZ pods
        pod = common.mesh_object(f"{name}-blockd-soz{k}", common.box((0.42, 0.6, 1.1), (0.0, 0.0, 0.0)), col, m["grey"], bd)
        pod.location = (0.0, side * 2.02, 1.25)
        bevel = pod.modifiers.new("bevel", "BEVEL")
        bevel.width = 0.05
        bevel.segments = 2
        for j, (dx, dz) in enumerate(((0.0, -0.62), (0.12, -0.62), (-0.12, -0.62), (0.0, 0.3))):
            n = common.mesh_object(f"{name}-blockd-soz{k}-n{j}", r7._chamber(0.045, 0.12), col, m["nozzle"], bd, smooth_angle=50)
            if j < 3:
                n.location = (dx, side * 2.02, 1.25 + dz)
            else:
                n.location = (0.0, side * 2.25, 1.25 + dz)
                n.rotation_euler = (side * math.radians(90), 0, 0)
    tunnel = common.mesh_object(f"{name}-blockd-tunnel", common.box((0.16, 0.1, top - 0.9), (0.0, 0.0, 0.0)), col, m["grey"], bd)
    tunnel.location = (1.89, 0.0, 0.6 + (top - 0.9) / 2 + 0.15)
    whips = bmesh.new()
    for a in (math.radians(45), math.radians(225)):
        common.beam((1.86 * math.cos(a), 1.86 * math.sin(a), top - 0.6), (2.4 * math.cos(a), 2.4 * math.sin(a), top + 0.3), 0.008, whips)
    common.mesh_object(f"{name}-blockd-whips", whips, col, m["metal"], bd)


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
    if os.environ.get("LW_BLOCKD_SIMPLE"):
        common.mesh_object(f"{name}-blockd-body", common.lathe([(0.0, 0.0), (CORE_R, 0.0), (1.85, 0.6), (1.85, BLOCKD[1] - BLOCKD[0]),
                                                                 (0.0, BLOCKD[1] - BLOCKD[0])], 96), col, m["white"], bd, smooth_angle=30)
    else:
        _blockd_detail(col, bd, m, name)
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
    for half, d in (("a", (1.0, 0.0, 0.0)), ("b", (-1.0, 0.0, 0.0))):
        bpy.data.objects[f"{name}-fairing-{half}"]["open_dir"] = d
    if MODEL:
        craft_models.proton_k(name, "l1" if payload == "l1" else "planetary" if PLAIN == "model" else "ours")
    return root


def first_stage_exits(name="proton"):
    return [o for o in bpy.data.objects if o.name.startswith(f"{name}-s1-chamber")]


if __name__ == "__main__":
    build(common.collection("proton"))
