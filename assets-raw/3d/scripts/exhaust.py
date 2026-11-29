"""Rocket exhaust for the 3D clips: the flame from a nozzle and the cloud billowing off the pad.

- `flame(parent, ...)`: a glowing, see-through cone hanging from a nozzle, parented to it, bright
  and white-yellow at the throat, orange further out, fading to nothing. An emission mesh, not a
  volume: EEVEE draws it sharp and cheap, and the archival grade's halation gives it its glow.
- `pad_cloud(...)`: the exhaust and steam thrown sideways by the flame deflector, a large volume
  built from soft lobes (flattened ellipsoids) whose edges are broken up by noise into billows.
  Large volumes suit EEVEE's volume grid; give the render a custom volume range round the pad.
- `flame_light(...)`: the flame's light on the pad and up into the cloud.
"""
import math

import bpy
from mathutils import Vector

import common


def _emission_cone(name, profile, col, parent, colors, strength, fade_from, length, noise=0.0):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    try:
        mat.surface_render_method = "BLENDED"
    except (AttributeError, TypeError):
        pass
    mat.use_backface_culling = False
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    coords = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(coords.outputs["Object"], sep.inputs[0])
    # t: 0 at the nozzle, 1 at the flame's end (the cone hangs down the object's -Z).
    t = nt.nodes.new("ShaderNodeMapRange")
    t.inputs["From Min"].default_value = 0.0
    t.inputs["From Max"].default_value = -length
    nt.links.new(sep.outputs["Z"], t.inputs["Value"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.0, (*colors[0], 1)
    els[1].position, els[1].color = 1.0, (*colors[-1], 1)
    for pos, c in zip((0.25, 0.6)[:len(colors) - 2], colors[1:-1]):
        e = els.new(pos)
        e.color = (*c, 1)
    nt.links.new(t.outputs[0], ramp.inputs["Fac"])
    emit = nt.nodes.new("ShaderNodeEmission")
    emit.inputs["Strength"].default_value = strength
    nt.links.new(ramp.outputs["Color"], emit.inputs["Color"])
    # Opacity: full near the nozzle, fading out from fade_from, softer at the cone's rim
    # (facing ratio), broken up by noise further out.
    fade = nt.nodes.new("ShaderNodeMapRange")
    fade.inputs["From Min"].default_value = fade_from
    fade.inputs["From Max"].default_value = 1.0
    fade.inputs["To Min"].default_value = 1.0
    fade.inputs["To Max"].default_value = 0.0
    fade.interpolation_type = "SMOOTHSTEP"
    nt.links.new(t.outputs[0], fade.inputs["Value"])
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.25
    rim = nt.nodes.new("ShaderNodeMath")
    rim.operation = "SUBTRACT"
    rim.inputs[0].default_value = 1.0
    nt.links.new(lw.outputs["Facing"], rim.inputs[1])
    alpha = nt.nodes.new("ShaderNodeMath")
    alpha.operation = "MULTIPLY"
    nt.links.new(fade.outputs[0], alpha.inputs[0])
    nt.links.new(rim.outputs[0], alpha.inputs[1])
    if noise > 0:
        tex = nt.nodes.new("ShaderNodeTexNoise")
        tex.inputs["Scale"].default_value = 1.2
        tex.inputs["Detail"].default_value = 6
        nt.links.new(coords.outputs["Object"], tex.inputs["Vector"])
        nmix = nt.nodes.new("ShaderNodeMapRange")
        nmix.inputs["To Min"].default_value = 1.0 - noise
        nt.links.new(tex.outputs["Fac"], nmix.inputs["Value"])
        a2 = nt.nodes.new("ShaderNodeMath")
        a2.operation = "MULTIPLY"
        nt.links.new(alpha.outputs[0], a2.inputs[0])
        nt.links.new(nmix.outputs[0], a2.inputs[1])
        alpha = a2
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(alpha.outputs[0], mix.inputs["Fac"])
    nt.links.new(transp.outputs[0], mix.inputs[1])
    nt.links.new(emit.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])

    obj = common.mesh_object(name, common.lathe(profile, 48), col, mat, parent, smooth_angle=80)
    obj.visible_shadow = False
    return obj


def flame(parent, col, nozzle_r=0.32, length=9.0, name="flame"):
    """The flame hanging from `parent`'s origin (put the parent at the nozzle's exit)."""
    outer = [(0.0, 0.02), (nozzle_r * 0.95, 0.0), (nozzle_r * 1.25, -length * 0.15),
             (nozzle_r * 1.9, -length * 0.5), (nozzle_r * 2.6, -length), (0.0, -length * 1.02)]
    core = [(0.0, 0.01), (nozzle_r * 0.85, 0.0), (nozzle_r * 0.8, -length * 0.12),
            (nozzle_r * 0.5, -length * 0.3), (0.0, -length * 0.42)]
    o = _emission_cone(f"{name}-outer", outer, col, parent,
                       [(1.0, 0.58, 0.1), (1.0, 0.34, 0.02), (0.85, 0.16, 0.0)],
                       strength=4.0, fade_from=0.45, length=length, noise=0.35)
    # Bright enough to read as white-hot, not so bright the view transform bleaches the orange
    # round it.
    c = _emission_cone(f"{name}-core", core, col, parent,
                       [(1.0, 0.72, 0.25), (1.0, 0.45, 0.06)],
                       strength=9.0, fade_from=0.5, length=length * 0.42)
    return o, c


def flame_light(location, col, energy=400000, color=(1.0, 0.62, 0.3), name="flame-light"):
    light = bpy.data.lights.new(name, "POINT")
    light.energy = energy
    light.color = color
    light.shadow_soft_size = 1.5
    light.volume_factor = 2.0
    obj = bpy.data.objects.new(name, light)
    obj.location = location
    col.objects.link(obj)
    return obj


def pad_cloud(col, lobes, density=3.0, size=(70, 50, 24), center=(0, 0, 10), name="pad-cloud",
              noise_scale=0.32, billow=1.1, color=(0.93, 0.92, 0.9), glow_at=None, glow_radius=7.0,
              glow=1.2, glow_color=(1.0, 0.45, 0.12)):
    """A volume of soft lobes: `lobes` is a list of (centre, radii) in world metres. Density is
    1 inside a lobe and falls off at its surface; noise pushes that surface in and out (`billow`)
    so the edges read as rolling puffs. `glow_at`: the flame's point in the cloud, which lights it
    from inside, orange, fading out over `glow_radius` (emission: a light inside a dense volume
    hardly reaches through it in EEVEE)."""
    old = bpy.data.objects.get(name)
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    bm = common.box(size, center)
    obj = common.mesh_object(name, bm, col)
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = (*color, 1)
    vol.inputs["Absorption Color"].default_value = (1, 1, 1, 1)
    nt.links.new(vol.outputs[0], out.inputs["Volume"])
    coords = nt.nodes.new("ShaderNodeTexCoord")
    p = coords.outputs["Object"]        # the box's origin is the world's, so these are world metres

    nearest = None
    for c, r in lobes:
        sub = nt.nodes.new("ShaderNodeVectorMath")
        sub.operation = "SUBTRACT"
        nt.links.new(p, sub.inputs[0])
        sub.inputs[1].default_value = c
        div = nt.nodes.new("ShaderNodeVectorMath")
        div.operation = "DIVIDE"
        nt.links.new(sub.outputs[0], div.inputs[0])
        div.inputs[1].default_value = r
        ln = nt.nodes.new("ShaderNodeVectorMath")
        ln.operation = "LENGTH"
        nt.links.new(div.outputs[0], ln.inputs[0])
        if nearest is None:
            nearest = ln.outputs["Value"]
        else:
            mn = nt.nodes.new("ShaderNodeMath")
            mn.operation = "SMOOTH_MIN"
            mn.inputs[2].default_value = 0.25
            nt.links.new(nearest, mn.inputs[0])
            nt.links.new(ln.outputs["Value"], mn.inputs[1])
            nearest = mn.outputs[0]

    big = nt.nodes.new("ShaderNodeTexNoise")
    big.inputs["Scale"].default_value = noise_scale
    big.inputs["Detail"].default_value = 6
    big.inputs["Roughness"].default_value = 0.55
    big.inputs["Distortion"].default_value = 0.3
    nt.links.new(p, big.inputs["Vector"])
    fine = nt.nodes.new("ShaderNodeTexNoise")
    fine.inputs["Scale"].default_value = noise_scale * 4
    fine.inputs["Detail"].default_value = 4
    nt.links.new(p, fine.inputs["Vector"])
    both = nt.nodes.new("ShaderNodeMath")
    both.operation = "MULTIPLY_ADD"
    nt.links.new(fine.outputs["Fac"], both.inputs[0])
    both.inputs[1].default_value = 0.3
    nt.links.new(big.outputs["Fac"], both.inputs[2])
    # field = 1 - nearest + (noise - 0.6) * billow: > 0 inside the (bumpy) cloud
    push = nt.nodes.new("ShaderNodeMath")
    push.operation = "MULTIPLY_ADD"
    nt.links.new(both.outputs[0], push.inputs[0])
    push.inputs[1].default_value = billow
    push.inputs[2].default_value = 1.0 - 0.75 * billow
    field = nt.nodes.new("ShaderNodeMath")
    field.operation = "SUBTRACT"
    nt.links.new(push.outputs[0], field.inputs[0])
    nt.links.new(nearest, field.inputs[1])
    edge = nt.nodes.new("ShaderNodeMapRange")
    edge.inputs["From Min"].default_value = 0.0
    edge.inputs["From Max"].default_value = 0.12
    edge.interpolation_type = "SMOOTHSTEP"
    nt.links.new(field.outputs[0], edge.inputs["Value"])
    dens = nt.nodes.new("ShaderNodeMath")
    dens.operation = "MULTIPLY"
    dens.inputs[1].default_value = density
    nt.links.new(edge.outputs[0], dens.inputs[0])
    nt.links.new(dens.outputs[0], vol.inputs["Density"])
    if glow_at is not None:
        gsub = nt.nodes.new("ShaderNodeVectorMath")
        gsub.operation = "DISTANCE"
        nt.links.new(p, gsub.inputs[0])
        gsub.inputs[1].default_value = glow_at
        gfall = nt.nodes.new("ShaderNodeMapRange")
        gfall.inputs["From Min"].default_value = 0.0
        gfall.inputs["From Max"].default_value = glow_radius
        gfall.inputs["To Min"].default_value = glow
        gfall.inputs["To Max"].default_value = 0.0
        gfall.interpolation_type = "SMOOTHERSTEP"
        nt.links.new(gsub.outputs["Value"], gfall.inputs["Value"])
        inside = nt.nodes.new("ShaderNodeMath")       # only where there is cloud to glow
        inside.operation = "MULTIPLY"
        nt.links.new(gfall.outputs[0], inside.inputs[0])
        nt.links.new(edge.outputs[0], inside.inputs[1])
        nt.links.new(inside.outputs[0], vol.inputs["Emission Strength"])
        vol.inputs["Emission Color"].default_value = (*glow_color, 1)
    obj.data.materials.append(mat)
    return obj


def deflector_lobes(across, base=(0.0, 0.0), scale=1.0):
    """Lobes for a cloud thrown both ways along `across` (a unit (x, y)) from a deflector at
    `base`: a column round the flame, then puffs growing and rising as they roll outwards."""
    ax, ay = across
    bx, by = base
    lobes = [((bx, by, 2.2), (3.2, 3.2, 3.0))]
    for side in (1, -1):
        for dist, (rx, ry, rz), zc in ((6.0, (5.0, 4.0, 3.4), 2.6), (12.0, (6.5, 5.0, 4.6), 3.6),
                                       (19.0, (7.5, 6.0, 5.8), 4.8)):
            d = dist * scale * side
            lobes.append(((bx + ax * d, by + ay * d, zc * scale),
                          (rx * scale, ry * scale, rz * scale)))
    return lobes
