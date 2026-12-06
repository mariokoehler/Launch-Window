"""The Gemini spacecraft (1964-66): the re-entry module (a dark cone 2.3 m across at its heat shield, its nose the cylindrical
rendezvous-and-recovery section with the docking bar), and behind it the white adapter (the retro section with four
retrorockets, then the equipment section, flaring to 3.05 m), about 5.8 m in all (Wikipedia's Project Gemini, Gemini
spacecraft) *(check the proportions)*.

`build(col, parent=None, name="gm")` returns the root at the adapter's base, +Z forward through the nose. Names:
`gm-capsule` (the re-entry module, its heat shield at its base), `gm-retro` (the retro section, dropped after the retrofire),
`gm-equipment` (the equipment section, dropped before it), `gm-retro0..3` (the retrorockets' nozzles), `gm-nose` (the docking
end). `CAPSULE_AT` the heat shield's height above the root.
"""
import math

import bmesh
import bpy

import common
import r7

EQUIP = (0.0, 1.5)           # the equipment section (white, flaring to 3.05 m at its base)
RETRO = (1.5, 2.3)           # the retro section
CAPSULE_AT = 2.3
CAP_H = 3.4                  # the re-entry module to the nose's end


def build(col, parent=None, name="gm"):
    import os
    import craft_models
    if craft_models.GEMINI_ON:                           # (2026-12-02) the user's own model (craft_models.py)
        import sys
        return craft_models.gemini(col, parent, name, sys.modules[__name__])
    if os.environ.get("LW_GEMINI_SIMPLE"):
        white = common.material(f"{name}-white", (0.86, 0.86, 0.84), roughness=0.5)
        dark = common.material(f"{name}-dark", (0.08, 0.08, 0.09), roughness=0.45, metallic=0.4)
        silver = common.material(f"{name}-silver", (0.7, 0.7, 0.68), roughness=0.3, metallic=1.0)
        nozzle = common.material(f"{name}-nozzle", (0.08, 0.06, 0.05), roughness=0.4, metallic=0.9)
        glass = silver
    else:                                                # (2026-11-30) the adapter's ribbed skin, the capsule's dark
        import surface                                   # corrugated shingles, glass windows, bare-metal fittings
        art = surface.ART                                # (the configuration art's: the adapter polished silver, not white;
        if art:                                          # the capsule navy-black metal; gold foil in the adapter's open end)
            white = surface.corrugated(f"{name}-white", (0.7, 0.71, 0.7), ribs=0.09, radius=1.4, roughness=0.22, metallic=0.9, depth=0.35)
            dark = surface.corrugated(f"{name}-dark", (0.05, 0.055, 0.075), ribs=0.05, radius=0.9, roughness=0.3, metallic=0.7, depth=0.6)
        else:
            white = surface.corrugated(f"{name}-white", (0.86, 0.86, 0.84), ribs=0.09, radius=1.4, roughness=0.45, metallic=0.0, depth=0.35)
            dark = surface.corrugated(f"{name}-dark", (0.09, 0.09, 0.1), ribs=0.05, radius=0.9, roughness=0.35, metallic=0.55, depth=0.6)
        silver = surface.metal(f"{name}-silver", (0.72, 0.72, 0.7), roughness=0.25)
        nozzle = surface.metal(f"{name}-nozzle", (0.1, 0.08, 0.07), roughness=0.32)
        glass = common.material(f"{name}-glass", (0.02, 0.03, 0.04), roughness=0.05, metallic=0.2, Coat_Weight=0.8)
        if surface.WEAR:
            surface.wear(white, "metal" if art else "paint", bare=(0.9, 0.9, 0.88))
            surface.wear(dark, "paint", bare=(0.5, 0.5, 0.5))
            surface.wear(silver, "metal", bare=(0.9, 0.9, 0.88))
            surface.wear(nozzle, "metal", bare=(0.4, 0.38, 0.36))
    shield = common.material(f"{name}-shield", (0.42, 0.33, 0.22), roughness=0.6)
    root = common.empty(name, col, parent)
    eq = common.empty(f"{name}-equipment", col, root)
    open_aft = not os.environ.get("LW_GEMINI_SIMPLE") and __import__("surface").ART     # (the art: an open end, foil inside)
    shell = [(1.525, EQUIP[0]), (1.25, EQUIP[1]), (0.0, EQUIP[1])] if open_aft else         [(0.0, EQUIP[0]), (1.525, EQUIP[0]), (1.25, EQUIP[1]), (0.0, EQUIP[1])]
    common.mesh_object(f"{name}-equipment-shell", common.lathe(shell, 64), col, white, eq, smooth_angle=30)
    rt = common.empty(f"{name}-retro", col, root)
    common.mesh_object(f"{name}-retro-shell", common.lathe([(1.25, RETRO[0]), (1.15, RETRO[1]), (0.0, RETRO[1]), (0.0, RETRO[0])], 64), col,
                       white, rt, smooth_angle=30)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        n = common.mesh_object(f"{name}-retro{k}", r7._chamber(0.08, 0.15), col, nozzle, rt, smooth_angle=50)
        n.location = (0.5 * math.cos(a), 0.5 * math.sin(a), RETRO[0] + 0.05)
    cap = common.empty(f"{name}-capsule", col, root, (0, 0, CAPSULE_AT))
    common.mesh_object(f"{name}-shield", common.lathe([(0.0, -0.1), (0.8, -0.08), (1.15, -0.02), (1.15, 0.02), (0.0, 0.02)], 64), col, shield,
                       cap, smooth_angle=35)
    common.mesh_object(f"{name}-cabin", common.lathe([(1.13, 0.02), (0.55, 1.7), (0.0, 1.7)], 64), col, dark, cap, smooth_angle=20)
    common.mesh_object(f"{name}-nose", common.lathe([(0.5, 1.7), (0.45, 3.2), (0.38, 3.4), (0.0, 3.4)], 48), col, dark, cap, smooth_angle=20)
    if not os.environ.get("LW_GEMINI_SIMPLE"):
        _art_detail(col, name, eq, rt, silver, dark)
    for k, y in enumerate((-0.3, 0.3)):                    # the two hatches' windows
        w = common.mesh_object(f"{name}-window{k}", common.box((0.06, 0.22, 0.3), (0.0, 0.0, 0.0)), col, glass, cap)
        w.location = (0.75, y, 1.1)
        w.rotation_euler = (0, math.radians(-19), 0)
    for k, y in enumerate((-0.32, 0.32)):                 # the two hatches over the seats, hinged at their outer edge
        h = common.empty(f"{name}-hatch{k}", col, cap, (0.62, y + (0.2 if y > 0 else -0.2), 1.0))
        h.rotation_euler = (0, math.radians(-19), 0)
        hp = common.mesh_object(f"{name}-hatch{k}-door", common.box((0.06, 0.4, 0.9), (0.0, -0.2 if y > 0 else 0.2, 0.1)), col, dark, h)
    bar = bmesh.new()
    common.beam((0.0, 0.0, 3.4), (0.0, 0.0, 3.62), 0.03, bar)
    common.mesh_object(f"{name}-docking-bar", bar, col, silver, cap)
    return root


def _art_detail(col, name, eq, rt, silver, dark):
    """(2026-11-30) The configuration art's adapter: gold foil across its open aft end, small hardware over the equipment and retro
    sections' skin (greebles.py; parented to them, so they jettison and hide with them). The capsule stays clean: it re-enters."""
    import surface
    if surface.ART:                                      # the open end: a dark lining, a domed foil bulkhead set back, tanks and
        foil = surface.foil(f"{name}-aft-foil", (0.8, 0.58, 0.24), roughness=0.22, crinkle=6.0)     # boxes in front of it
        lining = common.material(f"{name}-aft-lining", (0.04, 0.04, 0.045), roughness=0.6)
        common.mesh_object(f"{name}-aft-lining", common.lathe([(1.515, EQUIP[0] + 0.005), (1.43, EQUIP[0] + 0.45)], 64), col, lining, eq,
                           smooth_angle=40)
        common.mesh_object(f"{name}-aft-foil", common.lathe([(1.43, EQUIP[0] + 0.45), (0.9, EQUIP[0] + 0.55), (0.0, EQUIP[0] + 0.62)], 64),
                           col, foil, eq, smooth_angle=50)
        import bmesh
        inner = bmesh.new()
        for k in range(3):                               # spherical tanks wrapped in foil
            a = 0.6 + k * 2.1
            bmesh.ops.create_uvsphere(inner, u_segments=24, v_segments=12, radius=0.26,
                                      matrix=__import__("mathutils").Matrix.Translation((0.85 * math.cos(a), 0.85 * math.sin(a), EQUIP[0] + 0.42)))
        common.mesh_object(f"{name}-aft-tanks", inner, col, foil, eq, smooth_angle=60)
        boxes = bmesh.new()
        for k in range(5):                               # electronics in black boxes, a cable run
            a = 1.6 + k * 1.25
            r = 0.45 if k % 2 else 1.05
            bmesh.ops.create_cube(boxes, size=1.0, matrix=__import__("mathutils").Matrix.Translation((r * math.cos(a), r * math.sin(a), EQUIP[0] + 0.46))
                                  @ __import__("mathutils").Matrix.Rotation(a, 4, "Z") @ __import__("mathutils").Matrix.Diagonal((0.28, 0.2, 0.16, 1)))
        common.mesh_object(f"{name}-aft-boxes", boxes, col, lining, eq)
    if surface.GREEBLES:
        import greebles
        gm = surface.metal(f"{name}-greeble-metal", (0.55, 0.55, 0.53), roughness=0.42)
        if surface.WEAR:
            surface.wear(gm, "metal", bare=(0.75, 0.75, 0.72))
        mats = dict(metal=gm, paint=dark, dark=common.material(f"{name}-greeble-dark", (0.05, 0.05, 0.05), roughness=0.6),
                    gold=common.material(f"{name}-greeble-gold", (0.6, 0.45, 0.2), roughness=0.45, metallic=1.0),
                    foil=surface.foil(f"{name}-greeble-foil", (0.6, 0.6, 0.58), roughness=0.34))
        greebles.scatter(f"{name}-equipment", col, eq, mats, (EQUIP[0] + 0.15, EQUIP[1] - 0.12), 21, density=1.6,
                         profile=[(1.525, EQUIP[0]), (1.25, EQUIP[1])], pipes=4, rails=1, rows=2)
        greebles.scatter(f"{name}-retro", col, rt, mats, (RETRO[0] + 0.08, RETRO[1] - 0.1), 22, density=1.6,
                         profile=[(1.25, RETRO[0]), (1.15, RETRO[1])], pipes=2, rails=0, rows=1)


def capsule_only(col, name="gm"):
    """The re-entry module alone (the adapter gone), its root at its heat shield."""
    root = build(col, name=name)
    for nm in (f"{name}-equipment", f"{name}-retro"):
        o = bpy.data.objects[nm]
        for x in [o] + list(o.children_recursive):
            x.hide_render = True
    return root


def agena_target(col, parent=None, name="tv", pose="orbit"):
    """The Agena target vehicle (the Agena D, 1.52 m across, about 7 m, with the target docking adapter: a cone with its
    latches, a ring of lights *(check)*), its root at its engine's end, +Z to the docking cone. With the user's model
    (`LW_GATV_MODEL=` for ours) in its `pose` (craft_models.gatv)."""
    import os
    import craft_models
    if craft_models.GATV_ON:
        return craft_models.gatv(col, parent, name, pose)
    import surface
    detail = not os.environ.get("LW_GEMINI_SIMPLE")
    if detail and surface.ART:                            # (the configuration art's: ribbed silver)
        white = surface.corrugated(f"{name}-white", (0.72, 0.72, 0.71), ribs=0.07, radius=0.76, roughness=0.22, metallic=0.9, depth=0.3)
    elif detail:
        white = surface.paint(f"{name}-white", (0.86, 0.86, 0.84), roughness=0.4, metallic=0.0, panel=(0.8, 1.2), radius=0.76)
    else:
        white = common.material(f"{name}-white", (0.86, 0.86, 0.84), roughness=0.5)
    dark = common.material(f"{name}-dark", (0.1, 0.1, 0.1), roughness=0.45)
    silver = surface.metal(f"{name}-silver", (0.72, 0.72, 0.7), roughness=0.25) if detail else         common.material(f"{name}-silver", (0.72, 0.72, 0.7), roughness=0.3, metallic=1.0)
    nozzle = common.material(f"{name}-nozzle", (0.08, 0.06, 0.05), roughness=0.4, metallic=0.9)
    if detail and surface.WEAR:
        surface.wear(white, "metal" if surface.ART else "paint", bare=(0.9, 0.9, 0.88))
        surface.wear(silver, "metal", bare=(0.9, 0.9, 0.88))
    root = common.empty(name, col, parent)
    common.mesh_object(f"{name}-body", common.lathe([(0.0, 0.6), (0.76, 0.6), (0.76, 6.2), (0.0, 6.2)], 48), col, white, root, smooth_angle=30)
    common.mesh_object(f"{name}-aft", common.lathe([(0.77, 0.6), (0.77, 2.0)], 48), col, dark, root, smooth_angle=30)
    e = common.mesh_object(f"{name}-engine", r7._chamber(0.4, 1.0), col, nozzle, root, smooth_angle=50)
    e.location = (0, 0, 0.6)
    common.mesh_object(f"{name}-tda", common.lathe([(0.76, 6.2), (0.7, 6.6), (0.55, 6.6), (0.35, 6.75), (0.6, 7.2), (0.62, 7.25), (0.0, 7.25)], 48),
                       col, silver, root, smooth_angle=30)
    return root



def set_hatch(k, u, name="gm"):
    """Hatch `k` closed (0) or swung open about its outer edge (1)."""
    import craft_models
    mh = craft_models.hatch(k, name)
    if mh is not None:
        craft_models.set_hatch(mh, u)
        return
    h = bpy.data.objects[f"{name}-hatch{k}"]
    side = -1 if k == 0 else 1
    h.rotation_euler = (side * math.radians(100) * u, math.radians(-19), 0)


def key_hatch(k, f, u, name="gm"):
    import craft_models
    mh = craft_models.hatch(k, name)
    if mh is not None:
        craft_models.key_hatch(mh, f, u)
        return
    set_hatch(k, u, name)
    bpy.data.objects[f"{name}-hatch{k}"].keyframe_insert("rotation_euler", frame=f)

if __name__ == "__main__":
    build(common.collection("gm"))
