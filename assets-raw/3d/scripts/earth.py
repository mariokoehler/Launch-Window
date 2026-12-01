"""The Earth from orbit, for every clip off the ground: a real-size globe (metres, its centre at
EARTH_AT), NASA's day map (Blue Marble) with specular oceans, clouds drawn by the shader, NASA's
city lights (Black Marble) on the night side, a thin atmosphere glowing blue on the limb and orange
at the terminator; a black sky with faint stars; the sun, and earthshine on whatever's in orbit.

`build(col, sun_dir)`: `sun_dir` is the direction the sunlight comes from (towards the sun). The
maps are fetched by textures/fetch_earth.py. Craft and cameras sit near the world's origin, so the
Earth's centre is far below: EARTH_AT = (0, 0, -(R + altitude)).
"""
import math
import os

import bpy
from mathutils import Matrix, Vector

import common

R = 6.371e6
ATMOSPHERE = 9.0e4              # the glowing shell's height above the surface (metres)
FAR = 2.0e6                     # above this the globe is drawn shrunk (build) and its clouds coarser
FAR_SHRINK = 1.0e-3
SCALE = 1.2e4                   # how fast the glow thins with height (metres): its scale height
MAPS = common.TEXTURES / "earth"
PROC = bool(os.environ.get("LW_EARTH_PROC"))     # (2026-11-30, being tried) BlenderKit's "Procedural Earth" instead of the maps
HQ = not os.environ.get("LW_EARTH_SIMPLE")      # (2026-11-30, the default since) the sharper map, land detail, cumulus, the air's veil


def earth_at(altitude):
    return Vector((0.0, 0.0, -(R + altitude)))


def _node(nt, kind, **inputs):
    n = nt.nodes.new(kind)
    for k, v in inputs.items():
        if k.startswith("_"):
            setattr(n, k[1:], v)
        else:
            n.inputs[k.replace("__", " ")].default_value = v
    return n


def _math(nt, op, a, b=None, clamp=False):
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


def proc_material(local_sun, name="earth-proc"):
    """BlenderKit's "Procedural Earth" (by diaverx miky; free, royalty-free licence: renders may use it, the file itself is not
    redistributed, so it isn't in the repository: the BlenderKit add-on downloads it into ~/blenderkit_data). Made for a sphere
    about a unit across, so its object coordinates are scaled to ours; its own cyan rim is cut (our atmosphere shell glows);
    its city lights only where the sun is down. Its continents are invented (the user's fine with that: the configuration art's
    are too). None when the file isn't there."""
    import glob
    hits = sorted(glob.glob(os.path.join(os.path.expanduser("~"), "blenderkit_data", "materials", "procedural-earth_*", "*.blend")))
    if not hits:
        print("earth.proc_material: BlenderKit's Procedural Earth isn't downloaded")
        return None
    old = bpy.data.materials.get(name)
    if old is not None:
        bpy.data.materials.remove(old)
    with bpy.data.libraries.load(hits[0], link=False) as (src, dst):
        dst.materials = ["Procedural Earth"]
    m = dst.materials[0]
    m.name = name
    nt = m.node_tree
    for tc in [n for n in nt.nodes if n.type == "TEX_COORD"]:
        links = list(tc.outputs["Object"].links)
        if not links:
            continue
        sc = _node(nt, "ShaderNodeVectorMath", _operation="SCALE")
        sc.inputs["Scale"].default_value = 1.0 / R
        nt.links.new(tc.outputs["Object"], sc.inputs[0])
        for link in links:
            nt.links.new(sc.outputs[0], link.to_socket)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output)
    nt.links.new(nt.nodes["Mix Shader.002"].outputs[0], out.inputs["Surface"])          # (its rim glow off)
    lights = nt.nodes["Mix Shader.001"]                                                  # land | city lights
    fac = lights.inputs[0].links[0].from_socket
    coords = _node(nt, "ShaderNodeTexCoord")
    unit = _node(nt, "ShaderNodeVectorMath", _operation="NORMALIZE")
    nt.links.new(coords.outputs["Object"], unit.inputs[0])
    sun = _node(nt, "ShaderNodeVectorMath", _operation="DOT_PRODUCT")
    nt.links.new(unit.outputs[0], sun.inputs[0])
    sun.inputs[1].default_value = tuple(Vector(local_sun).normalized())
    night = _node(nt, "ShaderNodeMapRange", _interpolation_type="SMOOTHSTEP")
    night.inputs["From Min"].default_value = 0.05
    night.inputs["From Max"].default_value = -0.12
    nt.links.new(sun.outputs["Value"], night.inputs["Value"])
    nt.links.new(_math(nt, "MULTIPLY", fac, night.outputs[0]), lights.inputs[0])
    return m


def _clouds_hq(nt, vec, lat, sea, clouds):
    """The HQ clouds at `vec` (a direction from the Earth's centre, the globe's space): (cover, thickness), each 0 to 1."""
    warp = _node(nt, "ShaderNodeTexNoise", Scale=2.0, Detail=4.0)
    nt.links.new(vec, warp.inputs["Vector"])
    pos = _node(nt, "ShaderNodeVectorMath", _operation="MULTIPLY_ADD")
    nt.links.new(warp.outputs["Color"], pos.inputs[0])
    pos.inputs[1].default_value = (0.35, 0.35, 0.35)
    nt.links.new(vec, pos.inputs[2])
    p = pos.outputs[0]

    def noise(scale, detail, rough, at=p, lac=2.0, dist=0.0):
        n = _node(nt, "ShaderNodeTexNoise", Scale=scale, Detail=detail, Roughness=rough, Lacunarity=lac, Distortion=dist)
        nt.links.new(at, n.inputs["Vector"])
        return n.outputs["Fac"]

    raw = _math(nt, "ADD", noise(5.0, 12.0, 0.62, lac=2.2), _math(nt, "MULTIPLY", noise(60.0, 8.0, 0.6), 0.45))
    raw = _math(nt, "ADD", raw, _math(nt, "MULTIPLY", noise(260.0, 6.0, 0.55), 0.15))
    raw = _math(nt, "ADD", raw, _math(nt, "MULTIPLY", _math(nt, "COSINE", _math(nt, "MULTIPLY", lat, 6.0)), 0.06))
    raw = _math(nt, "ADD", raw, _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", noise(1400.0, 4.0, 0.6, dist=0.3), 0.5), 0.12))   # edges eaten
    lo = 1.18 - clouds * 0.5          # (the clips' 0.7: broken cloud over the sea, as the configuration art has it; 1.1 was overcast)
    cover = _node(nt, "ShaderNodeMapRange", _interpolation_type="SMOOTHSTEP")
    cover.inputs["From Min"].default_value = lo
    cover.inputs["From Max"].default_value = lo + 0.05
    nt.links.new(raw, cover.inputs["Value"])
    thick = _node(nt, "ShaderNodeMapRange")
    thick.inputs["From Min"].default_value = lo
    thick.inputs["From Max"].default_value = lo + 0.3
    nt.links.new(raw, thick.inputs["Value"])
    # fair-weather cumulus: fields of it (a hundred-odd km, here and there, a little more over land) of puffs (a few km)
    # gathered into clumps and streets (tens of km), with clear gaps between
    where = _node(nt, "ShaderNodeMapRange", _interpolation_type="SMOOTHSTEP")
    where.inputs["From Min"].default_value = 0.6 - 0.08 * clouds
    where.inputs["From Max"].default_value = 0.68 - 0.08 * clouds
    nt.links.new(_math(nt, "ADD", noise(40.0, 3.0, 0.5), _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", 1.0, sea), 0.04)), where.inputs["Value"])
    val = _math(nt, "ADD", _math(nt, "MULTIPLY", noise(2600.0, 3.0, 0.5, at=vec, dist=0.4), 0.45),
                _math(nt, "MULTIPLY", noise(450.0, 3.0, 0.5, at=vec), 0.4))
    val = _math(nt, "ADD", val, _math(nt, "MULTIPLY", noise(1100.0, 4.0, 0.5, at=vec), 0.15))     # puffs of mixed sizes
    pop = _node(nt, "ShaderNodeMapRange", _interpolation_type="SMOOTHSTEP")
    pop.inputs["From Min"].default_value = 0.53
    pop.inputs["From Max"].default_value = 0.62
    nt.links.new(val, pop.inputs["Value"])
    cumulus = _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", where.outputs[0], pop.outputs[0]), 0.95)
    return (_math(nt, "MAXIMUM", cover.outputs[0], cumulus),
            _math(nt, "MAXIMUM", thick.outputs[0], _math(nt, "MULTIPLY", cumulus, 0.55)))


def surface_material(sun_dir, clouds=0.55, name="earth-surface", far=False):
    """Land and sea from the day map, clouds over them, city lights where it's night. `far`: the
    whole disc in view (thousands of km off): the fine cloud fields, which only alias into blotches
    from there, are dropped and the clouds' edges softened."""
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = _node(nt, "ShaderNodeOutputMaterial")
    bsdf = _node(nt, "ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    coords = _node(nt, "ShaderNodeTexCoord")
    unit = _node(nt, "ShaderNodeVectorMath", _operation="NORMALIZE")
    nt.links.new(coords.outputs["Object"], unit.inputs[0])
    sep = _node(nt, "ShaderNodeSeparateXYZ")
    nt.links.new(unit.outputs[0], sep.inputs[0])
    # equirectangular: u from the longitude, v from the latitude
    lon = _math(nt, "ARCTAN2", sep.outputs["Y"], sep.outputs["X"])
    u = _math(nt, "MULTIPLY_ADD", lon, 1 / (2 * math.pi))
    nt.nodes[-1].inputs[2].default_value = 0.5
    lat = _math(nt, "ARCSINE", sep.outputs["Z"])
    v = _math(nt, "MULTIPLY_ADD", lat, 1 / math.pi)
    nt.nodes[-1].inputs[2].default_value = 0.5
    uv = _node(nt, "ShaderNodeCombineXYZ")
    nt.links.new(u, uv.inputs["X"])
    nt.links.new(v, uv.inputs["Y"])
    day = _node(nt, "ShaderNodeTexImage", _interpolation="Cubic")
    day.image = common.image(MAPS / ("day24k.jpg" if HQ and (MAPS / "day24k.jpg").exists() else "day.jpg"))
    nt.links.new(uv.outputs[0], day.inputs["Vector"])
    night = _node(nt, "ShaderNodeTexImage", _interpolation="Cubic")
    night.image = common.image(MAPS / "night.jpg")
    nt.links.new(uv.outputs[0], night.inputs["Vector"])

    # the sea: where the map is bluer than it is red
    rgb = _node(nt, "ShaderNodeSeparateColor")
    nt.links.new(day.outputs["Color"], rgb.inputs[0])
    sea = _math(nt, "SUBTRACT", rgb.outputs["Blue"], rgb.outputs["Red"])
    sea = _math(nt, "MULTIPLY", sea, 8.0, clamp=True)
    land_col = day.outputs["Color"]
    if HQ and not far:
        # the ground's detail below the map's pixels (500 m to 2 km): fields, ridges, valleys as light and dark mottling,
        # on the land only
        d1 = _node(nt, "ShaderNodeTexNoise", Scale=3200.0, Detail=6.0, Roughness=0.6)
        nt.links.new(unit.outputs[0], d1.inputs["Vector"])
        d2 = _node(nt, "ShaderNodeTexNoise", Scale=14000.0, Detail=4.0, Roughness=0.6)
        nt.links.new(unit.outputs[0], d2.inputs["Vector"])
        mott = _math(nt, "ADD", _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", d1.outputs["Fac"], 0.5), 0.55),
                     _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", d2.outputs["Fac"], 0.5), 0.35))
        gain = _math(nt, "ADD", 1.0, _math(nt, "MULTIPLY", mott, _math(nt, "SUBTRACT", 1.0, sea)))
        detailed = _node(nt, "ShaderNodeMix", _data_type="RGBA", _blend_type="MULTIPLY")
        detailed.inputs["Factor"].default_value = 1.0
        nt.links.new(day.outputs["Color"], detailed.inputs[6])
        g3 = _node(nt, "ShaderNodeCombineXYZ")
        for k in ("X", "Y", "Z"):
            nt.links.new(gain, g3.inputs[k])
        nt.links.new(g3.outputs[0], detailed.inputs[7])
        land_col = detailed.outputs[2]

    thick = shadow = None
    if HQ and not far:
        # (2026-11-30) clouds with crisp, cauliflower edges, thick cores bright and thin edges greyer, fair-weather cumulus
        # fields, and the clouds' shadows on the ground (the same field sampled a few km towards the sun)
        cloud, thick = _clouds_hq(nt, unit.outputs[0], lat, sea, clouds)
        toward = _node(nt, "ShaderNodeVectorMath", _operation="MULTIPLY_ADD")
        nt.links.new(unit.outputs[0], toward.inputs[2])
        toward.inputs[0].default_value = tuple(Vector(sun_dir).normalized())
        toward.inputs[1].default_value = (0.0006, 0.0006, 0.0006)
        shadow, _ = _clouds_hq(nt, toward.outputs[0], lat, sea, clouds)
    else:
        # clouds: warped fractal noise on the sphere, more of it in the storm belts and the tropics'
        # convergence zone, less over the subtropical highs
        warp = _node(nt, "ShaderNodeTexNoise", Scale=2.0, Detail=4.0)
        nt.links.new(unit.outputs[0], warp.inputs["Vector"])
        pos = _node(nt, "ShaderNodeVectorMath", _operation="MULTIPLY_ADD")
        nt.links.new(warp.outputs["Color"], pos.inputs[0])
        pos.inputs[1].default_value = (0.35, 0.35, 0.35)
        nt.links.new(unit.outputs[0], pos.inputs[2])
        cl = _node(nt, "ShaderNodeTexNoise", Scale=5.0, Detail=12.0, Roughness=0.62, Lacunarity=2.2)
        nt.links.new(pos.outputs[0], cl.inputs["Vector"])
        # finer cloud fields on top of the weather systems: seen from low orbit, the view spans about
        # a thousand kilometres, and clouds there show structure down to tens of kilometres
        fine = _node(nt, "ShaderNodeTexNoise", Scale=60.0, Detail=8.0, Roughness=0.6)
        nt.links.new(pos.outputs[0], fine.inputs["Vector"])
        finer = _node(nt, "ShaderNodeTexNoise", Scale=260.0, Detail=6.0, Roughness=0.55)
        nt.links.new(pos.outputs[0], finer.inputs["Vector"])
        raw = _math(nt, "ADD", _math(nt, "MULTIPLY", fine.outputs["Fac"], 0.12 if far else 0.45), cl.outputs["Fac"])
        raw = _math(nt, "ADD", _math(nt, "MULTIPLY", finer.outputs["Fac"], 0.0 if far else 0.15), raw)
        belts = _math(nt, "COSINE", _math(nt, "MULTIPLY", lat, 6.0))      # +1 at the equator, +-60°
        raw = _math(nt, "ADD", _math(nt, "MULTIPLY", belts, 0.06), raw)
        cover = _node(nt, "ShaderNodeMapRange", _interpolation_type="SMOOTHSTEP")
        lo = (0.86 if far else 1.1) - clouds * 0.5          # (far: the fine fields' lift is gone, so the threshold drops with it)
        cover.inputs["From Min"].default_value = lo
        cover.inputs["From Max"].default_value = lo + (0.3 if far else 0.12)
        nt.links.new(raw, cover.inputs["Value"])
        cloud = cover.outputs[0]

    # by day: the map with the clouds over it; the sea glossy
    tint = _node(nt, "ShaderNodeMix", _data_type="RGBA")
    nt.links.new(cloud, tint.inputs["Factor"])
    if shadow is not None:                          # the ground under a cloud's shadow darker
        shade = _node(nt, "ShaderNodeMix", _data_type="RGBA", _blend_type="MULTIPLY")
        nt.links.new(_math(nt, "MULTIPLY", shadow, 0.65), shade.inputs["Factor"])
        nt.links.new(land_col, shade.inputs[6])
        shade.inputs[7].default_value = (0.25, 0.27, 0.32, 1)
        land_col = shade.outputs[2]
    nt.links.new(land_col, tint.inputs[6])
    tint.inputs[7].default_value = (0.92, 0.93, 0.95, 1)
    if thick is not None:                           # thin cloud greyer (the ground through it), thick cloud bright white
        body = _node(nt, "ShaderNodeMix", _data_type="RGBA")
        nt.links.new(thick, body.inputs["Factor"])
        body.inputs[6].default_value = (0.6, 0.63, 0.68, 1)
        body.inputs[7].default_value = (0.96, 0.97, 0.99, 1)
        nt.links.new(body.outputs[2], tint.inputs[7])
    # haze: towards the horizon the air between the eye and the ground turns it blue
    lw = _node(nt, "ShaderNodeLayerWeight", Blend=0.3)
    haze = _math(nt, "MULTIPLY", _math(nt, "POWER", lw.outputs["Facing"], 4.0), 0.55)
    if HQ:                                              # the air's veil over everything, even straight down (Rayleigh's blue)
        haze = _math(nt, "ADD", haze, float(os.environ.get("LW_EARTH_VEIL", "0.08")))
    hazed = _node(nt, "ShaderNodeMix", _data_type="RGBA")
    nt.links.new(haze, hazed.inputs["Factor"])
    nt.links.new(tint.outputs[2], hazed.inputs[6])
    hazed.inputs[7].default_value = (0.42, 0.6, 0.9, 1)
    nt.links.new(hazed.outputs[2], bsdf.inputs["Base Color"])
    rough = _node(nt, "ShaderNodeMapRange")
    rough.inputs["To Min"].default_value = 0.9
    rough.inputs["To Max"].default_value = 0.32
    nt.links.new(_math(nt, "MULTIPLY", sea, _math(nt, "SUBTRACT", 1.0, cloud)), rough.inputs["Value"])
    nt.links.new(rough.outputs[0], bsdf.inputs["Roughness"])
    bsdf.inputs["Specular IOR Level"].default_value = 0.6

    # by night: the city lights, where the sun is down and no cloud hides them
    sun = _node(nt, "ShaderNodeVectorMath", _operation="DOT_PRODUCT")
    nt.links.new(unit.outputs[0], sun.inputs[0])
    sun.inputs[1].default_value = tuple(Vector(sun_dir).normalized())
    dark = _node(nt, "ShaderNodeMapRange", _interpolation_type="SMOOTHSTEP")
    dark.inputs["From Min"].default_value = 0.02
    dark.inputs["From Max"].default_value = -0.12
    nt.links.new(sun.outputs["Value"], dark.inputs["Value"])
    lights = _math(nt, "MULTIPLY", dark.outputs[0], _math(nt, "SUBTRACT", 1.0, cloud))
    # the night map draws the land and seas dimly blue round the lights: only the lights glow
    bw = _node(nt, "ShaderNodeRGBToBW")
    nt.links.new(night.outputs["Color"], bw.inputs[0])
    only = _node(nt, "ShaderNodeMapRange", _interpolation_type="SMOOTHSTEP")
    only.inputs["From Min"].default_value = 0.28
    only.inputs["From Max"].default_value = 0.65
    nt.links.new(bw.outputs[0], only.inputs["Value"])
    lit_city = _node(nt, "ShaderNodeMix", _data_type="RGBA", _blend_type="MULTIPLY")
    lit_city.inputs["Factor"].default_value = 1.0
    nt.links.new(night.outputs["Color"], lit_city.inputs[6])
    nt.links.new(only.outputs[0], lit_city.inputs[7])
    warm = _node(nt, "ShaderNodeMix", _data_type="RGBA", _blend_type="MULTIPLY")
    warm.inputs["Factor"].default_value = 1.0
    nt.links.new(lit_city.outputs[2], warm.inputs[6])
    warm.inputs[7].default_value = (1.0, 0.8, 0.5, 1)            # sodium lamps
    nt.links.new(warm.outputs[2], bsdf.inputs["Emission Color"])
    nt.links.new(_math(nt, "MULTIPLY", lights, 2.5), bsdf.inputs["Emission Strength"])
    mat.diffuse_color = (0.2, 0.3, 0.5, 1)
    return mat


def atmosphere_material(sun_dir, centre, name="earth-atmosphere", shrink=1.0):
    """The air seen edge-on. For each line of sight through the shell, how close it passes to the
    Earth's centre gives the height of its lowest point; the air thins with height (scale height
    SCALE), so the glow is brightest just above the limb and fades outward: blue by day,
    orange-red along the terminator, nothing on the night side. Lines that hit the ground add
    nothing (the surface's own haze covers that). `centre`: the Earth's centre, world."""
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    try:
        mat.surface_render_method = "BLENDED"
    except (AttributeError, TypeError):
        pass
    mat.use_backface_culling = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = _node(nt, "ShaderNodeOutputMaterial")
    geo = _node(nt, "ShaderNodeNewGeometry")
    rel = _node(nt, "ShaderNodeVectorMath", _operation="SUBTRACT")
    nt.links.new(geo.outputs["Position"], rel.inputs[0])
    rel.inputs[1].default_value = tuple(centre)
    if shrink != 1.0:                   # a globe drawn small and near: back to true metres
        big = _node(nt, "ShaderNodeVectorMath", _operation="SCALE")
        nt.links.new(rel.outputs[0], big.inputs[0])
        big.inputs["Scale"].default_value = 1.0 / shrink
        rel = big
    cross = _node(nt, "ShaderNodeVectorMath", _operation="CROSS_PRODUCT")
    nt.links.new(rel.outputs[0], cross.inputs[0])
    nt.links.new(geo.outputs["Incoming"], cross.inputs[1])
    dist = _node(nt, "ShaderNodeVectorMath", _operation="LENGTH")
    nt.links.new(cross.outputs[0], dist.inputs[0])
    height = _math(nt, "SUBTRACT", dist.outputs["Value"], R)
    above = _math(nt, "GREATER_THAN", height, 0.0)
    dense = _math(nt, "EXPONENT", _math(nt, "DIVIDE", _math(nt, "MULTIPLY", height, -1.0), SCALE))
    glow = _math(nt, "MULTIPLY", dense, above)
    # lit or not: the sun's side of the globe, where the line passes lowest (its point's direction)
    unit = _node(nt, "ShaderNodeVectorMath", _operation="NORMALIZE")
    nt.links.new(rel.outputs[0], unit.inputs[0])
    sun = _node(nt, "ShaderNodeVectorMath", _operation="DOT_PRODUCT")
    nt.links.new(unit.outputs[0], sun.inputs[0])
    sun.inputs[1].default_value = tuple(Vector(sun_dir).normalized())
    lit = _node(nt, "ShaderNodeMapRange", _interpolation_type="SMOOTHSTEP")
    lit.inputs["From Min"].default_value = -0.2
    lit.inputs["From Max"].default_value = 0.2
    nt.links.new(sun.outputs["Value"], lit.inputs["Value"])
    dusk = _node(nt, "ShaderNodeMapRange", _interpolation_type="SMOOTHSTEP")
    dusk.inputs["From Min"].default_value = 0.3
    dusk.inputs["From Max"].default_value = -0.05
    nt.links.new(sun.outputs["Value"], dusk.inputs["Value"])
    hue = _node(nt, "ShaderNodeMix", _data_type="RGBA")
    nt.links.new(dusk.outputs[0], hue.inputs["Factor"])
    hue.inputs[6].default_value = (0.3, 0.55, 1.0, 1)
    hue.inputs[7].default_value = (1.0, 0.45, 0.18, 1)
    strength = _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", glow, lit.outputs[0]), 4.0)
    emit = _node(nt, "ShaderNodeEmission")
    nt.links.new(hue.outputs[2], emit.inputs["Color"])
    nt.links.new(strength, emit.inputs["Strength"])
    transp = _node(nt, "ShaderNodeBsdfTransparent")
    add = _node(nt, "ShaderNodeAddShader")
    nt.links.new(transp.outputs[0], add.inputs[0])
    nt.links.new(emit.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], out.inputs["Surface"])
    return mat


BELOW = {"earth": ((0.42, 0.55, 0.78), 1.0), "moon": ((0.42, 0.41, 0.4), 0.45)}   # what lights a craft from below: colour, strength


def sky(stars=0.6, name="lw-space", below="earth", fill=None):
    """Black space with faint stars (the sunlit Earth outshines all but a few), as the camera sees it. What the surfaces see
    (their reflections and their soft light) is the world below them too: the lower sky bright with the Earth's blue-white
    (or the Moon's grey: `below`, None for neither), so metal has something to mirror and shadowed sides some light."""
    world = bpy.data.worlds.get(name) or bpy.data.worlds.new(name)
    bpy.context.scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = _node(nt, "ShaderNodeOutputWorld")
    bg = _node(nt, "ShaderNodeBackground")
    coords = _node(nt, "ShaderNodeTexCoord")
    vor = _node(nt, "ShaderNodeTexVoronoi", Scale=900.0)
    nt.links.new(coords.outputs["Generated"], vor.inputs["Vector"])
    star = _node(nt, "ShaderNodeMapRange")
    star.inputs["From Min"].default_value = 0.035
    star.inputs["From Max"].default_value = 0.0
    nt.links.new(vor.outputs["Distance"], star.inputs["Value"])
    bright = _node(nt, "ShaderNodeTexNoise", Scale=300.0)
    nt.links.new(coords.outputs["Generated"], bright.inputs["Vector"])
    lum = _math(nt, "MULTIPLY", _math(nt, "POWER", star.outputs[0], 3.0),
                _math(nt, "POWER", bright.outputs["Fac"], 6.0))
    nt.links.new(_math(nt, "MULTIPLY", lum, stars * 40.0), bg.inputs["Strength"])
    bg.inputs["Color"].default_value = (1, 1, 1, 1)
    if below is None:
        nt.links.new(bg.outputs[0], out.inputs["Surface"])
        return world
    colour, strength = BELOW[below]
    strength = strength if fill is None else fill          # (`fill`: another strength for the light from below)
    sep = _node(nt, "ShaderNodeSeparateXYZ")               # the direction's height: the lower half the body below, its limb soft
    nt.links.new(coords.outputs["Generated"], sep.inputs[0])
    ramp = _node(nt, "ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.36
    ramp.color_ramp.elements[0].color = (*colour, 1)
    ramp.color_ramp.elements[1].position = 0.52
    ramp.color_ramp.elements[1].color = (0.0, 0.0, 0.0, 1)
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    below_col = ramp.outputs["Color"]
    if below == "earth" and HQ:          # (2026-11-30) clouds over the sea in it, averaging the flat fill's brightness: a mirror (Vostok's
        cl = _node(nt, "ShaderNodeTexNoise", Scale=10.0, Detail=8.0, Roughness=0.6)    # sphere, the LK) shows an Earth, not a blue wash
        nt.links.new(coords.outputs["Generated"], cl.inputs["Vector"])
        cover = _node(nt, "ShaderNodeMapRange", _interpolation_type="SMOOTHSTEP")
        cover.inputs["From Min"].default_value = 0.5
        cover.inputs["From Max"].default_value = 0.68
        nt.links.new(cl.outputs["Fac"], cover.inputs["Value"])
        tint = _node(nt, "ShaderNodeMix", _data_type="RGBA")
        nt.links.new(cover.outputs[0], tint.inputs["Factor"])
        tint.inputs[6].default_value = (0.68, 0.72, 0.85, 1)                      # the sea (under the fill's blue)
        tint.inputs[7].default_value = (1.5, 1.42, 1.3, 1)                        # cloud
        mul = _node(nt, "ShaderNodeMix", _data_type="RGBA", _blend_type="MULTIPLY")
        mul.inputs["Factor"].default_value = 1.0
        nt.links.new(ramp.outputs["Color"], mul.inputs[6])
        nt.links.new(tint.outputs[2], mul.inputs[7])
        below_col = mul.outputs[2]
    lit = _node(nt, "ShaderNodeBackground")
    nt.links.new(below_col, lit.inputs["Color"])
    lit.inputs["Strength"].default_value = strength
    lp = _node(nt, "ShaderNodeLightPath")
    mix = _node(nt, "ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs["Fac"])
    nt.links.new(lit.outputs[0], mix.inputs[1])            # the surfaces see the lit world below
    nt.links.new(bg.outputs[0], mix.inputs[2])             # the camera sees black space and its stars
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return world


def turn(over):
    """The globe's rotation that puts the place `over` = (latitude, longitude), degrees, straight
    below the origin (at the top of the globe)."""
    from mathutils import Matrix
    lat, lon = (math.radians(a) for a in over)
    return Matrix.Rotation(-(math.pi / 2 - lat), 3, "Y") @ Matrix.Rotation(-lon, 3, "Z")


def _uvsphere(name, u, v, radius):
    """A UV sphere laid out as bmesh.ops.create_uvsphere lays it (the poles at +-Z, `u` meridians from +Y clockwise, `v`
    bands, no UVs), built from arrays: the operator took 8 s for the globe's 384 x 192 in every render process
    (2026-12-01). The shaders read Object coordinates, so only the vertices' places matter."""
    import numpy as np
    th = math.pi / 2 - np.arange(u) * (2 * math.pi / u)
    ph = np.arange(1, v) * (math.pi / v)
    ring = np.stack([np.outer(np.cos(th), np.sin(ph)), np.outer(np.sin(th), np.sin(ph)),
                     np.broadcast_to(np.cos(ph), (u, v - 1))], axis=-1).reshape(-1, 3)
    verts = np.concatenate([[[0.0, 0.0, 1.0]], ring, [[0.0, 0.0, -1.0]]]) * radius
    south = 1 + u * (v - 1)

    def at(i, j):                                          # meridian i, ring j (1 .. v-1)
        return 1 + (i % u) * (v - 1) + (j - 1)
    faces = []
    for i in range(u):
        faces.append((at(i, 1), 0, at(i + 1, 1)))
        for j in range(1, v - 1):
            faces.append((at(i, j + 1), at(i, j), at(i + 1, j), at(i + 1, j + 1)))
        faces.append((south, at(i, v - 1), at(i + 1, v - 1)))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts.tolist(), [], faces)
    me.update()
    return me


def build(col, sun_dir, altitude=4.0e5, clouds=0.65, sun_strength=5.0, over=(28.5, -80.6)):
    """The Earth below, the atmosphere, space, the sun and earthshine. `over`: the place (latitude,
    longitude) straight below the origin (Cape Canaveral by default). Returns the Earth."""
    sun_dir = Vector(sun_dir).normalized()
    # thousands of kilometres off, EEVEE's depth buffer can't resolve the globe (its screen-space
    # passes draw seams and facets across it): draw it a thousandth the size, a thousandth as far
    shrink = FAR_SHRINK if altitude > FAR else 1.0
    centre = earth_at(altitude) * shrink
    rot = turn(over)
    local_sun = rot.transposed() @ sun_dir          # the shaders work in the globe's own space
    surf = (proc_material(local_sun) if PROC else None) or surface_material(local_sun, clouds, far=altitude > FAR)
    globe = _uvsphere("earth", 384, 192, R)
    for p in globe.polygons:
        p.use_smooth = True
    globe.materials.append(surf)
    earth = bpy.data.objects.new("earth", globe)
    col.objects.link(earth)
    earth.location = centre
    earth.rotation_euler = rot.to_euler()
    earth.scale = (shrink,) * 3
    # no shadow from the globe: its shadow maps can't cover it (EEVEE's buffer overflows and
    # draws tiles of shade across the ground), and nothing in orbit is in it except at night,
    # which the sun's direction already handles
    earth.visible_shadow = False
    shell = _uvsphere("earth-atmosphere", 256, 128, R + ATMOSPHERE)
    for p in shell.polygons:
        p.use_smooth = True
    shell.materials.append(atmosphere_material(sun_dir, centre, shrink=shrink))
    air = bpy.data.objects.new("earth-atmosphere", shell)
    col.objects.link(air)
    air.location = centre
    air.rotation_euler = rot.to_euler()
    air.scale = (shrink,) * 3
    air.visible_shadow = False
    sky()
    for o in list(bpy.data.objects):
        if o.type == "LIGHT":
            bpy.data.objects.remove(o, do_unlink=True)
    light = bpy.data.lights.new("sun", "SUN")
    light.energy = sun_strength
    light.angle = math.radians(0.53)
    sun = bpy.data.objects.new("sun", light)
    sun.rotation_euler = (-sun_dir).to_track_quat("-Z", "Y").to_euler()
    col.objects.link(sun)
    # earthshine: the lit Earth below lights a craft's underside, faint and bluish
    up = bpy.data.lights.new("earthshine", "SUN")
    up.energy = 0.5 * max(0.15, sun_dir.z * -1 + 0.5)
    up.color = (0.55, 0.7, 1.0)
    up.angle = math.radians(60)
    es = bpy.data.objects.new("earthshine", up)
    es.rotation_euler = Vector((0, 0, 1)).to_track_quat("-Z", "Y").to_euler()
    col.objects.link(es)
    # the near clip not too near: with 5 cm, solid surfaces thousands of kilometres off got the
    # background's depth and vanished (the sun's disc); 50 cm keeps them (cameras stay ~3 m off)
    for cam in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        cam.data.clip_start = 0.5
        cam.data.clip_end = 2.0e7
    return earth


def key_moved(globe, air, offset, f, base=None):
    """Keys the globe and its air at `base` (their matrices, (globe's, air's); default their current
    ones) moved by `offset` at frame f, and the air shader's baked centre with them: the shell's
    glow is computed about that centre, so moving the shell alone tears it off the limb."""
    bg, ba = base if base is not None else (globe.matrix_world.copy(), air.matrix_world.copy())
    for o, b in ((globe, bg), (air, ba)):
        o.matrix_world = Matrix.Translation(offset) @ b
        o.keyframe_insert("location", frame=f)
    for mat in air.data.materials:
        for nd in mat.node_tree.nodes:
            if nd.type == "VECT_MATH" and nd.operation == "SUBTRACT" and nd.inputs[0].is_linked                     and nd.inputs[0].links[0].from_node.type == "NEW_GEOMETRY":
                nd.inputs[1].default_value = tuple(bg.translation + Vector(offset))
                nd.inputs[1].keyframe_insert("default_value", frame=f)

