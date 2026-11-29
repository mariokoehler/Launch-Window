"""A small town at dusk, for the orbit clips' cuts to the ground (what people saw of the first
satellites: a bright point crossing the evening sky): low houses with pitched roofs and lit windows,
a few trees, power poles, and on the roof the camera stands on, a radio amateur's antenna mast with
its wire dipole (the beeps the world heard). Generic, no particular country; no people.

`build(col)` makes the town and the evening, returns the camera's roof point.
"""
import math
import random

import bmesh
import bpy
from mathutils import Vector

import common
import pad


def _m(bm):
    me = bpy.data.meshes.new("tmp")
    bm.to_mesh(me)
    bm.free()
    pad._TMP.append(me)
    return me


def _house(walls, roofs, windows, x, y, w, d, h, heading, rnd):
    """A house: walls, a gable roof, lit and dark windows on its long sides."""
    c, s = math.cos(heading), math.sin(heading)

    def at(px, py, pz):
        return (x + px * c - py * s, y + px * s + py * c, pz)

    b = common.box((w, d, h), (0, 0, h / 2))
    for v in b.verts:
        v.co = Vector(at(v.co.x, v.co.y, v.co.z))
    walls.from_mesh(_m(b))
    rb = bmesh.new()
    ridge = h + d * 0.45
    pts = [(-w / 2 - 0.3, -d / 2 - 0.4, h - 0.1), (w / 2 + 0.3, -d / 2 - 0.4, h - 0.1), (w / 2 + 0.3, 0, ridge),
           (-w / 2 - 0.3, 0, ridge), (-w / 2 - 0.3, d / 2 + 0.4, h - 0.1), (w / 2 + 0.3, d / 2 + 0.4, h - 0.1)]
    vs = [rb.verts.new(at(*p)) for p in pts]
    rb.faces.new((vs[0], vs[1], vs[2], vs[3]))
    rb.faces.new((vs[3], vs[2], vs[5], vs[4]))
    gable = [rb.verts.new(at(-w / 2, -d / 2, h)), rb.verts.new(at(-w / 2, d / 2, h)), rb.verts.new(at(-w / 2, 0, ridge - 0.1))]
    rb.faces.new(gable)
    gable2 = [rb.verts.new(at(w / 2, -d / 2, h)), rb.verts.new(at(w / 2, 0, ridge - 0.1)), rb.verts.new(at(w / 2, d / 2, h))]
    rb.faces.new(gable2)
    roofs.from_mesh(_m(rb))
    for side in (-1, 1):
        for i in range(max(1, int(w / 2.6))):
            px = -w / 2 + 1.3 + i * 2.6
            if px > w / 2 - 0.8:
                break
            lit = rnd.random() < 0.55
            wb = common.box((0.9, 0.08, 1.1), (0, 0, 0))
            for v in wb.verts:
                v.co = Vector(at(v.co.x + px, v.co.y + side * (d / 2 + 0.03), v.co.z + h * 0.55))
            (windows[0] if lit else windows[1]).from_mesh(_m(wb))


def build(col, sun_elevation=-5.0, sun_rotation=250.0):
    rnd = random.Random(1957)
    ground = bmesh.new()
    bmesh.ops.create_grid(ground, x_segments=1, y_segments=1, size=6000)
    common.mesh_object("town-ground", ground, col,
                       pad._noise_mix("town-earth", (0.05, 0.05, 0.04), (0.09, 0.085, 0.07), 0.05, 0.95))
    walls, roofs = bmesh.new(), bmesh.new()
    lit, dark = bmesh.new(), bmesh.new()
    placed = []
    for i in range(140):
        for _ in range(20):
            x, y = rnd.uniform(-160, 160), rnd.uniform(8, 260)
            if all((x - px) ** 2 + (y - py) ** 2 > 18 ** 2 for px, py in placed):
                break
        placed.append((x, y))
        w, d, h = rnd.uniform(7, 12), rnd.uniform(6, 9), rnd.uniform(3.0, 6.5)
        _house(walls, roofs, (lit, dark), x, y, w, d, h, rnd.choice((0.0, math.pi / 2)) + rnd.uniform(-0.1, 0.1), rnd)
    # the roof the camera stands on (close, in the foreground) and its antenna mast
    _house(walls, roofs, (lit, dark), 0.0, -4.0, 10.0, 8.0, 5.0, 0.0, rnd)
    common.mesh_object("town-walls", walls, col,
                       pad._noise_mix("town-plaster", (0.25, 0.23, 0.2), (0.35, 0.32, 0.27), 0.6, 0.9))
    common.mesh_object("town-roofs", roofs, col, common.material("town-roof", (0.12, 0.08, 0.07), roughness=0.8))
    common.mesh_object("town-windows-lit", lit, col,
                       common.material("town-lamp", (0.9, 0.7, 0.4), Emission_Color=(1.0, 0.72, 0.38, 1.0),
                                       Emission_Strength=3.0))
    common.mesh_object("town-windows-dark", dark, col, common.material("town-glass", (0.02, 0.02, 0.025), roughness=0.1))
    trees = bmesh.new()
    for _ in range(90):
        x, y = rnd.uniform(-200, 200), rnd.uniform(10, 320)
        b = bmesh.new()
        bmesh.ops.create_icosphere(b, subdivisions=2, radius=1.0)
        r, h = rnd.uniform(2.5, 4.5), rnd.uniform(6, 12)
        for v in b.verts:
            v.co = Vector((x + v.co.x * r, y + v.co.y * r, h * 0.6 + v.co.z * h * 0.45))
        trees.from_mesh(_m(b))
    common.mesh_object("town-trees", trees, col, common.material("town-tree", (0.03, 0.04, 0.025), roughness=0.9),
                       smooth_angle=60)
    poles = bmesh.new()
    for i in range(12):
        x = -120 + i * 22
        common.beam((x, 30, 0), (x, 30, 9), 0.25, poles)
        common.beam((x - 1.1, 30, 8.6), (x + 1.1, 30, 8.6), 0.15, poles)
    mast = bmesh.new()
    common.beam((3.0, -4.0, 8.0), (3.0, -4.0, 14.5), 0.09, mast)
    common.beam((3.0, -4.0, 14.2), (-6.0, 14.0, 9.0), 0.02, mast)       # the dipole's wire, off to a chimney
    common.beam((3.0, -4.0, 14.2), (12.0, 10.0, 8.5), 0.02, mast)
    for k in range(3):                                                  # its guys
        a = k * 2 * math.pi / 3
        common.beam((3.0, -4.0, 12.0), (3.0 + 2.5 * math.cos(a), -4.0 + 2.5 * math.sin(a), 7.3), 0.012, mast)
    common.mesh_object("town-poles", poles, col, common.material("town-wood", (0.07, 0.05, 0.035), roughness=0.85))
    common.mesh_object("town-mast", mast, col, common.material("town-steel", (0.1, 0.1, 0.1), roughness=0.5, metallic=0.6))
    pad._cleanup()
    import style_tests
    for o in list(bpy.data.objects):
        if o.type == "LIGHT":
            bpy.data.objects.remove(o, do_unlink=True)
    style_tests.world_sky(elevation=sun_elevation, rotation=sun_rotation, strength=0.6)
    return Vector((0.0, -4.0, 8.5))
