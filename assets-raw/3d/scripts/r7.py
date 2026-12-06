"""The R-7 as the Sputnik launcher (8K71PS, 1957): a core stage (Block A) and four strap-ons
(Blocks B, V, G, D) in the "packet", a short nose fairing over the satellite. The R-7 family's
later rockets (Vostok, Voskhod, Luna, Soyuz) add upper stages to this.

Sizes (Wikipedia's Sputnik (rocket), russianspaceweb.com's 8K71PS and R-7 pages, This Day in
Aviation): 29.17 m overall; the core about 28 m and 2.95 m at its widest; the strap-ons 19.2 to
19.6 m long and 2.68 m across at the base, tapering to a point that leans on the core's waist;
10.3 m across the base with the strap-ons' fins. The shapes between are from drawings of the
rocket (plausible, not surveyed): the core narrow where the strap-ons' noses meet it, widening
above into its oxygen tank, the strap-ons' inner sides straight along the core and their outer
sides tapering.

Engines: each strap-on an RD-107 (four main chambers, two steering verniers on its outer side),
the core an RD-108 (four main chambers, four verniers). Oxygen above, kerosene below, in every
block: the oxygen tanks frost (`frost_level` in each material, as Juno I's).

`build(col)` returns the root empty, its origin on the axis at the nozzles' exits. Children named
for the clips: `r7-core` (with the fairing and the satellite on it), `r7-strapon0..3`,
`r7-fairing`, `r7-sputnik` (the sphere and its four antennas, folded under the fairing).

`UPPER` picks what rides on the core: "sputnik" (the 8K71PS above) or "vostok" (the Vostok-L/K: the
Block E upper stage on its open truss, `r7-blocke`, the Vostok spacecraft, `r7-vostok`, and the fairing
over its sphere, `r7-vfairing-a/-b`; about 38 m), or "sputnik2" (Sputnik 2 on its frame on the core,
`r7-sp2`, which never left it, under a longer fairing, `r7-sp2fairing-a/-b`), or "luna" (the 8K72 Luna:
the Block E as the Vostok's, the E-1 probe on it, `r7-luna`, under a cone in two halves,
`r7-lfairing-a/-b`; about 34 m), or "molniya" (the 8K78 Molniya: the Block I on the Block E's truss, as `r7-blocke`,
and over it a long fairing, `r7-lfairing-a/-b`, round the Block L and the probe, `r7-luna`; about 43 m), or
"molniya-l" (the Block L alone on the core's top as `r7-blocke`, the probe on it: for the burn out of parking
orbit, the Block I long gone). The Molniya's probe is `LW_R7_PROBE`'s (venera.py's "venera-7"). A clip script sets
it before building.

With `craft_models.R7_ON` (`LW_R7_MODEL`, default on) the core, the four blocks, and the Sputnik's fairing and satellite
are the user's model's (craft_models.r7), our empties still the parts that move; its core is 0.83 m shorter than ours, so
every upper stage's station comes down by that (the block at the end of this file). With it, `LW_SPUTNIK2_MODEL` (default
on) puts the user's Sputnik 2 on the core in place of ours (craft_models.sputnik2): its adapter and satellite under `r7-sp2`,
its fairing in one piece under `r7-sp2fairing`. With it, `LW_VOSTOK_MODEL` (default on) builds the "vostok" upper (never
the Voskhod's) from the R-7 Vostok's model (craft_models.r7's `vostok`, vostok_ship.py's): its own core and blocks, its
Block E and fairing on our `r7-blocke`, its spacecraft turned so the entry hatch is behind the fairing's window (its
sphere's centre on ours: our `VOSTOK_AT`, 30.22 with the model, puts its instrument module's flange on the Block E's rim,
31.73). With it, `LW_LUNA2_MODEL` (default on) builds the "luna" upper with the E-1 (never Luna 3's E-2A, `LW_LUNA_PROBE`
"e2a": the model's fairing can't hold it) from the R-7 Vostok's core and blocks and the user's Luna 2 (craft_models.r7's
`luna2`): its Block E, its one-piece fairing (`r7-lfairing-model` on a holder `r7-lfairing`) and its sphere under our
`r7-luna`, moved onto the sphere's centre. On the Baikonur pad (baikonur.py, in
the scene before the rocket is built) the packet turns 225 degrees about its axis, the blocks between the pad's arms:
`PACKET_YAW` (the last build's turn; strap-on k stands at k * 90 degrees plus it).
"""
import math
import os

import bmesh
import bpy
from mathutils import Matrix, Vector

import common
import craft_models

HEIGHT = 29.17
CORE_PROFILE = [            # (radius, z) up the core, from its engine section to the fairing's base
    (0.0, 1.05), (0.98, 1.05), (1.03, 1.6), (1.03, 17.6),
    (1.06, 18.8), (1.22, 20.2), (1.475, 21.6), (1.475, 25.3),
    (1.32, 26.0), (1.12, 26.6), (1.06, 27.0), (0.0, 27.0),
]
CORE_LOX = (19.0, 25.4)     # where the core's oxygen tank frosts (its upper, wide part)
STRAP_R = 1.34              # a strap-on's radius at its base
STRAP_TOP = 19.4            # its nose
STRAP_BASE = 1.2            # its engine section's foot
STRAP_AT = 2.30             # its axis from the core's, at the base
STRAP_LOX = (8.0, 18.6)     # its oxygen tank: the cone (kerosene in the straight lower part)
NOSE_AT = 1.25              # where a strap-on's nose meets the core (from the axis)
FAIRING_BASE = 27.0
EXIT_Z = 0.0                # the nozzles' exits
CHAMBER_R = 0.30            # a main chamber's exit radius
CG = 9.5                    # the fuelled packet's centre of mass above the exits (estimate)
GRIP_Z = 15.6               # where the support trusses hold the strap-ons (the load points)
STRAP_TAPER = 4.6           # where a strap-on's cone starts
STRAP_VENT = (1.95, 15.0)   # its oxygen vent, on its outer side: radius from the rocket's axis, height
CORE_VENT_R = 1.5           # the core's vents, under its upper ring
PACKET_YAW = 0.0            # the packet's turn about its axis (on the Baikonur pad, baikonur.YAW)
MODEL = craft_models.R7_ON
LUNA2 = craft_models.LUNA2_ON and os.environ.get("LW_LUNA_PROBE") != "e2a"     # (the "luna" upper: the user's Luna 2)
LUNA3 = craft_models.LUNA3_ON and os.environ.get("LW_LUNA_PROBE") == "e2a"     # (or the user's Luna 3 on Luna 2's Block E)
MOLNIYA = craft_models.MOLNIYA_ON  # (the "molniya" and "molniya-l" uppers: the user's R-7 Molniya)
SOYUZ7K = MODEL and MOLNIYA and craft_models.SOYUZ7K_ON   # (the "soyuz" upper: the user's 11A511 and 7K-OK)
MODEL_FROST = []            # (the model's frost sockets and bands, set by `build`)
UPPER = os.environ.get("LW_R7_UPPER", "sputnik")   # a clip script for the Vostok sets it
BLOCKE = (28.2, 31.0)       # the Block E's tank section (on its truss from the core's top)
BLOCKE_R = 1.33
VOSTOK_AT = 31.05           # the Vostok's instrument module's aft end
VFAIRING = (33.0, 38.3)


def _materials():
    grey = (0.14, 0.16, 0.13) if MODEL else (0.47, 0.48, 0.46)    # (the model's grey-green: its textures' median, linear)
    paint = _painted("r7-paint", grey, frost=None)
    return dict(
        core=_painted("r7-core-paint", grey, frost=CORE_LOX),
        strap=_painted("r7-strap-paint", grey, frost=STRAP_LOX),
        paint=paint,
        dark=common.material("r7-dark", (0.09, 0.09, 0.09), roughness=0.55),
        tail=common.material("r7-tail", (0.36, 0.37, 0.37), roughness=0.45, metallic=0.6),
        nozzle=common.material("r7-nozzle", (0.08, 0.06, 0.05), roughness=0.4, metallic=0.9),
        sphere=common.material("r7-sputnik", (0.92, 0.92, 0.9), roughness=0.22, metallic=1.0),
        whip=common.material("r7-whip", (0.7, 0.7, 0.7), roughness=0.25, metallic=1.0),
    )


def _painted(name, color, frost):
    """Light grey paint, a little uneven; a frost band (bottom, top) when the block carries oxygen."""
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    coords = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(coords.outputs["Object"], sep.inputs[0])
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 2.5
    noise.inputs["Detail"].default_value = 8.0
    nt.links.new(coords.outputs["Object"], noise.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.3
    ramp.color_ramp.elements[0].color = (color[0] * 0.9, color[1] * 0.9, color[2] * 0.88, 1)
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = (*color, 1)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    bsdf.inputs["Roughness"].default_value = 0.5
    bsdf.inputs["Coat Weight"].default_value = 0.15
    c = ramp.outputs["Color"]
    import os
    if not os.environ.get("LW_PAINT_SIMPLE"):            # (2026-11-30) panel lines, uneven shine, a little grime
        import surface
        vec = surface.around(nt, 1.5)
        br = nt.nodes.new("ShaderNodeTexBrick")
        br.offset = 0.5
        br.inputs["Scale"].default_value = 1.0
        br.inputs["Mortar Size"].default_value = 0.018
        br.inputs["Brick Width"].default_value = 1.2
        br.inputs["Row Height"].default_value = 1.6
        nt.links.new(vec, br.inputs["Vector"])
        line = br.outputs["Fac"]
        inv = nt.nodes.new("ShaderNodeMath")
        inv.operation = "SUBTRACT"
        inv.inputs[0].default_value = 1.0
        nt.links.new(line, inv.inputs[1])
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.3
        bump.inputs["Distance"].default_value = 0.004
        nt.links.new(inv.outputs[0], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
        lined = nt.nodes.new("ShaderNodeMix")
        lined.data_type = "RGBA"
        nt.links.new(line, lined.inputs["Factor"])
        nt.links.new(c, lined.inputs[6])
        lined.inputs[7].default_value = (color[0] * 0.4, color[1] * 0.4, color[2] * 0.4, 1)
        grime = nt.nodes.new("ShaderNodeTexNoise")       # streaks of grime down the body
        stretch = nt.nodes.new("ShaderNodeMapping")
        stretch.inputs["Scale"].default_value = (5.0, 5.0, 0.35)
        nt.links.new(coords.outputs["Object"], stretch.inputs["Vector"])
        nt.links.new(stretch.outputs["Vector"], grime.inputs["Vector"])
        grime.inputs["Scale"].default_value = 1.2
        grime.inputs["Detail"].default_value = 6.0
        dirty = nt.nodes.new("ShaderNodeMix")
        dirty.data_type = "RGBA"
        dirty.blend_type = "MULTIPLY"
        gm = nt.nodes.new("ShaderNodeMapRange")
        gm.inputs["From Min"].default_value = 0.45
        gm.inputs["From Max"].default_value = 0.75
        gm.inputs["To Min"].default_value = 0.0
        gm.inputs["To Max"].default_value = 0.6
        nt.links.new(grime.outputs["Fac"], gm.inputs["Value"])
        nt.links.new(gm.outputs["Result"], dirty.inputs["Factor"])
        nt.links.new(lined.outputs[2], dirty.inputs[6])
        dirty.inputs[7].default_value = (0.45, 0.43, 0.4, 1)
        c = dirty.outputs[2]
        rn = nt.nodes.new("ShaderNodeTexNoise")          # the shine: blotchy, a little streaked
        rn.inputs["Scale"].default_value = 3.0
        nt.links.new(stretch.outputs["Vector"], rn.inputs["Vector"])
        rr = nt.nodes.new("ShaderNodeMapRange")
        rr.inputs["To Min"].default_value = 0.32
        rr.inputs["To Max"].default_value = 0.6
        nt.links.new(rn.outputs["Fac"], rr.inputs["Value"])
        nt.links.new(rr.outputs["Result"], bsdf.inputs["Roughness"])
    if frost is not None:
        c = common._frost(nt, coords, sep, bsdf, c, frost, 0.5)
    nt.links.new(c, bsdf.inputs["Base Color"])
    mat.diffuse_color = (*color, 1)
    return mat


def _strapon_mesh():
    """A strap-on: round at the base, its cone leaning so its inner side runs straight up the
    core and its nose meets the core's waist. Built round its own axis at the origin, the core
    on its -X side."""
    prof = [(0.0, STRAP_BASE), (STRAP_R - 0.08, STRAP_BASE), (STRAP_R, STRAP_BASE + 0.25),
            (STRAP_R, 4.6)]
    steps = 14
    for i in range(1, steps + 1):
        u = i / steps
        z = 4.6 + (STRAP_TOP - 0.9 - 4.6) * u
        r = STRAP_R + (0.34 - STRAP_R) * (u ** 0.92)
        prof.append((r, z))
    prof += [(0.22, STRAP_TOP - 0.45), (0.1, STRAP_TOP - 0.12), (0.0, STRAP_TOP)]
    bm = common.lathe(prof, 64)
    # lean: the axis slides towards the core with height, so the nose lands at NOSE_AT
    shift = STRAP_AT - NOSE_AT
    for v in bm.verts:
        u = max(0.0, (v.co.z - 4.6) / (STRAP_TOP - 4.6))
        # the inner side stays straight: slide by what the taper took off that side
        v.co.x -= shift * u
    return bm


def _chamber(r_exit, length):
    return common.lathe([(0.0, length + 0.05), (r_exit * 0.42, length + 0.05), (r_exit * 0.45, length),
                         (r_exit * 0.62, length * 0.55), (r_exit, 0.0), (r_exit * 0.93, 0.0),
                         (r_exit * 0.55, length * 0.55), (0.0, length * 0.55)], 20)


def build(col, name="r7", upper=None):
    global PACKET_YAW, MODEL_FROST
    upper = upper or UPPER
    PACKET_YAW = 0.0
    if bpy.data.objects.get("bk-root") is not None:     # the Baikonur pad: turned as its mount is
        import baikonur
        PACKET_YAW = baikonur.YAW
    m = _materials()
    root = common.empty(name, col)

    # the core and its engine section
    core = common.mesh_object(f"{name}-core", common.lathe(CORE_PROFILE, 96), col, m["core"], root,
                              smooth_angle=35)
    for k, (dx, dy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        ch = common.mesh_object(f"{name}-core-chamber{k}", _chamber(CHAMBER_R, 1.05), col, m["nozzle"], core,
                                smooth_angle=50)
        ch.location = (0.36 * dx, 0.36 * dy, EXIT_Z)
    for k in range(4):                                  # four verniers between the strap-ons
        a = math.pi / 4 + k * math.pi / 2
        v = common.mesh_object(f"{name}-core-vernier{k}", _chamber(0.13, 0.55), col, m["nozzle"], core,
                               smooth_angle=50)
        v.location = (0.86 * math.cos(a), 0.86 * math.sin(a), EXIT_Z + 0.35)
    # a dark band where the core's tank sections join (the inter-tank ring), and the instrument ring
    for zb, zt, r in ((18.0, 18.4, 1.045), (25.55, 25.8, 1.43)):
        common.mesh_object(f"{name}-core-band{zb}", common.lathe([(r, zb), (r, zt)], 96), col, m["dark"], core,
                           smooth_angle=35)

    if upper in ("vostok", "voskhod"):
        _vostok_upper(col, name, m, core, upper == "voskhod")
    if upper == "sputnik2":
        _sputnik2_upper(col, name, m, core)
    if upper == "luna":
        _luna_upper(col, name, m, core)
    if upper in ("molniya", "molniya-l"):
        _molniya_upper(col, name, m, core, upper == "molniya-l")
    if upper == "soyuz":                                # the Soyuz (11A511): the Block I, the 7K-OK under its fairing, the escape tower
        import soyuz
        blocke = _blocki(col, name, m, core)
        ship = soyuz.build(col, "ok", blocke, name="soyuz")[0]
        ship.location = (0, 0, BLOCKI[1] - FAIRING_BASE + 0.3)
        for pv in soyuz.panels("soyuz"):                  # (folded inside the fairing, unseen: they'd poke through ours)
            if craft_models.SOYUZ7K_ON:                   # (the model's wings stowed: they follow the pivots)
                pv.rotation_euler.y = math.pi / 2
                continue
            for o in [pv] + list(pv.children_recursive):
                o.hide_render = True
        _fairing_halves(col, name, m, blocke, SFAIRING)
        sas = common.empty(f"{name}-sas", col, blocke, (0, 0, SFAIRING[1] - FAIRING_BASE))
        tb = bmesh.new()
        common.beam((0, 0, -0.1), (0, 0, 2.6), 0.16, tb)
        common.mesh_object(f"{name}-sas-rod", tb, col, m["paint"], sas)
        common.mesh_object(f"{name}-sas-motor", common.lathe([(0.0, 2.6), (0.45, 2.6), (0.45, 5.6), (0.25, 6.4), (0.0, 6.6)], 32), col,
                           m["paint"], sas, smooth_angle=35)
        if SOYUZ7K:                                       # (the model's Block I, adapter, fairing and tower; the ship on its seat)
            ship.location.z = craft_models.soyuz_upper(name, PACKET_YAW)
    if upper == "lk":                                   # the Soyuz-L: the Block I, the LK under the Molniya's fairing
        import lk
        blocke = _blocki(col, name, m, core)
        lkr = lk.build(col, blocke, name="lk")
        lkr.location = (0, 0, BLOCKI[1] - FAIRING_BASE + 0.3)
        _fairing_halves(col, name, m, blocke)
        if MODEL and craft_models.L3LK_ON:               # (the user's Block I and the Soyuz-L's adapter and fairing; the LK on it)
            lkr.location.z = craft_models.lk_upper(name, PACKET_YAW)
    # the fairing and the satellite under it (the Sputnik's)
    fair = [(1.06, FAIRING_BASE), (1.04, FAIRING_BASE + 0.25), (0.62, HEIGHT - 0.55),
            (0.3, HEIGHT - 0.12), (0.0, HEIGHT)]
    fairing = common.mesh_object(f"{name}-fairing", common.lathe([(0.0, FAIRING_BASE)] + fair, 64), col,
                                 m["paint"], core, smooth_angle=40)
    sat = common.empty(f"{name}-sputnik", col, core, (0, 0, FAIRING_BASE + 0.45))
    sphere = bmesh.new()
    bmesh.ops.create_uvsphere(sphere, u_segments=48, v_segments=24, radius=0.29)
    common.mesh_object(f"{name}-sputnik-sphere", sphere, col, m["sphere"], sat, smooth_angle=80)
    for k in range(4):                                  # the antennas, swept back along the cone
        a = math.pi / 4 + k * math.pi / 2
        whip = common.empty(f"{name}-sputnik-whip{k}", col, sat, (0.2 * math.cos(a), 0.2 * math.sin(a), 0.1))
        whip.rotation_euler = (0, 0, a)
        rod = bmesh.new()
        common.beam((0, 0, 0), (0, 0, -2.4), 0.022, rod)
        r = common.mesh_object(f"{name}-sputnik-rod{k}", rod, col, m["whip"], whip)
        # folded: swept back and in, under the fairing's cone (deployment swings them out to 35 deg)
        whip.rotation_euler = (0, math.radians(-12), a)

    if upper in ("vostok", "voskhod", "sputnik2", "luna", "molniya", "molniya-l", "lk", "soyuz"):
        for o in [fairing, sat] + list(sat.children_recursive):
            bpy.data.objects.remove(o, do_unlink=True)
    # the strap-ons, round the core at 90 degrees, their verniers and fins outboard
    for k in range(4):
        a = k * math.pi / 2 + PACKET_YAW
        holder = common.empty(f"{name}-strapon{k}", col, root,
                              (STRAP_AT * math.cos(a), STRAP_AT * math.sin(a), 0.0))
        holder.rotation_euler = (0, 0, a + math.pi)     # its -X towards the core... turned so +X faces in
        body = common.mesh_object(f"{name}-strapon{k}-body", _strapon_mesh(), col, m["strap"], holder,
                                  smooth_angle=35)
        body.rotation_euler = (0, 0, math.pi)            # the lean towards the core (its local -X is outward)
        for j, (dx, dy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
            ch = common.mesh_object(f"{name}-strapon{k}-chamber{j}", _chamber(CHAMBER_R, 1.15), col,
                                    m["nozzle"], holder, smooth_angle=50)
            ch.location = (0.38 * dx, 0.38 * dy, EXIT_Z)
        for j, dy in enumerate((-0.75, 0.75)):           # two verniers, outboard
            v = common.mesh_object(f"{name}-strapon{k}-vernier{j}", _chamber(0.14, 0.6), col, m["nozzle"],
                                   holder, smooth_angle=50)
            v.location = (-1.0, dy, EXIT_Z + 0.4)
        # the air fin (a stabilizer with its rudder), outboard at the foot
        fin = [(-STRAP_R + 0.05, STRAP_BASE + 0.1), (-STRAP_R + 0.05, STRAP_BASE + 3.2),
               (-2.85, STRAP_BASE + 1.0), (-2.85, STRAP_BASE + 0.1)]
        common.mesh_object(f"{name}-strapon{k}-fin", common.prism(fin, 0.08), col, m["tail"], holder)
        # the tail skirt round the chambers
        skirt = common.lathe([(STRAP_R - 0.08, STRAP_BASE), (STRAP_R - 0.2, STRAP_BASE - 0.15),
                              (STRAP_R - 0.25, STRAP_BASE - 0.15)], 48)
        common.mesh_object(f"{name}-strapon{k}-skirt", skirt, col, m["tail"], holder)
    MODEL_FROST = craft_models.r7(name, PACKET_YAW, upper == "sputnik", upper == "vostok" and craft_models.VOSTOK_ON,
                                  luna2=upper == "luna" and (LUNA2 or LUNA3),
                                  molniya=(upper in ("molniya", "molniya-l") and MOLNIYA) or (upper == "soyuz" and SOYUZ7K)
                                  or (upper == "voskhod" and craft_models.VOSKHOD_ON)
                                  or (upper == "lk" and craft_models.L3LK_ON)) if MODEL else []
    if upper == "sputnik2" and craft_models.SPUTNIK2_ON:     # the user's Sputnik 2, its fairing one piece (`-sp2fairing`)
        craft_models.sputnik2(name, PACKET_YAW)
    return root


def _blocke(col, name, m, core):
    """The Block E on its open truss from the core's top (it lit through the truss: hot staging)."""
    blocke = common.empty(f"{name}-blocke", col, core, (0, 0, FAIRING_BASE))
    truss = bmesh.new()
    for k in range(8):
        a = 2 * math.pi * k / 8
        b = a + math.pi / 8
        common.beam((1.0 * math.cos(a), 1.0 * math.sin(a), 0.0),
                    (1.15 * math.cos(b), 1.15 * math.sin(b), BLOCKE[0] - FAIRING_BASE), 0.07, truss)
    common.mesh_object(f"{name}-blocke-truss", truss, col, m["tail"], blocke)
    z0, z1 = BLOCKE[0] - FAIRING_BASE, BLOCKE[1] - FAIRING_BASE
    body = common.lathe([(0.0, z0), (1.18, z0), (BLOCKE_R, z0 + 0.4), (BLOCKE_R, z1), (0.0, z1)], 64)
    common.mesh_object(f"{name}-blocke-body", body, col, m["core"], blocke, smooth_angle=30)
    common.mesh_object(f"{name}-blocke-band", common.lathe([(BLOCKE_R + 0.01, z1 - 0.35), (BLOCKE_R + 0.01, z1 - 0.1)], 64),
                       col, m["dark"], blocke, smooth_angle=30)
    ch = common.mesh_object(f"{name}-blocke-chamber", _chamber(0.42, 0.9), col, m["nozzle"], blocke, smooth_angle=50)
    ch.location = (0, 0, z0 - 0.75)
    return blocke


def _vostok_upper(col, name, m, core, voskhod=False):
    """The Block E on its truss, the Vostok, the fairing over the sphere. The Voskhod's: the Molniya's Block I, the whole ship
    under a longer fairing (`VOSTOK_AT`, `VFAIRING` set for it when `LW_R7_UPPER` is "voskhod")."""
    import vostok_ship
    blocke = _blocki(col, name, m, core) if voskhod else _blocke(col, name, m, core)
    model = craft_models.VOSTOK_ON and not voskhod
    ship, sphere, module = vostok_ship.build(col, blocke, name=f"{name}-vostok", model=model)
    ship.location = (0, 0, VOSTOK_AT - FAIRING_BASE)
    if model:                                           # (the model's hatch behind its fairing's window)
        ship.rotation_euler = (0, 0, PACKET_YAW - ship["lw_model_yaw"])
    fz0, fz1 = VFAIRING[0] - FAIRING_BASE, VFAIRING[1] - FAIRING_BASE
    prof = [(0.0, fz0), (1.32, fz0), (1.32, fz0 + 2.6), (0.9, fz0 + 3.9), (0.35, fz1 - 0.2), (0.0, fz1)]
    if voskhod:
        prof = [(0.0, fz0), (1.36, fz0), (1.36, fz0 + 3.6), (0.95, fz1 - 1.1), (0.35, fz1 - 0.2), (0.0, fz1)]
    for side, half in ((1, "a"), (-1, "b")):
        bm = common.lathe(prof, 64)
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, 0), plane_no=(side, 0, 0), clear_inner=True)
        common.mesh_object(f"{name}-vfairing-{half}", bm, col, m["paint"], blocke, smooth_angle=35)
    if voskhod and MODEL and craft_models.VOSKHOD_ON:   # (the user's Voskhod: its Block I, adapter and fairing; the front to the blister)
        ship.rotation_euler = (0, 0, PACKET_YAW - ship["lw_model_yaw"])
        craft_models.voskhod_upper(name, PACKET_YAW, vostok_ship.VOSKHOD == "airlock")


SP2 = 4.0                   # Sputnik 2's height on the core


def _sputnik2_upper(col, name, m, core):
    """Sputnik 2 on its conical frame (the sphere at the top, the radiation instrument, the cabin at
    the bottom), fixed to the core, and its fairing in two halves."""
    sp2 = common.empty(f"{name}-sp2", col, core, (0, 0, FAIRING_BASE))
    frame = bmesh.new()
    for k in range(6):
        a = 2 * math.pi * k / 6
        common.beam((0.95 * math.cos(a), 0.95 * math.sin(a), 0.0), (0.18 * math.cos(a), 0.18 * math.sin(a), SP2 - 0.7), 0.05, frame)
    for zz, rr in ((0.6, 0.83), (1.8, 0.62), (2.8, 0.4)):
        for k in range(6):
            a, b = 2 * math.pi * k / 6, 2 * math.pi * (k + 1) / 6
            common.beam((rr * math.cos(a), rr * math.sin(a), zz), (rr * math.cos(b), rr * math.sin(b), zz), 0.035, frame)
    common.mesh_object(f"{name}-sp2-frame", frame, col, m["tail"], sp2)
    common.mesh_object(f"{name}-sp2-cabin", common.lathe([(0.0, 0.15), (0.34, 0.15), (0.34, 0.95), (0.25, 1.1), (0.0, 1.1)], 48),
                       col, m["sphere"], sp2, smooth_angle=40)
    common.mesh_object(f"{name}-sp2-instrument", common.lathe([(0.0, 1.5), (0.22, 1.5), (0.22, 2.3), (0.0, 2.3)], 32),
                       col, m["whip"], sp2, smooth_angle=40)
    ball = bmesh.new()
    bmesh.ops.create_uvsphere(ball, u_segments=40, v_segments=20, radius=0.29)
    b = common.mesh_object(f"{name}-sp2-sphere", ball, col, m["sphere"], sp2, smooth_angle=80)
    b.location = (0, 0, SP2 - 0.4)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        rod = bmesh.new()
        common.beam((0.2 * math.cos(a), 0.2 * math.sin(a), SP2 - 0.3), (0.95 * math.cos(a), 0.95 * math.sin(a), SP2 - 2.4), 0.02, rod)
        common.mesh_object(f"{name}-sp2-whip{k}", rod, col, m["whip"], sp2)
    prof = [(0.0, 0.0), (1.07, 0.0), (1.07, 0.5), (0.95, 1.2), (0.62, SP2 - 0.4), (0.3, SP2 + 0.2), (0.0, SP2 + 0.45)]
    for side, half in ((1, "a"), (-1, "b")):
        bm = common.lathe(prof, 64)
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, 0), plane_no=(side, 0, 0), clear_inner=True)
        common.mesh_object(f"{name}-sp2fairing-{half}", bm, col, m["paint"], sp2, smooth_angle=35)


def strapons(name="r7"):
    return [bpy.data.objects[f"{name}-strapon{k}"] for k in range(4)]


def chamber_exits(name="r7"):
    """Every main chamber's exit object (for flames): the core's four and each strap-on's four."""
    return [o for o in bpy.data.objects if o.name.startswith(f"{name}-") and "-chamber" in o.name and "-blocke" not in o.name
            and "-blockl" not in o.name]



LUNA_AT = 31.85             # the E-1's centre, on its adapter above the Block E
LFAIRING = (31.0, 34.2)


def _luna_upper(col, name, m, core):
    """The Block E, the E-1 probe on a short adapter, and the cone over it in two halves."""
    import luna_probe
    blocke = _blocke(col, name, m, core)
    z1 = BLOCKE[1] - FAIRING_BASE
    common.mesh_object(f"{name}-luna-adapter", common.lathe([(0.0, z1), (0.9, z1), (0.3, LUNA_AT - FAIRING_BASE - 0.5),
                                                            (0.0, LUNA_AT - FAIRING_BASE - 0.5)], 48), col, m["tail"], blocke,
                       smooth_angle=40)
    if os.environ.get("LW_LUNA_PROBE") == "e2a":                  # Luna 3's (luna3_probe.py), under the same cone
        import luna3_probe
        probe = luna3_probe.build(col, blocke, name=f"{name}-luna")
    else:
        probe = luna_probe.build(col, blocke, name=f"{name}-luna")
    probe.location = (0, 0, LUNA_AT - FAIRING_BASE)
    if os.environ.get("LW_LUNA_PROBE") != "e2a":
        luna_probe.set_open(0.0, name=f"{name}-luna")
    fz0, fz1 = LFAIRING[0] - FAIRING_BASE, LFAIRING[1] - FAIRING_BASE
    prof = [(0.0, fz0), (BLOCKE_R, fz0), (BLOCKE_R - 0.05, fz0 + 0.3), (0.55, fz1 - 0.5), (0.2, fz1 - 0.1), (0.0, fz1)]
    for side, half in ((1, "a"), (-1, "b")):
        bm = common.lathe(prof, 64)
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, 0), plane_no=(side, 0, 0), clear_inner=True)
        common.mesh_object(f"{name}-lfairing-{half}", bm, col, m["paint"], blocke, smooth_angle=35)



BLOCKI = (28.2, 34.9)       # the Molniya's Block I (2.66 m across, about 6.7 m)
BLOCKL = 1.2                # the Block L's radius, about 2.4 m across *(check)*, about 3 m long
SFAIRING = (34.9, 44.2)     # the Soyuz's fairing over the 7K-OK (about 8 m of ship) *(its length a guess)*
MFAIRING = (34.9, 42.5)     # the fairing over the Block L and the probe *(check its length)*
if UPPER == "voskhod":       # the Voskhod on the Block I, its fairing over the whole ship (its backup retro included)
    VOSTOK_AT = BLOCKI[1] + 0.05
    VFAIRING = (BLOCKI[1], BLOCKI[1] + 6.6)


def _probe_on(col, parent, name, z):
    import venera
    kind = os.environ.get("LW_R7_PROBE", "venera-7")
    probe = venera.build(col, parent, name=f"{name}-luna", kind=kind)
    probe.location = (0, 0, z)
    return probe


def _blockl(col, name, m, parent, z0, as_blocke):
    """The Block L: a short cylinder on its truss, its engine under it; the probe's adapter on top."""
    root = common.empty(f"{name}-blocke" if as_blocke else f"{name}-blockl", col, parent, (0, 0, z0))
    common.mesh_object(f"{name}-blockl-body", common.lathe([(0.0, 0.6), (BLOCKL, 0.6), (BLOCKL, 3.0), (0.6, 3.4), (0.0, 3.4)], 48), col,
                       m["core"], root, smooth_angle=30)
    t = bmesh.new()
    for k in range(6):
        a = 2 * math.pi * k / 6
        common.beam((1.1 * math.cos(a), 1.1 * math.sin(a), 0.0), (0.9 * math.cos(a), 0.9 * math.sin(a), 0.6), 0.05, t)
    common.mesh_object(f"{name}-blockl-truss", t, col, m["tail"], root)
    ch = common.mesh_object(f"{name}-blocke-chamber" if as_blocke else f"{name}-blockl-chamber", _chamber(0.3, 0.7), col, m["nozzle"], root,
                            smooth_angle=50)
    ch.location = (0, 0, 0.05)
    return root


def _molniya_upper(col, name, m, core, l_only):
    if l_only:
        bl = _blockl(col, name, m, core, FAIRING_BASE + 0.3, True)
        probe = _probe_on(col, bl, name, 3.45)
        if MOLNIYA:                                   # (the user's Block L alone, the probe on its payload plane)
            probe.location.z = craft_models.molniya_upper(name, PACKET_YAW, True)
        return
    blocke = common.empty(f"{name}-blocke", col, core, (0, 0, FAIRING_BASE))
    truss = bmesh.new()
    for k in range(8):
        a = 2 * math.pi * k / 8
        b = a + math.pi / 8
        common.beam((1.0 * math.cos(a), 1.0 * math.sin(a), 0.0), (1.15 * math.cos(b), 1.15 * math.sin(b), BLOCKI[0] - FAIRING_BASE), 0.07, truss)
    common.mesh_object(f"{name}-blocke-truss", truss, col, m["tail"], blocke)
    z0, z1 = BLOCKI[0] - FAIRING_BASE, BLOCKI[1] - FAIRING_BASE
    common.mesh_object(f"{name}-blocke-body", common.lathe([(0.0, z0), (1.18, z0), (1.33, z0 + 0.4), (1.33, z1), (0.0, z1)], 64), col, m["core"],
                       blocke, smooth_angle=30)
    common.mesh_object(f"{name}-blocke-band", common.lathe([(1.34, z1 - 0.35), (1.34, z1 - 0.1)], 64), col, m["dark"], blocke, smooth_angle=30)
    ch = common.mesh_object(f"{name}-blocke-chamber", _chamber(0.42, 0.9), col, m["nozzle"], blocke, smooth_angle=50)
    ch.location = (0, 0, z0 - 0.75)
    bl = _blockl(col, name, m, blocke, z1, False)
    probe = _probe_on(col, bl, name, 3.45)
    _fairing_halves(col, name, m, blocke)
    if MOLNIYA:                                       # (the user's Block I, Block L and fairing; the probe on its payload plane)
        probe.location.z = craft_models.molniya_upper(name, PACKET_YAW, False)


def _blocki(col, name, m, core):
    """The Block I on its truss (the Molniya's and the Voskhod's third stage), named as the Block E."""
    blocke = common.empty(f"{name}-blocke", col, core, (0, 0, FAIRING_BASE))
    truss = bmesh.new()
    for k in range(8):
        a = 2 * math.pi * k / 8
        b = a + math.pi / 8
        common.beam((1.0 * math.cos(a), 1.0 * math.sin(a), 0.0), (1.15 * math.cos(b), 1.15 * math.sin(b), BLOCKI[0] - FAIRING_BASE), 0.07, truss)
    common.mesh_object(f"{name}-blocke-truss", truss, col, m["tail"], blocke)
    z0, z1 = BLOCKI[0] - FAIRING_BASE, BLOCKI[1] - FAIRING_BASE
    common.mesh_object(f"{name}-blocke-body", common.lathe([(0.0, z0), (1.18, z0), (1.33, z0 + 0.4), (1.33, z1), (0.0, z1)], 64), col, m["core"],
                       blocke, smooth_angle=30)
    common.mesh_object(f"{name}-blocke-band", common.lathe([(1.34, z1 - 0.35), (1.34, z1 - 0.1)], 64), col, m["dark"], blocke, smooth_angle=30)
    ch = common.mesh_object(f"{name}-blocke-chamber", _chamber(0.42, 0.9), col, m["nozzle"], blocke, smooth_angle=50)
    ch.location = (0, 0, z0 - 0.75)
    return blocke


def _fairing_halves(col, name, m, blocke, span=None):
    fz0, fz1 = ((span or MFAIRING)[0] - FAIRING_BASE, (span or MFAIRING)[1] - FAIRING_BASE)
    prof = [(0.0, fz0), (1.36, fz0), (1.36, fz1 - 2.2), (0.9, fz1 - 0.8), (0.35, fz1 - 0.15), (0.0, fz1)]
    for side, half in ((1, "a"), (-1, "b")):
        bm = common.lathe(prof, 64)
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, 0), plane_no=(side, 0, 0), clear_inner=True)
        common.mesh_object(f"{name}-lfairing-{half}", bm, col, m["paint"], blocke, smooth_angle=35)


if MODEL:                   # the model's stations: its core's top plate 0.83 m lower than ours, every upper stage with it
    _DROP = craft_models.R7_FAIRING_Z - FAIRING_BASE
    FAIRING_BASE = craft_models.R7_FAIRING_Z
    BLOCKE = (BLOCKE[0] + _DROP, BLOCKE[1] + _DROP)
    BLOCKI = (BLOCKI[0] + _DROP, BLOCKI[1] + _DROP)
    VFAIRING = (VFAIRING[0] + _DROP, VFAIRING[1] + _DROP)
    LFAIRING = (LFAIRING[0] + _DROP, LFAIRING[1] + _DROP)
    SFAIRING = (SFAIRING[0] + _DROP, SFAIRING[1] + _DROP)
    MFAIRING = (MFAIRING[0] + _DROP, MFAIRING[1] + _DROP)
    VOSTOK_AT += _DROP
    if UPPER == "voskhod" and craft_models.VOSKHOD_ON:  # (the user's Voskhod: its ship's separation plane on the model's adapter)
        import vostok_ship as _vs
        VOSTOK_AT = craft_models.VH_SP - (_vs.MODULE + _vs.SPHERE_R - 0.12 - (craft_models.VH_SA_C - craft_models.VH_SP))
    LUNA_AT += _DROP
    STRAP_AT, STRAP_TOP, STRAP_TAPER, NOSE_AT = 2.52, 19.6, 8.5, 1.45
    CHAMBER_R = 0.454
    CORE_LOX, STRAP_LOX = craft_models.R7_CORE_LOX, craft_models.R7_BLOCK_LOX
    STRAP_VENT, CORE_VENT_R = (2.5, 15.0), 1.6


if __name__ == "__main__":
    col = common.collection("r7")
    build(col)
