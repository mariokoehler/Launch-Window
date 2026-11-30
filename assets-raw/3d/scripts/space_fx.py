"""Effects in space shared by the orbit and ascent clips: a stack breaking apart with no ground to fall
to (copies of its parts fly apart and tumble from the break, a brief flash, a thinning cloud), and
small gas puffs (springs, thrusters, a knock).
"""
import math
import random

import bpy
from mathutils import Quaternion, Vector

import common
import puffs


def _is_detail(o):
    return "-greebles-" in o.name or o.name.endswith("-bolts")


def _details_stay_on(groups):
    """Small hardware (greebles.py's merged meshes: one object spanning a whole band of a hull) goes with the biggest other
    fragment on the same module, not off on its own as a ring; with nothing else on its module it keeps its own group."""
    out = {k: list(v) for k, v in groups.items()}
    for key in list(out):
        objs = out[key]
        if not objs or not all(_is_detail(o) for o in objs):
            continue
        parent = objs[0].parent
        hosts = [(sum(len(o.data.vertices) for o in v if o.type == "MESH"), k) for k, v in out.items()
                 if k != key and v and not all(_is_detail(o) for o in v) and any(o.parent == parent for o in v)]
        if hosts:
            out[max(hosts)[1]] += objs
            del out[key]
    return out


def break_apart(groups, centre, fb, n, col, pcol, fps=30, seed=31, speed=(4.0, 9.0), flash=1.0):
    """`groups`: {name: [mesh objects]}, each flying off as one piece from frame `fb` (copies take over
    from the originals, which keep their motion up to the break). `centre`: where it bursts."""
    rnd = random.Random(seed)
    bpy.context.scene.frame_set(fb - 1)
    bpy.context.view_layer.update()
    groups = _details_stay_on(groups)
    for key, objs in groups.items():
        kept = [o.name for o in objs if o.hide_render]
        if kept:
            print("break_apart keeps hidden:", ", ".join(kept[:8]))
        objs = [o for o in objs if not o.hide_render]     # (what is hidden at the break, a stowed panel, stays hidden)
        if not objs:
            continue
        holder = common.empty(f"frag-{key}", col)
        mid = sum((o.matrix_world.translation for o in objs), Vector()) / len(objs)
        holder.location = mid
        bpy.context.view_layer.update()
        for o in objs:
            c = o.copy()
            c.animation_data_clear()
            col.objects.link(c)
            c.parent = holder
            c.matrix_parent_inverse = holder.matrix_world.inverted()
            c.matrix_world = o.matrix_world.copy()
            for obj, before in ((c, True), (o, False)):
                for f, hide in ((0, before), (fb - 1, before), (fb, not before)):
                    obj.hide_render = hide
                    obj.keyframe_insert("hide_render", frame=f)
        v = mid - centre
        v = (v.normalized() if v.length > 0.05 else Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0)).normalized()) * rnd.uniform(*speed)
        w = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized() * rnd.uniform(0.6, 1.8)
        holder.rotation_mode = "QUATERNION"
        for f in range(n + 1):
            u = max(0.0, (f - fb) / fps)
            holder.location = mid + v * u
            holder.rotation_quaternion = Quaternion(w.normalized(), w.length * u)
            holder.keyframe_insert("location", frame=f)
            holder.keyframe_insert("rotation_quaternion", frame=f)
    fire = puffs.material("puff-fire", density=4.0, white=(0.2, 0.18, 0.16), dark=(0.04, 0.035, 0.03),
                          heat=9.0, heat_color=(1.0, 0.3, 0.03))
    smoke = puffs.material("puff-smoke", density=2.0, white=(0.55, 0.52, 0.48), dark=(0.05, 0.045, 0.04))
    for j in range(16):
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized()
        r = rnd.uniform(5, 12) * flash
        puffs.emit(pcol, fire, f"flash-{j:02d}", fb, range(fb, n + 1),
                   lambda age, d=d, r=r: centre + d * r * (1 - math.exp(-age / 0.15)),
                   lambda age, r=r: 0.3 * r + r * 0.6 * (1 - math.exp(-age / 0.12)),
                   lambda age: min(1.0, 0.8 + age / 0.03) * max(0.0, 1.0 - age / 0.9),
                   lambda age: min(0.7, age / 0.6), lambda age: max(0.0, 1.0 - age / 0.5))
    for j in range(10):
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized()
        puffs.emit(pcol, smoke, f"cloud-{j:02d}", fb + 3, range(fb + 3, n + 1),
                   lambda age, d=d: centre + d * 9.0 * flash * (1 - math.exp(-age / 0.6)),
                   lambda age: flash * (3.0 + 4.0 * math.sqrt(min(age, 2) / 2)),
                   lambda age: min(1.0, age / 0.2) * max(0.0, 0.5 * (1 - age / 2.5)), lambda age: 0.6, None)


def gas(pcol, name, at, f0, n, count=8, reach=1.5, size=0.3, along=None, seed=4, opacity=0.3):
    """A small burst of gas (springs letting go, a thruster, a knock): white puffs spreading out from
    `at`, mostly along `along` if given."""
    rnd = random.Random(seed)
    mat = puffs.material("puff-bits", density=3.0, white=(0.85, 0.85, 0.83))
    for k in range(count):
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized()
        if along is not None:
            d = (along.normalized() * 1.5 + d * 0.5).normalized()
        puffs.emit(pcol, mat, f"{name}-{k}", f0, range(f0, n + 1),
                   lambda age, d=d: at + d * (reach * (1 - math.exp(-age / 0.3))),
                   lambda age: 0.15 * size + size * math.sqrt(min(age, 0.6) / 0.6),
                   lambda age: min(1.0, age / 0.02) * max(0.0, opacity * (1 - age / 0.7)))
