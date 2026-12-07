"""Luna 17 (November 1970, Lunokhod 1) from the climb to the rover's drive: `luna-17-ascent`, `-deployment`, `-tpi`,
`-trans-lunar-coast`, `-lunar-approach`, `luna-landing-rover`, `lunokhod-deploy`, `lunokhod-drive`; three variants each,
as frames, timed to the drawn sidecars. Luna 15's clips (luna15_space.py) with the Ye-8 carrying the rover
(`LW_YE8=rover`: two ramps folded up, the Lunokhod on the deck). (shots/luna-17.md)
- deploy: the ramps unfold to the ground, the lid opens, the rover rolls down the front ramp. Glitch: its wheels
  turn but it sits, then it rolls late. Failure: the lid never opens; nothing more happens.
- drive: across the mare beside the lander, its tracks behind it, past a rock. Glitch: it stops beside the rock,
  backs off and steers away. Failure: it bogs down at a crater's edge, its wheels digging in, and stops.

    blender -b --python assets-raw/3d/scripts/l17_<which>.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/luna17_space.py -- --sidecars
"""
import json
import math
import os
import random
import sys
from pathlib import Path

os.environ["LW_PROTON"] = "ye8"
os.environ["LW_YE8"] = "rover"
os.environ["LW_PREFIX"] = "luna-17"

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402
import launch_clip  # noqa: E402
import luna15_space as l15  # noqa: E402

l15.SITE = "lunokhod"
import lunar_ground  # noqa: E402
import lunokhod  # noqa: E402
import puffs  # noqa: E402
import ranger_space as rs  # noqa: E402
import style_tests  # noqa: E402
import craft_models  # noqa: E402
import ye8  # noqa: E402

FPS = 30
M = ye8.MODEL                                  # the user's Luna 17: its deck 1.70 m up, four rails at their slope
smooth = launch_clip.smooth
keyed, cam_keys, unparent = rs.keyed, rs.cam_keys, rs.unparent
DECK = ye8.DESC_Z + 0.45                       # the rover's wheels on the deck
RAMP_HINGE = 1.05
RAMP_LEN = 2.3
RAMP_DOWN = math.radians(39)

DP_RAMPS, DP_LID, DP_ROLL = (0.2, 2.6), (3.0, 3.6), 4.0
DP_SLIP, DP_LATE = 4.4, 5.5
DP_V, DP_ACC = 0.55, 0.6                       # rolled at the drive's speed (DR_SPEED), reached over 0.6 s: it rolled off at
#                                                4 m/s, far faster than the drive that follows (user, 2026-12-07)
DP_D = {"success": 11.0, "glitch": 12.0, "failure": 6.4}   # longer than drawn (6.4) to roll down at that speed, cut with its
#                                                front wheels on the ground, its back still on the rails; the roll (and its
#                                                cue) from 4.0 s, not 4.6; the drawn reveals kept
DP_HGA = (2.4, 2.95)                           # (the model) the high-gain antenna up off the lid before it opens


def ramp_path(s):
    """The rover's middle along its way off the lander, s metres from where it sits: (x, z, pitch). Along the deck,
    down the ramp, out on the ground; the pitch eased over a wheelbase where the slope changes. The model: its own
    path (the lowest wheel touching), nose down positive here."""
    if M:
        slope = bpy.data.objects["ye8-model-L17_Ramp_Fwd_L"]["slope_deg"]
        z, p = craft_models.luna17_path(s, slope)
        return s, z, -p
    x_top = RAMP_HINGE
    run = RAMP_LEN * math.cos(RAMP_DOWN)
    drop = RAMP_LEN * math.sin(RAMP_DOWN)

    def z_at(x):
        if x <= x_top:
            return DECK
        if x <= x_top + run:
            return DECK - (x - x_top) * math.tan(RAMP_DOWN)
        return max(0.0, DECK - drop)
    x = s
    zf, zb = z_at(x + 0.85), z_at(x - 0.85)               # the front and back wheels
    return x, (zf + zb) / 2, math.atan2(zb - zf, 1.7)


def ground_z(x, y):
    return lunar_ground.height(x, y)


def rover_on_ground(spot, x, y, heading=0.0):
    """The rover standing on the ground at (x, y) from the spot: its height and pitch from its wheels' heights."""
    c, s = math.cos(heading), math.sin(heading)
    hf = ground_z(spot.x + x + 0.85 * c, spot.y + y + 0.85 * s)
    hb = ground_z(spot.x + x - 0.85 * c, spot.y + y - 0.85 * s)
    hl = ground_z(spot.x + x - 0.8 * s, spot.y + y + 0.8 * c)
    hr = ground_z(spot.x + x + 0.8 * s, spot.y + y - 0.8 * c)
    z = (hf + hb + hl + hr) / 4
    pitch = math.atan2(hb - hf, 1.7)
    roll = math.atan2(hl - hr, 1.6)
    return (Matrix.Translation(Vector((spot.x + x, spot.y + y, z))) @ Matrix.Rotation(heading, 4, "Z") @
            Matrix.Rotation(pitch, 4, "Y") @ Matrix.Rotation(roll, 4, "X"))


def spin_wheels(f, dist):
    if M:
        craft_models.luna17_spin(dist, key=f)
        return
    for w in lunokhod.wheels():
        w.rotation_euler.y = dist / lunokhod.WHEEL_R
        w.keyframe_insert("rotation_euler", frame=f)


def wheel_dust(pcol, mat, at, f, n, name, rnd):
    for j in range(2):
        d = Vector((rnd.uniform(-1.0, -0.4), rnd.uniform(-0.4, 0.4), rnd.uniform(0.3, 0.9))).normalized()
        puffs.emit(pcol, mat, f"{name}-{f:03d}-{j}", f, range(f, n + 1),
                   lambda age, d=d, at=at: at + d * (1.2 * age) + Vector((0, 0, -0.81 * age * age)),
                   lambda age: 0.08 + 0.2 * math.sqrt(min(age, 1.0)),
                   lambda age: min(1.0, age / 0.05) * max(0.0, 0.55 * (1 - age / 1.0)))


def build_deploy(variant, n):
    rs.fresh()
    launch_clip.VOLUME_RANGE = (0.2, 150.0)
    spot = l15.site()
    lp = l15.lander(common.collection("ye8"))
    keyed(lp, 0, Matrix.Translation(spot))
    bpy.context.view_layer.update()
    rover = bpy.data.objects["lk"]
    unparent(rover)
    lid = None if M else lunokhod.lid()
    pcol = common.collection("puffs")
    dust = l15.dust_mat()
    rnd = random.Random(17)
    roll = DP_LATE if variant == "glitch" else DP_ROLL
    dist = 0.0
    for f in range(n + 1):
        t = f / FPS
        ramp_u = smooth((t - DP_RAMPS[0]) / (DP_RAMPS[1] - DP_RAMPS[0]))
        lid_u = 0.0 if variant == "failure" else smooth((t - DP_LID[0]) / (DP_LID[1] - DP_LID[0]))
        if M:
            craft_models.luna17_ramps(ramp_u, key=f)
            craft_models.luna17_hga(smooth((t - DP_HGA[0]) / (DP_HGA[1] - DP_HGA[0])), key=f)
            craft_models.luna17_lid(lid_u, key=f)
        else:
            ye8.set_ramps(ramp_u)
            for k in range(2):
                bpy.data.objects[f"ye8-ramp{k}"].keyframe_insert("rotation_euler", frame=f)
            lid.rotation_euler.y = lunokhod.LID_OPEN * lid_u
            lid.keyframe_insert("rotation_euler", frame=f)
        s = 0.0
        if variant != "failure" and t > roll:
            w = t - roll
            s = DP_V * (w * w / (2 * DP_ACC) if w < DP_ACC else DP_ACC / 2 + (w - DP_ACC))
        x, z, pitch = ramp_path(s)
        keyed(rover, f, Matrix.Translation(spot + Vector((x, 0, z))) @ Matrix.Rotation(pitch, 4, "Y"))
        turning = variant == "glitch" and DP_SLIP <= t < DP_LATE
        dist = s + (1.2 * (min(t, DP_LATE) - DP_SLIP) if variant == "glitch" and t >= DP_SLIP else 0.0)
        spin_wheels(f, dist)
        if turning and f % 3 == 0:                                         # it spins its wheels on the deck
            wheel_dust(pcol, dust, spot + Vector((x - 0.9, -0.8, z + 0.1)), f, n, "slip", rnd)
        if s > 0 and z < 0.2 and f % 4 == 0:
            wheel_dust(pcol, dust, spot + Vector((x - 0.9, 0.8, z + 0.05)), f, n, "roll", rnd)
    c0, a0 = Vector((2.8, -11.0, 2.4)), Vector((1.6, 0, 1.0))           # side on: the ramps in profile
    cam = style_tests.camera(location=tuple(spot + c0), target=tuple(spot + a0), lens=35)
    cam.data.clip_start, cam.data.clip_end = 0.1, 1.0e5
    for f in range(n + 1):
        t = f / FPS
        cam_keys(cam, f, spot + c0 + Vector((0.08, 0.12, 0.0)) * t, spot + a0 + Vector((0.15, 0, -0.05)) * t)
    rs.blur(0.2)


DR_SPEED = 0.55                                  # m/s: drawn faster than its 1 to 2 km/h
DR_FORK, DR_BACK, DR_ON = 3.2, 3.9, 4.8
DR_BOG = 3.2


def track_strip(col, spot, y0, length):
    """A wheel track: a strip laid on the ground along +X from the start, shown up to a keyed x (the shader's Value)."""
    import bmesh
    bm = bmesh.new()
    start = RAMP_HINGE + RAMP_LEN * math.cos(RAMP_DOWN) + 0.1      # from the ramp's foot
    if M:
        slope = math.radians(bpy.data.objects["ye8-model-L17_Ramp_Fwd_L"]["slope_deg"])
        start = craft_models.L17_LANE_X + (craft_models.L17_DECK + craft_models.L15_GROUND) / math.tan(slope) + 0.1
    steps = int((length - start) / 0.15)
    rows = []
    for i in range(steps + 1):
        x = start + i * 0.15
        row = []
        for dy in (-0.11, 0.11):
            row.append(bm.verts.new((x, y0 + dy, ground_z(spot.x + x, spot.y + y0 + dy) - spot.z + 0.012)))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        bm.faces.new((a[0], b[0], b[1], a[1]))
    mat = bpy.data.materials.get("lk-track")
    if mat is None:
        mat = bpy.data.materials.new("lk-track")
        mat.use_nodes = True
        nt = mat.node_tree
        for nd in list(nt.nodes):
            nt.nodes.remove(nd)
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Base Color"].default_value = (0.05, 0.048, 0.045, 1.0)
        bsdf.inputs["Roughness"].default_value = 1.0
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mix = nt.nodes.new("ShaderNodeMixShader")
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        val = nt.nodes.new("ShaderNodeValue")
        val.name = "reach"
        val.outputs[0].default_value = 0.0
        cmp_ = nt.nodes.new("ShaderNodeMath")
        cmp_.operation = "GREATER_THAN"
        nt.links.new(geo.outputs["Position"], sep.inputs[0])
        nt.links.new(sep.outputs["X"], cmp_.inputs[0])
        nt.links.new(val.outputs[0], cmp_.inputs[1])
        nt.links.new(cmp_.outputs[0], mix.inputs["Fac"])           # beyond the rover: clear
        nt.links.new(bsdf.outputs[0], mix.inputs[1])
        nt.links.new(tr.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs["Surface"])
    o = common.mesh_object(f"track{y0:+.1f}", bm, col, mat)
    o.location = spot
    return mat


def build_drive(variant, n):
    rs.fresh()
    launch_clip.VOLUME_RANGE = (0.2, 150.0)
    spot = l15.site()
    lp = l15.lander(common.collection("ye8"))
    keyed(lp, 0, Matrix.Translation(spot))
    ye8.set_ramps(1.0)
    bpy.context.view_layer.update()
    rover = bpy.data.objects["lk"]
    unparent(rover)
    if M:                                        # (the model) working: the antenna up, the lid open, the ninth wheel down
        craft_models.luna17_hga(1.0)
        craft_models.luna17_lid(1.0)
        craft_models.luna17_odo(1.0)
    else:
        lunokhod.lid().rotation_euler.y = lunokhod.LID_OPEN
    x0 = 6.0                                     # it starts out on the ground beyond the ramp, driving on along +X
    tcol = common.collection("tracks")
    mat = track_strip(tcol, spot, 0.8, x0 + 8.0)
    track_strip(tcol, spot, -0.8, x0 + 8.0)
    reach = mat.node_tree.nodes["reach"].outputs[0]
    pcol = common.collection("puffs")
    dust = l15.dust_mat()
    rnd = random.Random(71)
    # a rock: in its way in the glitch, beside it otherwise
    import bmesh
    rb = bmesh.new()
    bmesh.ops.create_icosphere(rb, subdivisions=1, radius=0.22)
    for vv in rb.verts:
        vv.co = Vector((vv.co.x * 1.2, vv.co.y, vv.co.z * 0.7 + 0.06)) * (1 + 0.15 * math.sin(7 * vv.co.x + 5 * vv.co.y))
    rock = common.mesh_object("rock", rb, common.collection("rock"), common.material("rock", (0.22, 0.21, 0.2), roughness=1.0))
    rx = x0 + DR_SPEED * DR_FORK + 1.05
    ry = -1.2                       # beside its near wheels (the camera's side), the same in every variant: it passes close
    rock.location = spot + Vector((rx, ry, ground_z(spot.x + rx, spot.y + ry) - spot.z))
    rock.rotation_euler = (0.2, 0.1, 0.6)
    x, y, dist, sink, far = x0, 0.0, 0.0, 0.0, x0
    for f in range(n + 1):
        t = f / FPS
        v = DR_SPEED * smooth(t / 0.4) if f else 0.0
        if variant == "glitch" and t >= DR_FORK:
            if t < DR_BACK:
                v = DR_SPEED * (1 - smooth((t - DR_FORK) / 0.3))           # it stops short of the rock
            elif t < DR_ON:
                v = -0.35 * math.sin(math.pi * (t - DR_BACK) / (DR_ON - DR_BACK))  # backs off
            else:
                v = DR_SPEED * smooth((t - DR_ON) / 0.4)
        heading = 0.0
        if variant == "glitch" and t >= DR_ON:
            heading = math.radians(10) * smooth((t - DR_ON) / 0.8)       # away from the rock
        if variant == "failure" and t >= DR_BOG:
            v = DR_SPEED * max(0.0, 1 - (t - DR_BOG) / 0.9)
        x += v / FPS * math.cos(heading)
        y += v / FPS * math.sin(heading)
        far = max(far, x)
        spinning = variant == "failure" and DR_BOG <= t < DR_BOG + 2.0
        dist += abs(v) / FPS + (DR_SPEED * 1.6 / FPS if spinning else 0.0)
        if variant == "failure" and t >= DR_BOG:
            sink = 0.12 * smooth((t - DR_BOG) / 1.8)
        m = rover_on_ground(spot - Vector((0, 0, sink)), x, y, heading)
        if variant == "failure" and t >= DR_BOG:
            m = m @ Matrix.Rotation(math.radians(-7) * smooth((t - DR_BOG) / 1.8), 4, "Y")   # its front dug in
        keyed(rover, f, m)
        spin_wheels(f, dist)
        reach.default_value = spot.x + far - 0.9            # (backing off doesn't take its tracks back)
        reach.keyframe_insert("default_value", frame=f)
        if (abs(v) > 0.05 or spinning) and f % (2 if spinning else 5) == 0:
            wheel_dust(pcol, dust, (m @ Vector((-0.9, 0.8, 0.1))).to_3d(), f, n, "w", rnd)
            if spinning:
                wheel_dust(pcol, dust, (m @ Vector((-0.9, -0.8, 0.1))).to_3d(), f, n, "w2", rnd)
    c0, a0 = Vector((x0 - 1.0, -11.0, 3.6)), Vector((x0 - 0.2, 0, 0.3))           # behind it: its tracks in view
    cam = style_tests.camera(location=tuple(spot + c0), target=tuple(spot + a0), lens=35)
    cam.data.clip_start, cam.data.clip_end = 0.1, 1.0e5
    for f in range(n + 1):
        t = f / FPS
        follow = Vector((DR_SPEED * 0.9 * t, 0, 0))                         # the success's pace in every variant
        cam_keys(cam, f, spot + c0 + follow, spot + a0 + follow)
    rs.blur(0.2)


l15.CLIPS_OF.update({"landing": "luna-landing-rover", "deploy_rover": "lunokhod-deploy", "drive": "lunokhod-drive"})
for k in ("sampler", "liftoff", "tec", "earth", "descent"):
    l15.CLIPS_OF.pop(k, None)
l15.BUILD.update({"deploy_rover": build_deploy, "drive": build_drive})
_l15_durations = l15.durations


def deploy_sidecar(v):
    """The drawn sidecar at DP_D's length, the success's roll cue moved to DP_ROLL."""
    d = rs.drawn("lunokhod-deploy", v)
    d["duration"] = DP_D[v]
    if v == "success":
        for c in d["cues"]:
            if c["sound"] == "deploy" and c["at"] > 1.0:
                c["at"] = DP_ROLL
    return d


def durations(which):
    return dict(DP_D) if which == "deploy_rover" else _l15_durations(which)


l15.durations = durations                      # (main looks it up at call time)


def write_sidecars():
    l15.write_sidecars()
    for v in ("success", "glitch", "failure"):
        p = rs.CLIPS / f"lunokhod-deploy-{v}.json"
        p.write_text(json.dumps(deploy_sidecar(v), indent=1) + "\n", encoding="utf-8")
        print("wrote", p)


if __name__ == "__main__":
    if "--sidecars" in sys.argv:
        write_sidecars()
