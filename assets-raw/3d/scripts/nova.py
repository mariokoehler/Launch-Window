"""The Nova as the user's model (Nova/ in the private model repo: the Saturn C-8 at its published lengths, eight F-1s, eight
J-2s and an S-IVB, fitted to LC-39A's launcher; its render copy built by make_craft_cache.py -- nova), with the direct-ascent
craft on its retrograde module (lunar_gemini.py's "da-stack") on the Nova's payload adapter: the Gemini direct ascent's lunar
missions (the user's, 2026-12-11; shots/lunar-gemini.md). saturn5.py's interface for the clips that fly the Saturn V
(apollo_pad.py, apollo_ascent.py, sat5_lunar.py, chosen there by `LW_SAT5_KIND=nova`): `build(col, name)` returns the root at
the F-1s' exits with the children `<name>-s1` (the first stage, its engines and fins), `-s2` (the second stage with the I/II
interstage *(it dropped on its own; here it stays on the S-II)* and the S-IVB's aft cone), `-s4` (the S-IVB, the IU and the
payload adapter, which stays on it), `-sla` (empty), `-csm` (the craft: `stack`), `-les` (empty: no escape tower); the
flames' anchors on the model's exits (`-f1-0..7`, `-j2-0` the centre J-2, `-j2-1..7`, `-s4-j2`). Every mesh named
`<name>-<group>-model-...` for the break-ups' groups. The stations from the model's spec.py (its PAD_INTERFACE).
"""
import bpy
from mathutils import Matrix

import common
import craft_models
import lunar_gemini as lg

R1, R2, R4 = 6.096, 5.029, 3.302
S1 = (0.0, 48.768)                        # the first stage, to its separation plane
S2 = (48.768, 97.116)                     # the I/II interstage, the S-II-8 and the S-IVB's aft cone
S4 = (97.116, 109.210)                    # the S-IVB from its separation plane
S4_CONE = 0.0                             # (its aft cone stays on the S-II)
IU = (109.210, 110.124)
SEAT = 111.924                            # the payload adapter's top: the retrograde module's base (PAYLOAD_INTERFACE seat)
SEP = SEAT                                # where the craft lets go (the adapter stays on the S-IVB)
TOP = "da-stack"
NOSE = SEAT - craft_models.DA_AD + lg.LENGTH["da-stack"]  # the craft's tip
CM = (NOSE - 3.5, NOSE)                   # (the capsule: what the cameras and the tower's code read as "CM")
YAW = craft_models.S5_YAW                 # its position II (+Y) onto LC-39's tower (our -X), as the Saturn V's
PARTS = {"NV_S1": ("s1", "s1-body"), "NV_Interstage": ("s2", "s2-aft"), "NV_S2": ("s2", "s2-body"),
         "NV_S4B": ("s4", "s4-body"), "NV_IU": ("s4", "iu")}
# LC-39A's arms and tail service masts at rest, clear of the Nova's wider stages (the model's spec.LC39_CLEAR_DEG, the
# arms' AXIS_ANGLE degrees toward open, the masts' toward their 62)
LC39_CLEAR_DEG = {"LC39_SwingArm_1": -9.5, "LC39_SwingArm_2": -8.0, "LC39_SwingArm_3": -8.0, "LC39_SwingArm_4": -9.0,
                  "LC39_SwingArm_5": 0.0, "LC39_SwingArm_6": -16.5, "LC39_SwingArm_7": -13.0,
                  "LC39_SwingArm_8": -11.0, "LC39_SwingArm_9": -9.5,
                  "LC39_TSM_1-2": 58.0, "LC39_TSM_3-2": 58.0, "LC39_TSM_3-4": 58.0}


def _anchor(col, nm, parent):
    o = bpy.data.objects.new(nm, bpy.data.meshes.new(f"{nm}-none"))   # (an empty mesh: the clips set its data, key it, hang
    col.objects.link(o)                                                  # flames on it)
    o.parent = parent
    o.hide_render = True                                                 # (no faces: kept out of the break-ups' groups)
    return o


def build(col, name="sat5", with_lm=True):
    root = common.empty(name, col)
    common.material(f"{name}-white", (0.88, 0.88, 0.86), roughness=0.45)    # (the break-ups' shards' skin, as saturn5's)
    holders = {k: common.empty(f"{name}-{k}", col, root) for k in ("s1", "s2", "s4", "sla", "csm")}
    common.empty(f"{name}-les", col, holders["csm"])
    with bpy.data.libraries.load(str(craft_models.NOVA), link=False) as (src, dst):
        names = [n for n in src.objects if n.startswith("NV_")]
    p = craft_models.append(craft_models.NOVA, names, f"{name}-model-")
    for n, o in p.items():
        if n != "NV_Root":
            col.objects.link(o)
    craft_models.place(p["NV_Root"], col, root, yaw=YAW)
    bpy.context.view_layer.update()
    exits = {n: o.matrix_world.copy() for n, o in p.items() if n.startswith("NV_Exit_")}
    for k in range(8):
        _anchor(col, f"{name}-f1-{k}", holders["s1"]).matrix_world = exits[f"NV_Exit_F1_{k + 1}"]
    for k, j in enumerate((8, 1, 2, 3, 4, 5, 6, 7)):                 # (j2-0 the centre one: the ascent's flame)
        a = _anchor(col, f"{name}-j2-{k}", holders["s2"])
        a.matrix_world = exits[f"NV_Exit_S2_J2_{j}"]
        a.hide_render = True
    _anchor(col, f"{name}-s4-j2", holders["s4"]).matrix_world = exits["NV_Exit_S4B_J2"]
    worlds = [(p[n], holders[h], g, p[n].matrix_world.copy()) for n, (h, g) in PARTS.items()]
    for o, parent, group, mw in worlds:
        o.parent = parent
        o.matrix_parent_inverse.identity()
        o.matrix_world = mw
    for o, parent, group, mw in worlds:
        for m in [o] + list(o.children_recursive):
            if m.type == "MESH" and m.name.startswith(f"{name}-model-"):
                m.name = f"{name}-{group}-model-{m.name[len(name) + 7:]}"
    bpy.data.objects.remove(p["NV_Root"], do_unlink=True)
    st = lg.stack("da-stack", col)                                   # the craft on its retrograde module, its Titan adapter left out
    csm = holders["csm"]
    bpy.context.view_layer.update()
    st.parent = csm
    st.matrix_parent_inverse = csm.matrix_world.inverted()
    st.matrix_world = root.matrix_world @ Matrix.Translation((0, 0, SEAT - craft_models.DA_AD)) @ Matrix.Rotation(YAW, 4, "Z")
    bpy.context.view_layer.update()
    return root

