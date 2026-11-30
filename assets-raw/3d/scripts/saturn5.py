"""The Saturn V with Apollo (1967-73), from published dimensions (Wikipedia's "Saturn V", "Apollo command and service module",
"Apollo Lunar Module"; NASA's SP-4029 key facts tables; checked 2026-11-30): the S-IC 42 m tall and 10 m across with five F-1s
and four fins; the S-II 24.8 m, 10.1 m across; the S-IVB 17.8 m, 6.6 m across (its conical interstage from the S-II's 10.1 m
included); the instrument unit 0.9 m; the spacecraft-LM adapter 8.5 m, tapering from 6.6 m to 3.9 m; the service module 3.9 m
across; the command module a cone 3.2 m tall and 3.9 m across; the escape tower about 10 m; about 111 m in all. The paint: the
S-IC white with its black roll pattern low and at the intertank, the S-II white, the S-IVB white with black aft quarters
*(the patterns simplified)*.

`build(col, name="sat5")` returns the root at the F-1s' exits. Children named for the clips: `sat5-s1` (the S-IC with its
engines and fins), `sat5-s2`, `sat5-s4` (the S-IVB with its interstage cone, the IU), `sat5-sla` (the adapter, the LM inside it:
`sat5-lm`), `sat5-csm` (service and command modules), `sat5-les` (the escape tower). `lm(col)` builds the lunar module on its own.
"""
import math

import bmesh
import bpy

import common
import r7

R1, R2, R4, RSM = 5.05, 5.05, 3.3, 1.955
S1 = (0.0, 42.0)
S2 = (42.0, 66.8)
S4 = (66.8, 84.6)
S4_CONE = 5.6           # the S-II/S-IVB interstage cone's height
IU = (84.6, 85.5)
SLA = (85.5, 94.0)
SM = (94.0, 97.9)
CM = (97.9, 101.1)
LES = (101.1, 111.2)


def _materials(name):
    return {
        "white": common.material(f"{name}-white", (0.88, 0.88, 0.86), roughness=0.45),
        "black": common.material(f"{name}-black", (0.05, 0.05, 0.05), roughness=0.5),
        "metal": common.material(f"{name}-metal", (0.62, 0.62, 0.6), roughness=0.35, metallic=0.85),
        "silver": common.material(f"{name}-silver", (0.8, 0.8, 0.78), roughness=0.38, metallic=0.4),   # (a mirror read black in space)
        "nozzle": common.material(f"{name}-nozzle", (0.08, 0.06, 0.05), roughness=0.4, metallic=0.9),
        "red": common.material(f"{name}-red", (0.6, 0.12, 0.08), roughness=0.5),
        "gold": common.material(f"{name}-gold", (0.75, 0.52, 0.18), roughness=0.4, metallic=1.0),
    }


def _band(col, name, parent, m, r, z0, z1, quarters=False):
    """A black band round the stage (or alternating black quarters: the roll pattern)."""
    if not quarters:
        common.mesh_object(name, common.lathe([(r + 0.01, z0), (r + 0.01, z1)], 96), col, m["black"], parent, smooth_angle=30)
        return
    for k in (0, 2):                                  # two opposite quarters black, two white
        b = bmesh.new()
        segs = 24
        a0 = k * math.pi / 2
        bot = [b.verts.new(((r + 0.015) * math.cos(a0 + (math.pi / 2) * i / segs), (r + 0.015) * math.sin(a0 + (math.pi / 2) * i / segs), z0))
               for i in range(segs + 1)]
        top = [b.verts.new(((r + 0.015) * math.cos(a0 + (math.pi / 2) * i / segs), (r + 0.015) * math.sin(a0 + (math.pi / 2) * i / segs), z1))
               for i in range(segs + 1)]
        for i in range(segs):
            b.faces.new((bot[i], bot[i + 1], top[i + 1], top[i]))
        common.mesh_object(f"{name}{k}", b, col, m["black"], parent, smooth_angle=30)


def build(col, name="sat5", with_lm=True):
    m = _materials(name)
    root = common.empty(name, col)
    s1 = common.empty(f"{name}-s1", col, root)
    common.mesh_object(f"{name}-s1-body", common.lathe([(0.0, 1.5), (R1 + 0.3, 1.5), (R1, 3.0), (R1, S1[1]), (0.0, S1[1])], 96), col,
                       m["white"], s1, smooth_angle=30)
    _band(col, f"{name}-s1-roll", s1, m, R1, 3.0, 9.0, quarters=True)
    _band(col, f"{name}-s1-inter", s1, m, R1, 23.0, 27.0, quarters=True)
    _band(col, f"{name}-s1-top", s1, m, R1, 39.5, 42.0, quarters=True)
    for k in range(5):                                   # the F-1s: one in the middle, four round it under their fairings
        a = math.pi / 4 + (k - 1) * math.pi / 2
        x, y = (0.0, 0.0) if k == 0 else (3.2 * math.cos(a), 3.2 * math.sin(a))
        e = common.mesh_object(f"{name}-f1-{k}", r7._chamber(1.85, 5.8), col, m["nozzle"], s1, smooth_angle=50)
        e.location = (x, y, 0.0)
        if k:
            fair = common.mesh_object(f"{name}-fairing{k}", common.lathe([(0.0, 1.5), (1.4, 1.5), (1.2, 8.0), (0.0, 9.0)], 32), col,
                                      m["white"], s1, smooth_angle=40)
            fair.location = (R1 * math.cos(a), R1 * math.sin(a), 0.0)
            fin = [(R1 + 0.6, 1.5), (R1 + 0.6, 6.5), (R1 + 3.3, 3.5), (R1 + 3.3, 1.5)]
            f = common.mesh_object(f"{name}-fin{k}", common.prism(fin, 0.25), col, m["white"], s1)
            f.rotation_euler = (0, 0, a)
    s2 = common.empty(f"{name}-s2", col, root)
    common.mesh_object(f"{name}-s2-body", common.lathe([(0.0, S2[0]), (R2, S2[0]), (R2, S2[1]), (0.0, S2[1])], 96), col, m["white"], s2,
                       smooth_angle=30)
    _band(col, f"{name}-s2-aft", s2, m, R2, S2[0], S2[0] + 1.0)
    for k in range(5):
        a = math.pi / 4 + (k - 1) * math.pi / 2
        x, y = (0.0, 0.0) if k == 0 else (2.0 * math.cos(a), 2.0 * math.sin(a))
        e = common.mesh_object(f"{name}-j2-{k}", r7._chamber(1.0, 3.4), col, m["nozzle"], s2, smooth_angle=50)
        e.location = (x, y, S2[0])
        e.hide_render = True                              # (inside the interstage until the S-IC goes)
    s4 = common.empty(f"{name}-s4", col, root)
    common.mesh_object(f"{name}-s4-cone", common.lathe([(R2, S4[0]), (R4, S4[0] + S4_CONE)], 96), col, m["white"], s4, smooth_angle=30)
    common.mesh_object(f"{name}-s4-body", common.lathe([(0.0, S4[0] + S4_CONE), (R4, S4[0] + S4_CONE), (R4, S4[1]), (0.0, S4[1])], 96), col,
                       m["white"], s4, smooth_angle=30)
    _band(col, f"{name}-s4-roll", s4, m, R4, S4[0] + S4_CONE, S4[0] + S4_CONE + 4.0, quarters=True)
    for k in (1, -1):                                    # its auxiliary propulsion modules
        apm = common.mesh_object(f"{name}-apm{k}", common.box((0.8, 1.2, 2.2), (0, 0, 0)), col, m["black"], s4)
        apm.location = (0, k * (R4 + 0.3), S4[0] + S4_CONE + 1.5)
    e = common.mesh_object(f"{name}-s4-j2", r7._chamber(1.0, 3.4), col, m["nozzle"], s4, smooth_angle=50)
    e.location = (0, 0, S4[0] + S4_CONE)
    common.mesh_object(f"{name}-iu", common.lathe([(0.0, IU[0]), (R4, IU[0]), (R4, IU[1]), (0.0, IU[1])], 96), col, m["metal"], s4,
                       smooth_angle=30)
    sla = common.empty(f"{name}-sla", col, root)
    for k in range(4):                                   # the adapter's four panels (they open in orbit)
        p = common.empty(f"{name}-sla-panel{k}", col, sla, (R4 * math.cos(k * math.pi / 2 + math.pi / 4), R4 * math.sin(k * math.pi / 2 + math.pi / 4),
                                                             SLA[0]))
        b = common.lathe([(R4 - 0.02, SLA[0]), (RSM, SLA[1])], 96)
        a = k * math.pi / 2 + math.pi / 4
        for side, ang in ((1, a - math.pi / 4), (-1, a + math.pi / 4)):
            bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(0, 0, 0),
                                   plane_no=(side * -math.sin(ang), side * math.cos(ang), 0), clear_inner=True)
        o = common.mesh_object(f"{name}-sla-skin{k}", b, col, m["white"], p, smooth_angle=30)
        o.location = (-p.location.x, -p.location.y, -SLA[0])
    if with_lm:
        l = lm(col, sla, name=f"{name}-lm", folded=True)
        l.location = (0, 0, SLA[0] + 0.6)
    csm = common.empty(f"{name}-csm", col, root)
    common.mesh_object(f"{name}-sm", common.lathe([(0.0, SM[0]), (RSM, SM[0]), (RSM, SM[1]), (0.0, SM[1])], 96), col, m["silver"], csm,
                       smooth_angle=30)
    for k in range(4):                                   # the radiator panels and the thruster quads
        a = k * math.pi / 2
        q = common.mesh_object(f"{name}-quad{k}", common.box((0.35, 0.6, 0.6), (0, 0, 0)), col, m["metal"], csm)
        q.location = ((RSM + 0.15) * math.cos(a + 0.4), (RSM + 0.15) * math.sin(a + 0.4), SM[1] - 1.0)
    e = common.mesh_object(f"{name}-sps", r7._chamber(1.25, 2.9), col, m["nozzle"], csm, smooth_angle=50)
    e.location = (0, 0, SM[0] - 2.75)                    # (its exit the origin: the bell hangs below the service module, in the adapter)
    common.mesh_object(f"{name}-cm", common.lathe([(0.0, CM[0]), (RSM, CM[0]), (RSM - 0.05, CM[0] + 0.3), (0.45, CM[1]), (0.0, CM[1])], 96), col,
                       m["white"], csm, smooth_angle=30)
    les = common.empty(f"{name}-les", col, csm)
    tower = bmesh.new()
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        common.beam((0.55 * math.cos(a), 0.55 * math.sin(a), CM[1] - 0.2), (0.35 * math.cos(a), 0.35 * math.sin(a), CM[1] + 3.0), 0.06, tower)
    for i in range(4):
        z = CM[1] + 0.75 * i
        for k in range(4):
            a, b2 = math.pi / 4 + k * math.pi / 2, math.pi / 4 + (k + 1) * math.pi / 2
            common.beam((0.45 * math.cos(a), 0.45 * math.sin(a), z + 0.37), (0.45 * math.cos(b2), 0.45 * math.sin(b2), z), 0.04, tower)
    common.mesh_object(f"{name}-les-tower", tower, col, m["red"], les)
    motor = common.lathe([(0.0, CM[1] + 3.0), (0.33, CM[1] + 3.0), (0.33, LES[1] - 1.8), (0.2, LES[1] - 0.8), (0.06, LES[1] - 0.1), (0.0, LES[1])], 32)
    common.mesh_object(f"{name}-les-motor", motor, col, m["white"], les, smooth_angle=40)
    return root


def lm(col, parent=None, name="lm", folded=False):
    """The lunar module (about 7 m tall on its legs, 9.4 m across them): the descent stage an octagon in gold foil with four
    legs and footpads (folded up in the adapter), the ascent stage above it (grey and black, its windows and docking hatch on
    top) *(drawn simply)*."""
    m = _materials(name)
    root = common.empty(name, col, parent)
    ds = common.empty(f"{name}-descent", col, root)
    common.mesh_object(f"{name}-descent-body", common.lathe([(0.0, 0.0), (2.1, 0.0), (2.1, 1.65), (0.0, 1.65)], 8), col, m["gold"], ds)
    e = common.mesh_object(f"{name}-descent-engine", r7._chamber(0.75, 1.0), col, m["nozzle"], ds, smooth_angle=50)
    e.location = (0, 0, 0.0)
    for k in range(4):
        a = k * math.pi / 2
        leg = common.empty(f"{name}-leg{k}", col, ds, (2.0 * math.cos(a), 2.0 * math.sin(a), 1.3))
        leg.rotation_euler = (0, 0, a)
        lb = bmesh.new()
        common.beam((0, 0, 0), (2.4, 0, -2.6), 0.08, lb)
        common.beam((-0.1, 0, -1.0), (2.4, 0, -2.6), 0.05, lb)
        common.mesh_object(f"{name}-leg{k}-strut", lb, col, m["metal"], leg)
        pad = common.mesh_object(f"{name}-pad{k}", common.lathe([(0.0, 0.0), (0.47, 0.0), (0.42, 0.12), (0.0, 0.14)], 24), col, m["metal"], leg,
                                 smooth_angle=40)
        pad.location = (2.4, 0, -2.75)
        if folded:
            leg.rotation_euler = (0, math.radians(-133), a)       # (folded up along the stage, inside the adapter)
    asc = common.empty(f"{name}-ascent", col, root, (0, 0, 1.7))
    common.mesh_object(f"{name}-ascent-body", common.lathe([(0.0, 0.0), (1.6, 0.0), (1.9, 1.2), (1.5, 2.6), (0.0, 2.8)], 8), col, m["metal"],
                       asc, smooth_angle=10)
    common.mesh_object(f"{name}-ascent-front", common.box((0.3, 1.6, 1.3), (1.7, 0.0, 1.4)), col, m["black"], asc)
    common.mesh_object(f"{name}-tunnel", common.lathe([(0.0, 2.7), (0.55, 2.7), (0.55, 3.2), (0.0, 3.2)], 24), col, m["metal"], asc,
                       smooth_angle=40)
    ae = common.mesh_object(f"{name}-ascent-engine", r7._chamber(0.35, 0.5), col, m["nozzle"], asc, smooth_angle=50)
    ae.location = (0, 0, 0.0)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        q = common.mesh_object(f"{name}-quad{k}", common.box((0.3, 0.3, 0.5), (0, 0, 0)), col, m["metal"], asc)
        q.location = (2.0 * math.cos(a), 2.0 * math.sin(a), 1.6)
    return root


if __name__ == "__main__":
    build(common.collection("sat5"))
