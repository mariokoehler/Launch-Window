"""Materials with some life in them, for the detailed craft (soyuz_hq.py first): the meshes are lathes and boxes without UVs, so
the patterns are mapped round the hull in cylindrical coordinates from each object's own space (`around`: the angle times a
radius across, the height up), which keeps pads and panel lines square on a cylinder, a cone or a sphere's belly.

- `blanket`: thermal blankets: quilted pads (a brick pattern's cells) puffed by a bump, their stitched seams darker and
  rougher, a soft cloth sheen, a little mottling;
- `paint`: painted metal: panel lines (thin, darker, a slight groove), the colour and the roughness a little uneven;
- `metal`: bare metal, fully metallic, its shine streaked;
- `foil`: crinkled metal foil (gold or silver), its highlights broken up by a noise bump;
- `bevel(obj, width)`: rounded edges on a mesh (a Bevel modifier, normals kept smooth), so its edges catch the light.
"""
import math
import os

import bpy

import common


def _nodes(name, color, roughness, metallic=0.0):
    m = common.material(name, color, roughness=roughness, metallic=metallic)
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    for n in [n for n in nt.nodes if n.type not in ("BSDF_PRINCIPLED", "OUTPUT_MATERIAL")]:
        nt.nodes.remove(n)                                 # (rebuilt each time: common.material reuses a material by name)
    return m, nt, b


def around(nt, radius=1.2, sphere=False):
    """Cylindrical coordinates in the object's space: (angle * radius, z, 0); returns the output socket. `sphere`: the height
    is the latitude's arc instead (atan2(z, the distance from the axis) * radius), so pads keep their size to the poles of a
    sphere centred on the object's origin."""
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    at = nt.nodes.new("ShaderNodeMath")
    at.operation = "ARCTAN2"
    nt.links.new(sep.outputs["Y"], at.inputs[0])
    nt.links.new(sep.outputs["X"], at.inputs[1])
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = radius
    nt.links.new(at.outputs[0], mul.inputs[0])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(mul.outputs[0], comb.inputs["X"])
    if sphere:
        rr = nt.nodes.new("ShaderNodeVectorMath")         # the distance from the axis
        rr.operation = "LENGTH"
        xy = nt.nodes.new("ShaderNodeCombineXYZ")
        nt.links.new(sep.outputs["X"], xy.inputs["X"])
        nt.links.new(sep.outputs["Y"], xy.inputs["Y"])
        nt.links.new(xy.outputs[0], rr.inputs[0])
        lat = nt.nodes.new("ShaderNodeMath")
        lat.operation = "ARCTAN2"
        nt.links.new(sep.outputs["Z"], lat.inputs[0])
        nt.links.new(rr.outputs["Value"], lat.inputs[1])
        arc = nt.nodes.new("ShaderNodeMath")
        arc.operation = "MULTIPLY"
        arc.inputs[1].default_value = radius
        nt.links.new(lat.outputs[0], arc.inputs[0])
        nt.links.new(arc.outputs[0], comb.inputs["Y"])
        # (round the poles the pads' width shrinks with the circles of latitude: scale the angle by cos(latitude))
        cos = nt.nodes.new("ShaderNodeMath")
        cos.operation = "COSINE"
        nt.links.new(lat.outputs[0], cos.inputs[0])
        w = nt.nodes.new("ShaderNodeMath")
        w.operation = "MULTIPLY"
        nt.links.new(mul.outputs[0], w.inputs[0])
        nt.links.new(cos.outputs[0], w.inputs[1])
        nt.links.new(w.outputs[0], comb.inputs["X"])
    else:
        nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
    return comb.outputs[0]


def _noise(nt, vec, scale, detail=4.0):
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = detail
    nt.links.new(vec, n.inputs["Vector"])
    return n


def _ramp_value(nt, src, lo, hi):
    """Map a 0..1 value to lo..hi."""
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = lo
    mr.inputs["To Max"].default_value = hi
    nt.links.new(src, mr.inputs["Value"])
    return mr.outputs["Result"]


def _mix_color(nt, fac, a, b):
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    if isinstance(fac, float):
        mx.inputs["Factor"].default_value = fac
    else:
        nt.links.new(fac, mx.inputs["Factor"])
    for i, c in ((6, a), (7, b)):
        if isinstance(c, tuple):
            mx.inputs[i].default_value = (*c[:3], 1)
        else:
            nt.links.new(c, mx.inputs[i])
    return mx.outputs[2]


def blanket(name, color, pad=0.28, radius=1.2, puff=0.35, sheen=0.35, sphere=False):
    """Quilted thermal blanket: pads `pad` metres square round a hull of about `radius` (`sphere`: a sphere's, around()'s)."""
    m, nt, b = _nodes(name, color, 0.85)
    vec = around(nt, radius, sphere)
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5
    br.inputs["Scale"].default_value = 1.0 / pad
    br.inputs["Mortar Size"].default_value = 0.03
    br.inputs["Mortar Smooth"].default_value = 1.0                # (a soft fall-off: the pads round into the stitching)
    br.inputs["Brick Width"].default_value = 1.0
    br.inputs["Row Height"].default_value = 1.0
    nt.links.new(vec, br.inputs["Vector"])
    seam = br.outputs["Fac"]                               # 1 on the stitching, 0 on the pads
    inv = nt.nodes.new("ShaderNodeMath")
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1.0
    nt.links.new(seam, inv.inputs[1])
    bump = nt.nodes.new("ShaderNodeBump")                  # the pads puffed out between the seams
    bump.inputs["Strength"].default_value = puff
    bump.inputs["Distance"].default_value = 0.035
    nt.links.new(inv.outputs[0], bump.inputs["Height"])
    fine = _noise(nt, vec, 60.0, 8.0)                      # the cloth's weave, faint
    bump2 = nt.nodes.new("ShaderNodeBump")
    bump2.inputs["Strength"].default_value = 0.08
    nt.links.new(fine.outputs["Fac"], bump2.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bump2.inputs["Normal"])
    nt.links.new(bump2.outputs["Normal"], b.inputs["Normal"])
    mott = _noise(nt, vec, 1.6)                            # uneven: sun-faded patches
    base = _mix_color(nt, mott.outputs["Fac"], tuple(c * 0.85 for c in color), tuple(min(1.0, c * 1.12) for c in color))
    col = _mix_color(nt, seam, base, tuple(c * 0.78 for c in color))
    nt.links.new(col, b.inputs["Base Color"])
    nt.links.new(_ramp_value(nt, seam, 0.82, 0.95), b.inputs["Roughness"])
    b.inputs["Sheen Weight"].default_value = sheen
    b.inputs["Sheen Roughness"].default_value = 0.5
    return m


def paint(name, color, roughness=0.45, metallic=0.3, panel=(0.9, 0.6), radius=1.2, lines=0.012, grime=0.12):
    """Painted metal: panel lines on a `panel` (across, up) grid, the colour and roughness a little uneven."""
    m, nt, b = _nodes(name, color, roughness, metallic)
    vec = around(nt, radius)
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.0
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = lines
    br.inputs["Brick Width"].default_value = panel[0]
    br.inputs["Row Height"].default_value = panel[1]
    nt.links.new(vec, br.inputs["Vector"])
    line = br.outputs["Fac"]
    inv = nt.nodes.new("ShaderNodeMath")
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1.0
    nt.links.new(line, inv.inputs[1])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.25
    bump.inputs["Distance"].default_value = 0.004
    nt.links.new(inv.outputs[0], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    mott = _noise(nt, vec, 4.0)
    base = _mix_color(nt, mott.outputs["Fac"], tuple(c * (1 - grime) for c in color), tuple(min(1.0, c * (1 + grime * 0.5)) for c in color))
    col = _mix_color(nt, line, base, tuple(c * 0.45 for c in color))
    nt.links.new(col, b.inputs["Base Color"])
    rough = _noise(nt, vec, 9.0)                           # blotches, and streaks along the hull (handling, wiping)
    stretch = nt.nodes.new("ShaderNodeMapping")
    stretch.inputs["Scale"].default_value = (14.0, 0.8, 1.0)
    nt.links.new(vec, stretch.inputs["Vector"])
    streak = _noise(nt, stretch.outputs["Vector"], 3.0, 6.0)
    both = nt.nodes.new("ShaderNodeMath")
    both.operation = "MULTIPLY_ADD"
    both.inputs[2].default_value = 0.0
    nt.links.new(rough.outputs["Fac"], both.inputs[0])
    nt.links.new(streak.outputs["Fac"], both.inputs[1])
    nt.links.new(_ramp_value(nt, both.outputs[0], roughness - 0.12, roughness + 0.2), b.inputs["Roughness"])
    return m


def metal(name, color=(0.75, 0.75, 0.73), roughness=0.22):
    """Bare metal: fully metallic, its roughness streaked (machining, handling), so its reflections break up."""
    m, nt, b = _nodes(name, color, roughness, 1.0)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    stretch = nt.nodes.new("ShaderNodeMapping")
    stretch.inputs["Scale"].default_value = (1.0, 1.0, 12.0)
    nt.links.new(tc.outputs["Object"], stretch.inputs["Vector"])
    streak = _noise(nt, stretch.outputs["Vector"], 6.0, 6.0)
    nt.links.new(_ramp_value(nt, streak.outputs["Fac"], roughness - 0.08, roughness + 0.14), b.inputs["Roughness"])
    return m


def foil(name, color=(0.78, 0.56, 0.22), roughness=0.25, crinkle=3.5):
    """Crinkled metal foil: large wrinkles (a stretched Voronoi's ridges) and finer crumpling (noise) break its highlights into
    facets and patches, its colour a little uneven where the sun catches it."""
    m, nt, b = _nodes(name, color, roughness, 1.0)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vo = nt.nodes.new("ShaderNodeTexVoronoi")
    vo.feature = "DISTANCE_TO_EDGE"
    vo.inputs["Scale"].default_value = crinkle
    vo.inputs["Randomness"].default_value = 1.0
    warp = _noise(nt, tc.outputs["Object"], 2.0, 3.0)    # (the cells' edges wander: wrinkles, not tiles)
    add = nt.nodes.new("ShaderNodeVectorMath")
    add.operation = "MULTIPLY_ADD"
    add.inputs[1].default_value = (0.35, 0.35, 0.35)
    nt.links.new(warp.outputs["Color"], add.inputs[0])
    nt.links.new(tc.outputs["Object"], add.inputs[2])
    nt.links.new(add.outputs[0], vo.inputs["Vector"])
    fine = _noise(nt, tc.outputs["Object"], crinkle * 6, 8.0)
    big = nt.nodes.new("ShaderNodeBump")
    big.inputs["Strength"].default_value = 0.9
    big.inputs["Distance"].default_value = 0.05
    nt.links.new(vo.outputs["Distance"], big.inputs["Height"])
    small = nt.nodes.new("ShaderNodeBump")
    small.inputs["Strength"].default_value = 0.35
    nt.links.new(fine.outputs["Fac"], small.inputs["Height"])
    nt.links.new(big.outputs["Normal"], small.inputs["Normal"])
    nt.links.new(small.outputs["Normal"], b.inputs["Normal"])
    tint = _noise(nt, tc.outputs["Object"], 1.5, 2.0)
    nt.links.new(_mix_color(nt, tint.outputs["Fac"], tuple(c * 0.75 for c in color), tuple(min(1.0, c * 1.1) for c in color)),
                 b.inputs["Base Color"])
    nt.links.new(_ramp_value(nt, fine.outputs["Fac"], roughness - 0.1, roughness + 0.15), b.inputs["Roughness"])
    return m


def bevel(obj, width=0.015, segments=2):
    """Rounded edges, so they catch the light; the faces' shading kept smooth across them."""
    mod = obj.modifiers.new("bevel", "BEVEL")
    mod.width = width
    mod.segments = segments
    mod.limit_method = "ANGLE"
    mod.angle_limit = math.radians(30)
    mod.harden_normals = False
    return obj


def corrugated(name, color, ribs=0.06, radius=1.0, roughness=0.4, metallic=0.3, depth=0.5):
    """Corrugated sheet (Gemini's shingles, its adapter's ribbed skin): ribs `ribs` metres apart running along the hull (a wave
    round it), a little uneven in colour and shine."""
    m, nt, b = _nodes(name, color, roughness, metallic)
    vec = around(nt, radius)
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "X"
    wave.inputs["Scale"].default_value = 1.0 / ribs / 6.2832 * 6.2832
    wave.inputs["Distortion"].default_value = 0.0
    sc = nt.nodes.new("ShaderNodeVectorMath")
    sc.operation = "SCALE"
    sc.inputs["Scale"].default_value = 1.0 / ribs * 0.159
    nt.links.new(vec, sc.inputs[0])
    nt.links.new(sc.outputs[0], wave.inputs["Vector"])
    wave.inputs["Scale"].default_value = 1.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = depth
    bump.inputs["Distance"].default_value = 0.01
    side = nt.nodes.new("ShaderNodeSeparateXYZ")          # ribs only on the sides: a flat end (normal along the axis) stays plain
    nt.links.new(nt.nodes.new("ShaderNodeTexCoord").outputs["Normal"], side.inputs[0])
    az = nt.nodes.new("ShaderNodeMath")
    az.operation = "ABSOLUTE"
    nt.links.new(side.outputs["Z"], az.inputs[0])
    fade = nt.nodes.new("ShaderNodeMapRange")
    fade.inputs["From Min"].default_value = 0.6
    fade.inputs["From Max"].default_value = 0.9
    fade.inputs["To Min"].default_value = 1.0
    fade.inputs["To Max"].default_value = 0.0
    nt.links.new(az.outputs[0], fade.inputs["Value"])
    rib = nt.nodes.new("ShaderNodeMath")
    rib.operation = "MULTIPLY"
    nt.links.new(wave.outputs["Fac"], rib.inputs[0])
    nt.links.new(fade.outputs["Result"], rib.inputs[1])
    nt.links.new(rib.outputs[0], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    mott = _noise(nt, vec, 3.0)
    nt.links.new(_mix_color(nt, mott.outputs["Fac"], tuple(c * 0.85 for c in color), tuple(min(1.0, c * 1.1) for c in color)),
                 b.inputs["Base Color"])
    rn = _noise(nt, vec, 7.0)
    nt.links.new(_ramp_value(nt, rn.outputs["Fac"], roughness - 0.08, roughness + 0.12), b.inputs["Roughness"])
    return m


# --- the look (2026-11-30, after the in-game configuration art; the user's choice) ----------------------------------------------
# Every detailed craft reads these: ART, each craft in the art's palette (the Soyuz's dark polished metal and olive satin; the
# others' own: Apollo's silver aluminium, Gemini's black and gold); WEAR, used, not new (wear() below); GREEBLES, small hardware
# over the hulls (greebles.py). Each has a switch back to the first draft's.
ART = not os.environ.get("LW_HISTORICAL")             # (the real ships' colours instead)
WEAR = not os.environ.get("LW_NO_WEAR")
GREEBLES = not os.environ.get("LW_NO_GREEBLES")


# --- wear ------------------------------------------------------------------------------------------------------------------
# Used, not new: chipped paint at the edges, grime in the joints, scratches, smudged and streaked gloss, dust. The masks are
# ambientCG's CC0 maps (textures/fetch_wear.py), box-projected in each object's own space (no UVs needed, and they move with
# the object, so they hold still in a clip); the edges come from an Ambient Occlusion node looking inside the mesh (EEVEE has no
# Pointiness or Bevel node, so the free edge-wear add-ons, built on those, don't work in it), the joints from one looking out.

WEAR_MAPS = common.TEXTURES / "wear"


def _wear_map(nt, asset, suffix, scale, stretch=(1.0, 1.0, 1.0)):
    path = WEAR_MAPS / asset / f"{asset}_2K-JPG_{suffix}.jpg"
    if not path.exists():
        return None
    img = nt.nodes.new("ShaderNodeTexImage")
    img.image = common.image(path)
    img.image.colorspace_settings.name = "Non-Color"
    img.projection = "BOX"
    img.projection_blend = 0.3
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = tuple(s / scale for s in stretch)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], img.inputs["Vector"])
    return img.outputs["Color"]


def _m(nt, op, a, b=None, clamp=False):
    n = nt.nodes.new("ShaderNodeMath")
    n.operation = op
    n.use_clamp = clamp
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            nt.links.new(v, n.inputs[i])
    return n.outputs[0]


def _socket_or_value(nt, sock):
    """What drives a Principled input: its linked socket, or its value."""
    return sock.links[0].from_socket if sock.is_linked else (tuple(sock.default_value)[:3] if hasattr(sock.default_value, "__len__")
                                                             else float(sock.default_value))


def wear(m, kind="paint", amount=1.0, bare=(0.62, 0.62, 0.6), edge=0.07, scale=1.0):
    """Lay the wear over material `m` (built by paint, metal or blanket): kind "paint" (chips to `bare` metal at the edges,
    scratches, grime, smudges, dust), "metal" (scratches, smudges, grime) or "cloth" (dust and grime only). `edge`: how far in
    from an edge the chipping reaches (metres); `scale`: the masks' size (metres a tile)."""
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    col0 = _socket_or_value(nt, b.inputs["Base Color"])
    rough0 = _socket_or_value(nt, b.inputs["Roughness"])
    metal0 = float(b.inputs["Metallic"].default_value)
    scr = _wear_map(nt, "Scratches003", "Opacity", 1.4 * scale)
    smu = _wear_map(nt, "SurfaceImperfections013", "Opacity", 1.3 * scale)
    streak = _wear_map(nt, "Smear004", "Roughness", 2.2 * scale, stretch=(1.0, 1.0, 0.35))
    dust = _wear_map(nt, "SurfaceImperfections015", "Opacity", 1.1 * scale)
    if None in (scr, smu, streak, dust):
        print("surface.wear: the wear maps are missing (python -I assets-raw/3d/textures/fetch_wear.py)")
        return m
    cav_ao = nt.nodes.new("ShaderNodeAmbientOcclusion")       # the joints: occluded from outside
    cav_ao.samples = 8
    cav_ao.inputs["Distance"].default_value = 0.12
    cavity = _m(nt, "SUBTRACT", 1.0, cav_ao.outputs["AO"])
    chips = None
    if kind == "paint":
        in_ao = nt.nodes.new("ShaderNodeAmbientOcclusion")    # the edges: occluded from inside the mesh
        in_ao.inside = True
        in_ao.samples = 8
        in_ao.inputs["Distance"].default_value = edge
        edge_raw = nt.nodes.new("ShaderNodeMapRange")
        edge_raw.inputs["From Min"].default_value = 0.96
        edge_raw.inputs["From Max"].default_value = 0.7
        nt.links.new(in_ao.outputs["AO"], edge_raw.inputs["Value"])
        broken = _m(nt, "MULTIPLY", edge_raw.outputs["Result"], _m(nt, "ADD", dust, 0.25))   # broken up: chips, not a line
        th = nt.nodes.new("ShaderNodeMapRange")
        th.inputs["From Min"].default_value = 0.33
        th.inputs["From Max"].default_value = 0.48
        nt.links.new(broken, th.inputs["Value"])
        chips = _m(nt, "MULTIPLY", th.outputs["Result"], amount)
    # the colour: grime in the joints and dust, scratches lighter, chips down to the metal
    grime = _m(nt, "MULTIPLY", _m(nt, "ADD", _m(nt, "MULTIPLY", cavity, 0.7), _m(nt, "MULTIPLY", dust, 0.28)), amount, clamp=True)
    c = _mix_color(nt, grime, col0, (0.06, 0.055, 0.05)) if not isinstance(col0, tuple) else \
        _mix_color(nt, grime, col0, (0.06, 0.055, 0.05))
    if kind != "cloth":
        s = _m(nt, "MULTIPLY", _m(nt, "POWER", scr, 0.8), 0.4 * amount, clamp=True)
        c = _mix_color(nt, s, c, tuple(min(1.0, x * 1.15) for x in bare))
    if chips is not None:
        c = _mix_color(nt, chips, c, bare)
    nt.links.new(c, b.inputs["Base Color"])
    # the gloss: smudged and streaked, rougher in the grime and the scratches, the chips bare metal's
    r = rough0 if not isinstance(rough0, float) else None
    rv = nt.nodes.new("ShaderNodeValue")
    rv.outputs[0].default_value = rough0 if isinstance(rough0, float) else 0.0
    r = r or rv.outputs[0]
    gain = 0.32 if kind != "cloth" else 0.05
    r = _m(nt, "ADD", r, _m(nt, "MULTIPLY", _m(nt, "SUBTRACT", smu, 0.15), gain * amount))
    r = _m(nt, "ADD", r, _m(nt, "MULTIPLY", _m(nt, "SUBTRACT", streak, 0.4), 0.18 * amount))
    if kind != "cloth":
        r = _m(nt, "ADD", r, _m(nt, "MULTIPLY", scr, 0.15 * amount))
    if chips is not None:
        rm = nt.nodes.new("ShaderNodeMix")
        rm.data_type = "FLOAT"
        nt.links.new(chips, rm.inputs["Factor"])
        nt.links.new(r, rm.inputs[2])
        rm.inputs[3].default_value = 0.32
        r = rm.outputs[0]
        mm = nt.nodes.new("ShaderNodeMix")
        mm.data_type = "FLOAT"
        nt.links.new(chips, mm.inputs["Factor"])
        mm.inputs[2].default_value = metal0
        mm.inputs[3].default_value = 1.0
        nt.links.new(mm.outputs[0], b.inputs["Metallic"])
    nt.links.new(_m(nt, "MAXIMUM", _m(nt, "MINIMUM", r, 1.0), 0.03), b.inputs["Roughness"])
    return m
