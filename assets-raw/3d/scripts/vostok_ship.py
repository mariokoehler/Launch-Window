"""The Vostok spacecraft (1960-63; Korabl-Sputnik 2 to Vostok 6): the descent module, a 2.3 m sphere
with its ablative covering, portholes and hatch, held by four metal straps on the instrument module,
a double cone with a ring of gas bottles round its widest part, the TDU retro-rocket's nozzle at its
aft end and antennas (Wikipedia's Vostok (spacecraft); russianspaceweb.com's Vostok pages). Details
plausible, not surveyed *(check the bottles' count, the antennas)*.

`build(col, parent=None, name="vostok", model=None)` returns (root, sphere, module): the root at the instrument
module's aft end on the axis, +Z towards the sphere; `sphere` and `module` are empties for the two
halves (the modules' separation moves `sphere`); straps are on the module. `model` (default: `LW_VOSTOK_MODEL`,
never for the Voskhod): the user's model's spacecraft in place of ours (craft_models.vostok), our empties still the
parts that move.
"""
import math

import os

import bmesh
import bpy

import common
import craft_models

VOSKHOD = os.environ.get("LW_VOSKHOD", "")      # "1": the Voskhod (the backup retro on the sphere's top); "airlock": also Volga

MODULE = 2.25           # the instrument module's length
WIDEST = (1.21, 1.45)   # its widest radius, and how far up (nearer the sphere)
SPHERE_R = 1.15


def build(col, parent=None, name="vostok", model=None):
    grey = common.material(f"{name}-sphere", (0.42, 0.41, 0.38), roughness=0.75)
    metal = common.material(f"{name}-metal", (0.68, 0.68, 0.66), roughness=0.35, metallic=0.85)
    bottle = common.material(f"{name}-bottle", (0.55, 0.56, 0.55), roughness=0.3, metallic=0.9)
    glass = common.material(f"{name}-glass", (0.02, 0.03, 0.04), roughness=0.05, metallic=0.2, Coat_Weight=0.8)
    dark = common.material(f"{name}-dark", (0.07, 0.07, 0.07), roughness=0.5, metallic=0.4)
    nozzle = common.material(f"{name}-nozzle", (0.08, 0.06, 0.05), roughness=0.4, metallic=0.9)
    import surface
    if surface.ART:                      # (2026-11-30) the configuration art's: a polished silver sphere, the module ribbed silver,
        grey = surface.metal(f"{name}-sphere", (0.85, 0.85, 0.83), roughness=0.09)      # its tanks dark (Voskhod's olive green)
        metal = surface.corrugated(f"{name}-metal", (0.72, 0.72, 0.7), ribs=0.07, radius=1.0, roughness=0.25, metallic=0.9, depth=0.3)
        dark = common.material(f"{name}-dark", (0.22, 0.22, 0.23), roughness=0.22, metallic=0.9)        # (the hatch: dark polished)
        bottle = (common.material(f"{name}-bottle", (0.17, 0.21, 0.12), roughness=0.32, metallic=0.4) if VOSKHOD else
                  common.material(f"{name}-bottle", (0.12, 0.12, 0.13), roughness=0.3, metallic=0.8))
    if surface.WEAR:
        surface.wear(grey, "metal" if surface.ART else "paint", bare=(0.9, 0.9, 0.88), amount=0.7)
        surface.wear(metal, "metal", bare=(0.9, 0.9, 0.88))
    root = common.empty(name, col, parent)
    module = common.empty(f"{name}-module", col, root)
    r, h = WIDEST
    prof = [(0.0, 0.0), (0.55, 0.0), (r, h), (0.95, MODULE), (0.0, MODULE)]
    common.mesh_object(f"{name}-module-body", common.lathe(prof, 64), col, metal, module, smooth_angle=20)
    if surface.GREEBLES:                 # small hardware on the module's two cones (it never re-enters), clear of the tanks' ring
        import greebles
        gm = surface.metal(f"{name}-greeble-metal", (0.55, 0.55, 0.53), roughness=0.42)
        if surface.WEAR:
            surface.wear(gm, "metal", bare=(0.75, 0.75, 0.72))
        mats = dict(metal=gm, paint=bottle, dark=dark, gold=common.material(f"{name}-greeble-gold", (0.6, 0.45, 0.2), roughness=0.45,
                                                                            metallic=1.0),
                    foil=surface.foil(f"{name}-greeble-foil", (0.6, 0.6, 0.58), roughness=0.34))
        greebles.scatter(f"{name}-module-lower", col, module, mats, (0.3, h - 0.28), 31, density=2.2, profile=prof, pipes=4, rails=0,
                         rows=2)
        greebles.scatter(f"{name}-module-upper", col, module, mats, (h + 0.28, MODULE - 0.15), 32, density=2.2, profile=prof, pipes=2,
                         rails=0, rows=1, avoid=[(k * math.pi / 2 + math.pi / 4, MODULE - 0.1, 0.12) for k in range(4)])
    for k in range(16):
        a = 2 * math.pi * k / 16
        b = bmesh.new()
        bmesh.ops.create_uvsphere(b, u_segments=16, v_segments=10, radius=0.17)
        o = common.mesh_object(f"{name}-bottle{k}", b, col, bottle, module, smooth_angle=60)
        o.location = ((r + 0.06) * math.cos(a), (r + 0.06) * math.sin(a), h)
    noz = common.lathe([(0.0, 0.05), (0.12, 0.05), (0.15, 0.0), (0.3, -0.45), (0.27, -0.45), (0.0, -0.05)], 32)
    common.mesh_object(f"{name}-tdu", noz, col, nozzle, module, smooth_angle=50)
    for k in range(4):                                       # the instrument module's antennas, swept back
        a = math.pi / 4 + k * math.pi / 2
        rod = bmesh.new()
        common.beam((0.55 * math.cos(a), 0.55 * math.sin(a), 0.1), (1.3 * math.cos(a), 1.3 * math.sin(a), -0.9), 0.015, rod)
        common.mesh_object(f"{name}-antenna{k}", rod, col, metal, module)
    # the straps over the sphere, from the module's top ring to a fitting on the sphere's crown
    # (each strap on its own hinge at its foot, `<name>-strap<k>`: rotate its local X to swing it open, outward, as the
    # separation releases them; they stay on the module)
    zc = MODULE + SPHERE_R - 0.12
    from mathutils import Matrix, Vector
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        rr = SPHERE_R + 0.025
        pts = []
        for i in range(13):
            th = math.radians(-50 + 140 * i / 12)          # from below the equator over towards the crown
            pts.append(Vector((rr * math.cos(th) * math.cos(a), rr * math.cos(th) * math.sin(a), zc + rr * math.sin(th))))
        hinge = common.empty(f"{name}-strap{k}", col, module, tuple(pts[0]))
        hinge.rotation_euler = (0.0, 0.0, a + math.pi / 2)  # its X along the hull's tangent: +X swings the strap outward
        inv = (Matrix.Translation(pts[0]) @ Matrix.Rotation(a + math.pi / 2, 4, "Z")).inverted()
        strap = bmesh.new()
        for p0, p1 in zip(pts, pts[1:]):
            common.beam(tuple(inv @ p0), tuple(inv @ p1), 0.05, strap)
        common.mesh_object(f"{name}-strap{k}-band", strap, col, metal, hinge)
    sphere = common.empty(f"{name}-sphere", col, root, (0, 0, zc))
    b = bmesh.new()
    bmesh.ops.create_uvsphere(b, u_segments=64, v_segments=32, radius=SPHERE_R)
    common.mesh_object(f"{name}-sphere-body", b, col, grey, sphere, smooth_angle=60)
    for k, (az, el, rad) in enumerate(((0.3, 0.25, 0.14), (2.0, -0.1, 0.11), (-1.2, 0.4, 0.09))):
        w = common.lathe([(0.0, 0.0), (rad, 0.0), (rad, 0.03), (0.0, 0.03)], 24)
        o = common.mesh_object(f"{name}-window{k}", w, col, glass, sphere, smooth_angle=60)
        n = (math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el))
        o.location = tuple(c * (SPHERE_R - 0.012) for c in n)
        from mathutils import Vector
        o.rotation_euler = Vector((0, 0, 1)).rotation_difference(Vector(n)).to_euler()
    hatch = common.lathe([(0.0, 0.0), (0.5, 0.0), (0.5, 0.025), (0.0, 0.025)], 32)
    ht = common.mesh_object(f"{name}-hatch", hatch, col, dark, sphere, smooth_angle=60)
    from mathutils import Vector
    n = Vector((-0.6, -0.55, 0.58)).normalized()
    ht.location = n * (SPHERE_R - 0.01)
    ht.rotation_euler = Vector((0, 0, 1)).rotation_difference(n).to_euler()
    whip = bmesh.new()
    common.beam((0, 0, SPHERE_R), (0, 0, SPHERE_R + 1.4), 0.012, whip)
    common.mesh_object(f"{name}-whip", whip, col, metal, sphere)
    if VOSKHOD:                                                 # the backup solid retrorocket on the sphere's crown
        bk = common.empty(f"{name}-backup", col, sphere, (0, 0, SPHERE_R - 0.06))
        common.mesh_object(f"{name}-backup-body", common.lathe([(0.0, 0.0), (0.38, 0.0), (0.38, 0.7), (0.28, 0.85), (0.0, 0.85)], 32), col,
                           metal, bk, smooth_angle=30)
        for k in range(3):
            a = 2 * math.pi * k / 3
            o = common.mesh_object(f"{name}-backup-nozzle{k}", common.lathe([(0.0, 0.0), (0.07, 0.0), (0.11, 0.18), (0.0, 0.18)], 16), col,
                                   nozzle, bk, smooth_angle=50)
            o.location = (0.18 * math.cos(a), 0.18 * math.sin(a), 0.82)
    if VOSKHOD == "airlock":                                    # Volga, the inflatable airlock, over the hatch
        fabric = common.material(f"{name}-fabric", (0.86, 0.85, 0.8), roughness=0.85)
        al = common.empty(f"{name}-airlock", col, sphere)
        al.location = n * (SPHERE_R - 0.25)
        al.rotation_euler = Vector((0, 0, 1)).rotation_difference(n).to_euler()
        common.mesh_object(f"{name}-airlock-body", common.lathe([(0.0, 0.0), (0.6, 0.0), (0.6, 2.3), (0.0, 2.3)], 48), col, fabric, al,
                           smooth_angle=30)
        for z in (0.5, 1.15, 1.8):
            common.mesh_object(f"{name}-airlock-rib{z}", common.lathe([(0.615, z), (0.615, z + 0.08)], 48), col, metal, al, smooth_angle=30)
        common.mesh_object(f"{name}-airlock-rim", common.lathe([(0.62, 2.25), (0.62, 2.35), (0.42, 2.35), (0.42, 2.3)], 48), col, dark, al,
                           smooth_angle=30)
        lid = common.empty(f"{name}-airlock-lid", col, al, (0.42, 0, 2.35))      # hinged at its edge
        common.mesh_object(f"{name}-airlock-lid-disc", common.lathe([(0.0, 0.0), (0.42, 0.0), (0.42, 0.04), (0.0, 0.04)], 32), col, dark, lid,
                           smooth_angle=30).location = (-0.42, 0, 0)
    if model is None:
        model = craft_models.VOSTOK_ON and not VOSKHOD
    if model:
        craft_models.vostok(name, root, sphere, module)
    elif VOSKHOD and craft_models.VOSKHOD_ON:                   # (the user's Voskhod: craft_models.voskhod)
        craft_models.voskhod(name, root, sphere, module, VOSKHOD == "airlock")
    return root, sphere, module


if __name__ == "__main__":
    build(common.collection("vostok"))
