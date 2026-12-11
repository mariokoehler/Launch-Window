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
`LW_SAT5_TOP=da` (2026-12-11, the user's: the Gemini direct ascent's Earth-orbit tests on the Saturn V): the direct-ascent
craft on the IU in the SLA's and the CSM's place (`_da_top`).
"""
import math
import os

import bmesh
from mathutils import Matrix, Vector
import bpy

import common
import craft_models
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
TOP = os.environ.get("LW_SAT5_TOP")     # "da": the direct-ascent craft in Apollo's place
if craft_models.SATURN5_ON:              # the model's (craft_models.saturn5): the IU, the SLA, and the CSM on its seat
    _up = craft_models.S5_SEAT - SM[0]
    IU = (craft_models.S5_IU, craft_models.S5_SLA)
    SLA = (craft_models.S5_SLA, craft_models.S5_SEAT)
    SM, CM, LES = ((a + _up, b + _up) for a, b in (SM, CM, LES))
if craft_models.APOLLO_CSM_ON:           # the CSM model's: its heat shield's foot, the docking ring's top, the tower's tip
    SM = (craft_models.S5_SEAT, craft_models.AP_CM_BASE)
    CM = (craft_models.AP_CM_BASE, craft_models.AP_APEX)
    LES = (craft_models.AP_APEX, craft_models.AP_LES_TOP)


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
        if craft_models.APOLLO_LM_ON:                     # (the user's LM: where its own fit in the SLA puts it)
            craft_models.apollo_lm_seat(name)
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
    if not os.environ.get("LW_SAT5_SIMPLE"):
        _csm_detail(col, name, csm, m)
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
    if craft_models.SATURN5_ON:
        craft_models.saturn5(name)
    if craft_models.APOLLO_CSM_ON:
        craft_models.apollo_csm(name)
    if TOP == "da":
        _da_top(col, name, root)
    return root


def _da_top(col, name, root):
    """The direct-ascent craft (lunar_gemini.py's "da", its launch adapter left out) on the IU in the SLA's and the CSM's
    place, its landing module (6.58 m across) on the IU's top (6.6 m): the SLA, the LM, the CSM and the tower hidden, the
    craft (`stack`) under `<name>-csm`, which the clips move as the payload."""
    import lunar_gemini as lg
    for k in ("sla", "csm"):
        top = bpy.data.objects[f"{name}-{k}"]
        for o in [top] + list(top.children_recursive):
            if o.type == "MESH":
                o.hide_render = True
    st = lg.stack("da", col)
    csm = bpy.data.objects[f"{name}-csm"]
    bpy.context.view_layer.update()
    seat = IU[1] - (craft_models.DA_AD if lg.LPM_MODEL else 0.0)     # (the stack's root: where its adapter's foot was)
    st.parent = csm
    st.matrix_parent_inverse = csm.matrix_world.inverted()
    st.matrix_world = root.matrix_world @ Matrix.Translation((0, 0, seat))


def _csm_detail(col, name, csm, m):
    """The CSM in more detail (2026-11-30; LW_SAT5_SIMPLE for the plain one): each piece on the part the clips move, so the
    service module's jettison takes its own along. The service module polished aluminium with its radiator panels, the RCS quads
    with four nozzles each, the S-band high-gain antenna on its boom at the aft end, two scimitar antennas; the command module's
    reflective foil skin, its windows, the hatch's outline and the docking probe on its apex *(placed from photographs)*."""
    import surface
    sm, cm = bpy.data.objects[f"{name}-sm"], bpy.data.objects[f"{name}-cm"]
    alu = surface.metal(f"{name}-alu", (0.86, 0.86, 0.85), roughness=0.27)
    rad = surface.paint(f"{name}-radiator", (0.9, 0.9, 0.88), roughness=0.35, metallic=0.0, panel=(0.35, 1.0), radius=RSM, lines=0.02)
    skin = (surface.metal(f"{name}-cm-polished", (0.9, 0.9, 0.92), roughness=0.25) if surface.ART     # (the art's command module:
            else surface.foil(f"{name}-cm-foil", (0.82, 0.82, 0.84), roughness=0.3))                # polished, satin)
    glass = common.material(f"{name}-glass", (0.02, 0.03, 0.04), roughness=0.05, metallic=0.2, Coat_Weight=0.8)
    if surface.WEAR:                                       # (2026-11-30) used, not new: surface.wear
        surface.wear(alu, "metal", bare=(0.95, 0.95, 0.94))
        surface.wear(rad, "paint", bare=(0.8, 0.8, 0.78))
        if surface.ART:
            surface.wear(skin, "metal", bare=(0.95, 0.95, 0.94), amount=0.6)
    sm.data.materials.clear()
    sm.data.materials.append(alu)
    cm.data.materials.clear()
    cm.data.materials.append(skin)
    surface.bevel(sm, 0.02)
    for k, z in enumerate((SM[0] + 0.05, SM[1] - 0.08)):  # the bulkheads' rims
        common.mesh_object(f"{name}-sm-rim{k}", common.lathe([(RSM + 0.015, z), (RSM + 0.015, z + 0.05)], 96), col, m["black"], sm, smooth_angle=40)
    for k in range(8):                                   # the radiator panels round the upper half, between the quads
        a = k * math.pi / 4 + math.pi / 8 + 0.4
        o = common.mesh_object(f"{name}-sm-rad{k}", common.box((0.03, 0.9, 1.6), (0, 0, 0)), col, rad, sm)
        o.location = ((RSM + 0.012) * math.cos(a), (RSM + 0.012) * math.sin(a), SM[1] - 1.1)
        o.rotation_euler = (0, 0, a)
    for k in range(4):                                   # the quads: four nozzles each (up, down, the two sides)
        q = bpy.data.objects[f"{name}-quad{k}"]
        q.data.materials.clear()
        q.data.materials.append(alu)
        q.parent = sm
        q.matrix_parent_inverse = sm.matrix_world.inverted() if False else q.matrix_parent_inverse
        for j, (rx, ry) in enumerate(((0, 0), (math.pi, 0), (math.pi / 2, 0), (-math.pi / 2, 0))):
            nz = common.mesh_object(f"{name}-quad{k}-n{j}", common.lathe([(0.0, 0.0), (0.04, 0.0), (0.08, 0.16), (0.0, 0.16)], 16), col, m["nozzle"], q,
                                    smooth_angle=50)
            nz.location = (0.1, 0, 0)
            nz.rotation_euler = (rx, ry, 0)
    hg = common.empty(f"{name}-sm-hga", col, sm, (0, 0, 0))   # the high-gain antenna: a boom off the aft end, four dishes on a box
    a = math.radians(200)
    boom = bmesh.new()
    common.beam((RSM * math.cos(a), RSM * math.sin(a), SM[0] + 0.3), ((RSM + 1.3) * math.cos(a), (RSM + 1.3) * math.sin(a), SM[0] - 0.4), 0.04, boom)
    common.mesh_object(f"{name}-sm-hga-boom", boom, col, alu, hg)
    hx = Vector(((RSM + 1.3) * math.cos(a), (RSM + 1.3) * math.sin(a), SM[0] - 0.4))
    common.mesh_object(f"{name}-sm-hga-box", common.box((0.25, 0.25, 0.25), tuple(hx)), col, m["white"], hg)
    for j, (dx, dz) in enumerate(((0.32, 0.32), (-0.32, 0.32), (0.32, -0.32), (-0.32, -0.32))):
        d = common.mesh_object(f"{name}-sm-hga-dish{j}", common.lathe([(0.0, 0.0), (0.15, 0.03), (0.3, 0.1), (0.29, 0.11), (0.0, 0.02)], 24), col,
                               m["white"], hg, smooth_angle=40)
        side = Vector((-math.sin(a), math.cos(a), 0.0))
        d.location = hx + side * dx + Vector((0, 0, dz))
        d.rotation_euler = (0, math.radians(90), a)
    for k, a2 in enumerate((math.radians(60), math.radians(240))):      # the scimitar antennas
        sc = bmesh.new()
        for i in range(8):
            t0, t1 = i / 8, (i + 1) / 8
            p0 = Vector(((RSM + 0.05 + 0.35 * math.sin(math.pi * t0)) * math.cos(a2), (RSM + 0.05 + 0.35 * math.sin(math.pi * t0)) * math.sin(a2),
                         SM[1] - 2.6 + 1.2 * t0))
            p1 = Vector(((RSM + 0.05 + 0.35 * math.sin(math.pi * t1)) * math.cos(a2), (RSM + 0.05 + 0.35 * math.sin(math.pi * t1)) * math.sin(a2),
                         SM[1] - 2.6 + 1.2 * t1))
            common.beam(tuple(p0), tuple(p1), 0.03, sc)
        common.mesh_object(f"{name}-sm-scimitar{k}", sc, col, m["white"], sm)
    h = CM[1] - CM[0]                                    # the command module: windows, the hatch, the probe on the apex
    def cone_r(z):                                       # its radius at height z above its base
        return RSM - (RSM - 0.45) * (z / h)
    for k, (az, z, sz) in enumerate(((math.radians(-90), 1.55, 0.15), (math.radians(-55), 1.75, 0.11), (math.radians(-125), 1.75, 0.11),
                                     (math.radians(-20), 1.5, 0.13), (math.radians(-160), 1.5, 0.13))):
        r = cone_r(z)
        w = common.empty(f"{name}-cm-window{k}", col, cm)
        tilt = (RSM - 0.45) / h
        out = Vector((math.cos(az), math.sin(az), tilt)).normalized()
        w.location = (r * math.cos(az), r * math.sin(az), CM[0] + z)
        w.rotation_euler = Vector((0, 0, 1)).rotation_difference(out).to_euler()
        common.mesh_object(f"{name}-cm-window{k}-pane", common.lathe([(0.0, 0.0), (sz, 0.0), (sz, 0.02), (0.0, 0.02)], 24), col, glass, w, smooth_angle=60)
    hb = bmesh.new()                                     # the hatch's outline, below the middle window
    az = math.radians(-90)
    for i in range(16):
        t0, t1 = 2 * math.pi * i / 16, 2 * math.pi * (i + 1) / 16
        def pt(t):
            z = 0.95 + 0.38 * math.sin(t)
            r = cone_r(z) + 0.01
            a3 = az + 0.24 * math.cos(t)
            return (r * math.cos(a3), r * math.sin(a3), CM[0] + z)
        common.beam(pt(t0), pt(t1), 0.012, hb)
    common.mesh_object(f"{name}-cm-hatch-seam", hb, col, m["black"], cm)
    pr = bmesh.new()
    common.beam((0, 0, CM[1]), (0, 0, CM[1] + 0.55), 0.04, pr)
    common.mesh_object(f"{name}-cm-probe", pr, col, alu, cm)
    common.mesh_object(f"{name}-cm-probe-head", common.lathe([(0.0, CM[1] + 0.5), (0.07, CM[1] + 0.5), (0.0, CM[1] + 0.64)], 16), col, alu, cm, smooth_angle=40)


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
    if not os.environ.get("LW_SAT5_SIMPLE"):
        _lm_detail(col, name, ds, asc, m, folded)
    if craft_models.APOLLO_LM_ON:                         # (the user's LM)
        craft_models.apollo_lm(name, folded)
    return root


def _lm_detail(col, name, ds, asc, m, folded):
    """The LM in more detail (2026-11-30; LW_SAT5_SIMPLE for the plain one), each piece on the stage the clips move: the
    descent stage in crinkled gold foil with black patches, the ladder and porch on the front leg (+X), secondary struts, the
    contact probes under three pads; the ascent stage panelled grey, its triangular windows and square hatch on the front, the
    quads' nozzles, the rendezvous radar dish, the S-band steerable dish, two VHF antennas, the docking hatch's rim on top
    *(placed from photographs)*."""
    import surface
    gold = surface.foil(f"{name}-foil-gold", (0.8, 0.58, 0.22), roughness=0.3)
    black = surface.foil(f"{name}-foil-black", (0.05, 0.05, 0.055), roughness=0.35)
    grey = surface.paint(f"{name}-asc-paint", (0.42, 0.43, 0.44), roughness=0.38, metallic=0.35, panel=(0.9, 0.7), radius=1.8, lines=0.005)
    alu = surface.metal(f"{name}-alu", (0.8, 0.8, 0.78), roughness=0.3)
    glass = common.material(f"{name}-glass", (0.02, 0.03, 0.04), roughness=0.05, metallic=0.2, Coat_Weight=0.8)
    if surface.WEAR:                                       # (2026-11-30) used, not new: the paint and bare metal (the foil has its own)
        surface.wear(grey, "paint", bare=(0.75, 0.75, 0.73))
        surface.wear(alu, "metal", bare=(0.92, 0.92, 0.9))
    body = bpy.data.objects[f"{name}-descent-body"]
    body.data.materials.clear()
    body.data.materials.append(gold)
    for k in (1, 3, 5, 7):                               # black foil on four of the eight faces' lower halves
        a = k * math.pi / 4 + math.pi / 8
        r = 2.1 * math.cos(math.pi / 8) + 0.01
        o = common.mesh_object(f"{name}-descent-patch{k}", common.box((0.02, 1.3, 0.7), (0, 0, 0)), col, black, ds)
        o.location = (r * math.cos(a), r * math.sin(a), 0.45)
        o.rotation_euler = (0, 0, a)
    for k in range(4):
        leg = bpy.data.objects[f"{name}-leg{k}"]
        lb = bmesh.new()                                 # the secondary struts back to the stage
        common.beam((0.0, 0.5, -0.4), (1.6, 0, -1.7), 0.035, lb)
        common.beam((0.0, -0.5, -0.4), (1.6, 0, -1.7), 0.035, lb)
        common.mesh_object(f"{name}-leg{k}-struts2", lb, col, alu, leg)
        if k != 0:                                       # the contact probes (not on the ladder's leg)
            pb = bmesh.new()
            common.beam((2.4, 0, -2.75), (2.4, 0, -4.2), 0.012, pb)
            common.mesh_object(f"{name}-leg{k}-probe", pb, col, alu, leg)
    if not folded:                                       # the ladder down the front leg, the porch at its top
        leg = bpy.data.objects[f"{name}-leg0"]
        lb = bmesh.new()
        for i in range(8):
            t = (i + 0.5) / 8
            p0 = Vector((0.15, 0, -0.15)).lerp(Vector((2.2, 0, -2.4)), t)
            common.beam(tuple(p0 + Vector((0, -0.3, 0))), tuple(p0 + Vector((0, 0.3, 0))), 0.02, lb)
        for y in (-0.3, 0.3):
            common.beam((0.15, y, -0.15), (2.2, y, -2.4), 0.025, lb)
        common.mesh_object(f"{name}-ladder", lb, col, alu, leg)
        common.mesh_object(f"{name}-porch", common.box((0.8, 0.8, 0.05), (2.35, 0, 1.68)), col, alu, ds)
    a_body = bpy.data.objects[f"{name}-ascent-body"]
    a_body.data.materials.clear()
    a_body.data.materials.append(grey)
    front = bpy.data.objects[f"{name}-ascent-front"]
    front.data.materials.clear()
    front.data.materials.append(black)
    for k, y in enumerate((-0.42, 0.42)):                # the two triangular windows, tilted down
        tri = bmesh.new()
        vs = [tri.verts.new(v) for v in ((1.86, y * 0.35, 1.95), (1.86, y * 1.5, 1.95), (1.86, y * 1.0, 1.55))]
        tri.faces.new(vs)
        o = common.mesh_object(f"{name}-window{k}", tri, col, glass, asc)
    common.mesh_object(f"{name}-hatch", common.box((0.02, 0.8, 0.8), (1.86, 0, 0.75)), col, alu, asc)
    for k in range(4):                                   # the quads' nozzles: up, down, the two sides
        q = bpy.data.objects[f"{name}-quad{k}"]
        for j, (rx, ry) in enumerate(((0, 0), (math.pi, 0), (math.pi / 2, 0), (-math.pi / 2, 0))):
            nz = common.mesh_object(f"{name}-quad{k}-n{j}", common.lathe([(0.0, 0.0), (0.035, 0.0), (0.07, 0.14), (0.0, 0.14)], 16), col, m["nozzle"],
                                    q, smooth_angle=50)
            nz.location = (0, 0, 0.25) if j == 0 else ((0, 0, -0.25) if j == 1 else (0, 0.15 * (1 if j == 2 else -1), 0))
            nz.rotation_euler = (rx, ry, 0)
    rr = common.mesh_object(f"{name}-radar", common.lathe([(0.0, 0.0), (0.18, 0.03), (0.38, 0.12), (0.37, 0.13), (0.0, 0.03)], 32), col, alu, asc,
                            smooth_angle=40)
    rr.location = (1.3, 0.0, 2.75)
    rr.rotation_euler = (0, math.radians(60), 0)
    sb = bmesh.new()                                     # the S-band steerable dish on its boom (to the right, up)
    common.beam((-0.6, -1.4, 2.2), (-0.9, -1.9, 3.1), 0.03, sb)
    common.mesh_object(f"{name}-sband-boom", sb, col, alu, asc)
    sd = common.mesh_object(f"{name}-sband", common.lathe([(0.0, 0.0), (0.15, 0.02), (0.32, 0.09), (0.31, 0.1), (0.0, 0.02)], 32), col,
                            m["white"], asc, smooth_angle=40)
    sd.location = (-0.9, -1.9, 3.1)
    sd.rotation_euler = (math.radians(30), 0, 0)
    for k, (x, y) in enumerate(((-0.4, 0.9), (-1.0, -0.5))):    # the VHF antennas
        vb = bmesh.new()
        common.beam((x, y, 2.5), (x * 1.3, y * 1.3, 3.5), 0.012, vb)
        common.mesh_object(f"{name}-vhf{k}", vb, col, alu, asc)
    common.mesh_object(f"{name}-tunnel-rim", common.lathe([(0.55, 3.15), (0.62, 3.15), (0.62, 3.22), (0.55, 3.22)], 32), col, alu, asc,
                       smooth_angle=40)


if __name__ == "__main__":
    build(common.collection("sat5"))
