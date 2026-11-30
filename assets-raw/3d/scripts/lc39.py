"""Launch Complex 39's pad with a mobile launcher, as for the Saturn V (1967-73): the launcher's platform (about 49 by 41 m, 7.6 m
deep, a square hole for the exhaust) on six pedestals 7 m high over the flame trench, and its launch umbilical tower (red, about
12 m square and 116 m above the deck, a hammerhead crane on top) with nine swing arms reaching to the rocket (Wikipedia's
"Mobile launcher platform"; NASA SP-4204 appendix B; apollomaniacs' mobile launcher page; checked 2026-11-30 except the
platform's plan, from memory *(check)*). A concrete hardstand round it, the flame trench's mouth beyond.

`build(col)` returns the root; `DECK` is the deck's height, where the rocket stands. `COLLIDERS` name what falling parts hit.
"""
import math

import bmesh

import common

PED = 7.0
DECK = PED + 7.6
TOWER_AT = (-18.0, 0.0)         # the tower's centre, beside the rocket at the origin (on -X: the cameras' far left)
TOWER_W, TOWER_H = 12.0, 116.0
ARMS = (19.0, 30.0, 45.0, 60.0, 68.0, 78.0, 86.0, 93.0, 100.0)   # the swing arms' heights above the deck *(spaced by eye)*
COLLIDERS = ("lc39-ground", "lc39-hardstand", "lc39-platform")


def build(col, name="lc39"):
    concrete = common.material(f"{name}-concrete", (0.6, 0.6, 0.58), roughness=0.9)
    grey = common.material(f"{name}-grey", (0.45, 0.46, 0.47), roughness=0.7, metallic=0.3)
    red = common.material(f"{name}-red", (0.62, 0.16, 0.1), roughness=0.6)
    dark = common.material(f"{name}-dark", (0.12, 0.12, 0.12), roughness=0.8)
    root = common.empty(name, col)
    import random
    import lc37
    lm = lc37._materials()                               # the Cape's ground and scrub, as LC-37's
    ground = bmesh.new()
    bmesh.ops.create_grid(ground, x_segments=1, y_segments=1, size=4000)
    common.mesh_object(f"{name}-ground", ground, col, lm["ground"], root).location.z = -0.03
    rnd = random.Random(39)
    scrub = bmesh.new()
    for ring, count, (w0, w1), (h0, h1) in (((420, 1500), 800, (12, 34), (4, 11)), ((130, 400), 500, (1.5, 5), (0.6, 1.8))):
        for _ in range(count):
            a = rnd.uniform(0, 2 * math.pi)
            dist = rnd.uniform(*ring)
            b = bmesh.new()
            bmesh.ops.create_icosphere(b, subdivisions=1, radius=0.5)
            w, h = rnd.uniform(w0, w1), rnd.uniform(h0, h1)
            for v in b.verts:
                v.co.x = v.co.x * w + dist * math.cos(a)
                v.co.y = v.co.y * w + dist * math.sin(a)
                v.co.z = (v.co.z + 0.2) * h
            scrub.from_mesh(lc37._m(b))
    common.mesh_object(f"{name}-scrub", scrub, col, common.material("lc39-bush", (0.06, 0.08, 0.04), roughness=0.9), root, smooth_angle=60)
    g = bmesh.new()
    bmesh.ops.create_grid(g, x_segments=1, y_segments=1, size=110.0)
    common.mesh_object(f"{name}-hardstand", g, col, concrete, root)
    trench = common.mesh_object(f"{name}-trench", common.box((14.0, 120.0, 0.2), (0, 0, 0)), col, dark, root)
    trench.location = (0, 0, 0.02)
    for x in (-15.0, 0.0, 15.0):
        for y in (-12.0, 12.0):
            ped = common.mesh_object(f"{name}-ped{x}-{y}", common.box((2.5, 2.5, PED), (0, 0, PED / 2)), col, concrete, root)
            ped.location = (x, y, 0.0)
    plat = bmesh.new()
    bmesh.ops.create_cube(plat, size=1.0)
    for v in plat.verts:
        v.co = (v.co.x * 49.0, v.co.y * 41.0, PED + 3.8 + v.co.z * 7.6)
    po = common.mesh_object(f"{name}-platform", plat, col, grey, root)
    hole = common.mesh_object(f"{name}-hole", common.box((13.7, 13.7, 0.1), (0, 0, DECK + 0.01)), col, dark, root)
    t = bmesh.new()                                      # the tower: corner columns, girts every 6 m, diagonals
    tx, ty = TOWER_AT
    h = TOWER_W / 2
    corners = [(tx - h, ty - h), (tx + h, ty - h), (tx + h, ty + h), (tx - h, ty + h)]
    for cx, cy in corners:
        common.beam((cx, cy, DECK), (cx, cy, DECK + TOWER_H), 0.35, t)
    z = DECK
    while z < DECK + TOWER_H:
        for i in range(4):
            (x0, y0), (x1, y1) = corners[i], corners[(i + 1) % 4]
            common.beam((x0, y0, z), (x1, y1, z), 0.2, t)
            common.beam((x0, y0, z), (x1, y1, z + 6.0), 0.12, t)
        z += 6.0
    common.mesh_object(f"{name}-tower", t, col, red, root)
    crane = bmesh.new()
    common.beam((tx, ty, DECK + TOWER_H), (tx, ty, DECK + TOWER_H + 6.0), 0.5, crane)
    common.beam((tx + 14.0, ty, DECK + TOWER_H + 6.0), (tx - 10.0, ty, DECK + TOWER_H + 6.0), 0.45, crane)
    common.mesh_object(f"{name}-crane", crane, col, red, root)
    for k, za in enumerate(ARMS):                        # the swing arms, from the tower's face (+X) to the rocket
        arm = common.empty(f"{name}-arm{k}", col, root, (tx + h, ty, DECK + za))
        a = bmesh.new()
        length = -(tx + h) - (5.5 if za < 66 else 3.6 if za < 85 else 2.2)
        for dz in (0.0, 2.2):
            for dy in (-1.0, 1.0):
                common.beam((0, dy, dz), (length, dy, dz), 0.12, a)
        for i in range(int(length // 2) + 1):
            common.beam((2.0 * i, -1.0, 0.0), (2.0 * i, 1.0, 2.2), 0.06, a)
        common.mesh_object(f"{name}-arm{k}-truss", a, col, red, arm)
    for k in range(4):                                   # the hold-down arms round the S-IC's base
        an = math.pi / 4 + k * math.pi / 2
        hd = common.mesh_object(f"{name}-holddown{k}", common.box((1.2, 1.2, 1.6), (0, 0, 0.8)), col, grey, root)
        hd.location = (6.6 * math.cos(an), 6.6 * math.sin(an), DECK)
    return root


if __name__ == "__main__":
    build(common.collection("lc39"))
