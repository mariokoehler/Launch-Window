"""The Mercury capsule (1959-63): a blunt cone, the heat shield 1.89 m across at its base, its sides dark shingles,
narrowing to the cylindrical recovery compartment (the parachutes) and the antenna canister on top; the retropack (three
solid retrorockets on a frame) strapped over the heat shield; on the pad and for the first minutes of flight the escape
tower (a red lattice) with its rocket on top (Wikipedia's Mercury spacecraft, Launch escape system; NASA's "This New
Ocean") *(check the proportions)*.

`build(col, parent=None, name="mc", tower=True)` returns the root at the heat shield's middle, +Z up through the nose.
Names: `mc-shield` (the heat shield), `mc-retropack` (dropped after the retrofire), `mc-tower` (the escape tower, jettisoned),
`mc-retro0..2` (the retrorockets' nozzles, for their flames), `mc-bag` (the landing bag, shown let down for the splashdown).
"""
import math

import bmesh
import bpy

import common
import craft_models
import r7

VARIANT = "atlas" if __import__("os").environ.get("LW_ATLAS") == "mercury" else "mr3"   # (the model's: mercury_space sets it per clip)

H_CONE, H_REC, H_ANT = 1.1, 0.55, 0.45      # the cone, the recovery compartment and the antenna canister's heights
R_BASE, R_TOP, R_REC, R_ANT = 0.945, 0.4, 0.4, 0.28


def build(col, parent=None, name="mc", tower=True):
    if craft_models.MERCURY_ON:                       # the user's model (craft_models.mercury_capsule), the same names
        return craft_models.mercury_capsule(col, parent, name, tower, VARIANT)
    shingles = common.material(f"{name}-shingles", (0.07, 0.07, 0.075), roughness=0.45, metallic=0.5)
    shield = common.material(f"{name}-shield", (0.42, 0.33, 0.22), roughness=0.6)
    silver = common.material(f"{name}-silver", (0.7, 0.7, 0.68), roughness=0.3, metallic=1.0)
    red = common.material(f"{name}-red", (0.62, 0.1, 0.06), roughness=0.5)
    white = common.material(f"{name}-white", (0.86, 0.86, 0.84), roughness=0.5)
    nozzle = common.material(f"{name}-nozzle", (0.08, 0.06, 0.05), roughness=0.4, metallic=0.9)
    import surface
    if surface.ART:                      # (2026-11-30) the configuration art's: dark gunmetal shingles with a sheen, beaded along the
        shingles = surface.corrugated(f"{name}-shingles", (0.1, 0.1, 0.11), ribs=0.035, radius=0.7, roughness=0.3, metallic=0.75,
                                      depth=0.5)                                 # cone; the nose, the retropack polished silver
        silver = surface.metal(f"{name}-silver", (0.78, 0.78, 0.76), roughness=0.22)
        shield = common.material(f"{name}-shield", (0.3, 0.17, 0.1), roughness=0.42, metallic=0.35)        # (copper-brown)
        red = common.material(f"{name}-red", (0.55, 0.08, 0.05), roughness=0.4, metallic=0.2)
    if surface.WEAR:
        surface.wear(shingles, "paint", bare=(0.5, 0.5, 0.5))
        surface.wear(silver, "metal", bare=(0.9, 0.9, 0.88))
    root = common.empty(name, col, parent)
    common.mesh_object(f"{name}-shield", common.lathe([(0.0, -0.12), (0.6, -0.1), (R_BASE, -0.02), (R_BASE, 0.02), (0.0, 0.02)], 64), col,
                       shield, root, smooth_angle=35)
    z1 = H_CONE
    common.mesh_object(f"{name}-cone", common.lathe([(R_BASE - 0.02, 0.02), (R_TOP, z1), (0.0, z1)], 64), col, shingles, root, smooth_angle=20)
    z2 = z1 + H_REC
    common.mesh_object(f"{name}-recovery", common.lathe([(R_REC, z1), (R_REC, z2), (0.0, z2)], 48), col, shingles, root, smooth_angle=20)
    z3 = z2 + H_ANT
    common.mesh_object(f"{name}-antenna", common.lathe([(R_ANT, z2), (R_ANT, z3), (0.0, z3)], 32), col, silver, root, smooth_angle=20)
    # the retropack: a frame with three retrorockets over the heat shield, held by three straps
    rp = common.empty(f"{name}-retropack", col, root, (0, 0, -0.12))
    common.mesh_object(f"{name}-retropack-frame", common.lathe([(0.0, 0.0), (0.42, 0.0), (0.38, -0.12), (0.0, -0.12)], 32), col, silver, rp)
    for k in range(3):
        a = 2 * math.pi * k / 3
        b = bmesh.new()
        bmesh.ops.create_uvsphere(b, u_segments=16, v_segments=8, radius=0.15)
        o = common.mesh_object(f"{name}-retro-case{k}", b, col, silver, rp, smooth_angle=60)
        o.location = (0.22 * math.cos(a), 0.22 * math.sin(a), -0.2)
        n = common.mesh_object(f"{name}-retro{k}", r7._chamber(0.06, 0.12), col, nozzle, rp, smooth_angle=50)
        n.location = (0.22 * math.cos(a), 0.22 * math.sin(a), -0.33)
        strap = bmesh.new()
        sa = a + math.pi / 3
        common.beam((0.4 * math.cos(sa), 0.4 * math.sin(sa), -0.05), (0.85 * math.cos(sa), 0.85 * math.sin(sa), 0.05), 0.02, strap)
        common.mesh_object(f"{name}-strap{k}", strap, col, silver, rp)
    # the landing bag, folded behind the heat shield (shown let down for the splashdown)
    bag = common.empty(f"{name}-bag", col, root, (0, 0, -0.1))
    common.mesh_object(f"{name}-bag-skirt", common.lathe([(0.9, 0.0), (0.85, -1.2), (0.0, -1.2)], 32), col, white, bag, smooth_angle=30)
    bag.scale = (1, 1, 0.02)
    for o in [bag] + list(bag.children_recursive):
        o.hide_render = True
    if tower:
        tw = common.empty(f"{name}-tower", col, root, (0, 0, z3))
        lat = bmesh.new()
        legs = [(0.35 * math.cos(2 * math.pi * k / 3), 0.35 * math.sin(2 * math.pi * k / 3)) for k in range(3)]
        for (x, y) in legs:
            common.beam((x, y, 0.0), (x * 0.35, y * 0.35, 3.0), 0.035, lat)
        for z, s in ((0.8, 0.82), (1.6, 0.64), (2.4, 0.46)):
            for k in range(3):
                x0, y0 = legs[k]
                x1, y1 = legs[(k + 1) % 3]
                common.beam((x0 * s, y0 * s, z), (x1 * s, y1 * s, z), 0.025, lat)
        common.mesh_object(f"{name}-tower-lattice", lat, col, red, tw)
        common.mesh_object(f"{name}-tower-motor", common.lathe([(0.0, 3.0), (0.14, 3.0), (0.14, 4.1), (0.06, 4.5), (0.0, 4.55)], 24), col, white,
                           tw, smooth_angle=35)
        for k in range(3):
            a = 2 * math.pi * k / 3
            n = common.mesh_object(f"{name}-tower-nozzle{k}", r7._chamber(0.05, 0.12), col, nozzle, tw, smooth_angle=50)
            n.location = (0.1 * math.cos(a), 0.1 * math.sin(a), 3.0)
            n.rotation_euler = (math.radians(25) * math.sin(a), math.radians(-25) * math.cos(a), 0)
    return root


HEIGHT = craft_models.MC_TOP if craft_models.MERCURY_ON else H_CONE + H_REC + H_ANT


if __name__ == "__main__":
    build(common.collection("mc"))
