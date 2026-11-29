"""Pioneer Venus Orbiter (May 1978) from the climb to Venus orbit: `pioneer-venus-orbiter-ascent`, `-deployment`, `-tpi`,
`-earth-departure`, `-earth-venus-transit`, `-venus-approach`, `-venus-orbit`; three variants each, as frames, timed to
the drawn sidecars (Surveyor's for the first three and the approach, Mariner 10's transit). The Atlas-Centaur: Ranger's
clips through Surveyor's hooks (as Mariner 10's), with the Orbiter's drum. (shots/pioneer-venus.md)
- earth departure: planets.py's: the drum let go of the Centaur, spinning up, its magnetometer boom telescoping out.
- venus orbit: planets.py's: the drum spinning over the clouds.

    blender -b --python assets-raw/3d/scripts/pvo_<which>.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/pvo_space.py -- --sidecars
"""
import json
import os
import sys
from pathlib import Path

os.environ["LW_ATLAS"] = "centaur"
PREFIX = "pioneer-venus-orbiter"

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402
import moon  # noqa: E402
import pioneer_venus  # noqa: E402
import planets  # noqa: E402
import ranger_space as rs  # noqa: E402
import surveyor_space  # noqa: E402


def _folded(col, parent=None):
    return pioneer_venus.build(col, parent)


def _open(col):
    r = pioneer_venus.build(col)
    pioneer_venus.set_open(1.0)
    return r


rs.PAYLOAD = dict(build=_folded, root="pv", key_open=lambda f, u: None, shroud_r=1.65)      # it opens after the departure
rs.SHIP = _open
rs.VIEW = 1.3


def build_approach(variant, n):
    """Ranger's approach with Venus ahead where the Moon was."""
    rs.build_approach(variant, n)
    meshes = [o for o in bpy.data.collections["moona"].all_objects if o.type == "MESH"]
    root = next(o for o in bpy.data.collections["moona"].all_objects if o.parent is None)
    v = planets.venus(common.collection("planet"), Vector(), moon.R * 1.5)
    v.parent = root
    v.matrix_parent_inverse = Matrix()
    v.location = (0, 0, 0)
    for o in meshes:
        o.hide_render = True


CLIPS_OF = {"ascent": f"{PREFIX}-ascent", "deploy": f"{PREFIX}-deployment", "tpi": f"{PREFIX}-tpi",
            "departure": f"{PREFIX}-earth-departure", "evt": f"{PREFIX}-earth-venus-transit", "approach": f"{PREFIX}-venus-approach",
            "orbit": f"{PREFIX}-venus-orbit"}
surveyor_space.CLIPS_OF.clear()
surveyor_space.CLIPS_OF.update(CLIPS_OF)
surveyor_space.BUILD.update({
    "departure": lambda v, n: planets.build_departure(v, n, _folded, pioneer_venus.key_open, spin=0.25),
    "evt": rs.build_coast, "approach": build_approach,
    "orbit": lambda v, n: planets.build_venus_orbit(v, n, _open, spin=0.25)})


def write_sidecars():
    rs.CLIPS.mkdir(parents=True, exist_ok=True)
    for which, clip in CLIPS_OF.items():
        for v in ("success", "glitch", "failure"):
            p = rs.CLIPS / f"{clip}-{v}.json"
            d = rs.deploy_sidecar(clip, v) if which == "deploy" else rs.drawn(clip, v)
            p.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8")
            print("wrote", p)


if __name__ == "__main__":
    if "--sidecars" in sys.argv:
        write_sidecars()
