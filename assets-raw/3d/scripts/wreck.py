"""A rocket breaking up over its pad or above the ground, for any vehicle: rigid pieces by Bullet,
smoke trails, fires where they land, a fireball (the R-7's, the Saturn I's and the Delta's own
break-ups came first; later vehicles use this).
"""
import math
import random

import bpy
from mathutils import Matrix, Vector

import physics
import puffs


def break_up(root, groups, skin, colliders, flight_matrix, fb, n, col, pcol, smoke, fire, blast_z=10.0, rise=0.35,
             fps=30, seed=5, shard_z=(3.0, 18.0), shard_r=1.2, fireball=1.0):
    """A rocket in pieces at frame `fb`: `groups` = ((name, (name prefixes), mass), ...) of its parts,
    each one rigid piece, plus shards of `skin`; each rides with the rocket (`flight_matrix(f)`) until
    `fb`, gets the blast's kick and Bullet takes it down among `colliders` (object names). Smoke trails,
    fires where they land, a fireball where it broke. Returns the heavy pieces' positions per frame."""
    rnd = random.Random(seed)
    bpy.context.view_layer.update()
    rest = root.matrix_world.copy()
    meshes = [o for o in root.children_recursive if o.type == "MESH" and not o.hide_render]   # (hidden parts stay hidden)
    _kept = [o.name for o in root.children_recursive if o.type == "MESH" and o.hide_render]
    if _kept:
        print("break-up keeps hidden:", ", ".join(_kept[:8]))
    pieces = []
    taken = set()
    for name, keys, mass in groups:
        objs = [o for o in meshes if o not in taken and any(o.name.startswith(k) for k in keys)]
        if not objs:
            continue
        taken.update(objs)
        obj, mid = physics.joined(f"frag-{name}", objs, rest, col)
        pieces.append((obj, mass, Matrix.Translation(mid)))
    for j in range(8):
        sh = physics.plate(f"shard{j}", (rnd.uniform(0.6, 1.4), rnd.uniform(0.5, 1.1)), skin, col)
        z = rnd.uniform(*shard_z)
        a = rnd.uniform(0, 2 * math.pi)
        pieces.append((sh, 25, Matrix.Translation((shard_r * math.cos(a), shard_r * math.sin(a), z)) @ Matrix.Rotation(a + math.pi / 2, 4, "Z")))
    blast = flight_matrix(fb - 1) @ Vector((0, 0, blast_z))
    for obj, mass, off in pieces:
        small = mass < 100
        obj.rotation_mode = "QUATERNION"
        for f in range(0, fb):
            m = flight_matrix(min(f, fb - 1)) @ off
            if f == fb - 1:
                out = m.translation - blast
                out = out.normalized() if out.length > 0.1 else Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0.3)).normalized()
                out.z = max(-0.4, min(out.z, rise))
                out.normalize()
                kick = out * (rnd.uniform(5, 9) if small else rnd.uniform(1.5, 3.5)) + Vector(
                    (rnd.uniform(-1.5, 1.5), rnd.uniform(-1.5, 1.5), rnd.uniform(0, 1.5)))
                spin = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * (2.5 if small else 0.5)
                m = Matrix.Translation(kick / fps) @ m
                m = Matrix.Translation(m.translation) @ (Matrix.Rotation(spin.length / fps, 3, spin.normalized()) @ m.to_3x3()).to_4x4()
            obj.matrix_world = m
            obj.keyframe_insert("location", frame=f)
            obj.keyframe_insert("rotation_quaternion", frame=f)
        for f, hide in ((0, True), (fb - 1, True), (fb, False)):
            obj.hide_render = hide
            obj.keyframe_insert("hide_render", frame=f)
    for o in meshes:
        for f, hide in ((fb - 1, False), (fb, True)):
            o.hide_render = hide
            o.keyframe_insert("hide_render", frame=f)
    colliders = [bpy.data.objects[c] for c in colliders if bpy.data.objects.get(c)]
    track = physics.simulate([(o, m) for o, m, _ in pieces], fb, n, colliders)
    wreck = {}
    for k, (obj, mass, _) in enumerate(pieces):
        path = [(f, track[obj.name][f].translation.copy()) for f in range(fb, n + 1)]
        for f, at in path:
            if mass >= 1000:
                wreck.setdefault(f, []).append(at)
        landed = None
        for (f0, a0), (f1, a1) in zip(path, path[1:]):
            if (a1 - a0).length * fps < 5.0 and f1 > fb + 5:
                landed = (f1, a1)
                break
        if mass >= 100 or k % 3 == 0:
            for f, at in path:
                if landed and f >= landed[0]:
                    break
                puffs.emit(pcol, smoke, f"wake{k}-{f:03d}", f, range(f, n + 1),
                           lambda age, at=at: at + Vector((0.3, 0.1, 0.6)) * age,
                           lambda age, s=1.0 if mass >= 100 else 0.5: s * (0.75 + 1.1 * math.sqrt(min(age, 3) / 3)),
                           lambda age: min(1.0, age / 0.06) * max(0.0, 0.7 - 0.22 * age),
                           lambda age: min(0.75, 0.35 + 0.5 * age), lambda age: max(0.0, 0.7 - age * 2.5))
        if landed and mass >= 100:
            lf, lat = landed
            for j in range(0, n + 1 - lf, 3):
                f = lf + j
                puffs.emit(pcol, fire, f"fire{k}-{f:03d}", f, range(f, n + 1),
                           lambda age, at=lat: at + Vector((0.5 * age, 0.15 * age, 1.6 * age)),
                           lambda age: 0.8 + 1.4 * math.sqrt(min(age, 2) / 2),
                           lambda age: min(1.0, age / 0.08) * max(0.0, 0.9 - 0.35 * age),
                           lambda age: min(1.0, 0.3 + age * 0.8), lambda age: max(0.0, 0.9 - age * 1.6))
    for j in range(16):
        off = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.6, 1))).normalized()
        reach = rnd.uniform(3.0, 7.5) * fireball
        delay = int(rnd.uniform(0, 3))
        puffs.emit(pcol, fire, f"blast-{j:02d}", fb + delay, range(fb + delay, n + 1),
                   lambda age, off=off, reach=reach: blast + off * reach * (1 - math.exp(-age / 0.18)) + Vector((0, 0, 1.2 * age)),
                   lambda age, reach=reach: 1.9 + reach * 0.45 * (1 - math.exp(-age / 0.15)) + 0.5 * age,
                   lambda age: min(1.0, 0.7 + age / 0.04) * max(0.0, 1.0 - 0.22 * age),
                   lambda age: min(0.8, age / 1.1), lambda age: max(0.0, 1.0 - age / 0.9))
    return wreck
