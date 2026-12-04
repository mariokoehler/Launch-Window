"""Juno I with Explorer 1 (the Jupiter-C that launched the first US satellite, 1958-02-01 UTC).

Built from a side drawing of the rocket in "drawing units" (PX = 1400 for the whole length,
y measured down from the antenna tip); the paint map (`textures/make_juno1_paint.py`) uses the
same units. Overall length 68 ft 7 in (21.2 m), body diameter 70 in, fin span 13 ft.

`build(col)` returns the rocket's root empty, its origin at the base of the tail on the axis.
Its parts are children, named so a later clip can animate them: `juno1-booster` (the Redstone
stage with the tail and fins), `juno1-upper` (the spinning tub with the upper stages), and
`juno1-explorer` (the satellite with its last stage).

With `LW_JUNO1_MODEL` on (craft_models.py), the Juno I wears the user's model (2026-12-04): `MODEL`; its stations here
(LOX_TANK, EXIT_Z, CUTS) are the model's. With `LW_JUNO2_MODEL` on, the Juno II wears the user's model the same way
(`MODEL2`, craft_models.juno2): the shroud over its upper stages, thrown off in the ascent (ascent_clip.py).
"""
import math
import os

import bpy

import common

PX = 1400
METRES = 21.2
S = METRES / PX


def z(y):
    """Height in metres of a drawing y (down from the tip)."""
    return (PX - y) * S


def r(px):
    return px * S


VARIANT = os.environ.get("LW_JUNO", "juno1")     # "juno2": the Juno II (Pioneer 4), see build
BODY_R = 0.89 if VARIANT == "juno1" else 1.335
LOX_TANK = (z(1210) + 0.05, z(805) - 0.04) if VARIANT == "juno1" else (7.2, 14.2)   # metres: where the oxygen tank frosts
BASE_Y = 1385      # the tail's bottom edge; the nozzle reaches to 1400
NOZZLE_Y = 1400
import craft_models  # noqa: E402
MODEL = VARIANT == "juno1" and craft_models.JUNO1_ON
MODEL2 = VARIANT == "juno2" and craft_models.JUNO2_ON
if MODEL:
    LOX_TANK = craft_models.JE_LOX
if MODEL2:
    LOX_TANK = craft_models.J2_LOX
EXIT_Z = craft_models.JE_EXIT if MODEL else z(NOZZLE_Y)      # the A-7's nozzle exit
EXIT_R = r(21)                                                # its radius (the flames')
if MODEL2:
    EXIT_Z, EXIT_R = craft_models.J2_EXIT, craft_models.J2_EXIT_R
# the break-ups' joints: tail | lower tank | upper tank | guidance (the model's: just off its seams)
CUTS = [2.90, 9.10, craft_models.JE_SEP - 0.004] if MODEL else [z(1210), z(790), z(380)]
if MODEL2:
    CUTS = craft_models.J2_CUTS


def _materials():
    # The LOX tank is the aft one (alcohol forward): from the tail's top to the lower black band.
    if VARIANT == "juno2":
        import r7
        paint = r7._painted("juno1-paint", (0.84, 0.84, 0.82), frost=LOX_TANK)
    else:
        paint = common.cylinder_mapped("juno1-paint", common.TEXTURES / "juno1-paint.png",
                                       height=METRES, roughness=0.42, coat=0.2, grime=0.35,
                                       frost=LOX_TANK)
    white = common.material("juno1-white", (0.82, 0.81, 0.78), roughness=0.45, Coat_Weight=0.2)
    tail = common.material("juno1-tail", (0.55, 0.56, 0.56), roughness=0.4, metallic=0.6)
    black = common.material("juno1-black", (0.02, 0.02, 0.022), roughness=0.5)
    nozzle = common.material("juno1-nozzle", (0.10, 0.07, 0.06), roughness=0.35, metallic=0.9)
    explorer = _explorer_material()
    steel = common.material("juno1-steel", (0.62, 0.62, 0.6), roughness=0.3, metallic=1.0)
    return dict(paint=paint, white=white, tail=tail, black=black, nozzle=nozzle,
                explorer=explorer, steel=steel)


EXPLORER_STRIPES_FROM = 1.05   # metres above the satellite's base: the instrument section


def _explorer_material():
    """Explorer 1's skin: sandblasted stainless steel, the instrument section (its upper part)
    with eight lengthwise white stripes for temperature control (NASA's description; models and
    photos of the time differ in colours and layout)."""
    mat = bpy.data.materials.get("juno1-explorer") or bpy.data.materials.new("juno1-explorer")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    coords = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(coords.outputs["Object"], sep.inputs[0])
    atan = nt.nodes.new("ShaderNodeMath")
    atan.operation = "ARCTAN2"
    nt.links.new(sep.outputs["Y"], atan.inputs[0])
    nt.links.new(sep.outputs["X"], atan.inputs[1])
    turns = nt.nodes.new("ShaderNodeMath")
    turns.operation = "MULTIPLY"
    turns.inputs[1].default_value = 8 / (2 * math.pi)
    nt.links.new(atan.outputs[0], turns.inputs[0])
    frac = nt.nodes.new("ShaderNodeMath")
    frac.operation = "FRACT"
    nt.links.new(turns.outputs[0], frac.inputs[0])
    stripe = nt.nodes.new("ShaderNodeMath")
    stripe.operation = "LESS_THAN"
    stripe.inputs[1].default_value = 0.4
    nt.links.new(frac.outputs[0], stripe.inputs[0])
    upper = nt.nodes.new("ShaderNodeMath")
    upper.operation = "GREATER_THAN"
    upper.inputs[1].default_value = EXPLORER_STRIPES_FROM
    nt.links.new(sep.outputs["Z"], upper.inputs[0])
    white = nt.nodes.new("ShaderNodeMath")
    white.operation = "MULTIPLY"
    nt.links.new(stripe.outputs[0], white.inputs[0])
    nt.links.new(upper.outputs[0], white.inputs[1])
    color = nt.nodes.new("ShaderNodeMix")
    color.data_type = "RGBA"
    nt.links.new(white.outputs[0], color.inputs["Factor"])
    color.inputs[6].default_value = (0.42, 0.42, 0.42, 1)
    color.inputs[7].default_value = (0.85, 0.85, 0.82, 1)
    nt.links.new(color.outputs[2], bsdf.inputs["Base Color"])
    metal = nt.nodes.new("ShaderNodeMath")
    metal.operation = "SUBTRACT"
    metal.inputs[0].default_value = 1.0
    nt.links.new(white.outputs[0], metal.inputs[1])
    nt.links.new(metal.outputs[0], bsdf.inputs["Metallic"])
    bsdf.inputs["Roughness"].default_value = 0.45
    mat.diffuse_color = (0.6, 0.6, 0.6, 1)
    return mat


def _tub_material():
    """The spinning tub: white, with a black panel down one side (the side drawing shows it), so
    its spin shows."""
    mat = bpy.data.materials.get("juno1-tub") or bpy.data.materials.new("juno1-tub")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    coords = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(coords.outputs["Object"], sep.inputs[0])
    atan = nt.nodes.new("ShaderNodeMath")
    atan.operation = "ARCTAN2"
    nt.links.new(sep.outputs["Y"], atan.inputs[0])
    nt.links.new(sep.outputs["X"], atan.inputs[1])
    panel = nt.nodes.new("ShaderNodeMath")
    panel.operation = "LESS_THAN"
    panel.inputs[1].default_value = -1.9          # a panel about 70 degrees wide
    nt.links.new(atan.outputs[0], panel.inputs[0])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    nt.links.new(panel.outputs[0], mix.inputs["Factor"])
    mix.inputs[6].default_value = (0.82, 0.81, 0.78, 1)
    mix.inputs[7].default_value = (0.02, 0.02, 0.022, 1)
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.45
    bsdf.inputs["Coat Weight"].default_value = 0.2
    mat.diffuse_color = (0.82, 0.81, 0.78, 1)
    return mat


def spin(upper, n, rate, fps=30):
    """Keys the upper stages' spin about their axis: `rate(t)` in revolutions per second (the tub
    was spun to 550 rpm on the pad, about 9 a second)."""
    angle = 0.0
    for f in range(n + 1):
        upper.rotation_euler.z = angle
        upper.keyframe_insert("rotation_euler", index=2, frame=f)
        angle += 2 * math.pi * rate(f / fps) / fps
    ad = upper.animation_data
    for fc in _fcurves(upper):
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"


def _fcurves(obj):
    ad = obj.animation_data
    if ad is None or ad.action is None:
        return []
    action = ad.action
    if hasattr(action, "fcurves") and len(getattr(action, "fcurves", [])):
        return list(action.fcurves)
    curves = []
    for layer in getattr(action, "layers", []):
        for strip in layer.strips:
            for bag in strip.channelbags:
                curves.extend(bag.fcurves)
    return curves


SPIN_PAD = 550 / 60      # revolutions a second: the tub's spin at lift-off


def _jupiter(col, name, m, root):
    """The Juno II's first stage, a Jupiter missile: 2.67 m across, no fins, a short tail skirt round
    its engine, the tank section, a cone up to the upper stages (Wikipedia's Juno II, PGM-19 Jupiter).
    Built under Juno I's names so the clips that animate Juno I animate it too; the tub sits at
    Juno I's height (the Jupiter's 18.3 m less a little), so their cameras hold."""
    top = z(236)
    body = [(0.0, z(BASE_Y)), (1.0, z(BASE_Y)), (1.2, 0.9), (BODY_R, 1.4), (BODY_R, 14.6), (1.05, 16.2),
            (0.62, top - 0.2), (r(21), top), (0.0, top)]
    booster = common.mesh_object(f"{name}-booster", common.lathe(body, 128), col, m["paint"], root, smooth_angle=35)
    for zb, zt in ((6.9, 7.3), (14.5, 14.8)):
        common.mesh_object(f"{name}-band{zb}", common.lathe([(BODY_R + 0.008, zb), (BODY_R + 0.008, zt)], 128), col,
                           m["black"], booster, smooth_angle=35)
    skirt = common.lathe([(1.25, z(BASE_Y)), (1.36, 0.6), (1.36, 1.4)], 96)
    common.mesh_object(f"{name}-skirt", skirt, col, m["tail"], booster, smooth_angle=35)
    noz = [(0.35, z(BASE_Y) + 0.05), (0.42, z(BASE_Y)), (0.55, z(NOZZLE_Y)), (0.52, z(NOZZLE_Y)), (0.3, z(BASE_Y) + 0.1),
           (0.0, z(BASE_Y) + 0.1)]
    common.mesh_object(f"{name}-nozzle", common.lathe(noz, 48), col, m["nozzle"], booster, smooth_angle=60)
    return booster


def _pioneer4(col, name, m, upper):
    """Pioneer 4 on the last stage: a small gold cone with its probe antenna (the "explorer" part's
    names kept for the clips); with `LW_PIONEER4_MODEL` (default on) the user's model in its place
    (craft_models.pioneer4), our cone never built (the break-ups join every mesh on the tub)."""
    gold = common.material(f"{name}-gold", (0.8, 0.62, 0.3), roughness=0.35, metallic=1.0)
    explorer = common.empty(f"{name}-explorer", col, upper, (0, 0, z(144) - z(236)))
    motor = [(0.0, 0.0), (r(7.5), 0.0), (r(7.5), 0.9), (0.0, 0.9)]
    common.mesh_object(f"{name}-satellite", common.lathe(motor, 48), col, m["white"], explorer, smooth_angle=40)
    import craft_models
    if craft_models.PIONEER4_ON:
        craft_models.pioneer4(explorer, f"{name}-pioneer", 0.9)
        return
    cone = [(0.0, 0.9), (0.115, 0.9), (0.03, 1.41), (0.0, 1.41)]
    common.mesh_object(f"{name}-pioneer", common.lathe(cone, 48), col, gold, explorer, smooth_angle=40)
    tip = [(0.0, 1.41), (0.008, 1.41), (0.006, 1.75), (0.0, 1.75)]
    common.mesh_object(f"{name}-antenna", common.lathe(tip, 12), col, m["steel"], explorer)


def build(col, name="juno1"):
    m = _materials()
    root = common.empty(name, col)
    if VARIANT == "juno2":
        _jupiter(col, name, m, root)
        upper = common.empty(f"{name}-upper", col, root, (0, 0, z(236)))
        _tub(col, name, m, upper)
        _pioneer4(col, name, m, upper)
        if MODEL2:
            craft_models.juno2(name)
        return root

    # The booster: tail, the long tank section, the instrument cone. Paint is mapped from the
    # origin at the base, so the booster's mesh keeps its origin there.
    body = [
        (0.0, z(BASE_Y)),
        (r(20), z(BASE_Y)),
        (r(56), z(BASE_Y) + 0.02),
        (BODY_R, z(BASE_Y) + 0.08),
        (BODY_R, z(380)),
        (r(51), z(345)),
        (r(42), z(305)),
        (r(25), z(268)),
        (r(24), z(250)),
        (r(21), z(246)),
        (r(21), z(236)),
        (0.0, z(236)),
    ]
    booster = common.mesh_object(f"{name}-booster", common.lathe(body, 128), col,
                                 m["paint"], root, smooth_angle=35)

    # Four fins in line with the paint's quarters, each with its air vane at the tip.
    root_top, root_bot = z(1210), z(BASE_Y)
    tip_top = z(1335)
    fin_out = r(98)
    for k in range(4):
        a = k * math.pi / 2
        outline = [(BODY_R - 0.05, root_bot), (BODY_R - 0.05, root_top),
                   (fin_out, tip_top), (fin_out, root_bot + 0.05)]
        fin = common.mesh_object(f"{name}-fin{k}", common.prism(outline, 0.07), col,
                                 m["tail"], booster)
        vane = [(fin_out - 0.02, z(1390)), (fin_out - 0.02, z(1338)),
                (r(127), z(1342)), (r(127), z(1386))]
        common.mesh_object(f"{name}-vane{k}", common.prism(vane, 0.05), col, m["tail"], fin)
        fin.rotation_euler = (0, 0, a)

    noz = [(r(14), z(BASE_Y) + 0.01), (r(16), z(BASE_Y)), (r(21), z(NOZZLE_Y)),
           (r(19.5), z(NOZZLE_Y)), (r(13), z(BASE_Y) + 0.05), (0.0, z(BASE_Y) + 0.05)]
    common.mesh_object(f"{name}-nozzle", common.lathe(noz, 48), col, m["nozzle"], booster,
                       smooth_angle=60)

    # Small fairings on the instrument section (the antenna and scoop housings).
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        fair = common.box((0.16, 0.12, 0.55), (BODY_R + 0.04, 0, z(440)))
        f = common.mesh_object(f"{name}-fairing{k}", fair, col, m["white"], booster)
        f.rotation_euler = (0, 0, a)

    # The upper stages' tub, spinning on its spindle (empty at the spindle so it can spin).
    upper = common.empty(f"{name}-upper", col, root, (0, 0, z(236)))
    _tub(col, name, m, upper)
    _explorer(col, name, m, upper)
    if MODEL:
        craft_models.juno1(name)
    return root


def _tub(col, name, m, upper):
    tub = [(0.0, 0.0), (r(26), 0.0), (r(26), z(158) - z(236)),
           (r(33), z(155) - z(236)), (r(33), z(146) - z(236)), (r(9), z(144) - z(236)),
           (0.0, z(144) - z(236))]
    common.mesh_object(f"{name}-tub", common.lathe(tub, 96), col, _tub_material(), upper,
                       smooth_angle=35)
    # the second stage's eleven nozzles in a ring under the tub (hidden by the neck until it fires)
    for k in range(11):
        a = 2 * math.pi * k / 11
        bell = [(0.0, 0.02), (0.045, 0.02), (0.05, 0.0), (0.075, -0.12), (0.066, -0.12), (0.0, -0.02)]
        nz = common.mesh_object(f"{name}-s2-nozzle{k}", common.lathe(bell, 16), col, m["nozzle"], upper)
        nz.location = (0.27 * math.cos(a), 0.27 * math.sin(a), 0.0)
    band = [(r(26.4), z(205) - z(236)), (r(26.4), z(190) - z(236))]
    common.mesh_object(f"{name}-tub-band", common.lathe(band, 96), col, m["black"], upper,
                       smooth_angle=35)


def _explorer(col, name, m, upper):
    # Explorer 1 with its last stage: a slim striped cylinder, a nose cone, the antenna.
    explorer = common.empty(f"{name}-explorer", col, upper, (0, 0, z(144) - z(236)))
    sat = [(0.0, 0.0), (r(7.5), 0.0), (r(7.5), z(42) - z(144)), (r(5), z(24) - z(144)),
           (r(2.2), z(14) - z(144)), (0.0, z(14) - z(144))]
    common.mesh_object(f"{name}-satellite", common.lathe(sat, 48), col, m["explorer"],
                       explorer, smooth_angle=40)
    tip = [(0.0, z(14) - z(144)), (r(0.8), z(14) - z(144)), (r(0.5), z(0) - z(144)),
           (0.0, z(0) - z(144))]
    common.mesh_object(f"{name}-antenna", common.lathe(tip, 12), col, m["steel"], explorer)


if __name__ == "__main__":
    col = common.collection("juno1")
    build(col)
