"""A 1958 Microlock tracking station (JPL's, which followed Explorer 1), for the orbit clips' cuts to
the ground: an array of helical antennas on a square ground plane, on an azimuth-elevation mount;
the instrument van (the station's receivers were built into a 25-foot van, NASA's account), a
generator trailer, a work lamp; a desert valley with hills round it, at dusk, when a satellite
still catches the sun overhead.

`build(col)` makes the station and the evening; `point(array, az, el)` aims the array.
"""
import math
import random

import bmesh
import bpy
from mathutils import Matrix, Vector

import common
import pad

MOUNT_AT = Vector((0.0, 0.0, 0.0))


def _helix(radius, length, turns, wire, segments=180):
    curve = bpy.data.curves.new("helix", "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = wire
    curve.bevel_resolution = 2
    sp = curve.splines.new("POLY")
    sp.points.add(segments)
    for i in range(segments + 1):
        u = i / segments
        a = 2 * math.pi * turns * u
        sp.points[i].co = (radius * math.cos(a), radius * math.sin(a), length * u, 1.0)
    return curve


def antenna(col, at):
    """The mount and the array. Returns (azimuth pivot, elevation pivot): turn the first about Z,
    the second about X; the array looks along the elevation pivot's +Z."""
    steel = common.material("gs-steel", (0.6, 0.6, 0.57), roughness=0.5, metallic=0.4)
    paint = common.material("gs-paint", (0.62, 0.62, 0.58), roughness=0.55)
    copper = common.material("gs-helix", (0.75, 0.45, 0.25), roughness=0.35, metallic=1.0)
    glass = common.material("gs-fibreglass", (0.85, 0.82, 0.7), roughness=0.4, Transmission_Weight=0.3)
    base = common.lathe([(0.0, 0.0), (0.9, 0.0), (0.9, 0.3), (0.35, 0.4), (0.3, 2.2), (0.0, 2.2)], 32)
    common.mesh_object("gs-pedestal", base, col, paint, smooth_angle=40).location = at
    az = common.empty("gs-azimuth", col, None, at + Vector((0, 0, 2.2)))
    yoke = bmesh.new()
    common.beam((-1.4, 0, 0.1), (1.4, 0, 0.1), 0.3, yoke)
    for x in (-1.4, 1.4):
        common.beam((x, 0, 0.1), (x, 0, 1.3), 0.25, yoke)
    common.mesh_object("gs-yoke", yoke, col, paint, az)
    el = common.empty("gs-elevation", col, az, (0, 0, 1.2))
    el.rotation_mode = "XYZ"
    plane = bmesh.new()
    plane.from_mesh(_m(common.box((2.6, 2.6, 0.06), (0, 0, 0.0))))
    for k in range(-3, 4):
        common.beam((k * 0.4, -1.3, -0.06), (k * 0.4, 1.3, -0.06), 0.04, plane)
    common.beam((-1.3, 0, 0), (1.3, 0, 0), 0.12, plane)            # the elevation axle
    common.mesh_object("gs-groundplane", plane, col, steel, el)
    for i, (x, y) in enumerate(((-0.6, -0.6), (0.6, -0.6), (-0.6, 0.6), (0.6, 0.6))):
        tube = common.lathe([(0.0, 0.0), (0.05, 0.0), (0.05, 1.7), (0.0, 1.7)], 16)
        t = common.mesh_object(f"gs-tube{i}", tube, col, glass, el)
        t.location = (x, y, 0.03)
        h = bpy.data.objects.new(f"gs-helix{i}", _helix(0.17, 1.6, 9, 0.012))
        h.data.materials.append(copper)
        col.objects.link(h)
        h.parent = el
        h.location = (x, y, 0.08)
    return az, el


def _m(bm):
    me = bpy.data.meshes.new("tmp")
    bm.to_mesh(me)
    bm.free()
    pad._TMP.append(me)
    return me


def point(az_pivot, el_pivot, azimuth, elevation, frame=None):
    """Aims the array: azimuth (radians, from +Y towards +X), elevation above the horizon."""
    az_pivot.rotation_euler = (0, 0, -azimuth)
    el_pivot.rotation_euler = (-(math.pi / 2 - elevation), 0, 0)
    if frame is not None:
        az_pivot.keyframe_insert("rotation_euler", frame=frame)
        el_pivot.keyframe_insert("rotation_euler", frame=frame)


def build(col, sun_elevation=-3.0, sun_rotation=250.0):
    """The station in its valley at dusk. Returns (azimuth pivot, elevation pivot)."""
    sand = pad._noise_mix("gs-desert", (0.2, 0.17, 0.12), (0.33, 0.29, 0.21), 0.05, 0.95, detail=12.0)
    rock = pad._noise_mix("gs-hills", (0.12, 0.1, 0.09), (0.2, 0.17, 0.14), 0.002, 0.95, detail=8.0)
    ground = bmesh.new()
    bmesh.ops.create_grid(ground, x_segments=1, y_segments=1, size=12000)
    common.mesh_object("gs-ground", ground, col, sand)
    # hills round the valley: a ring of ridges with a ragged skyline
    rnd = random.Random(33)
    hills = bmesh.new()
    n = 480
    rings = []
    bumps = [rnd.uniform(-1, 1) for _ in range(60)]
    for r, hgt in ((2500.0, 0.0), (3600.0, 1.0), (5200.0, 0.6)):
        ring = []
        for i in range(n):
            a = 2 * math.pi * i / n
            # a skyline of ridges: a few broad swells and smaller crests, smoothly varying
            crest = sum(bumps[k] * math.sin((k + 2) * a + k) / (k + 2) ** 0.8 for k in range(12))
            h = hgt * (200 + 240 * (0.5 + 0.5 * math.sin(3 * a + 1.3)) + 120 * crest)
            ring.append(hills.verts.new((r * math.cos(a), r * math.sin(a), max(h, -1))))
        rings.append(ring)
    for lo, hi in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            hills.faces.new((lo[i], lo[j], hi[j], hi[i]))
    common.mesh_object("gs-hills", hills, col, rock, smooth_angle=40)
    # scrub: low dark bushes scattered on the valley floor
    scrub = bmesh.new()
    for _ in range(900):
        a = rnd.uniform(0, 2 * math.pi)
        d = rnd.uniform(15, 900)
        b = bmesh.new()
        bmesh.ops.create_icosphere(b, subdivisions=1, radius=0.5)
        w, hh = rnd.uniform(0.6, 1.6), rnd.uniform(0.4, 0.9)
        for v in b.verts:
            v.co.x = v.co.x * w + d * math.cos(a)
            v.co.y = v.co.y * w + d * math.sin(a)
            v.co.z = (v.co.z + 0.15) * hh
        scrub.from_mesh(_m(b))
    common.mesh_object("gs-scrub", scrub, col, common.material("gs-bush", (0.06, 0.07, 0.04), roughness=0.9),
                       smooth_angle=60)
    # the van, the generator, cables, a work lamp
    van_mat = common.material("gs-van", (0.55, 0.55, 0.5), roughness=0.5, metallic=0.3)
    window = common.material("gs-window", (0.9, 0.75, 0.45), roughness=0.3, Emission_Color=(1.0, 0.78, 0.45, 1.0),
                             Emission_Strength=4.0)
    van = common.empty("gs-van", col, None, (-11.0, 3.0, 0.0))
    van.rotation_euler.z = math.radians(-70)
    common.mesh_object("gs-van-body", common.box((7.6, 2.5, 2.6), (0, 0, 2.05)), col, van_mat, van)
    common.mesh_object("gs-van-cab", common.box((1.8, 2.4, 1.9), (4.5, 0, 1.7)), col, van_mat, van)
    for x in (-2.5, -0.8, 0.9):
        common.mesh_object(f"gs-van-win{x}", common.box((1.0, 0.06, 0.6), (x, -1.27, 2.6)), col, window, van)
    wheels = bmesh.new()
    for x in (-2.6, -1.5, 4.5):
        for y in (-1.1, 1.1):
            wheels.from_mesh(_m(common.box((0.9, 0.3, 0.9), (x, y, 0.45))))
    common.mesh_object("gs-van-wheels", wheels, col, common.material("gs-tyre", (0.02, 0.02, 0.02), roughness=0.8), van)
    gen = common.empty("gs-generator", col, None, (-15.0, -3.0, 0.0))
    gen.rotation_euler.z = math.radians(-30)
    common.mesh_object("gs-gen-box", common.box((2.6, 1.6, 1.5), (0, 0, 1.15)), col, van_mat, gen)
    cable = bpy.data.curves.new("gs-cable", "CURVE")
    cable.dimensions = "3D"
    cable.bevel_depth = 0.03
    sp = cable.splines.new("BEZIER")
    sp.bezier_points.add(2)
    for bp, co in zip(sp.bezier_points, ((-0.8, 0.3, 0.05), (-5.0, 1.4, 0.03), (-9.6, 2.2, 1.0))):
        bp.co = co
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    cable.materials.append(common.material("gs-cable-mat", (0.02, 0.02, 0.02), roughness=0.6))
    co = bpy.data.objects.new("gs-cable", cable)
    col.objects.link(co)
    pole = bmesh.new()
    common.beam((-6.0, -2.0, 0), (-6.0, -2.0, 6.0), 0.15, pole)
    common.mesh_object("gs-lamp-pole", pole, col, van_mat)
    lamp = bpy.data.lights.new("gs-lamp", "SPOT")
    lamp.energy = 4000
    lamp.spot_size = math.radians(70)
    lamp.color = (1.0, 0.85, 0.6)
    lo = bpy.data.objects.new("gs-lamp", lamp)
    lo.location = (-6.0, -2.0, 6.0)
    lo.rotation_euler = (Vector((0, 0, 3.0)) - Vector(lo.location)).to_track_quat("-Z", "Y").to_euler()
    col.objects.link(lo)
    az, el = antenna(col, MOUNT_AT)
    pad._cleanup()

    # the evening: the sun just down, the sky's afterglow; a faint skylight on the ground
    import style_tests
    for o in list(bpy.data.objects):
        if o.type == "LIGHT" and o.name not in ("gs-lamp",):
            bpy.data.objects.remove(o, do_unlink=True)
    style_tests.world_sky(elevation=sun_elevation, rotation=sun_rotation, strength=0.6)
    return az, el
