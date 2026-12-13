"""Apollo with its lunar module (#135, #136; shots/apollo.md), through builders that fit:
- **the docked CSM and LM** to the Moon and into orbit (`apollo-tlc`, `apollo-loi`, `apollo-lunar-orbit`): lunar_trip.py's
  coast, burn and orbit, the CSM's nose docked to the LM's top (the service module's engine the one that burns), the LM's
  legs folded until lunar orbit;
- **the LM on the Moon** (`apollo-powered-descent`, `-lunar-landing`, `-flag`, `-lunar-liftoff`, `-lunar-ascent`): da_moon.py's
  stories (the direct-ascent Gemini's, themselves after Apollo's drawn ones) with the LM in the craft's place: its descent
  stage the landing module, its ascent stage the ascent module, their engines the same.

    blender -b --python assets-raw/3d/scripts/am_<which>.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/apollo_moon.py -- --sidecars
"""
import json
import math
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import apollo_space  # noqa: E402  (its CSM, the lunar_trip hooks)
import common  # noqa: E402
import da_moon  # noqa: E402
import launch_clip  # noqa: E402
import lunar_gemini as lg  # noqa: E402
import lunar_trip as lt  # noqa: E402
import ranger_space as rs  # noqa: E402
import saturn5  # noqa: E402
import zond5_flight as zf  # noqa: E402

FPS = 30
ASC_AT = 1.7                                              # the ascent stage's seat above the LM's root (saturn5.lm)
TUNNEL_TOP = ASC_AT + 3.2
PAD_BOTTOM = 2.75 - 1.3                                   # the pads' bottom below the LM's root, legs out
if saturn5.craft_models.APOLLO_LM_ON:                     # (the user's LM: its interstage plane, ring top and pads)
    ASC_AT = saturn5.craft_models.LM_ASC_AT
    TUNNEL_TOP = saturn5.craft_models.LM_TUNNEL_TOP
    PAD_BOTTOM = saturn5.craft_models.LM_DS_BOTTOM


FOLDED = False                                            # the LM's legs folded (in the adapter, and docked on the way out)


def lm_named(col, ascent_only=False):
    """saturn5's LM, its parts named as da_moon's craft (gd-landing, gd-ascent, gd-engine, gd-asc-engine; `gm` an empty on
    the ascent stage, where the direct ascent's capsule rode)."""
    root = saturn5.lm(col, name="lm", folded=FOLDED)
    for old, new in (("lm-descent", "gd-landing"), ("lm-ascent", "gd-ascent"), ("lm-descent-engine", "gd-engine"),
                     ("lm-ascent-engine", "gd-asc-engine")):
        bpy.data.objects[old].name = new
    common.empty("gm", col, bpy.data.objects["gd-ascent"])
    if ascent_only:
        land = bpy.data.objects["gd-landing"]
        for o in [land] + list(land.children_recursive):
            o.hide_render = True
    return root


def csm_lm(col):
    """The CSM (its root at the service module's foot, +Z forward) with the LM docked on its nose, upside down."""
    holder = apollo_space.csm(col)
    lmr = lm_named(col)
    lmr.parent = holder
    nose = saturn5.CM[1] - saturn5.SM[0]
    lmr.matrix_parent_inverse = Matrix()
    lmr.matrix_basis = Matrix.Translation((0, 0, nose + TUNNEL_TOP)) @ Matrix.Rotation(math.pi, 4, "X")
    if saturn5.craft_models.APOLLO_LM_ON:                 # (the user's LM: clocked to the CSM model as after the transposition)
        cm_ = saturn5.craft_models
        lmr.matrix_basis = (Matrix.Translation((0, 0, nose + TUNNEL_TOP)) @ Matrix.Rotation(cm_.S5_YAW, 4, "Z")
                            @ Matrix.Rotation(math.pi, 4, "X") @ Matrix.Rotation(-cm_.LM_YAW, 4, "Z"))
    return holder


def craft_root(col):
    return {"da-legs": lm_named, "da-asc": lambda c: lm_named(c, ascent_only=True), "csm-lm": csm_lm,
            "apollo-csm": apollo_space.csm}[lt.ALONE](col)


lt.craft_root = craft_root
rs.SHIP = craft_root
da_moon.legged = lm_named
da_moon.FOOT = PAD_BOTTOM
CREW_SUIT = os.environ.get("LW_APOLLO_SUIT", "a7l") or None      # (the crews' suit, astronaut.py's: the user's A7L, 2026-12-01;
da_moon.CREW_SUIT = CREW_SUIT                               # LW_APOLLO_SUIT=gemini for the Gemini suit, LW_NO_SUITS for the stick figure)
da_moon.SITE = "apollo"
da_moon.LADDER = "lm-model-LM_Ladder"                        # (the flag clip opens on the ladder: approach.FLAG_LEAD)
lg.LAND_H = ASC_AT
lg.ENGINES["csm-lm"] = ["sat5-sps"]
lg.LENGTH["csm-lm"] = saturn5.CM[1] - saturn5.SM[0] + TUNNEL_TOP + 1.5
lg.LENGTH["da-legs"] = 7.0
lg.LENGTH["da-asc"] = 9.0


def with_alone(alone, build, folded=False, cam=1.0):
    def run(v, n):
        global FOLDED
        lt.ALONE = alone
        FOLDED = folded
        zf.CO_CAM = zf.CO_CAM * cam                       # (the coast's camera drawn back for the longer stack)
        zf.CO_AIM = zf.CO_AIM * cam
        build(v, n)
    return run


# --- in lunar orbit: the CSM and the LM apart and together ---------------------------------------------

NOSE = saturn5.CM[1] - saturn5.SM[0]                      # the CSM's nose (the command module's apex) from its root
ON_X = Matrix.Rotation(math.radians(90), 4, "Y")          # the CSM's nose along +X (lunar_trip's lone())


EARTH = {"on": False}                                     # Apollo 9's tests in Earth orbit: the Earth below, not the Moon


def moon_pair(n, ascent_only):
    """Over the Moon (lunar_trip's scene; over the Earth with EARTH on): the LM at the origin, its top (the docking tunnel)
    toward -X; the CSM, keyed by the clip, nose along +X. Returns (csm, lm, front): `front` the tunnel's x."""
    lt.ALONE = "apollo-csm"
    if EARTH["on"]:
        import mercury_space as ms
        ms.CRAFT = lambda col, name="apcsm": apollo_space.csm(col)
        csm = ms.capsule_scene(1.6e5)[0]
    else:
        csm = lt.moon_scene(n)
    lmr = lm_named(common.collection("lmc"), ascent_only=ascent_only)
    lmr.matrix_world = Matrix.Rotation(math.radians(-90), 4, "Y") @ Matrix.Translation((0, 0, -(ASC_AT if ascent_only else 0.0)))
    bpy.context.view_layer.update()
    return csm, lmr, -(TUNNEL_TOP - (ASC_AT if ascent_only else 0.0))


def csm_pair(n):
    """moon_pair's frame over the Earth with a second CSM as the target (Apollo's Earth-orbit rendezvous: two CSMs, each on
    its own rocket; the user's, 2026-12-13: the target was an ascent stage): a copy of the chaser, its nose at the origin
    toward -X. Returns (csm, target, front)."""
    EARTH["on"] = True
    csm, lmr, _ = moon_pair(n, True)
    for o in [lmr] + list(lmr.children_recursive):
        bpy.data.objects.remove(o, do_unlink=True)
    col = common.collection("target")
    copies = {}
    for o in [csm] + list(csm.children_recursive):
        c = o.copy()
        if c.animation_data is not None:
            c.animation_data_clear()
        col.objects.link(c)
        copies[o] = c
    for o, c in copies.items():
        if o.parent in copies:
            c.parent = copies[o.parent]
    tgt = copies[csm]
    tgt.parent = None
    tgt.matrix_world = Matrix.Translation((NOSE, 0, 0)) @ Matrix.Rotation(math.radians(-90), 4, "Y")
    bpy.context.view_layer.update()
    return csm, tgt, 0.0


def _pair_camera(front, n, lm_end=False):
    """`lm_end`: the LM jettison's, from beyond the LM and a little below, so the cut from the docking (on the CSM's side)
    reads as a cut (the user, 2026-12-07)."""
    import gemini_space as gs
    if lm_end:
        gs.pair_camera(Vector((front + 12.0, -20.0, 6.0)), Vector((front - 4.0, 0, -1.5)), n)
        return
    gs.pair_camera(Vector((front - 9.0, -24.0, 7.0)), Vector((front - 3.0, 0, 0.0)), n)


def build_parting(variant, n, ascent_only):
    """lunar_gemini_space's undocking with the CSM backing off the LM (or, for the jettison, the empty ascent stage): the
    latches go (0.9 s). Glitch: they hold; the second try (2.33) works. Failure: they hold again: it jerks and stays."""
    import gemini_space as gs
    import lunar_gemini_space as lgs
    import space_fx
    csm, lmr, front = moon_pair(n, ascent_only)
    pcol = common.collection("puffs")
    go = {"success": 0.9, "glitch": 2.333, "failure": None}[variant]
    for f in range(n + 1):
        t = f / FPS
        x = front - NOSE
        if go is not None and t > go:
            w = t - go
            x -= 0.45 * w + 0.08 * w * w
        if variant == "failure" and 2.333 < t < 2.9:
            x -= 0.06 * math.sin(math.pi * (t - 2.333) / 0.567)
        rs.keyed(csm, f, Matrix.Translation((x, 0, 0)) @ ON_X)
    for k, tp in enumerate([0.9] + ([2.333] if variant != "success" else [])):
        gs.puff(pcol, csm, int(round(tp * FPS)), n, Vector((1, 0, 0)), 70 + k)
    for tp in lgs.UD[variant]:
        space_fx.gas(pcol, f"latch{tp}", Vector((front, 0, 0)), int(round(tp * FPS)), n, count=4, reach=0.5, size=0.12)
    _pair_camera(front, n, lm_end=ascent_only)


def build_docking(variant, n):
    """gemini_space's docking with the CSM closing on the ascent stage (contact 3.6 s: approach.py's crawl). Glitch: it
    bounces off and goes in again. Failure: contact, then it backs away (the docking aborted)."""
    import approach
    import gemini_space as gs
    csm, lmr, front = moon_pair(n, True)
    pcol = common.collection("puffs")
    for f in range(n + 1):
        t = f / FPS
        rs.keyed(csm, f, Matrix.Translation((front - NOSE - approach.dk_gap(variant, t), 0, 0)) @ ON_X)
    for k, tp in enumerate(approach.DK_PUFFS[variant]):
        gs.puff(pcol, csm, int(round(tp * FPS)), n, Vector((-1 if k == 0 else 1, 0, 0)), 90 + k)
    _pair_camera(front, n)


# --- on foot: the moonwalk and the samples ---------------------------------------------------------------

def _surface(n):
    """da_moon's site with the LM standing behind; returns the spot and the walker (astronaut.py's figure)."""
    import astronaut
    spot = da_moon.site()
    lmr = lm_named(common.collection("gd"))
    import lunar_ground
    lx, ly = spot.x - 7.0, spot.y + 5.0
    rs.keyed(lmr, 0, Matrix.Translation((lx, ly, lunar_ground.height(lx, ly) + PAD_BOTTOM)))
    return spot, astronaut.build(common.collection("eva"), suit=CREW_SUIT)


def _rock(name, at, r=0.18):
    import bmesh
    rb = bmesh.new()
    bmesh.ops.create_icosphere(rb, subdivisions=1, radius=r)
    for vv in rb.verts:
        vv.co = Vector((vv.co.x * 1.2, vv.co.y, vv.co.z * 0.75)) * (1 + 0.15 * math.sin(7 * vv.co.x + 5 * vv.co.y))
    o = common.mesh_object(name, rb, common.collection("rock"), common.material("rock", (0.22, 0.21, 0.2), roughness=1.0))
    o.location = at
    return o


MW_TRIP = 2.6                                              # the walk's trip (glitch and failure part here)
MW_SUIT_UP = (1.2, 2.4)                                    # the suit back on its feet after the trip: glitch, failure (s)


def build_moonwalk(variant, n):
    """Loping out from the LM, bounding (the low gravity's two-footed hop). Glitch: a trip (2.6 s), down on a knee, and up
    and on. Failure: down at the trip, slow to rise, and back toward the LM. The suit (the user's slow Mixamo walks,
    2026-12-11): it starts walking from standing beside the LM, its first steps' pace their own, then the slow loop's."""
    import astronaut
    spot, w = _surface(n)
    suit = astronaut.free("eva")                          # (the suit walks on its own legs; its stumble and fall are its own)
    slow = suit and all(a in bpy.data.actions for a in ("walk_start_fit", "walk_slow_loop_fit"))
    pos, back = spot + Vector((-4.0, 2.5, 0.0)), 0.0
    ft = int(MW_TRIP * FPS)
    loop = "walk_slow_loop_fit" if slow else "walk_loop_fit"
    if slow:                                              # (its own pace: the start's steps, then the loop's)
        pos = pos + Vector((math.cos(math.radians(-30)), math.sin(math.radians(-30)), 0.0)) * 1.5
        pace = astronaut.stroll("eva", 0, n if variant == "success" else ft + 2, stop=None)
        v = astronaut.pace("eva", loop) * FPS
    walked, dist = {}, 0.0
    for f in range(n + 1):
        t = f / FPS
        speed = 1.6
        if slow:
            speed = (pace[f] - pace[f - 1]) * FPS if 0 < f <= max(pace) and f in pace else (0.0 if f == 0 else v)
        lean, drop, head = math.radians(8), 0.0, math.radians(-30)
        if suit and variant != "success" and t > MW_TRIP:      # (its own actions pose the trip: it only stops, no slide)
            u = t - MW_TRIP
            halt = launch_clip.smooth(u / 0.4)
            if variant == "glitch":
                speed *= 1 - halt * (1 - launch_clip.smooth((u - MW_SUIT_UP[0]) / 0.4))
            else:
                back = launch_clip.smooth((u - MW_SUIT_UP[1]) / 0.8)
                speed = (v if slow else 1.6) * (1 - halt) - (v if slow else 0.9) * back
        elif variant != "success" and t > MW_TRIP:
            u = t - MW_TRIP
            down = launch_clip.smooth(u / 0.35)
            up = launch_clip.smooth((u - (0.9 if variant == "glitch" else 1.6)) / 0.8)
            fall = down * (1 - up)
            lean += math.radians(55) * fall
            drop = 0.45 * fall
            speed *= 1 - fall
            if variant == "failure" and u > 1.6:
                back = launch_clip.smooth((u - 1.6) / 0.8)
                speed = -0.9 * back
        step = Vector((math.cos(head), math.sin(head), 0.0)) * speed / FPS
        pos = pos + step
        dist += step.length
        walked[f] = dist
        hop = 0.25 * abs(math.sin(math.pi * 1.4 * t)) * (speed > 0.3)
        turn = head + math.pi * back
        if suit:
            hop, drop, lean = 0.0, 0.0, 0.0
        rs.keyed(w, f, Matrix.Translation(pos + Vector((0, 0, 0.85 + hop - drop))) @ Matrix.Rotation(turn, 4, "Z")
                 @ Matrix.Rotation(lean, 4, "Y"))
        if not suit:
            astronaut.pose("eva", f, t, "work")
    if suit:
        if variant == "success":
            if not slow:
                astronaut.walk("eva", 0, n, walked)
        elif variant == "glitch":                         # down on a knee, up, and on
            up = ft + int(MW_SUIT_UP[0] * FPS)
            if not slow:
                astronaut.walk("eva", 0, ft + 2, walked)
            astronaut.play("eva", "fixing_kneeling_fit", ft, up, blend=3, speed=1.6, part=(0, 22))
            astronaut.play("eva", "fixing_kneeling_fit", up - 12, up + 4, blend=4, speed=1.2, part=(108, 124))
            astronaut.walk("eva", up, n, walked, blend=6, action=loop)
        else:                                             # flat on the back, slow to rise, back toward the LM
            up = ft + int(MW_SUIT_UP[1] * FPS)
            if not slow:
                astronaut.walk("eva", 0, ft + 2, walked)
            astronaut.play("eva", "death01_fit", ft, up, blend=3, speed=1.5)
            astronaut.play("eva", "laytoidle_fit", ft + int(1.6 * FPS), up, blend=4, speed=1.5)
            astronaut.walk("eva", up, n, walked, blend=6, action=loop)
    da_moon.surface_camera(spot + Vector((-1.5, 1.0, 0.0)), n, back=(4.5, -10.0, 1.6))


SA_PICK, SA_SLIP = (1.6, 3.2), 4.1


def _samples_suit(variant, n, bag):
    """The suit's samples: it stands, kneels (by the grab at 2.3 s), rises (3.2) and stands; the glitch kneels again for the
    dropped rock (4.6 to 6.4). Its bag rides on its pelvis, down with it."""
    import astronaut
    a, b = SA_PICK

    def kneel(down, up):
        astronaut.play("eva", "fixing_kneeling_fit", int(down * FPS), int(up * FPS), blend=6, part=(0, 22))
        astronaut.play("eva", "fixing_kneeling_fit", int(up * FPS), int((up + 0.6) * FPS), blend=4, speed=0.9, part=(108, 124))
        astronaut.play("eva", "idle_loop_fit", int((up + 0.6) * FPS), n + 1, blend=6)
    astronaut.play("eva", "idle_loop_fit", 0, n + 1, blend=0)
    kneel(a, b - 0.6)
    if variant == "glitch":
        kneel(SA_SLIP + 0.5, SA_SLIP + 1.7)
    rig = bpy.data.objects["eva-suit-rig"]
    bpy.context.scene.frame_set(0)
    m = bag.matrix_world.copy()
    bag.parent, bag.parent_type, bag.parent_bone = rig, "BONE", "pelvis"
    bpy.context.view_layer.update()
    bag.matrix_world = m


def build_samples(variant, n):
    """Beside a rock: the astronaut bends (1.6 s), takes it up with the tongs and lifts it into the bag at the hip (3.2).
    Glitch: it slips out (4.1) and is taken up again. Failure: it slips out and rolls away down the slope, out of reach."""
    import astronaut
    import bmesh
    spot, w = _surface(n)
    suit = astronaut.free("eva")                          # (the suit kneels and takes it up by hand; the tongs are the stick's)
    at = spot + Vector((-1.0, 0.5, 0.0))
    rock = _rock("sample", at + (Vector((0.5, -0.2, 0.07)) if suit else Vector((0.7, 0.0, 0.12))),
                 r=0.1 if suit else 0.18)                 # (the suit holds it in one hand: a fist-sized rock)
    r0 = rock.location.copy()
    tong_mat = common.material("tongs", (0.7, 0.7, 0.7), roughness=0.4, metallic=0.8)
    tb = bmesh.new()
    common.beam((0, 0, 0), (0.75, 0, -0.75), 0.015, tb)
    tcol = common.collection("evatools")                 # (a second "eva" call would empty the walker's)
    tongs = common.mesh_object("tongs", tb, tcol, tong_mat, w)
    tongs.location = (0.25, -0.2, 0.15)
    tongs.hide_render = suit
    bag = common.mesh_object("bag", common.box((0.22, 0.3, 0.3), (0, 0, 0)), tcol,
                             common.material("bag", (0.85, 0.85, 0.8), roughness=0.8), w)
    bag.location = (0.0, 0.32, -0.05)
    bag.hide_render = suit                               # (the suit keeps the rock in its hand: the user's, 2026-12-11, the bag a
                                                         # box on the hip, the rock going through him or up his arm into it)
    tip = Vector((0.25 + 0.75, -0.2, 0.15 - 0.75))
    held_from = SA_PICK[0] + 0.7
    again = SA_SLIP + (1.2 if suit else 1.1)               # (the glitch's second grab)
    if suit:
        _samples_suit(variant, n, bag)
        hand = bpy.data.objects["eva-suit-rig"]
    grab = None
    for f in range(n + 1):
        t = f / FPS
        a, b = SA_PICK
        bend = launch_clip.smooth((t - a) / 0.7) * (1 - launch_clip.smooth((t - b + 0.6) / 0.6))
        if variant == "glitch" and t > SA_SLIP + 0.5:          # down again for it, and up
            bend = max(bend, launch_clip.smooth((t - SA_SLIP - 0.5) / 0.6) * (1 - launch_clip.smooth((t - SA_SLIP - 1.7) / 0.6)))
        if suit:
            bend = 0.0
        rs.keyed(w, f, Matrix.Translation(at + Vector((0, 0, 0.85 - 0.2 * bend))) @ Matrix.Rotation(math.radians(55) * bend, 4, "Y"))
        if not suit:
            astronaut.pose("eva", f, t, "work")
        bpy.context.scene.frame_set(f)
        if suit:                                          # (in the right hand, under the knuckles)
            tip_w = hand.matrix_world @ hand.pose.bones["middle_01_r"].head + Vector((0.0, 0.0, -0.06))
            bag_w = bag.matrix_world.translation + Vector((0.0, 0.0, 0.12))
        else:
            tip_w = (w.matrix_world @ tip.to_4d()).to_3d()
            bag_w = (w.matrix_world @ Vector((0.0, 0.32, 0.12, 1.0))).to_3d()
        held = held_from <= t
        if variant != "success" and t >= SA_SLIP:
            held = variant == "glitch" and t >= again
        if held and grab is None:                         # taken up: it eases from where it lay onto the tongs (keycheck.py)
            grab = (t, rock.location.copy() - tip_w)
        if not held:
            grab = None
        if held:
            ease = 1 - launch_clip.smooth((t - grab[0]) / 0.4)
            in_bag = 0.0 if suit else launch_clip.smooth((t - max(b, grab[0] + 0.5)) / 0.5)    # (after each grab: the glitch's
            #                                                                                      second too)
            pos = (tip_w + grab[1] * ease).lerp(bag_w, in_bag)
        elif t < held_from:
            pos = r0
        else:                                                 # dropped at the slip: it falls, and in the failure rolls off
            u = t - SA_SLIP
            p0 = rock.get("p0")
            if p0 is None:
                p0 = list(rock.location)
                rock["p0"] = p0
            p0 = Vector(p0)
            ground = r0.z
            z = max(ground, p0.z - 0.81 * u * u)
            roll = Vector((0.9 * u, -0.5 * u, 0.0)) if variant == "failure" else Vector()
            if suit and variant == "glitch":                # (it rolls back under the hand that will take it up again)
                roll = (r0 - p0) * launch_clip.smooth(u / 0.6)
                roll.z = 0.0
            pos = Vector((p0.x, p0.y, z)) + roll
        rock.location = pos
        rock.keyframe_insert("location", frame=f)
        rock.rotation_euler = (0.0, 3.0 * (t - SA_SLIP) if variant == "failure" and t > SA_SLIP else 0.0, 0.0)
        rock.keyframe_insert("rotation_euler", frame=f)                 # (every frame: keyed late, it turned early)
    import style_tests                                      # (low, on the hands and the rock: surface_camera aims 2.5 m up)
    c0, a0 = at + Vector((3.2, -5.0, 1.3)), at + Vector((0.5, 0.0, 0.55))
    cam = style_tests.camera(location=tuple(c0), target=tuple(a0), lens=32)
    cam.data.clip_start, cam.data.clip_end = 0.1, 2.0e4
    for f in range(n + 1):
        rs.cam_keys(cam, f, c0 + Vector((-0.08, 0.04, 0.0)) * (f / FPS), a0)
    rs.blur(0.2)


# --- the rover -------------------------------------------------------------------------------------------

LRV_L, LRV_W, WHEEL_R = 3.1, 1.83, 0.41                    # the Lunar Roving Vehicle: 3.1 m long, its wheels 0.82 m across
WHEELBASE = 2.3                                            # *(the track and wheelbase from memory: check)*


LRV_WHEELS = ("FL", "FR", "RL", "RR")                       # (the model's wheels in our order: 0, 1 front, 2, 3 rear)
LRV_SEAT = {+1: (-0.261, 0.368, 1.198), -1: (-0.259, -0.368, 1.210)}   # (the model's ROVER_INTERFACE crew roots, L and R,
LRV_SEAT_PITCH = 25.0                                      # the suit leant back 25 deg: the cache's chair poses on its low seats)


def lrv_model(col, name="lrv"):
    """The user's Lunar Roving Vehicle (Apollo 15's LRV-1; craft_models.LRV) under lrv()'s names: `<name>` its root on
    the ground under the chassis' centre, `<name>-body` the chassis, `<name>-wheel<k>` the wheels (spinning about Y, XYZ
    Euler), `<name>-steer<k>` their steering (about Z)."""
    import craft_models
    root = common.empty(name, col)
    body = common.empty(f"{name}-body", col, root, (0, 0, 0))
    with bpy.data.libraries.load(str(craft_models.LRV), link=False) as (src, dst):
        names = [n for n in src.objects if n.startswith("LRV_")]
    p = craft_models.append(craft_models.LRV, names, f"{name}-model-")
    for n, o in p.items():
        if n != "LRV_Root":
            col.objects.link(o)
    craft_models.place(p["LRV_Root"], col, body)
    for k, w in enumerate(LRV_WHEELS):
        wl, st = p[f"LRV_Wheel_{w}"], p[f"LRV_Steer_{w}"]
        wl.name, st.name = f"{name}-wheel{k}", f"{name}-steer{k}"
        for o in (wl, st):
            o.rotation_mode = "XYZ"
            o.rotation_euler = (0, 0, 0)
    return root


def lrv(col, name="lrv"):
    """The Lunar Roving Vehicle, drawn simply: an open frame, four wire-mesh wheels under fenders, two seats, the high-gain
    umbrella antenna on its mast at the front and the TV camera. Its root on the ground under its middle, +X forward;
    `<name>-wheel<k>` spin about their Y. The user's model instead, unless LW_LRV_MODEL is empty (lrv_model)."""
    import craft_models
    if craft_models.LRV_ON:
        return lrv_model(col, name)
    import bmesh
    metal = common.material(f"{name}-metal", (0.62, 0.62, 0.6), roughness=0.45, metallic=0.7)
    mesh = common.material(f"{name}-mesh", (0.3, 0.3, 0.28), roughness=0.6, metallic=0.5)
    seat = common.material(f"{name}-seat", (0.55, 0.5, 0.42), roughness=0.8)
    white = common.material(f"{name}-white", (0.85, 0.85, 0.82), roughness=0.5)
    root = common.empty(name, col)
    body = common.empty(f"{name}-body", col, root, (0, 0, 0))
    fb = bmesh.new()
    z = WHEEL_R + 0.12
    for y in (-0.55, 0.55):
        common.beam((-LRV_L / 2, y, z), (LRV_L / 2, y, z), 0.035, fb)
    for x in (-LRV_L / 2, -0.4, 0.4, LRV_L / 2):
        common.beam((x, -0.55, z), (x, 0.55, z), 0.03, fb)
    for x in (-WHEELBASE / 2, WHEELBASE / 2):              # the suspension arms out to the wheels
        for y in (-1, 1):
            common.beam((x, 0.5 * y, z), (x, (LRV_W / 2 - 0.12) * y, WHEEL_R), 0.03, fb)
    common.beam((1.25, -0.2, z), (1.25, -0.2, z + 1.5), 0.02, fb)       # the antenna's mast
    common.mesh_object(f"{name}-frame", fb, col, metal, body)
    common.mesh_object(f"{name}-floor", common.box((LRV_L - 0.3, 1.1, 0.04), (0, 0, z + 0.03)), col, mesh, body)
    for y in (-0.33, 0.33):                                 # the seats, their backs
        common.mesh_object(f"{name}-seat{y}", common.box((0.5, 0.48, 0.06), (-0.25, y, z + 0.32)), col, seat, body)
        common.mesh_object(f"{name}-back{y}", common.box((0.06, 0.48, 0.5), (-0.5, y, z + 0.6)), col, seat, body)
    common.mesh_object(f"{name}-console", common.box((0.15, 0.4, 0.45), (0.35, 0.0, z + 0.4)), col, metal, body)
    dish = common.mesh_object(f"{name}-dish", common.lathe([(0.0, 0.0), (0.45, 0.12), (0.5, 0.16)], 32), col, white, body,
                              smooth_angle=40)
    dish.location = (1.25, -0.2, z + 1.5)
    dish.rotation_euler = (0, math.radians(-60), 0)
    common.mesh_object(f"{name}-tv", common.box((0.25, 0.12, 0.12), (1.45, 0.25, z + 0.55)), col, white, body)
    for k, (x, y) in enumerate(((WHEELBASE / 2, LRV_W / 2), (WHEELBASE / 2, -LRV_W / 2), (-WHEELBASE / 2, LRV_W / 2),
                                (-WHEELBASE / 2, -LRV_W / 2))):
        w = common.empty(f"{name}-wheel{k}", col, root, (x, y, WHEEL_R))
        wb = bmesh.new()
        bmesh.ops.create_cone(wb, cap_ends=True, segments=32, radius1=WHEEL_R, radius2=WHEEL_R, depth=0.23)
        wo = common.mesh_object(f"{name}-tyre{k}", wb, col, mesh, w)
        wo.rotation_euler = (math.radians(90), 0, 0)
        hb = bmesh.new()
        for i in range(6):                                  # the spokes' chevrons, to see it turn
            a = i * math.pi / 3
            common.beam((0, 0, 0), (0.95 * WHEEL_R * math.cos(a), 0.12 if y > 0 else -0.12, 0.95 * WHEEL_R * math.sin(a)), 0.02, hb)
        common.mesh_object(f"{name}-hub{k}", hb, col, metal, w)
        fen = common.mesh_object(f"{name}-fender{k}", common.box((0.9, 0.27, 0.03), (x, y, 2 * WHEEL_R + 0.06)), col, mesh, body)
    return root


RV_BUMP, RV_STALL = 2.4, 2.4                                # glitch: the bump (it flies, lands at 2.8); failure: it slows


def build_rover(variant, n):
    """The rover across the plain, two crew aboard, dust thrown off its wheels. Glitch: a bump throws it up (2.4 s), it lands
    hard (2.8) and drives on. Failure: a drive goes (2.4): it slews and slows to a stop by 3.4."""
    import astronaut
    import puffs
    import random
    import lunar_ground
    spot = da_moon.site()
    lm_r = lm_named(common.collection("gd"))
    import lunar_ground
    lx, ly = spot.x - 14.0, spot.y + 9.0                   # (on the ground where it stands, not at the spot's height)
    rs.keyed(lm_r, 0, Matrix.Translation((lx, ly, lunar_ground.height(lx, ly) + PAD_BOTTOM)))
    rov = lrv(common.collection("lrv"))
    model = "lrv-steer0" in bpy.data.objects
    crew = []
    for k, y in enumerate((-0.33, 0.33)):
        a = astronaut.build(common.collection(f"crew{k}"), name=f"crew{k}", suit=CREW_SUIT)
        a.parent = bpy.data.objects["lrv-body"]
        a.location = (-0.2, y, WHEEL_R + 0.12 + 0.75)
        a.rotation_euler = (0, math.radians(-15), 0)
        if model:                                          # (the model's seats: its fit check's roots, leant back 25 deg)
            a.location = LRV_SEAT[1 if y > 0 else -1]
            a.rotation_euler = (0, math.radians(-LRV_SEAT_PITCH), 0)
        elif astronaut.free(f"crew{k}"):                  # seated: leant back 10 deg, the seat of its pants on the cushion (its
            a.location = (-0.03, y, WHEEL_R + 0.12 + 0.35 + 0.517)   # actions' 0.47 m under the waist), its soles on the floor
            a.rotation_euler = (0, math.radians(-10), 0)
        if astronaut.free(f"crew{k}"):                    # (sitting: the commander drives, the other rides)
            astronaut.play(f"crew{k}", "driving_loop_fit" if y > 0 else "sitting_idle_loop_fit", 0, n + 1, blend=0)
        crew.append(a)
    pcol = common.collection("puffs")
    dust = da_moon.dust_mat()
    rnd = random.Random(17)
    x, v, spin = -9.0, 2.6, 0.0
    head = 0.0
    track = []
    for f in range(n + 1):
        t = f / FPS
        if variant == "failure" and t > RV_STALL:
            v = max(0.0, v - 2.6 / 1.0 / FPS)
            head = math.radians(14) * launch_clip.smooth((t - RV_STALL) / 1.0)
        x += v / FPS
        spin += v / WHEEL_R / FPS
        hop, pitch = 0.0, 0.0
        if variant == "glitch" and RV_BUMP < t < RV_BUMP + 0.6:
            u = (t - RV_BUMP) / 0.6
            hop = 0.5 * math.sin(math.pi * u)
            pitch = math.radians(-10) * math.sin(2 * math.pi * u)
        gx, gy = spot.x + x, spot.y
        gz = lunar_ground.height(gx, gy)
        track.append(Vector((gx, gy, gz)))
        rs.keyed(rov, f, Matrix.Translation((gx, gy, gz + hop)) @ Matrix.Rotation(head, 4, "Z") @ Matrix.Rotation(pitch, 4, "Y"))
        for k in range(4):
            wl = bpy.data.objects[f"lrv-wheel{k}"]
            wl.rotation_euler = (0, spin, 0)
            wl.keyframe_insert("rotation_euler", frame=f)
            if model:                                      # (failure: the slew steers it, front and rear opposite ways)
                st = bpy.data.objects[f"lrv-steer{k}"]
                turn = 0.0
                if variant == "failure" and t > RV_STALL:
                    turn = math.radians(18) * math.sin(math.pi * min(1.0, (t - RV_STALL) / 1.0))
                st.rotation_euler = (0, 0, turn if k < 2 else -turn)
                st.keyframe_insert("rotation_euler", frame=f)
        for k, a in enumerate(crew):
            astronaut.pose(f"crew{k}", f, t, "work")
        if v > 0.5 and hop == 0.0 and f % 2 == 0:            # the rooster tails off the rear wheels
            for k in (2, 3):
                bpy.context.scene.frame_set(f)
                at = (bpy.data.objects[f"lrv-wheel{k}"].matrix_world.translation).copy()
                d = Vector((-1.0, rnd.uniform(-0.3, 0.3), 0.9)).normalized()
                puffs.emit(pcol, dust, f"dust-{f}-{k}", f, range(f, n + 1),
                           lambda age, at=at, d=d: at + d * (2.0 * age) + Vector((0, 0, -0.8 * age * age)),
                           lambda age: 0.15 + 0.5 * min(age, 1.0), lambda age: max(0.0, 0.45 * (1 - age / 1.0)))
        if variant == "glitch" and f == int(round((RV_BUMP + 0.6) * FPS)):
            space_dust = [Vector((spot.x + x, spot.y, gz))]
            for j in range(8):
                d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0.4)).normalized()
                puffs.emit(pcol, dust, f"thud-{j}", f, range(f, n + 1),
                           lambda age, d=d, c=space_dust[0]: c + d * (2.5 * (1 - math.exp(-age / 0.3))),
                           lambda age: 0.4 + 0.8 * min(age, 1.0), lambda age: max(0.0, 0.5 * (1 - age / 1.4)))
    import style_tests
    cam = style_tests.camera(location=tuple(track[0] + Vector((3.0, -10.0, 2.0))), target=tuple(track[0]), lens=30)
    cam.data.clip_start, cam.data.clip_end = 0.1, 2.0e4
    lag = Vector()                                         # (it follows the rover, smoothed: its bumps stay in the picture)
    for f in range(n + 1):
        lag = track[f] if f == 0 else lag.lerp(track[f], 0.12)
        rs.cam_keys(cam, f, lag + Vector((3.5, -10.0, 2.0)), lag + Vector((0.6, 0.0, 0.9)))
    rs.blur(0.2)


def build_rv_approach(variant, n):
    """The CSM's burn closing on the ascent stage (gemini_space.py's rendezvous approach: drawn nearer). Glitch: the burn
    short, it stops farther off. Failure: it drifts away."""
    import approach
    import gemini_space as gs
    csm, lmr, front = csm_pair(n)
    pcol = common.collection("puffs")
    for f in range(n + 1):
        t = f / FPS
        rs.keyed(csm, f, Matrix.Translation((front - NOSE - approach.rv_gap(variant, t, 20.0), 3.0, 0.8)) @ ON_X)
    for k, tp in enumerate(approach.RV_PUFFS[variant]):
        gs.puff(pcol, csm, int(round(tp * FPS)), n, Vector((1, 0, 0)), 60 + k)
    gs.pair_camera(Vector((front - 38.0, -54.0, 11.0)), Vector((front - 21.0, 0, 0)), n)   # (the target CSM in the frame)


def build_station(variant, n):
    """Station keeping 12 m off the ascent stage, puffing (0.2, 1.4 s) (gemini_space.py's rendezvous). Glitch: it drifts and
    is brought back. Failure: it drifts off and is lost."""
    import gemini_space as gs
    csm, lmr, front = csm_pair(n)
    pcol = common.collection("puffs")
    smooth = launch_clip.smooth
    for f in range(n + 1):
        t = f / FPS
        y = 2.5 + 0.2 * math.sin(2 * math.pi * 0.2 * t)
        x = front - NOSE - 12.0
        if variant == "glitch" and t > 1.9:
            y += 3.0 * smooth((t - 1.9) / 1.0) * (1 - smooth((t - 3.0) / 1.2))
        if variant == "failure" and t > 1.9:
            y += 4.0 * (t - 1.9) ** 1.3
            x -= 1.5 * (t - 1.9)
        rs.keyed(csm, f, Matrix.Translation((x, y, 0.0)) @ ON_X)
    for k, tp in enumerate([0.2, 1.4] + ([3.0] if variant == "glitch" else [])):
        gs.puff(pcol, csm, int(round(tp * FPS)), n, Vector((0, -1 if k == 2 else 1, 0)), 40 + k)
    _pair_camera(front - 2.0, n)                         # (the target CSM in the frame)


def build_hoi(variant, n):
    """The docked CSM and LM, the SPS burning for the high orbit (lunar_gemini_space.py's injection timings: 1.0 to 2.6 s;
    glitch: cut at 1.6, relit; failure: the relight sputters and dies)."""
    import lunar_gemini_space as lgs
    import mercury_space as ms
    import random
    ms.CRAFT = lambda col, name="apcsm": csm_lm(col)
    cap, ga = lgs.scene(1.6e5)
    rs.keyed(cap, 0, lgs.SIDE)
    fl = lgs.burn_flames(common.collection("exhaust"), ["sat5-sps"], size=1.6)
    rnd = random.Random(5)
    for f in range(n + 1):
        t = f / FPS
        on = any(a <= t < b for a, b in lgs.HOI[variant])
        k = (1.0 + 0.05 * math.sin(f * 3.1)) if on else 0.0
        if variant == "failure" and 2.2 <= t < 2.6:
            k *= 0.3 + 0.6 * rnd.random()
        for e in fl:
            rs.key_flame(e, f, k, 1.0)
    import gemini_space as gs
    gs.pair_camera(Vector((6.0, -34.0, 9.0)), Vector((7.0, 0, 0.0)), n)


def build_high(variant, n):
    """The docked CSM and LM in the high orbit, the Earth's disc far below (lunar_gemini_space.py's)."""
    import lunar_gemini_space as lgs
    import mercury_space as ms
    ms.CRAFT = lambda col, name="apcsm": csm_lm(col)
    ms.CAM_SCALE = 5.0
    lgs.build_high_orbit(variant, n)


def _earth(build):
    def run(v, n):
        EARTH["on"] = True
        build(v, n)
    return run


CLIPS_OF = {"tlc": "apollo-tlc", "loi": "apollo-loi", "lorbit": "apollo-lunar-orbit", "descent": "apollo-powered-descent",
            "landing": "apollo-lunar-landing", "flag": "apollo-flag", "liftoff": "apollo-lunar-liftoff", "ascent": "apollo-lunar-ascent",
            "undock": "apollo-undocking-moon", "dock": "apollo-docking-asc-moon", "jettison": "apollo-lem-jettison-moon",
            "moonwalk": "apollo-moonwalk", "samples": "apollo-samples", "rover": "apollo-rover-drive",
            "undock_e": "apollo-undocking", "dock_e": "apollo-docking-asc", "jettison_e": "apollo-lem-jettison",
            "rv_approach": "apollo-rendezvous-target-approach", "rendezvous": "apollo-rendezvous",
            "hoi": "apollo-hoi", "high": "apollo-high-orbit", "staging": "apollo-lunar-ascent-staging"}
rs.DRAWN_AS["apollo-lunar-ascent-staging"] = "apollo-lunar-ascent"   # (the ascent right after the descent: the ascent's timing)
BUILD = {"tlc": with_alone("csm-lm", lambda v, n: zf.build_coast(v, n), folded=True, cam=1.7),
         "loi": with_alone("csm-lm", lambda v, n: lt.build_moon_burn(v, n, "loi"), folded=True),
         "lorbit": with_alone("csm-lm", lt.build_moon_orbit),
         "descent": lambda v, n: _descent(v, n), "landing": da_moon.build_landing, "flag": da_moon.build_flag,
         "liftoff": da_moon.build_liftoff, "ascent": da_moon.build_ascent,
         "undock": lambda v, n: build_parting(v, n, False), "dock": build_docking, "jettison": lambda v, n: build_parting(v, n, True),
         "moonwalk": build_moonwalk, "samples": build_samples, "rover": build_rover,
         "undock_e": _earth(lambda v, n: build_parting(v, n, False)), "dock_e": _earth(build_docking),
         "jettison_e": _earth(lambda v, n: build_parting(v, n, True)), "rv_approach": _earth(build_rv_approach),
         "rendezvous": _earth(build_station), "hoi": build_hoi, "high": build_high,
         "staging": da_moon.build_staging}
SIDECAR = {"tlc": zf.coast_sidecar}
DURATION = {"tlc": zf.CO_D}


def _descent(v, n):
    da_moon.build_descent(v, n)                           # (it sets lt.ALONE "da-legs" and LENGTH 15 itself)


def write_sidecars():
    rs.CLIPS.mkdir(parents=True, exist_ok=True)
    for which, clip in CLIPS_OF.items():
        for v in ("success", "glitch", "failure"):
            p = rs.CLIPS / f"{clip}-{v}.json"
            d = SIDECAR[which](v) if which in SIDECAR else rs.drawn(clip, v)
            p.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8")
            print("wrote", p)


def main(which):
    clip = CLIPS_OF[which]
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    variant = argv[0] if argv else "success"
    sc = bpy.context.scene
    sc.render.fps = FPS
    n = int(round((DURATION[which][variant] if which in DURATION else rs.D(clip)[variant]) * FPS))
    sc.frame_start, sc.frame_end = 0, n
    BUILD[which](variant, n)
    sc.frame_start, sc.frame_end = 0, n
    if "--still" in argv:
        t = float(argv[argv.index("--still") + 1])
        launch_clip.render_still(variant, t, launch_clip.FRAMES.parent / "previews" / clip / f"{variant}-{t:.2f}.png")
    else:
        nums = [int(a) for a in argv[1:3] if a.lstrip("-").isdigit()]
        launch_clip.render_frames(variant, *(nums + [None, None])[:2], clip=clip)


if __name__ == "__main__":
    if "--sidecars" in sys.argv:
        write_sidecars()
